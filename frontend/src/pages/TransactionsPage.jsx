/** Transactions page — table view with active/returned filter. */

import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Alert from "../components/Alert";
import Loader from "../components/Loader";
import { useApp } from "../context/AppContext";
import { useTransactions } from "../hooks/useTransactions";
import transactionService from "../services/transactionService";
import { DEFAULT_PAGE_SIZE, ROUTES } from "../utils/constants";
import { formatDate } from "../utils/helpers";

export default function TransactionsPage() {
  const { notify } = useApp();
  const navigate = useNavigate();
  const [filter, setFilter] = useState("all"); // all | active | returned
  const [page, setPage] = useState(1);
  const [busy, setBusy] = useState(false);

  const activeOnly =
    filter === "active" ? true : filter === "returned" ? false : undefined;

  const { data, loading, error, refetch } = useTransactions({
    page,
    pageSize: DEFAULT_PAGE_SIZE,
    activeOnly,
  });

  const items = data?.items || [];
  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / DEFAULT_PAGE_SIZE));

  async function handleReturn(t) {
    setBusy(true);
    try {
      await transactionService.returnBook({ transactionId: t.transaction_id });
      notify.success("Book returned.");
      refetch();
    } catch (err) {
      notify.error(err.message || "Failed to return book.");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Transactions</h1>
          <p className="page-header__subtitle">
            {total} {total === 1 ? "transaction" : "transactions"} on record.
          </p>
        </div>
        <div className="row">
          <Link to={ROUTES.BORROW} className="btn btn--primary">
            + Borrow
          </Link>
          <Link to={ROUTES.RETURN} className="btn">
            Return
          </Link>
        </div>
      </header>

      <div className="toolbar">
        <select
          className="form__select"
          style={{ maxWidth: 220 }}
          value={filter}
          onChange={(e) => {
            setFilter(e.target.value);
            setPage(1);
          }}
        >
          <option value="all">All transactions</option>
          <option value="active">Active loans</option>
          <option value="returned">Returned</option>
        </select>
      </div>

      {error && <Alert kind="danger">{error.message}</Alert>}

      {loading ? (
        <Loader label="Loading transactions..." />
      ) : items.length === 0 ? (
        <div className="empty-state">
          <h3>No transactions found</h3>
          <p>Borrow a book to record your first transaction.</p>
          <Link to={ROUTES.BORROW} className="btn btn--primary">
            Borrow a book
          </Link>
        </div>
      ) : (
        <>
          <div className="table-wrap">
            <table className="table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>Book</th>
                  <th>Borrower</th>
                  <th>Borrowed</th>
                  <th>Returned</th>
                  <th>Status</th>
                  <th className="text-right">Action</th>
                </tr>
              </thead>
              <tbody>
                {items.map((t) => {
                  const active = !t.return_date;
                  return (
                    <tr key={t.transaction_id}>
                      <td>{t.transaction_id}</td>
                      <td>
                        {t.book?.title || `Book #${t.book_id}`}
                        <br />
                        <span className="muted" style={{ fontSize: "0.82rem" }}>
                          {t.book?.author}
                        </span>
                      </td>
                      <td>
                        {t.borrower?.borrower_name ||
                          `Borrower #${t.borrower_id}`}
                        <br />
                        <span className="muted" style={{ fontSize: "0.82rem" }}>
                          {t.borrower?.email}
                        </span>
                      </td>
                      <td>{formatDate(t.borrow_date)}</td>
                      <td>{t.return_date ? formatDate(t.return_date) : "—"}</td>
                      <td>
                        <span
                          className={`pill pill--${
                            active ? "borrowed" : "available"
                          }`}
                        >
                          {active ? "Active" : "Returned"}
                        </span>
                      </td>
                      <td className="text-right">
                        {active ? (
                          <button
                            type="button"
                            className="btn btn--small btn--primary"
                            onClick={() => handleReturn(t)}
                            disabled={busy}
                          >
                            Mark returned
                          </button>
                        ) : (
                          <button
                            type="button"
                            className="btn btn--small"
                            onClick={() =>
                              navigate(`${ROUTES.BOOKS}#${t.book_id}`)
                            }
                          >
                            View book
                          </button>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>

          <nav className="row row--between mt-2" aria-label="Pagination">
            <span className="muted">
              Page {page} of {totalPages}
            </span>
            <div className="row">
              <button
                type="button"
                className="btn btn--small"
                disabled={page <= 1}
                onClick={() => setPage((p) => Math.max(1, p - 1))}
              >
                ← Previous
              </button>
              <button
                type="button"
                className="btn btn--small"
                disabled={page >= totalPages}
                onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
              >
                Next →
              </button>
            </div>
          </nav>
        </>
      )}
    </section>
  );
}
