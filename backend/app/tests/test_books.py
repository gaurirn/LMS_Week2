"""Tests for the Book endpoints."""

API = "/api/v1"


def _make_book(client, **overrides):
    payload = {
        "title": "Clean Architecture",
        "author": "Robert C. Martin",
        "category": "Software Engineering",
        "isbn": "9780134494166",
    }
    payload.update(overrides)
    r = client.post(f"{API}/books", json=payload)
    assert r.status_code == 201, r.text
    return r.json()["data"]


def test_create_and_get_book(client):
    book = _make_book(client)
    assert book["book_id"] >= 1
    assert book["availability_status"] == "available"

    r = client.get(f"{API}/books/{book['book_id']}")
    assert r.status_code == 200
    assert r.json()["data"]["title"] == "Clean Architecture"


def test_duplicate_isbn_rejected(client):
    _make_book(client)
    r = client.post(
        f"{API}/books",
        json={
            "title": "Different title",
            "author": "Different author",
            "category": "Other",
            "isbn": "9780134494166",
        },
    )
    assert r.status_code == 409
    assert r.json()["success"] is False


def test_validation_error_returns_422(client):
    r = client.post(f"{API}/books", json={})
    assert r.status_code == 422
    body = r.json()
    assert body["success"] is False
    assert "errors" in body["data"]


def test_update_book(client):
    book = _make_book(client)
    r = client.put(
        f"{API}/books/{book['book_id']}",
        json={"category": "Engineering"},
    )
    assert r.status_code == 200
    assert r.json()["data"]["category"] == "Engineering"


def test_delete_book(client):
    book = _make_book(client)
    r = client.delete(f"{API}/books/{book['book_id']}")
    assert r.status_code == 200
    r = client.get(f"{API}/books/{book['book_id']}")
    assert r.status_code == 404


def test_list_pagination(client):
    for i in range(3):
        _make_book(client, isbn=f"978013449416{i}", title=f"Book {i}")
    r = client.get(f"{API}/books?page=1&page_size=2")
    body = r.json()
    assert body["data"]["total"] == 3
    assert len(body["data"]["items"]) == 2
