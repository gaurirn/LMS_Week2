"""Tests for borrow / return flows and the dashboard."""

API = "/api/v1"


def _seed(client):
    book = client.post(
        f"{API}/books",
        json={
            "title": "Domain-Driven Design",
            "author": "Eric Evans",
            "category": "Software Engineering",
            "isbn": "9780321125217",
        },
    ).json()["data"]
    borrower = client.post(
        f"{API}/borrowers",
        json={
            "borrower_name": "John Doe",
            "email": "john@example.com",
            "phone": "+1-555-987-6543",
        },
    ).json()["data"]
    return book, borrower


def test_borrow_flow_updates_availability(client):
    book, borrower = _seed(client)
    r = client.post(
        f"{API}/borrow",
        json={"book_id": book["book_id"], "borrower_id": borrower["borrower_id"]},
    )
    assert r.status_code == 200, r.text
    txn = r.json()["data"]
    assert txn["return_date"] is None

    # Book should now be borrowed.
    book_after = client.get(f"{API}/books/{book['book_id']}").json()["data"]
    assert book_after["availability_status"] == "borrowed"


def test_cannot_borrow_unavailable_book(client):
    book, borrower = _seed(client)
    client.post(
        f"{API}/borrow",
        json={"book_id": book["book_id"], "borrower_id": borrower["borrower_id"]},
    )
    r = client.post(
        f"{API}/borrow",
        json={"book_id": book["book_id"], "borrower_id": borrower["borrower_id"]},
    )
    assert r.status_code == 409
    assert r.json()["success"] is False


def test_cannot_delete_borrowed_book(client):
    book, borrower = _seed(client)
    client.post(
        f"{API}/borrow",
        json={"book_id": book["book_id"], "borrower_id": borrower["borrower_id"]},
    )
    r = client.delete(f"{API}/books/{book['book_id']}")
    assert r.status_code == 409


def test_return_flow_makes_book_available(client):
    book, borrower = _seed(client)
    txn = client.post(
        f"{API}/borrow",
        json={"book_id": book["book_id"], "borrower_id": borrower["borrower_id"]},
    ).json()["data"]

    r = client.post(
        f"{API}/return", json={"transaction_id": txn["transaction_id"]}
    )
    assert r.status_code == 200, r.text
    returned = r.json()["data"]
    assert returned["return_date"] is not None

    book_after = client.get(f"{API}/books/{book['book_id']}").json()["data"]
    assert book_after["availability_status"] == "available"


def test_return_twice_rejected(client):
    book, borrower = _seed(client)
    txn = client.post(
        f"{API}/borrow",
        json={"book_id": book["book_id"], "borrower_id": borrower["borrower_id"]},
    ).json()["data"]
    client.post(f"{API}/return", json={"transaction_id": txn["transaction_id"]})
    r = client.post(
        f"{API}/return", json={"transaction_id": txn["transaction_id"]}
    )
    assert r.status_code == 409


def test_search_books(client):
    _seed(client)
    r = client.get(f"{API}/search?keyword=evans")
    assert r.status_code == 200
    data = r.json()["data"]
    assert data["total"] >= 1
    assert any("Evans" in b["author"] for b in data["items"])


def test_dashboard_stats(client):
    _seed(client)
    r = client.get(f"{API}/dashboard/stats")
    assert r.status_code == 200
    stats = r.json()["data"]
    assert stats["total_books"] >= 1
    assert stats["total_borrowers"] >= 1
