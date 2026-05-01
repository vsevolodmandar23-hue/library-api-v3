from typing import Any
from uuid import UUID

from repository.book_repository import BookRepository
from schemas.book import BookCreate, BookPage, BookRead, BookStatus
from services.cursor import encode_cursor
from services.sorting import BookSortField, SortOrder


class BookService:
    def __init__(self, repository: BookRepository) -> None:
        self.repository = repository

    async def get_books(
        self,
        status: BookStatus | None = None,
        author: str | None = None,
        sort_by: BookSortField | None = None,
        order: SortOrder = SortOrder.ASC,
        limit: int = 10,
        cursor: dict[str, Any] | None = None,
    ) -> BookPage:
        books = await self.repository.get_all(
            status=status,
            author=author,
            sort_by=sort_by,
            order=order,
            limit=limit + 1,
            cursor=cursor,
        )

        has_next_page = len(books) > limit
        page_books = books[:limit]
        next_cursor = None

        if has_next_page and page_books:
            last_book = page_books[-1]
            payload: dict[str, Any] = {"id": str(last_book.id)}
            if sort_by == BookSortField.TITLE:
                payload["value"] = last_book.title
            elif sort_by == BookSortField.RELEASE_YEAR:
                payload["value"] = last_book.release_year
            next_cursor = encode_cursor(payload)

        return BookPage(
            items=[BookRead.model_validate(book) for book in page_books],
            next_cursor=next_cursor,
        )

    async def get_book_by_id(self, book_id: UUID) -> BookRead | None:
        book = await self.repository.get_by_id(book_id)
        if book is None:
            return None
        return BookRead.model_validate(book)

    async def create_book(self, book: BookCreate) -> BookRead:
        created = await self.repository.add(book)
        return BookRead.model_validate(created)

    async def delete_book(self, book_id: UUID) -> None:
        await self.repository.delete(book_id)
