# Book API :: Python and FastAPI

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

- Python 3.14, one process per CPU
- FastAPI 0.168
- Granian 2.8
- asyncmy 0.3
- MySQL 8.4
