from contextlib import asynccontextmanager

from fastapi import FastAPI

from controller import router
from repository import BookRepository, create_pool
from service import BookService


@asynccontextmanager
async def lifespan(app: FastAPI):
    pool = await create_pool()
    app.state.service = BookService(BookRepository(pool))
    yield
    pool.close()
    await pool.wait_closed()


app = FastAPI(lifespan=lifespan, openapi_url=None)
app.include_router(router)
