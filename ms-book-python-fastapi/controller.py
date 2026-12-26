from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse
from pydantic import TypeAdapter

from model import Book

router = APIRouter(prefix="/v1/books")
books_json = TypeAdapter(list[Book])


@router.get("/{book_id}", response_model=Book)
async def find_by_id(book_id: int, request: Request):
    book = await request.app.state.service.find_by_id(book_id)
    if book is None:
        raise HTTPException(404, "Book not found")
    return book


@router.get("", response_model=list[Book])
async def find_books(request: Request, after: int = 0, limit: int | None = None):
    service = request.app.state.service
    if limit is None:
        return StreamingResponse(json_array(service.find_all()), media_type="application/json")
    return await service.find_page(after, limit)


async def json_array(groups):
    separator = b"["
    async for books in groups:
        yield separator + books_json.dump_json(books, by_alias=True)[1:-1]
        separator = b","
    yield b"[]" if separator == b"[" else b"]"
