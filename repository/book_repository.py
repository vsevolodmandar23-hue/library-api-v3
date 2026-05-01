from typing import Any
from uuid import UUID

from sqlalchemy import Select, and_, delete, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.book import Book
from schemas.book import BookCreate, BookStatus
from services.sorting import BookSortField, SortOrder


class BookRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_all(
        self,
        status: BookStatus | None = None,
        author: str | None = None,
        sort_by: BookSortField | None = None,
        order: SortOrder = SortOrder.ASC,
        limit: int = 10,
        cursor: dict[str, Any] | None = None,
    ) -> list[Book]:
        query: Select[tuple[Book]] = select(Book)

        if status is not None:
            query = query.where(Book.status == status.value)

        if author is not None:
            query = query.where(func.lower(Book.author).contains(author.casefold()))

        if sort_by is None:
            query = query.order_by(Book.id.asc())
            if cursor is not None:
                query = query.where(Book.id > UUID(str(cursor["id"])))
        else:
            column = Book.title if sort_by == BookSortField.TITLE else Book.release_year
            query = query.order_by(
                column.desc() if order == SortOrder.DESC else column.asc(),
                Book.id.asc(),
            )
            if cursor is not None:
                cursor_value = cursor.get("value")
                cursor_id = UUID(str(cursor["id"]))
                if sort_by == BookSortField.RELEASE_YEAR and cursor_value is not None:
                    cursor_value = int(cursor_value)

                primary_condition = column < cursor_value if order == SortOrder.DESC else column > cursor_value
                query = query.where(
                    or_(
                        primary_condition,
                        and_(column == cursor_value, Book.id > cursor_id),
                    )
                )

        result = await self.session.execute(query.limit(limit))
        return list(result.scalars().all())

    async def get_by_id(self, book_id: UUID) -> Book | None:
        return await self.session.get(Book, book_id)

    async def add(self, book: BookCreate) -> Book:
        created = Book(**book.model_dump())
        self.session.add(created)
        await self.session.commit()
        await self.session.refresh(created)
        return created

    async def delete(self, book_id: UUID) -> None:
        await self.session.execute(delete(Book).where(Book.id == book_id))
        await self.session.commit()
