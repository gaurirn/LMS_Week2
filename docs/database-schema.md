# Database Schema

The application uses three tables. SQLite is the default; the schema
is portable to PostgreSQL by changing `DATABASE_URL`.

## Tables

### `books`

| Column                | Type           | Constraints                              |
| --------------------- | -------------- | ---------------------------------------- |
| `book_id`             | INTEGER        | PRIMARY KEY, AUTOINCREMENT               |
| `title`               | VARCHAR(200)   | NOT NULL, indexed                        |
| `author`              | VARCHAR(150)   | NOT NULL, indexed                        |
| `category`            | VARCHAR(100)   | NOT NULL, indexed                        |
| `isbn`                | VARCHAR(20)    | NOT NULL, **UNIQUE**, indexed            |
| `availability_status` | VARCHAR(20)    | NOT NULL, indexed, default `"available"` |
| `created_at`          | DATETIME       | NOT NULL, default UTC now                |
| `updated_at`          | DATETIME       | NOT NULL, default UTC now, on update     |

Composite index: `(title, author)`.

### `borrowers`

| Column          | Type           | Constraints                              |
| --------------- | -------------- | ---------------------------------------- |
| `borrower_id`   | INTEGER        | PRIMARY KEY, AUTOINCREMENT               |
| `borrower_name` | VARCHAR(120)   | NOT NULL, indexed                        |
| `email`         | VARCHAR(255)   | NOT NULL, **UNIQUE**, indexed            |
| `phone`         | VARCHAR(25)    | NOT NULL                                 |
| `created_at`    | DATETIME       | NOT NULL                                 |
| `updated_at`    | DATETIME       | NOT NULL, on update                      |

### `transactions`

| Column            | Type      | Constraints                                  |
| ----------------- | --------- | -------------------------------------------- |
| `transaction_id`  | INTEGER   | PRIMARY KEY, AUTOINCREMENT                   |
| `book_id`         | INTEGER   | NOT NULL, FK -> `books(book_id)` ON DELETE RESTRICT |
| `borrower_id`     | INTEGER   | NOT NULL, FK -> `borrowers(borrower_id)` ON DELETE RESTRICT |
| `borrow_date`     | DATETIME  | NOT NULL                                     |
| `return_date`     | DATETIME  | NULL while loan is active                    |

Indexes:
- `(book_id, return_date)` — quickly find active loans for a book.
- `(borrower_id, return_date)` — quickly find active loans per borrower.

## Relationships

```
books 1───* transactions *───1 borrowers
```

- A `Book` has many `Transaction`s (its borrow history).
- A `Borrower` has many `Transaction`s (their borrow history).
- A `Transaction` references exactly one `Book` and one `Borrower`.

## Business invariants (enforced in the service layer)

- A book can only be borrowed while `availability_status = "available"`.
- A successful borrow flips the book to `"borrowed"` and inserts a
  transaction with `borrow_date = now()` and `return_date = NULL`.
- A return sets `return_date = now()` and flips the book back to
  `"available"`.
- A book cannot be deleted while it has an active loan.
- A borrower cannot be deleted while they have an active loan.
- ISBN uniqueness across all books.
- Email uniqueness across all borrowers.

## Diagram (ASCII)

```
+----------------+        +--------------------+        +----------------+
| books          |        | transactions        |        | borrowers      |
+----------------+        +--------------------+        +----------------+
| book_id (PK)   |<-------| book_id (FK)        |------>| borrower_id    |
| title          |        | borrower_id (FK)    |        | (PK)           |
| author         |        | borrow_date         |        | borrower_name  |
| category       |        | return_date (nullable)|       | email (unique) |
| isbn (unique)  |        +--------------------+        | phone          |
| availability   |                                       +----------------+
| created_at     |
| updated_at     |
+----------------+
```
