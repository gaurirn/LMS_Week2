/**
 * ReturnBook page — list of active loans, pick one and submit return.
 */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Alert from "../components/Alert";
import Loader from "../components/Loader";
import { useApp } from "../context/AppContext";
import { useTransactions } from "../hooks/useTransactions";
import transactionService from "../services/transactionService";
import { ROUTES } from "../utils/constants";
import { formatDate } from "../utils/helpers";

export default function ReturnBook() {
  const navigate = useNavigate();
  const { notify } = useApp();
  const { data, loading, error, refetch } = useTransactions({
    page: 1,
    pageSize: 100,
    activeOnly: true,
  });
  const [busyId, setBusyId] = useState(null);

  const items = data?.items || [];

  async function handleReturn(t) {
    setBusyId(t.transaction_id);
    try {
      await transactionService.returnBook({ transactionId: t.transaction_id });
      notify.success(`Returned "${t.book?.title || "book"}".`);
      refetch();
    } catch (err) {
      notify.error(err.message || "Failed to return book.");
    } finally {
      setBusyId(null);
    }
  }

  if (loading) return <Loader label="Loading active loans..." />;

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Return a book</h1>
          <p className="page-header__subtitle">
            All currently active loans are listed below.
          </p>
        </div>
      </header>

      {error && <Alert kind="danger">{error.message}</Alert>}

      {items.length === 0 ? (
        <div className="empty-state">
          <h3>Nothing to return</h3>
          <p>There are no active loans at the moment.</p>
          <button
            type="button"
            className="btn"
            onClick={() => navigate(ROUTES.TRANSACTIONS)}
          >
            View transactions
          </button>
        </div>
      ) : (
        <div className="table-wrap">
          <table className="table">
            <thead>
              <tr>
                <th>#</th>
                <th>Book</th>
                <th>Borrower</th>
                <th>Borrowed</th>
                <th className="text-right">Action</th>
              </tr>
            </thead>
            <tbody>
              {items.map((t) => (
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
                  </td>
                  <td>{formatDate(t.borrow_date)}</td>
                  <td className="text-right">
                    <button
                      type="button"
                      className="btn btn--small btn--primary"
                      onClick={() => handleReturn(t)}
                      disabled={busyId === t.transaction_id}
                    >
                      {busyId === t.transaction_id ? "Working..." : "Mark returned"}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </section>
  );
}
