from uuid import uuid4


def book_payload(
    title: str = "Clean Code",
    author: str = "Robert C. Martin",
    description: str = "A handbook of agile software craftsmanship",
    status: str = "available",
    release_year: int = 2008,
) -> dict:
    return {
        "title": title,
        "author": author,
        "description": description,
        "status": status,
        "release_year": release_year,
    }


def test_create_book_returns_201_and_uuid(client):
    response = client.post("/books", json=book_payload())

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Clean Code"
    assert "id" in data


def test_create_book_validates_input(client):
    response = client.post("/books", json={"title": "", "author": "", "release_year": -1})

    assert response.status_code == 422


def test_get_all_books(client):
    client.post("/books", json=book_payload(title="Book A"))
    client.post("/books", json=book_payload(title="Book B"))

    response = client.get("/books")

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["next_cursor"] is None


def test_get_book_by_id(client):
    created = client.post("/books", json=book_payload()).json()

    response = client.get(f"/books/{created['id']}")

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_book_by_unknown_id_returns_404(client):
    response = client.get(f"/books/{uuid4()}")

    assert response.status_code == 404


def test_filter_by_status(client):
    client.post("/books", json=book_payload(title="Available", status="available"))
    client.post("/books", json=book_payload(title="Borrowed", status="borrowed"))

    response = client.get("/books?status=borrowed")

    assert response.status_code == 200
    books = response.json()["items"]
    assert len(books) == 1
    assert books[0]["title"] == "Borrowed"


def test_filter_by_author_case_insensitive_partial_match(client):
    client.post("/books", json=book_payload(title="Book 1", author="George Orwell"))
    client.post("/books", json=book_payload(title="Book 2", author="Robert C. Martin"))

    response = client.get("/books?author=orwell")

    assert response.status_code == 200
    books = response.json()["items"]
    assert len(books) == 1
    assert books[0]["author"] == "George Orwell"


def test_sort_by_title(client):
    client.post("/books", json=book_payload(title="C Book"))
    client.post("/books", json=book_payload(title="A Book"))

    response = client.get("/books?sort_by=title&order=asc")

    assert response.status_code == 200
    assert [book["title"] for book in response.json()["items"]] == ["A Book", "C Book"]


def test_sort_by_release_year_desc(client):
    client.post("/books", json=book_payload(title="Old", release_year=1990))
    client.post("/books", json=book_payload(title="New", release_year=2020))

    response = client.get("/books?sort_by=release_year&order=desc")

    assert response.status_code == 200
    assert [book["release_year"] for book in response.json()["items"]] == [2020, 1990]


def test_cursor_pagination(client):
    client.post("/books", json=book_payload(title="A Book"))
    client.post("/books", json=book_payload(title="B Book"))
    client.post("/books", json=book_payload(title="C Book"))

    first_response = client.get("/books?sort_by=title&order=asc&limit=2")
    assert first_response.status_code == 200
    first_page = first_response.json()
    assert [book["title"] for book in first_page["items"]] == ["A Book", "B Book"]
    assert first_page["next_cursor"] is not None

    second_response = client.get(
        "/books",
        params={
            "sort_by": "title",
            "order": "asc",
            "limit": 2,
            "cursor": first_page["next_cursor"],
        },
    )
    assert second_response.status_code == 200
    second_page = second_response.json()
    assert [book["title"] for book in second_page["items"]] == ["C Book"]
    assert second_page["next_cursor"] is None


def test_invalid_cursor_returns_400(client):
    response = client.get("/books?cursor=bad-cursor")

    assert response.status_code == 400


def test_delete_book_is_idempotent(client):
    created = client.post("/books", json=book_payload()).json()

    first_response = client.delete(f"/books/{created['id']}")
    second_response = client.delete(f"/books/{created['id']}")

    assert first_response.status_code == 204
    assert second_response.status_code == 204
    assert client.get(f"/books/{created['id']}").status_code == 404
