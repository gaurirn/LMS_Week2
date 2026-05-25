# API Documentation

Base URL (dev): `http://localhost:8000/api/v1`

Every response is wrapped in the same envelope:

```json
{ "success": true, "message": "OK", "data": { /* payload */ } }
```

On errors, `success` is `false`, `message` describes what happened,
and `data` may carry an `errors[]` array.

---

## Books

### List

`GET /books`

Query parameters:

| Name           | Type     | Default | Notes                       |
| -------------- | -------- | ------- | --------------------------- |
| `page`         | int      | 1       | ≥1                          |
| `page_size`    | int      | 20      | 1–100                       |
| `availability` | enum     | —       | `available` or `borrowed`   |

Response `200`:

```json
{
  "success": true,
  "message": "OK",
  "data": {
    "total": 42,
    "page": 1,
    "page_size": 20,
    "items": [
      {
        "book_id": 1,
        "title": "Clean Architecture",
        "author": "Robert C. Martin",
        "category": "Software Engineering",
        "isbn": "9780134494166",
        "availability_status": "available",
        "created_at": "2026-05-14T08:30:00",
        "updated_at": "2026-05-14T08:30:00"
      }
    ]
  }
}
```

### Get

`GET /books/{book_id}` — `200` or `404`.

### Create

`POST /books`

```json
{
  "title": "Clean Architecture",
  "author": "Robert C. Martin",
  "category": "Software Engineering",
  "isbn": "9780134494166"
}
```

Returns `201` with the created book.

Errors:
- `409` if `isbn` already exists: `"A book with ISBN '...' already exists."`
- `422` for missing/invalid fields.

### Update

`PUT /books/{book_id}` — partial update body. Returns `200` with the
updated book; `404` if not found; `409` if the new ISBN collides.

### Delete

`DELETE /books/{book_id}` — `200` on success; `404` if not found; `409`
if the book is currently borrowed.

---

## Borrowers

### List

`GET /borrowers?page=1&page_size=20&keyword=jane`

### Get / Create / Update / Delete

Symmetric with Books. Body for create:

```json
{
  "borrower_name": "Jane Doe",
  "email": "jane@example.com",
  "phone": "+1-555-010-2030"
}
```

Errors:
- `409` if email already exists.
- `409` if deleting a borrower with active loans.
- `422` for invalid email or missing fields.

---

## Transactions

### Borrow

`POST /borrow`

```json
{ "book_id": 1, "borrower_id": 1 }
```

Errors:
- `404` if either id is unknown.
- `409` if the book is not currently available.

### Return

`POST /return`

```json
{ "transaction_id": 1 }
```

Errors:
- `404` if transaction not found.
- `409` if the transaction has already been returned.

### List

`GET /transactions`

Query parameters:

| Name          | Type | Default | Notes                                  |
| ------------- | ---- | ------- | -------------------------------------- |
| `page`        | int  | 1       |                                        |
| `page_size`   | int  | 20      |                                        |
| `active_only` | bool | —       | `true` = only loans without return_date|
| `book_id`     | int  | —       | filter by book                         |
| `borrower_id` | int  | —       | filter by borrower                     |

Each item includes embedded `book` and `borrower` objects.

---

## Search

`GET /search`

Query parameters (all optional, partial-match, case-insensitive):

| Name        | Notes                                  |
| ----------- | -------------------------------------- |
| `keyword`   | matches title / author / category / isbn |
| `title`     | partial title match                    |
| `author`    | partial author match                   |
| `category`  | partial category match                 |
| `page`      | ≥1                                     |
| `page_size` | 1–100                                  |

Returns the same shape as `GET /books`.

---

## Dashboard

`GET /dashboard/stats?recent_limit=5`

```json
{
  "success": true,
  "message": "OK",
  "data": {
    "total_books": 42,
    "available_books": 30,
    "borrowed_books": 12,
    "total_borrowers": 18,
    "active_loans": 12,
    "recent_transactions": [ /* TransactionResponse[] */ ]
  }
}
```

---

## HTTP status codes

| Code | When                                                |
| ---- | --------------------------------------------------- |
| 200  | Successful GET / PUT / DELETE / POST (borrow/return)|
| 201  | Resource created                                    |
| 400  | Update body had no fields                           |
| 404  | Resource id not found                               |
| 409  | Conflict (duplicate ISBN/email, borrow-when-unavailable, delete-while-borrowed, return-twice) |
| 422  | Request body / query failed validation              |
| 500  | Unhandled / database error                          |
