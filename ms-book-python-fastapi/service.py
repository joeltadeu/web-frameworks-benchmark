from collections.abc import AsyncIterator

from model import Book
from repository import BookRepository


class BookService:
    def __init__(self, repository: BookRepository):
        self.repository = repository

    async def find_by_id(self, book_id: int) -> Book | None:
        return await self.repository.find_by_id(book_id)

    async def find_page(self, after: int, limit: int) -> list[Book]:
        return await self.repository.find_page(after, min(max(limit, 1), 1000))

    def find_all(self) -> AsyncIterator[list[Book]]:
        return self.repository.find_all()
