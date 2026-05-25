"""Tests for the Borrower endpoints."""

API = "/api/v1"


def _make_borrower(client, **overrides):
    payload = {
        "borrower_name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1-555-010-2030",
    }
    payload.update(overrides)
    r = client.post(f"{API}/borrowers", json=payload)
    assert r.status_code == 201, r.text
    return r.json()["data"]


def test_create_and_get_borrower(client):
    borrower = _make_borrower(client)
    assert borrower["borrower_id"] >= 1
    r = client.get(f"{API}/borrowers/{borrower['borrower_id']}")
    assert r.status_code == 200
    assert r.json()["data"]["email"] == "jane@example.com"


def test_duplicate_email_rejected(client):
    _make_borrower(client)
    r = client.post(
        f"{API}/borrowers",
        json={
            "borrower_name": "Someone Else",
            "email": "JANE@example.com",
            "phone": "+1-555-000-0000",
        },
    )
    assert r.status_code == 409
    assert r.json()["success"] is False


def test_invalid_email_returns_422(client):
    r = client.post(
        f"{API}/borrowers",
        json={
            "borrower_name": "Jane",
            "email": "not-an-email",
            "phone": "+1-555-010-2030",
        },
    )
    assert r.status_code == 422


def test_update_and_delete_borrower(client):
    borrower = _make_borrower(client)
    r = client.put(
        f"{API}/borrowers/{borrower['borrower_id']}",
        json={"borrower_name": "Jane Smith"},
    )
    assert r.status_code == 200
    assert r.json()["data"]["borrower_name"] == "Jane Smith"

    r = client.delete(f"{API}/borrowers/{borrower['borrower_id']}")
    assert r.status_code == 200
    r = client.get(f"{API}/borrowers/{borrower['borrower_id']}")
    assert r.status_code == 404
