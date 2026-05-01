# Library API v3

FastAPI API для бібліотеки з PostgreSQL, SQLAlchemy async, Docker та Cursor pagination.

## Запуск через Docker

```bash
docker compose up --build
```

Документація API: `http://127.0.0.1:8000/docs`

## Локальний запуск

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

## Ендпоінти

- `GET /books` — отримати книги з cursor pagination.
  - Фільтри: `status=available|borrowed`, `author=<text>`
  - Сортування: `sort_by=title|release_year`, `order=asc|desc`
  - Пагінація: `limit=<1..100>`, `cursor=<next_cursor>`
  - Формат відповіді:

```json
{
  "items": [],
  "next_cursor": null
}
```

- `GET /books/{book_id}` — отримати книгу за UUID.
- `POST /books` — додати книгу. UUID генерується автоматично.
- `DELETE /books/{book_id}` — ідемпотентне видалення. Повертає `204 No Content`.

## Тести

```bash
pytest
```
