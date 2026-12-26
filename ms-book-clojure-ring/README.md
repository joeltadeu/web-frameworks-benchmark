# Book API :: Clojure and Ring

One of the services compared in the [web frameworks benchmark](../README.md).

| Endpoint | Description |
|---|---|
| `GET /v1/books/{id}` | One book, or 404 |
| `GET /v1/books?after=0&limit=50` | Up to 1,000 books with an id greater than `after` |
| `GET /v1/books` | Every book (1,000,000 rows, about 163 MB) |

## Run

```bash
docker compose up --build
curl http://localhost:8080/v1/books/1
```

The first start takes about half a minute, because MySQL loads 1,000,000 books.

## Stack

- Clojure 1.12, Java 25
- Ring 1.15 on Jetty
- Reitit 0.11
- next.jdbc 1.4 with HikariCP
- jsonista 1.1
- MySQL 8.4
