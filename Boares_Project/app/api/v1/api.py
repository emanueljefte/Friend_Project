from fastapi import APIRouter
from app.api.v1.endpoints import books, search

api_router = APIRouter()

api_router.include_router(books.router, prefix="/books", tags=["Livros"])
api_router.include_router(search.router, prefix="/search", tags=["Busca"])