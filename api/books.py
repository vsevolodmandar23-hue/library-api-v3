from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession

from models.database import get_session
from repository.book_repository import BookRepository
from schemas.book import BookCreate, BookPage, BookRead, BookStatus
from services.book_service import BookService
from services.cursor import decode_cursor
from services.sorting import BookSortField, SortOrder

router = APIRouter(prefix="/books", tags=["books"])


def get_book_service(session: Annotated[AsyncSession, Depends(get_session)]) -> BookService:
    return BookService(BookRepository(session))


@router.get("", response_model=BookPage, status_code=status.HTTP_200_OK)
async def get_books(
    service: Annotated[BookService, Depends(get_book_service)],
    status_filter: Annotated[BookStatus | None, Query(alias="status")] = None,
    author: Annotated[str | None, Query(min_length=1)] = None,
    sort_by: BookSortField | None = None,
    order: SortOrder = SortOrder.ASC,
    limit: Annotated[int, Query(ge=1, le=100)] = 10,
    cursor: str | None = None,
) -> BookPage:
    decoded_cursor = decode_cursor(cursor) if cursor else None
    return await service.get_books(
        status=status_filter,
        author=author,
        sort_by=sort_by,
        order=order,
        limit=limit,
        cursor=decoded_cursor,
    )


@router.get("/{book_id}", response_model=BookRead, status_code=status.HTTP_200_OK)
async def get_book_by_id(
    book_id: UUID,
    service: Annotated[BookService, Depends(get_book_service)],
) -> BookRead:
    book = await service.get_book_by_id(book_id)
    if book is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    return book


@router.post("", response_model=BookRead, status_code=status.HTTP_201_CREATED)
async def create_book(
    book: BookCreate,
    service: Annotated[BookService, Depends(get_book_service)],
) -> BookRead:
    return await service.create_book(book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: UUID,
    service: Annotated[BookService, Depends(get_book_service)],
) -> Response:
    await service.delete_book(book_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
