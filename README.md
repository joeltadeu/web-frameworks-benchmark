# Web frameworks benchmark

## Why this project exists

I wanted to study different web frameworks and compare them fairly. The same small service is written once per technology:
it reads books from a MySQL table with 1,000,000 rows, returns one by id, and lists them. Then every version runs on the same
computer, with the same limits and the same tests, to compare speed, memory, startup time and size.

## Services

| Project | Language | Framework | Database access | Runtime |
|---|---|---|---|---|
| [ms-book-springboot-rest-jdbc](ms-book-springboot-rest-jdbc) | Java | Spring Boot 4.2.1 | JdbcTemplate | Java 25, virtual threads |
| [ms-book-springboot-rest-hibernate](ms-book-springboot-rest-hibernate) | Java | Spring Boot 4.2.1 | Spring Data JPA | Java 25, virtual threads |
| [ms-book-springboot-reactive](ms-book-springboot-reactive) | Java | Spring Boot 4.2.1 | R2DBC | Java 25, reactive |
| [ms-book-springboot-native](ms-book-springboot-native) | Java | Spring Boot 4.2.1 | JdbcTemplate | GraalVM 25 native |
| [ms-book-quarkus-rest-jdbc](ms-book-quarkus-rest-jdbc) | Java | Quarkus 4.0.2 | JDBC | Java 25, virtual threads |
| [ms-book-quarkus-rest-hibernate](ms-book-quarkus-rest-hibernate) | Java | Quarkus 4.0.2 | Hibernate Panache | Java 25, virtual threads |
| [ms-book-quarkus-reactive](ms-book-quarkus-reactive) | Java | Quarkus 4.0.2 | Vert.x MySQL client | Java 25, reactive |
| [ms-book-quarkus-native](ms-book-quarkus-native) | Java | Quarkus 4.0.2 | JDBC | GraalVM 25 native |
| [ms-book-micronaut-rest-jdbc](ms-book-micronaut-rest-jdbc) | Java | Micronaut 5.2.11 | Micronaut Data JDBC | Java 25, virtual threads |
| [ms-book-micronaut-reactive](ms-book-micronaut-reactive) | Java | Micronaut 5.2.11 | R2DBC | Java 25, reactive |
| [ms-book-micronaut-native](ms-book-micronaut-native) | Java | Micronaut 5.2.11 | Micronaut Data JDBC | GraalVM 25 native |
| [ms-book-helidon-rest-jdbc](ms-book-helidon-rest-jdbc) | Java | Helidon 27.0.3 | Helidon DbClient JDBC | Java 27, virtual threads |
| [ms-book-java-without-framework](ms-book-java-without-framework) | Java | JDK HttpServer | JDBC | Java 25, virtual threads |
| [ms-book-rust-actix-diesel](ms-book-rust-actix-diesel) | Rust | Actix Web 4.25 | Diesel 2.4 | Rust 1.100 |
| [ms-book-rust-rocket-diesel](ms-book-rust-rocket-diesel) | Rust | Rocket 0.5.4 | Diesel 2.4 | Rust 1.100 |
| [ms-book-rust-axum-sqlx](ms-book-rust-axum-sqlx) | Rust | Axum 0.8.9 | SQLx 0.9 | Rust 1.100 |
| [ms-book-go-mux-gorm](ms-book-go-mux-gorm) | Go | gorilla/mux 1.8.1 | GORM 1.31 | Go 1.27 |
| [ms-book-go-fiber](ms-book-go-fiber) | Go | Fiber 3.8.0 | database/sql | Go 1.27 |
| [ms-book-dotnet-entity-framework](ms-book-dotnet-entity-framework) | C# | ASP.NET Core 10 | Entity Framework Core 9, Pomelo | .NET 10 |
| [ms-book-node-fastify](ms-book-node-fastify) | JavaScript | Fastify 5.12 | mysql2 | Node.js 26, 4 processes |
| [ms-book-python-fastapi](ms-book-python-fastapi) | Python | FastAPI 0.168 | asyncmy | Python 3.14, 4 processes |
| [ms-book-clojure-ring](ms-book-clojure-ring) | Clojure | Ring 1.15.6, Reitit 0.11 | next.jdbc | Java 25 |
| [ms-book-elixir-phoenix](ms-book-elixir-phoenix) | Elixir | Phoenix 1.8.19 | Ecto 3.15 | Erlang/OTP 29 |
| [ms-book-gleam-wisp](ms-book-gleam-wisp) | Gleam | Wisp 2.2.2, Mist 6 | shork 1.5 | Erlang/OTP 29 |

Every service has the same API:

| Endpoint | Returns |
|---|---|
| `GET /v1/books/{id}` | One book, or 404 |
| `GET /v1/books?after=0&limit=50` | Up to 1,000 books with an id greater than `after` |
| `GET /v1/books` | All 1,000,000 books |

## Results

<!-- results:start -->
| Service | Score | One book by id, 500 users | Slowest 1% of requests, 500 users | Page of 50 books, 100 users | Peak memory under load | Startup time | Docker image size |
|---|--:|--:|--:|--:|--:|--:|--:|
| [Go Fiber](ms-book-go-fiber) | 75.8 | 35,699 req/s | 59 ms | 20,197 req/s | 37 MB | 139 ms | 16.7 MB |
| [Rust Axum](ms-book-rust-axum-sqlx) | 63.8 | 25,140 req/s | 23 ms | 15,657 req/s | 22.6 MB | 166 ms | 90 MB |
| [Go mux](ms-book-go-mux-gorm) | 62.2 | 27,945 req/s | 77 ms | 12,801 req/s | 41.8 MB | 151 ms | 16.9 MB |
| [Rust Actix](ms-book-rust-actix-diesel) | 53.7 | 33,192 req/s | 32 ms | 24,208 req/s | 104 MB | 147 ms | 91.3 MB |
| [Rust Rocket](ms-book-rust-rocket-diesel) | 43.2 | 23,609 req/s | 47 ms | 16,530 req/s | 113 MB | 163 ms | 93.1 MB |
| [Quarkus native](ms-book-quarkus-native) | 41.6 | 30,245 req/s | 31 ms | 16,058 req/s | 273 MB | 166 ms | 88.5 MB |
| [Micronaut native](ms-book-micronaut-native) | 38.6 | 26,614 req/s | 44 ms | 17,280 req/s | 212 MB | 167 ms | 120 MB |
| [Node Fastify](ms-book-node-fastify) | 31.1 | 28,809 req/s | 22 ms | 21,295 req/s | 352 MB | 389 ms | 300 MB |
| [.NET EF Core](ms-book-dotnet-entity-framework) | 29.5 | 28,457 req/s | 27 ms | 18,842 req/s | 190 MB | 851 ms | 250 MB |
| [Plain Java](ms-book-java-without-framework) | 27.6 | 28,234 req/s | 44 ms | 20,477 req/s | 370 MB | 447 ms | 238 MB |
| [Elixir Phoenix](ms-book-elixir-phoenix) | 27.6 | 20,454 req/s | 30 ms | 12,650 req/s | 207 MB | 756 ms | 168 MB |
| [Quarkus JDBC](ms-book-quarkus-rest-jdbc) | 25.6 | 31,966 req/s | 30 ms | 21,682 req/s | 389 MB | 1,082 ms | 263 MB |
| [Quarkus reactive](ms-book-quarkus-reactive) | 23.8 | 26,391 req/s | 30 ms | 21,622 req/s | 446 MB | 1,201 ms | 258 MB |
| [Spring Boot native](ms-book-springboot-native) | 22 | 18,651 req/s | 102 ms | 12,174 req/s | 856 MB | 222 ms | 138 MB |
| [Python FastAPI](ms-book-python-fastapi) | 21.4 | 17,575 req/s | 56 ms | 11,624 req/s | 245 MB | 819 ms | 253 MB |
| [Clojure Ring](ms-book-clojure-ring) | 21.2 | 27,980 req/s | 36 ms | 17,631 req/s | 727 MB | 1,103 ms | 252 MB |
| [Quarkus Hibernate](ms-book-quarkus-rest-hibernate) | 20.7 | 30,618 req/s | 31 ms | 18,790 req/s | 588 MB | 1,893 ms | 287 MB |
| [Micronaut JDBC](ms-book-micronaut-rest-jdbc) | 20.6 | 27,606 req/s | 44 ms | 18,573 req/s | 620 MB | 1,253 ms | 259 MB |
| [Gleam Wisp](ms-book-gleam-wisp) | 19.1 | 10,632 req/s | 61 ms | 5,605 req/s | 177 MB | 464 ms | 326 MB |
| [Micronaut reactive](ms-book-micronaut-reactive) | 19.1 | 19,714 req/s | 36 ms | 14,284 req/s | 663 MB | 1,276 ms | 256 MB |
| [Spring WebFlux](ms-book-springboot-reactive) | 15.5 | 17,415 req/s | 39 ms | 9,604 req/s | 775 MB | 1,934 ms | 278 MB |
| [Helidon SE](ms-book-helidon-rest-jdbc) | 14.4 | 21,429 req/s | 248 ms | 11,123 req/s | 440 MB | 864 ms | 371 MB |
| [Spring Boot JDBC](ms-book-springboot-rest-jdbc) | 13.7 | 21,964 req/s | 81 ms | 17,487 req/s | 1,724 MB | 2,119 ms | 264 MB |
| [Spring Boot Hibernate](ms-book-springboot-rest-hibernate) | 11.8 | 19,616 req/s | 100 ms | 14,932 req/s | 1,792 MB | 2,759 ms | 290 MB |
<!-- results:end -->

### What the numbers say

These points describe the run of 26 December 2026 on an AMD Ryzen 9 9900X.

- **Best overall: Go Fiber.** It is the fastest for one book by id, and it is also small, light and quick to start.
- **Lowest memory: Rust Axum**, with 23 MB at its peak. **Rust Actix** is the fastest for pages of 50 books.
- **Java is close in speed.** For one book by id, Quarkus JDBC reaches about 90% of the speed of Go Fiber. Java loses points for memory,
  startup time and image size.
- **GraalVM native starts fast and is now close to the JVM in speed.** Native services start in about 0.2 seconds instead of 1 to 2,
  use less memory and have smaller images. For one book by id, Quarkus and Micronaut native are about 5% behind their JVM versions, and
  Spring Boot native is 15% slower. For pages of 50 books the gap is 7% to 30%. They take 55 to 87 seconds to build instead of 4 to 7.
- **Clojure Ring is as fast as plain Java for one book by id**, with 27,980 requests per second. It uses about twice the memory.
- **Elixir Phoenix is steady and light.** It is slower than most Java services, at 20,454 requests per second, but it needs only 207 MB, and
  its slowest 1% of requests take 30 ms with 500 users.
- **Gleam Wisp is the slowest here**, at 10,632 requests per second, about half of Elixir on the same Erlang runtime.
  Its memory use is low, at 177 MB.
- **The database access matters as much as the framework.** Extra commands per request made some services here two times slower
  until they were fixed, and the MySQL provider from Oracle for .NET stalled under load.
- **Do not load a million rows at once.** Micronaut JDBC builds the full list in memory and passed the 2 GB limit once.
  It now has a smaller Java heap, which leaves more room for the network buffers.
- **Not explained yet:** Quarkus native is much slower with 100 users (14,359 requests per second) than with 500 (30,245).
  It happened in all three full runs, but not in a short test. With 100 users it used only 2.6 of its 4 CPU threads.

### Why Spring Boot native is slower than Quarkus and Micronaut native

Nothing is missing: all three use the same MySQL driver, connection settings, garbage collector and compiler options.
Changing the memory limit from 2 GB to 6 GB, or turning off virtual threads or metrics, made almost no difference. Two things add up:

- **Spring does more work per request.** A profiler showed about 50% of the processor time in the service's own code, against about 37% in
  Quarkus native. It is spread over many small steps in Tomcat and Spring MVC. Quarkus does much of that work at build time.
- **A native program does not optimise itself while running.** The JVM does. GraalVM can use a recording of real traffic instead (PGO).
  All three native services now use it. In the full test it made Spring Boot native 15% faster for one book by id and 11% faster for pages.
  Quarkus and Micronaut native gained about as much or more, so Spring Boot is still behind them.

After a run, `benchmark/results/report.html` has every number, interactive charts and a sortable table.
The raw data is in `benchmark/results/results.json`.

### Overall score

100 would mean best in everything. It combines speed with 500 users, speed for pages, slowest requests, memory, startup and image size with equal weight.

![Overall score](books-assets/charts/overall-score.svg)

### Speed against memory

Each dot is one service. The best place is the top left: many requests with little memory.
Where dots are too close, some have no name; the table above has their numbers.

![Speed against memory](books-assets/charts/speed-vs-memory.svg)

### One book by id

500 users ask for a random book as fast as they can. The query is tiny, so this mostly shows the cost of the framework.

![One book by id](books-assets/charts/throughput-by-id-500.svg)

### Page of 50 books

100 users ask for 50 books from a random position. Reading rows, creating objects and writing JSON matter more here.

![Page of 50 books](books-assets/charts/throughput-page.svg)

### Slowest 1% of requests

99% of the requests were faster than this with 500 users. It is what an unlucky user notices.

![Slowest 1% of requests](books-assets/charts/latency-p99.svg)

### Peak memory under load

The highest memory during the load tests, with a limit of 2 GB. The JVM keeps memory it could give back, so its number is not the least it can run with.

![Peak memory under load](books-assets/charts/memory.svg)

### Startup time

From container start until the first book is served.

![Startup time](books-assets/charts/startup.svg)

### Docker image size

Uncompressed, including the base image and the runtime.

![Docker image size](books-assets/charts/image-size.svg)

### Requests per CPU core

Requests per second divided by the CPU cores the service really used. It shows who does the most work with the same processor.

![Requests per CPU core](books-assets/charts/cpu-efficiency.svg)

### Build time

Time to build the Docker image after a code change, with the libraries already downloaded.

![Build time](books-assets/charts/build-time.svg)

### Read all 1,000,000 books

One client downloads the whole table as JSON, about 163 MB.

![Read all 1,000,000 books](books-assets/charts/full-read.svg)

## How it is measured

- **One at a time.** Each service runs alone in Docker with 2 GB of memory and 4 CPU threads. MySQL and Gatling have their own CPU threads.
- **Same rules.** Every service may open up to 32 database connections, and uses release builds and production settings.
- **Same work per book.** Every service reads the row, creates a book object and turns it into JSON. None has a separate DTO.
  The code is split into model, repository, service and controller, or the closest thing that is usual in that language.
- **Correct first.** Each service must return the right book, the right page and a 404 before it is measured.
- **Warm-up.** Every service gets load before the measured tests, because the JVM needs time to reach full speed.
- **Random ids.** Each request asks for a different book, and users do not pause between requests.

Things to keep in mind:

- Everything runs on one computer and each number comes from one 30-second test, so treat differences under about 10% as equal.
- The Java framework services also collect Prometheus metrics, which costs them a little speed.
- For the full read, some services stream rows and others build the whole list first. The report shows which.
- Java services use Java 25 LTS. Helidon 27 requires Java 27. The native builds use Oracle GraalVM 25.
- The native services are built with a profile recorded from this benchmark's own traffic, which favours them a little.

## Run it yourself

You need Docker with at least 24 GB of memory (the native builds use up to 14 GB) and 24 CPU threads, and Python 3.11 or newer.
With fewer CPU threads, change `SERVICE_CPUS`, `MYSQL_CPUS` and `CLIENT_CPUS` in [benchmark/run.py](benchmark/run.py).

```bash
python benchmark/run.py       # build, check and measure every service
python benchmark/run.py --build-times    # time every build (optional)
python benchmark/report.py    # create the HTML report, the charts and the table above
```

Useful options:

```bash
python benchmark/run.py --only quarkus,axum    # only some services; other results are kept
python benchmark/run.py --check                # only check that the answers are correct
python benchmark/run.py --no-build             # use the images that already exist
python benchmark/run.py --seconds 60           # longer load tests
python benchmark/run.py --profile              # record the traffic the native builds are optimised for, after changing their code
```

### Run one service

```bash
cd ms-book-go-fiber
docker compose up --build
curl http://localhost:8080/v1/books/1
```

The first start takes about half a minute, because MySQL loads 1,000,000 books. Several Java projects also start Prometheus
on port 9090 and Grafana on port 3000.

### Run only Gatling

With a service running on port 8080, Java 25 and Maven:

```bash
cd book-performance-tests
mvn gatling:test -Dscenario=byId -Dusers=100 -DdurationSeconds=30
```

| Option | Meaning | Default |
|---|---|---|
| `bookUrl` | Address of the service | `http://localhost:8080` |
| `scenario` | `byId` or `page` | `byId` |
| `users` | Users sending requests at the same time | 100 |
| `durationSeconds` | Length of the test | 30 |
| `pageSize` | Books per page in the `page` scenario | 50 |

Gatling writes its own HTML report to `book-performance-tests/target/gatling`.

## Other folders

| Folder | Content |
|---|---|
| [benchmark](benchmark) | Runner, report generator and results |
| [book-performance-tests](book-performance-tests) | Gatling tests |
| [book-database](book-database) | Database schema and the script that creates 1,000,000 books |
| [books-assets](books-assets) | Charts, database diagram and Postman collection |
