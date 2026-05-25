/** Card representation of a single Borrower row. */

export default function BorrowerCard({ borrower, onEdit, onDelete, busy = false }) {
  if (!borrower) return null;
  return (
    <article className="card card--hoverable">
      <header className="card__header">
        <div>
          <h3 className="card__title">{borrower.borrower_name}</h3>
          <p className="card__subtitle">{borrower.email}</p>
        </div>
        <span className="pill pill--info">#{borrower.borrower_id}</span>
      </header>
      <p className="muted" style={{ margin: 0 }}>
        <strong>Phone:</strong> {borrower.phone}
      </p>
      <footer className="card__footer">
        {onEdit && (
          <button
            type="button"
            className="btn btn--small"
            onClick={() => onEdit(borrower)}
            disabled={busy}
          >
            Edit
          </button>
        )}
        {onDelete && (
          <button
            type="button"
            className="btn btn--small btn--danger"
            onClick={() => onDelete(borrower)}
            disabled={busy}
          >
            Delete
          </button>
        )}
      </footer>
    </article>
  );
}
