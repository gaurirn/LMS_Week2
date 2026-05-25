/** Card representation of a single Book row. */

import { Link } from "react-router-dom";
import { AVAILABILITY, ROUTES } from "../utils/constants";
import { availabilityLabel } from "../utils/helpers";

export default function BookCard({ book, onDelete, onBorrow, busy = false }) {
  if (!book) return null;
  const isAvailable = book.availability_status === AVAILABILITY.AVAILABLE;

  return (
    <article className="card card--hoverable">
      <header className="card__header">
        <div>
          <h3 className="card__title">{book.title}</h3>
          <p className="card__subtitle">by {book.author}</p>
        </div>
        <span className={`pill pill--${book.availability_status}`}>
          {availabilityLabel(book.availability_status)}
        </span>
      </header>
      <p className="muted" style={{ margin: 0 }}>
        <strong>Category:</strong> {book.category}
        <br />
        <strong>ISBN:</strong> {book.isbn}
      </p>
      <footer className="card__footer">
        {onBorrow && isAvailable && (
          <button
            type="button"
            className="btn btn--small btn--primary"
            onClick={() => onBorrow(book)}
            disabled={busy}
          >
            Borrow
          </button>
        )}
        <Link to={ROUTES.EDIT_BOOK(book.book_id)} className="btn btn--small">
          Edit
        </Link>
        {onDelete && (
          <button
            type="button"
            className="btn btn--small btn--danger"
            onClick={() => onDelete(book)}
            disabled={busy}
          >
            Delete
          </button>
        )}
      </footer>
    </article>
  );
}
