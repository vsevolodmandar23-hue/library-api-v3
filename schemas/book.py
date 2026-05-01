from enum import StrEnum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class BookStatus(StrEnum):
    AVAILABLE = "available"
    BORROWED = "borrowed"


class BookCreate(BaseModel):
    title: Annotated[str, Field(min_length=1, max_length=200, examples=["Clean Code"])]
    author: Annotated[str, Field(min_length=1, max_length=150, examples=["Robert C. Martin"])]
    description: Annotated[str | None, Field(max_length=2000)] = None
    status: BookStatus = BookStatus.AVAILABLE
    release_year: Annotated[int, Field(ge=0, le=2100, examples=[2008])]


class BookRead(BookCreate):
    id: UUID

    model_config = ConfigDict(from_attributes=True)


class BookPage(BaseModel):
    items: list[BookRead]
    next_cursor: str | None = None
