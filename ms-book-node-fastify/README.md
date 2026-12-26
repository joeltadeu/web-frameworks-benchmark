# Book API :: Node.js and Fastify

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

- Node.js 26 LTS, one process per CPU
- Fastify 5.12
- mysql2 3.27
- MySQL 8.4
