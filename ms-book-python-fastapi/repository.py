import os
from collections.abc import AsyncIterator

import asyncmy
from asyncmy.cursors import DictCursor, SSDictCursor

from model import Book

POOL_SIZE = 32
WORKERS = len(os.sched_getaffinity(0))
SELECT = "SELECT id, title, isbn, language_id, num_pages, publication_date, publisher_id FROM book"


async def create_pool():
    size = max(1, POOL_SIZE // WORKERS)
    return await asyncmy.create_pool(
        host="book-mysql-db", user="root", password="root", db="performance-books",
        minsize=size, maxsize=size, autocommit=True,
    )


class BookRepository:
    def __init__(self, pool):
        self.pool = pool

    async def find_by_id(self, book_id: int) -> Book | None:
        async with self.pool.acquire() as connection, connection.cursor(DictCursor) as cursor:
            await cursor.execute(SELECT + " WHERE id = %s", (book_id,))
            row = await cursor.fetchone()
        return Book(**row) if row else None

    async def find_page(self, after: int, limit: int) -> list[Book]:
        async with self.pool.acquire() as connection, connection.cursor(DictCursor) as cursor:
            await cursor.execute(SELECT + " WHERE id > %s ORDER BY id LIMIT %s", (after, limit))
            return [Book(**row) for row in await cursor.fetchall()]

    async def find_all(self) -> AsyncIterator[list[Book]]:
        """Yields 1000 books at a time, so the table is never held in memory."""
        async with self.pool.acquire() as connection, connection.cursor(SSDictCursor) as cursor:
            await cursor.execute(SELECT)
            while rows := await cursor.fetchmany(1000):
                yield [Book(**row) for row in rows]
