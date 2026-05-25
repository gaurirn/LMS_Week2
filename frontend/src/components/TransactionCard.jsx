/** Compact card showing a borrow/return transaction. */

import { formatDate } from "../utils/helpers";

export default function TransactionCard({ transaction, onReturn, busy = false }) {
  if (!transaction) return null;
  const active = !transaction.return_date;
  return (
    <article className="card card--hoverable">
      <header className="card__header">
        <div>
          <h3 className="card__title">
            {transaction.book?.title || `Book #${transaction.book_id}`}
          </h3>
          <p className="card__subtitle">
            {transaction.borrower?.borrower_name ||
              `Borrower #${transaction.borrower_id}`}
          </p>
        </div>
        <span className={`pill pill--${active ? "borrowed" : "available"}`}>
          {active ? "Active" : "Returned"}
        </span>
      </header>
      <p className="muted" style={{ margin: 0 }}>
        <strong>Borrowed:</strong> {formatDate(transaction.borrow_date)}
        <br />
        <strong>Returned:</strong>{" "}
        {transaction.return_date
          ? formatDate(transaction.return_date)
          : "— not yet —"}
      </p>
      {onReturn && active && (
        <footer className="card__footer">
          <button
            type="button"
            className="btn btn--small btn--primary"
            onClick={() => onReturn(transaction)}
            disabled={busy}
          >
            Mark returned
          </button>
        </footer>
      )}
    </article>
  );
}
