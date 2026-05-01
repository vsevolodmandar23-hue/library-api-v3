from enum import StrEnum


class BookSortField(StrEnum):
    TITLE = "title"
    RELEASE_YEAR = "release_year"


class SortOrder(StrEnum):
    ASC = "asc"
    DESC = "desc"
