"""Turns benchmark/results/results.json into benchmark/results/report.html and the charts used by README.md.

    python benchmark/report.py

Standard library only. The HTML file needs no server and no internet connection.
"""
import html
import json
import math
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
RESULTS = ROOT / "benchmark" / "results" / "results.json"
REPORT = ROOT / "benchmark" / "results" / "report.html"
CHARTS = ROOT / "books-assets" / "charts"
README = ROOT / "README.md"

GROUPS = {"jvm": "Java on the JVM", "native": "Java, GraalVM native", "other": "Other languages"}
LIGHT = {"surface": "#ffffff", "ink": "#191919", "muted": "#666666", "grid": "#e6e6e6",
         "jvm": "#257de0", "native": "#f47230", "other": "#00b894"}
DARK = {"surface": "#191919", "ink": "#efefef", "muted": "#9c9c9c", "grid": "#383838",
        "jvm": "#338ced", "native": "#e76624", "other": "#00a888"}


def variables(colors):
    return "".join(f"--{name}:{value};" for name, value in colors.items())


THEME = (f":root{{color-scheme:light;{variables(LIGHT)}}}"
         f"@media (prefers-color-scheme:dark){{:root{{color-scheme:dark;{variables(DARK)}}}}}")
SVG_STYLE = ("text{font:13px system-ui,-apple-system,'Segoe UI',sans-serif;fill:var(--ink)}"
             ".m{fill:var(--muted);font-size:12px}.t{font-size:17px;font-weight:600}"
             ".g{stroke:var(--grid)}.jvm{fill:var(--jvm)}.native{fill:var(--native)}.other{fill:var(--other)}")


def group(service):
    if service["language"] != "Java":
        return "other"
    return "native" if "native" in service["runtime"] else "jvm"


def show(value, unit=""):
    if value is None:
        return "failed"
    text = f"{value:,.0f}" if value >= 100 else f"{value:,.1f}".removesuffix(".0") if value >= 10 else f"{value:.2g}"
    return f"{text}{unit}"


# ---------------------------------------------------------------- metrics

def under_load(service):
    return max(service[phase]["peakMemoryMb"] for phase in ("byId100", "byId500", "page100"))


# key, title, higher is better, unit, value, explanation
METRICS = [
    ("throughput-by-id", "One book by id, 100 users", True, " req/s", lambda s: s["byId100"]["requestsPerSecond"],
     "Requests per second when 100 users keep asking for a random book out of 1,000,000. "
     "The work per request is tiny, so this mostly shows the cost of the framework itself."),
    ("throughput-by-id-500", "One book by id, 500 users", True, " req/s", lambda s: s["byId500"]["requestsPerSecond"],
     "The same request with five times more users. A good service keeps its speed; a weak one gets slower."),
    ("latency-p99", "Slowest 1% of requests, 500 users", False, " ms", lambda s: s["byId500"]["p99Ms"],
     "99% of the requests were faster than this. It is what an unlucky user notices when the service is saturated."),
    ("throughput-page", "Page of 50 books, 100 users", True, " req/s", lambda s: s["page100"]["requestsPerSecond"],
     "Requests per second for 50 books at a time from a random position. "
     "Reading rows, creating objects and writing JSON matter more here than HTTP handling."),
    ("memory", "Peak memory under load", False, " MB", under_load,
     "Highest container memory seen in the three load tests, with a limit of 2 GB. The JVM keeps memory it could "
     "give back, so its number is what it uses when 2 GB is available, not the least it can run with."),
    ("startup", "Startup time", False, " ms", lambda s: s["startupMs"],
     "From container start until the first book is served, median of three starts."),
    ("image-size", "Docker image size", False, " MB", lambda s: s["imageMb"],
     "Uncompressed size of the final image, including the base image and the runtime."),
    ("full-read", "Read all 1,000,000 books", False, " s", lambda s: s["fullRead"].get("seconds"),
     "Time for one client to download the whole table as JSON, median of three reads. "
     "Services marked 'streamed' in the table write rows as they read them; 'buffered' ones build the full list first."),
    ("cpu-efficiency", "Requests per CPU core, 500 users", True, " req/s",
     lambda s: s["byId500"]["requestsPerSecond"] * 100 / s["byId500"]["cpuPercent"],
     "Requests per second divided by the CPU cores the service really used. "
     "The best ones do the most work with the same processor, which matters when you pay for it."),
    ("build-time", "Build time", False, " s", lambda s: s.get("buildSeconds"),
     "Time to build the Docker image after a code change, with the libraries already downloaded. "
     "Python and Node.js have nothing to compile. Go and Rust compile their libraries again here."),
]
PHASES = [("byId100", "One book by id", 100), ("byId500", "One book by id", 500), ("page100", "Page of 50 books", 100)]
SCORE_KEYS = ("throughput-by-id-500", "throughput-page", "latency-p99", "memory", "startup", "image-size")


def score(service, services):
    """Geometric mean of 'how close to the best' over SCORE_KEYS, 0 to 100."""
    parts = []
    for key, _, higher, _, value, _ in METRICS:
        if key in SCORE_KEYS:
            values = [max(value(s), 1e-9) for s in services]
            mine = max(value(service), 1e-9)
            parts.append(mine / max(values) if higher else min(values) / mine)
    return 100 * math.prod(parts) ** (1 / len(parts))


# ---------------------------------------------------------------- charts

def ticks(top, count=5):
    raw = top / count
    size = 10 ** math.floor(math.log10(raw))
    step = next(m * size for m in (1, 2, 2.5, 5, 10) if m * size >= raw)
    return [step * i for i in range(math.ceil(top / step) + 1)]


def legend(x, y):
    parts = []
    for key, label in GROUPS.items():
        parts.append(f'<circle class="{key}" cx="{x + 5}" cy="{y - 4}" r="5"/><text class="m" x="{x + 16}" y="{y}">{label}</text>')
        x += 32 + 7 * len(label)
    return "".join(parts)


def svg(width, height, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
            f'aria-label="{html.escape(title)}"><style>{THEME}{SVG_STYLE}</style>'
            f'<rect width="{width}" height="{height}" fill="var(--surface)"/>'
            f'<text class="t" x="16" y="28">{html.escape(title)}</text>{body}</svg>')


def bar_chart(title, higher, unit, rows):
    """rows: (service, value or None), drawn best first."""
    rows = sorted(rows, key=lambda r: (r[1] is None, (-r[1] if higher else r[1]) if r[1] is not None else 0))
    left, right, top, band = 190, 90, 76, 24
    width, height = 860, top + band * len(rows) + 14
    longest = max(value for _, value in rows if value is not None)
    scale = (width - left - right) / longest
    body = [f'<text class="m" x="16" y="50">{"Higher" if higher else "Lower"} is better</text>', legend(left, 50)]
    for i, (service, value) in enumerate(rows):
        y = top + i * band
        label = html.escape(service["label"])
        tip = html.escape(f'{service["label"]}: {show(value, unit)} ({service["framework"]}, {service["runtime"]})')
        body.append(f'<g data-tip="{tip}"><rect x="0" y="{y - 4}" width="{width}" height="{band}" fill="transparent"/>'
                    f'<text x="{left - 10}" y="{y + 12}" text-anchor="end">{label}</text>')
        if value is not None:
            length = max(value * scale, 2)
            radius = min(4, length / 2)
            body.append(f'<path class="{group(service)}" d="M{left} {y}h{length - radius:.1f}a{radius:.1f} {radius:.1f} 0 0 1 '
                        f'{radius:.1f} {radius:.1f}v{16 - 2 * radius:.1f}a{radius:.1f} {radius:.1f} 0 0 1 -{radius:.1f} '
                        f'{radius:.1f}h-{length - radius:.1f}z"/>')
            body.append(f'<text class="m" x="{left + length + 8:.1f}" y="{y + 12}">{show(value, unit)}</text>')
        else:
            body.append(f'<text class="m" x="{left + 8}" y="{y + 12}">did not finish</text>')
        body.append("</g>")
    body.append(f'<line class="g" x1="{left}" x2="{left}" y1="{top - 6}" y2="{height - 14}"/>')
    return svg(width, height, title, "".join(body))


def scatter_chart(services):
    """Memory is on a log scale: the services range from about ten to over a thousand megabytes."""
    width, height, left, right, top, bottom = 860, 500, 70, 30, 76, 440
    points = [(s, under_load(s), s["byId500"]["requestsPerSecond"]) for s in services]
    low = math.floor(math.log10(min(p[1] for p in points)))
    high = math.log10(max(p[1] for p in points) * 1.3)
    steps = ticks(max(p[2] for p in points))
    px = lambda mb: left + (math.log10(mb) - low) / (high - low) * (width - left - right)
    py = lambda rps: bottom - rps / steps[-1] * (bottom - top)
    body = ['<text class="m" x="16" y="50">Top left is best</text>', legend(190, 50)]
    for step in steps:
        body.append(f'<line class="g" x1="{left}" x2="{width - right}" y1="{py(step):.1f}" y2="{py(step):.1f}"/>'
                    f'<text class="m" x="{left - 8}" y="{py(step) + 4:.1f}" text-anchor="end">{step / 1000:g}K</text>')
    for mb in (m * 10 ** e for e in range(low, 5) for m in (1, 3)):
        if low <= math.log10(mb) <= high:
            body.append(f'<text class="m" x="{px(mb):.1f}" y="{bottom + 20}" text-anchor="middle">{mb:g} MB</text>')
    body.append(f'<text class="m" x="{(left + width - right) / 2}" y="{bottom + 44}" text-anchor="middle">'
                'Peak memory under load (log scale)</text>')
    taken = []
    for service, mb, rps in sorted(points, key=lambda p: -p[2]):
        x, y, label = px(mb), py(rps), service["label"]
        size = 7 * len(label)
        text = ""
        # try right, left, above and below; a point without room keeps its tooltip and its table row
        for tx, ty in ((x + 9, y + 4), (x - 9 - size, y + 4), (x - size / 2, y - 10), (x - size / 2, y + 20)):
            box = (tx, ty - 12, tx + size, ty + 3)
            clear = all(box[2] < b[0] or box[0] > b[2] or box[3] < b[1] or box[1] > b[3] for b in taken)
            dots = all(not (box[0] - 6 < px(m) < box[2] + 6 and box[1] - 5 < py(r) < box[3] + 5)
                       for s, m, r in points if s is not service)
            if clear and dots and tx > left and box[2] < width:
                taken.append(box)
                text = f'<text class="m" x="{tx:.1f}" y="{ty:.1f}">{html.escape(label)}</text>'
                break
        tip = html.escape(f"{label}: {show(rps)} req/s with {show(mb)} MB")
        body.append(f'<g data-tip="{tip}"><circle cx="{x:.1f}" cy="{y:.1f}" r="14" fill="transparent"/>'
                    f'<circle class="{group(service)}" cx="{x:.1f}" cy="{y:.1f}" r="6" stroke="var(--surface)" stroke-width="2"/>{text}</g>')
    return svg(width, height, "Speed against memory, 500 users", "".join(body))


# ---------------------------------------------------------------- page

PAGE_STYLE = """
*{box-sizing:border-box}
body{margin:0;background:var(--surface);color:var(--ink);font:16px/1.55 system-ui,-apple-system,'Segoe UI',sans-serif}
main{max-width:940px;margin:0 auto;padding:40px 20px 80px}
h1{font-size:32px;line-height:1.2;margin:0 0 8px}h2{font-size:22px;margin:56px 0 8px}p{max-width:70ch}
.muted{color:var(--muted)}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin:28px 0}
.tile{border:1px solid var(--grid);border-radius:8px;padding:14px 16px}
.tile b{display:block;font-size:20px}.tile span{color:var(--muted);font-size:14px}
figure{margin:28px 0 0;border:1px solid var(--grid);border-radius:8px;overflow:auto}
figure svg{display:block;width:100%;min-width:640px;height:auto}
[data-tip]:hover rect{fill:var(--grid);fill-opacity:.5}
.table{overflow:auto;border:1px solid var(--grid);border-radius:8px}
table{border-collapse:collapse;font-size:14px;width:100%;font-variant-numeric:tabular-nums}
th,td{padding:8px 10px;text-align:right;white-space:nowrap;border-bottom:1px solid var(--grid)}
th:first-child,td:first-child{text-align:left;position:sticky;left:0;background:var(--surface)}
th button{all:unset;cursor:pointer;font-weight:600}th button:focus-visible{outline:2px solid var(--jvm)}
#tip{position:fixed;pointer-events:none;background:var(--ink);color:var(--surface);padding:6px 10px;border-radius:6px;font-size:13px;opacity:0;max-width:320px}
"""

SCRIPT = """
const tip=document.getElementById('tip');
document.addEventListener('pointermove',e=>{const g=e.target.closest('[data-tip]');tip.style.opacity=g?1:0;
 if(g){tip.textContent=g.dataset.tip;tip.style.left=Math.min(e.clientX+14,innerWidth-tip.offsetWidth-8)+'px';tip.style.top=(e.clientY+16)+'px'}});
document.querySelectorAll('th button').forEach(b=>b.onclick=()=>{const body=b.closest('table').tBodies[0],i=b.parentNode.cellIndex;
 const up=b.dataset.up!=='1';b.dataset.up=up?'1':'0';const v=r=>r.cells[i].dataset.v;
 [...body.rows].sort((a,c)=>(isNaN(v(a))?v(a).localeCompare(v(c)):v(a)-v(c))*(up?1:-1)).forEach(r=>body.append(r))});
"""


def table(services):
    columns = [("Service", None), ("Score", lambda s: score(s, services))]
    columns += [(title, value) for _, title, _, _, value, _ in METRICS]
    columns += [("p50 ms, 500 users", lambda s: s["byId500"]["p50Ms"]), ("Idle memory MB", lambda s: s["idleMemoryMb"]),
                ("Memory in full read MB", lambda s: s["fullRead"]["peakMemoryMb"]),
                ("Compiled app without base image MB", lambda s: s["appMb"]),
                ("CPU % (max 400)", lambda s: s["byId500"]["cpuPercent"]),
                ("Failed requests", lambda s: sum(s[p]["failed"] for p in ("byId100", "byId500", "page100")))]
    head = "".join(f"<th><button>{title}</button></th>" for title, _ in columns)
    rows = []
    for s in sorted(services, key=lambda s: -score(s, services)):
        cells = [f'<td data-v="{html.escape(s["label"])}">{html.escape(s["label"])}<br><span class="muted">'
                 f'{html.escape(s["framework"])} · {html.escape(s["persistence"])} · {html.escape(s["runtime"])} · {s["fullRead"]["mode"]}</span></td>']
        for _, value in columns[1:]:
            number = value(s)
            cells.append(f'<td data-v="{1e12 if number is None else number}">{"0" if number == 0 else show(number)}</td>')
        rows.append(f"<tr>{''.join(cells)}</tr>")
    return f'<div class="table"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def gatling_table(services, seconds):
    """Every load test of every service, one row each."""
    columns = [("Service", None), ("Test", None), ("Users", None), ("Seconds", None), ("Requests OK", None), ("Requests KO", None),
               ("Requests/s", "requestsPerSecond"), ("Mean OK ms", "meanMs"), ("Mean KO ms", "meanFailedMs"),
               ("p50 ms", "p50Ms"), ("p95 ms", "p95Ms"), ("p99 ms", "p99Ms"), ("Max ms", "maxMs"),
               ("Peak memory MB", "peakMemoryMb"), ("CPU %", "cpuPercent")]
    rows = []
    for s in services:
        for key, test, users in PHASES:
            r = s[key]
            cells = [f'<td data-v="{html.escape(s["label"])}">{html.escape(s["label"])}</td>', f'<td data-v="{test}">{test}</td>']
            numbers = [users, seconds, r["requests"] - r["failed"], r["failed"]] + [r.get(name) for _, name in columns[6:]]
            cells += [f'<td data-v="{-1 if n is None else n}">{"–" if n is None else f"{n:,.0f}"}</td>' for n in numbers]
            rows.append(f"<tr>{''.join(cells)}</tr>")
    head = "".join(f"<th><button>{title}</button></th>" for title, _ in columns)
    return f'<div class="table"><table><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>'


def readme_summary(services):
    """Markdown table that replaces the text between the results markers in README.md."""
    keys = ("throughput-by-id-500", "throughput-page", "latency-p99", "memory", "startup", "image-size")
    chosen = [m for m in METRICS if m[0] in keys]
    lines = ["| Service | Score | " + " | ".join(m[1] for m in chosen) + " |", "|---|--:|" + "--:|" * len(chosen)]
    for s in sorted(services, key=lambda s: -score(s, services)):
        cells = " | ".join(show(m[4](s), m[3]) for m in chosen)
        lines.append(f"| [{s['label']}]({s['name']}) | {show(score(s, services))} | {cells} |")
    return "\n".join(lines)


def main():
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    services, env = data["services"], data["environment"]
    CHARTS.mkdir(parents=True, exist_ok=True)

    figures, tiles = [], []
    overall = bar_chart("Overall score", True, "", [(s, score(s, services)) for s in services])
    charts = {"overall-score": overall, "speed-vs-memory": scatter_chart(services)}
    for key, title, higher, unit, value, explanation in METRICS:
        rows = [(s, value(s)) for s in services]
        if all(number is None for _, number in rows):  # build times are optional
            continue
        charts[key] = bar_chart(title, higher, unit, rows)
        finished = [r for r in rows if r[1] is not None]
        best = (max if higher else min)(finished, key=lambda r: r[1])
        tiles.append(f'<div class="tile"><span>{title}</span><b>{html.escape(best[0]["label"])}</b>{show(best[1], unit)}</div>')
        figures.append(f"<h2>{title}</h2><p>{explanation}</p><figure>{charts[key]}</figure>")
    for key, chart in charts.items():
        (CHARTS / f"{key}.svg").write_text(chart, encoding="utf-8")

    dates = sorted(s["measuredAt"][:10] for s in services)
    measured = dates[0] if dates[0] == dates[-1] else f"{dates[0]} to {dates[-1]}"
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Web frameworks benchmark</title><style>{THEME}{PAGE_STYLE}</style></head><body><main>
<h1>Web frameworks benchmark</h1>
<p>{len(services)} versions of the same book service, one per technology, reading a MySQL table with {env['books']:,} books.</p>
<p class="muted">Measured {measured} on {html.escape(env['cpu'])}, Docker {env['docker']}, MySQL {env['mysql']}, Gatling {env['gatling']}.</p>
<div class="tiles">{''.join(tiles)}</div>
<h2>Overall score</h2>
<p>100 would mean best in everything. The score combines speed with 500 users, speed for pages, slowest requests, memory,
startup and image size with equal weight. If only speed matters to you, use the speed charts instead.</p>
<figure>{overall}</figure>
<h2>Speed against memory</h2><p>Each dot is one service. Hover over it for the numbers.</p>
<figure>{charts['speed-vs-memory']}</figure>
{''.join(figures)}
<h2>All numbers</h2><p>Select a column title to sort.</p>{table(services)}
<h2>Gatling results</h2><p>OK requests got the right answer. KO requests failed, and a dash means there were none.</p>
{gatling_table(services, env['secondsPerTest'])}
<h2>How it was measured</h2>
<p>Each service ran alone with {env['serviceMemory'].upper()}B of memory, CPU threads {env['serviceCpus']} and up to {env['connectionPool']}
database connections. MySQL and Gatling had their own CPU threads. After a warm-up, each load test ran for
{env['secondsPerTest']} seconds with no pause between requests. Every service first had to pass the same correctness checks.</p>
<p>Everything ran on one computer, so treat differences of a few percent as equal. The Java framework services also collect
metrics for Prometheus, which costs them a little speed.</p>
</main><div id="tip" role="tooltip"></div><script>{SCRIPT}</script></body></html>"""
    REPORT.write_text(page, encoding="utf-8")
    start, end = "<!-- results:start -->", "<!-- results:end -->"
    readme = README.read_text(encoding="utf-8")
    before, rest = readme.split(start)
    README.write_text(f"{before}{start}\n{readme_summary(services)}\n{end}{rest.split(end)[1]}", encoding="utf-8")
    print(f"Wrote {REPORT} and {len(charts)} charts in {CHARTS}")


if __name__ == "__main__":
    main()
