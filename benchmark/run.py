"""Builds, checks and measures every service, then writes benchmark/results/results.json.

    python benchmark/run.py                      build and measure everything
    python benchmark/run.py --only go,axum       only the services whose name contains one of these
    python benchmark/run.py --check              only verify that every service answers correctly
    python benchmark/run.py --build-times        only time the builds, and add them to the existing results
    python benchmark/run.py --profile            record the traffic that the GraalVM native builds are optimised for

Needs Docker and Python 3.11+. Everything runs in containers named bench-*.
"""
import argparse
import datetime
import gzip
import json
import pathlib
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "benchmark" / "results" / "results.json"
SCRIPTS = ROOT / "book-database" / "src" / "main" / "resources" / "scripts"

NETWORK, SUBNET = "bench-books", "10.77.0.0/24"
MYSQL, CLIENT, SERVICE = "bench-mysql", "bench-client", "bench-service"
SERVICE_IP = "10.77.0.50"
URL = f"http://{SERVICE_IP}:8080/v1/books"
TOTAL_BOOKS = 1_000_000

# Separate CPUs, so the service, the database and the load generator never compete
SERVICE_CPUS, MYSQL_CPUS, CLIENT_CPUS = "0-3", "4-11", "12-23"
SERVICE_MEMORY = "2g"

PHASES = [("byId100", "byId", 100), ("byId500", "byId", 500), ("page100", "page", 100)]
COMMENTS = {".py": "#", ".ex": "#", ".clj": ";"}
FIELDS = ["id", "title", "isbn", "languageId", "numPages", "publicationDate", "publisherId"]


def docker(*args, check=True, timeout=None):
    done = subprocess.run(["docker", *map(str, args)], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=timeout)
    if check and done.returncode:
        raise RuntimeError(f"docker {' '.join(map(str, args))[:200]}\n{done.stdout[-1500:]}{done.stderr[-1500:]}")
    return done.stdout.strip()


def in_client(script, **kwargs):
    return docker("exec", CLIENT, "sh", "-c", script, **kwargs)


# ---------------------------------------------------------------- environment

def start_environment():
    stop_environment()
    docker("network", "create", "--subnet", SUBNET, NETWORK)
    docker("build", "-q", "-t", "bench/gatling", ROOT / "book-performance-tests")
    docker("run", "-d", "--name", CLIENT, "--network", NETWORK, "--cpuset-cpus", CLIENT_CPUS,
           "--entrypoint", "sleep", "bench/gatling", "infinity")
    docker("run", "-d", "--name", MYSQL, "--network", NETWORK, "--network-alias", "book-mysql-db",
           "--cpuset-cpus", MYSQL_CPUS, "-e", "MYSQL_ROOT_PASSWORD=root", "-e", "MYSQL_ROOT_HOST=%",
           "-v", f"{SCRIPTS / 'book_schema.sql'}:/docker-entrypoint-initdb.d/0_init.sql:ro",
           "-v", f"{SCRIPTS / 'book_million.sql'}:/docker-entrypoint-initdb.d/1_million.sql:ro",
           "mysql:8.4", "--innodb-buffer-pool-size=2G", "--max-connections=500", "--skip-log-bin")
    print("Loading 1,000,000 books into MySQL...", flush=True)
    # Over TCP, because the temporary server used while loading only listens on the socket.
    # Reading every title also brings the whole table into the buffer pool.
    query = ("exec mysql -h127.0.0.1 -uroot -proot performance-books -N "
             "-e 'SELECT COUNT(*), SUM(LENGTH(title)) FROM book'")
    deadline = time.time() + 180
    while time.time() < deadline:
        rows = docker("exec", MYSQL, "sh", "-c", query, check=False)
        if rows:
            assert int(rows.split()[0]) == TOTAL_BOOKS, f"expected {TOTAL_BOOKS} books, got {rows}"
            return
        time.sleep(1)
    raise RuntimeError("MySQL did not become ready in 3 minutes")


def stop_environment():
    docker("rm", "-f", "-v", SERVICE, CLIENT, MYSQL, check=False)
    docker("network", "rm", NETWORK, check=False)


def start_service(name):
    docker("rm", "-f", SERVICE, check=False)
    docker("run", "-d", "--name", SERVICE, "--network", NETWORK, "--ip", SERVICE_IP, "--cpuset-cpus", SERVICE_CPUS,
           "--memory", SERVICE_MEMORY, "--memory-swap", SERVICE_MEMORY, f"bench/{name}")


def measured_start(name):
    """Milliseconds from container start until the first book is served."""
    docker("rm", "-f", SERVICE, check=False)
    probe = subprocess.Popen(
        ["docker", "exec", CLIENT, "timeout", "90", "sh", "-c",
         f"until curl -sf --connect-timeout 0.05 -o /dev/null {URL}/1; do :; done; date +%s%N"],
        stdout=subprocess.PIPE, text=True)
    time.sleep(0.5)
    start_service(name)
    while probe.poll() is None:
        time.sleep(0.2)
        if docker("inspect", "-f", "{{.State.Running}}", SERVICE) != "true":
            probe.kill()
            in_client("pkill timeout", check=False)
    ready = probe.communicate()[0].strip()
    if not ready:
        raise RuntimeError(f"the service stopped or gave no answer in 90 s\n{docker('logs', '--tail', 30, SERVICE, check=False)}")
    started = in_client(f"date -d {docker('inspect', '-f', '{{.State.StartedAt}}', SERVICE)} +%s%N")
    return (int(ready) - int(started)) / 1e6


# ---------------------------------------------------------------- correctness

def check_contract():
    """A fast wrong answer is worthless, so every service must first give the right ones."""
    status = "curl -s -o /dev/null -w '%{http_code}' "
    book = json.loads(in_client(f"curl -s {URL}/1"))
    assert sorted(book) == sorted(FIELDS), f"fields {sorted(book)}"
    assert (book["id"], book["languageId"], book["numPages"], book["publicationDate"], book["publisherId"]) == \
           (1, 2, 276, "1996-09-01", 1010), book
    for book_id in (777_777, TOTAL_BOOKS):
        assert json.loads(in_client(f"curl -s {URL}/{book_id}"))["id"] == book_id
    assert in_client(f"{status} {URL}/{TOTAL_BOOKS + 1}") == "404", "a missing book must be 404"
    page = json.loads(in_client(f"curl -s '{URL}?after=500000&limit=50'"))
    assert [b["id"] for b in page] == list(range(500_001, 500_051)), "wrong page"
    assert sorted(page[0]) == sorted(FIELDS)


# ---------------------------------------------------------------- measuring

def megabytes(text):
    value, unit = re.match(r"([\d.]+)\s*([kKMG]?i?B)", text).groups()
    return float(value) * {"B": 1e-6, "kB": 1e-3, "KiB": 1 / 1024, "MiB": 1, "GiB": 1024, "MB": 0.954, "GB": 954}[unit]


class Sampler:
    """Records memory and CPU of the containers about once per second."""

    def __enter__(self):
        self.samples = {SERVICE: [], MYSQL: [], CLIENT: []}
        self.process = subprocess.Popen(["docker", "stats", "--format", "{{.Name}}|{{.CPUPerc}}|{{.MemUsage}}",
                                         SERVICE, MYSQL, CLIENT], stdout=subprocess.PIPE, text=True, encoding="utf-8")
        self.thread = threading.Thread(target=self._read, daemon=True)
        self.thread.start()
        return self

    def _read(self):
        for line in self.process.stdout:
            match = re.search(r"(bench-[a-z]+)\|([\d.]+)%\|(\S+)", line)
            if match:
                self.samples[match[1]].append((float(match[2]), megabytes(match[3])))

    def __exit__(self, *_):
        self.process.terminate()
        self.thread.join(5)

    def cpu(self, container):
        # the first and last samples are partly outside the load
        values = [cpu for cpu, _ in self.samples[container]]
        return round(statistics.mean(values[2:-1] or values or [0]), 1)

    def peak_memory(self):
        return round(max((memory for _, memory in self.samples[SERVICE]), default=0), 1)


def gatling(scenario, users, seconds):
    out = in_client(
        f"rm -rf /tmp/gatling && java -Xmx6g --add-opens=java.base/java.lang=ALL-UNNAMED -Dscenario={scenario} -Dusers={users} -DdurationSeconds={seconds} "
        f"-DbookUrl=http://{SERVICE_IP}:8080 -cp 'target/test-classes:target/libs/*' io.gatling.app.Gatling "
        "-s com.performance.book.simulation.BookLoadSimulation -rf /tmp/gatling > /tmp/gatling.log 2>&1; "
        "tail -60 /tmp/gatling.log", timeout=seconds + 120)
    # Gatling 3.17 has no JSON statistics, so this reads its final summary: "> name | total | ok | failed"
    summary = {name.strip(): cells.split("|") for name, cells in re.findall(r"^> ([^|\n]+)\|(.+)$", out, re.M)}
    if "request count" not in summary:
        raise RuntimeError(f"Gatling wrote no statistics\n{out[-1500:]}")

    def number(key, column=1):
        text = summary[key][column].strip().replace(",", "")
        return 0.0 if text == "-" else float(text)

    requests, failed = number("request count", 0), number("request count", 2)
    return {"requests": int(requests), "failed": int(failed),
            "requestsPerSecond": round((requests - failed) / seconds, 1),
            "meanMs": number("mean response time (ms)"),
            "meanFailedMs": number("mean response time (ms)", 2) if failed else None,
            "p50Ms": number("response time 50th percentile (ms)"),
            "p95Ms": number("response time 95th percentile (ms)"),
            "p99Ms": number("response time 99th percentile (ms)"), "maxMs": number("max response time (ms)")}


def full_read():
    """Reads all books three times with one client."""
    with Sampler() as sampler:
        rows = in_client(f"curl -s --max-time 180 {URL} | tr ',' '\\n' | grep -c '\"id\":' || true", timeout=200)
        if int(rows or 0) != TOTAL_BOOKS:
            state = docker("inspect", "-f", "{{.State.Status}} oom={{.State.OOMKilled}}", SERVICE)
            return {"error": f"returned {rows or 0} of {TOTAL_BOOKS} books ({state})",
                    "peakMemoryMb": sampler.peak_memory()}
        runs = [in_client(f"curl -s --max-time 180 -o /dev/null -w '%{{time_total}} %{{time_starttransfer}} "
                          f"%{{size_download}} %{{exitcode}}' {URL}", check=False, timeout=200).split() for _ in range(3)]
        if any(r[3] != "0" for r in runs):
            state = docker("inspect", "-f", "{{.State.Status}} oom={{.State.OOMKilled}}", SERVICE)
            return {"error": f"failed on a repeated read ({state})", "peakMemoryMb": sampler.peak_memory()}
    return {"seconds": round(statistics.median(float(r[0]) for r in runs), 2),
            "firstByteSeconds": round(statistics.median(float(r[1]) for r in runs), 3),
            "sizeMb": round(float(runs[0][2]) / 1e6, 1), "peakMemoryMb": sampler.peak_memory()}


def layers_mb(image):
    sizes = docker("history", "--human=false", "--format", "{{.Size}}", image).split()
    return sum(map(int, sizes)) / 1e6


def image_sizes(name):
    base = re.findall(r"^FROM (\S+)", (ROOT / name / "Dockerfile").read_text(encoding="utf-8"), re.M)[-1]
    if not docker("image", "inspect", "-f", "ok", base, check=False):
        docker("pull", "-q", base)
    total = layers_mb(f"bench/{name}")
    return {"imageMb": round(total, 1), "appMb": round(total - layers_mb(base), 1)}


def build_seconds(name):
    """Seconds to build the image after a code change, with the libraries already downloaded. Best of two."""
    seconds = []
    for attempt in range(2):
        with tempfile.TemporaryDirectory() as folder:
            context = pathlib.Path(folder) / name
            shutil.copytree(ROOT / name, context, ignore=shutil.ignore_patterns("target", "bin", "obj", "old", "monitoring", ".mvn"))
            source = next(p for p in sorted(context.rglob("*")) if p.name not in ("build.rs", "build.clj")
                          and p.suffix in (".java", ".go", ".rs", ".cs", ".js", ".py", ".ex", ".gleam", ".clj"))
            with source.open("a", encoding="utf-8") as file:
                file.write(f"\n{COMMENTS.get(source.suffix, '//')} build {time.time_ns()}\n")
            start = time.time()
            docker("build", "-q", "--output", "type=cacheonly", context)
            seconds.append(time.time() - start)
    return round(min(seconds), 1)


def add_build_time(name):
    seconds = build_seconds(name)
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    next(s for s in data["services"] if s["name"] == name)["buildSeconds"] = seconds
    RESULTS.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    print(f"  build {seconds} s", flush=True)


def record_profile(name):
    """Runs an instrumented build under the benchmark's load and saves what it recorded, for GraalVM's --pgo."""
    measured_start(f"{name}-profile")
    gatling("byId", 100, 12)
    gatling("page", 100, 12)
    full_read()
    docker("stop", "-t", 60, SERVICE)  # the profile is written on exit
    with tempfile.TemporaryDirectory() as folder:
        docker("cp", f"{SERVICE}:/default.iprof", folder)
        profile = (pathlib.Path(folder) / "default.iprof").read_bytes()
    (ROOT / name / "default.iprof.gz").write_bytes(gzip.compress(profile, mtime=0))
    print(f"  recorded {len(profile) / 1e6:.0f} MB", flush=True)


def measure(service, seconds):
    name = service["name"]
    result = dict(service, **image_sizes(name))
    result["startupMs"] = round(statistics.median(measured_start(name) for _ in range(3)))
    check_contract()
    time.sleep(5)
    with Sampler() as sampler:
        time.sleep(4)
    result["idleMemoryMb"] = sampler.peak_memory()

    # JIT compilers need load before they reach full speed
    gatling("byId", 100, seconds)
    gatling("page", 100, seconds // 2)

    for key, scenario, users in PHASES:
        with Sampler() as sampler:
            result[key] = gatling(scenario, users, seconds)
        result[key] |= {"peakMemoryMb": sampler.peak_memory(), "cpuPercent": sampler.cpu(SERVICE),
                        "mysqlCpuPercent": sampler.cpu(MYSQL), "gatlingCpuPercent": sampler.cpu(CLIENT)}
        print(f"  {key}: {result[key]['requestsPerSecond']:>9,.0f} req/s  p99 {result[key]['p99Ms']:.0f} ms  "
              f"{result[key]['peakMemoryMb']:.0f} MB  failed {result[key]['failed']}", flush=True)
    result["fullRead"] = {"mode": service["fullRead"], **full_read()}
    print(f"  full read: {result['fullRead']}", flush=True)
    return result


def save(result, seconds):
    data = json.loads(RESULTS.read_text(encoding="utf-8")) if RESULTS.exists() else {"services": []}
    order = [s["name"] for s in json.loads((ROOT / "benchmark" / "services.json").read_text(encoding="utf-8"))]
    result.update({"buildSeconds": s["buildSeconds"] for s in data["services"]
                   if s["name"] == result["name"] and "buildSeconds" in s})
    others = [s for s in data["services"] if s["name"] != result["name"] and s["name"] in order]
    info = json.loads(docker("info", "--format", "{{json .}}"))
    cpu = in_client("grep -m1 'model name' /proc/cpuinfo | cut -d: -f2")
    RESULTS.parent.mkdir(exist_ok=True)
    RESULTS.write_text(json.dumps({
        "environment": {"cpu": cpu, "dockerCpus": info["NCPU"], "dockerMemoryGb": round(info["MemTotal"] / 2 ** 30),
                        "docker": info["ServerVersion"], "os": info["OperatingSystem"], "mysql": "8.4",
                        "gatling": "3.17.0", "books": TOTAL_BOOKS, "serviceCpus": SERVICE_CPUS,
                        "serviceMemory": SERVICE_MEMORY, "secondsPerTest": seconds, "connectionPool": 32},
        "services": sorted(others + [result], key=lambda s: order.index(s["name"])),
    }, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--only", help="comma separated parts of service names")
    parser.add_argument("--check", action="store_true", help="only verify the answers")
    parser.add_argument("--build-times", action="store_true", help="only time the builds of measured services")
    parser.add_argument("--profile", action="store_true", help="only record the profiles of the native services")
    parser.add_argument("--no-build", action="store_true", help="use the images that already exist")
    parser.add_argument("--seconds", type=int, default=30, help="duration of each load test (default 30)")
    args = parser.parse_args()

    services = json.loads((ROOT / "benchmark" / "services.json").read_text(encoding="utf-8"))
    if args.only:
        services = [s for s in services if any(part in s["name"] for part in args.only.split(","))]
    if args.profile:
        services = [s for s in services if "native" in s["runtime"]]
    failures = []

    def attempt(service, action):
        try:
            action()
        except Exception as error:
            failures.append(service["name"])
            print(f"  FAILED {service['name']}: {error}", flush=True)

    if args.build_times:
        for number, service in enumerate(services, 1):
            print(f"{number}/{len(services)} {service['name']}", flush=True)
            attempt(service, lambda: add_build_time(service["name"]))
        sys.exit(f"Failed: {', '.join(failures)}" if failures else 0)

    if not args.no_build:
        for service in list(services):
            print(f"Building {service['name']}", flush=True)
            image = ["-t", f"bench/{service['name']}"]
            if args.profile:
                image = ["-t", f"bench/{service['name']}-profile", "--build-arg", "OPTIMIZE=--pgo-instrument"]
            attempt(service, lambda: docker("build", "-q", *image, ROOT / service["name"]))
        services = [s for s in services if s["name"] not in failures]

    try:
        start_environment()
        for number, service in enumerate(services, 1):
            stamp = datetime.datetime.now().strftime("%H:%M:%S")
            print(f"[{stamp}] {number}/{len(services)} {service['name']}", flush=True)

            def run():
                if args.profile:
                    record_profile(service["name"])
                elif args.check:
                    print(f"  startup {measured_start(service['name']):.0f} ms", flush=True)
                    check_contract()
                    print(f"  full read {full_read()}", flush=True)
                else:
                    result = measure(service, args.seconds)
                    result["measuredAt"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
                    save(result, args.seconds)

            attempt(service, run)
    finally:
        stop_environment()
    if failures:
        sys.exit(f"Failed: {', '.join(failures)}")


if __name__ == "__main__":
    main()
