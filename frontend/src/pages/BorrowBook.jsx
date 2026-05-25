/**
 * BorrowBook page — choose an available book + a borrower, then submit.
 * Supports a `?bookId=` query param so other pages can preselect.
 */

import { useEffect, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import Alert from "../components/Alert";
import Loader from "../components/Loader";
import { useApp } from "../context/AppContext";
import { useBooks } from "../hooks/useBooks";
import { useBorrowers } from "../hooks/useBorrowers";
import transactionService from "../services/transactionService";
import { AVAILABILITY, ROUTES } from "../utils/constants";

export default function BorrowBook() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { notify } = useApp();
  const initialBookId = params.get("bookId") || "";
  const [bookId, setBookId] = useState(initialBookId);
  const [borrowerId, setBorrowerId] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState(null);

  const books = useBooks({
    page: 1,
    pageSize: 100,
    availability: AVAILABILITY.AVAILABLE,
  });
  const borrowers = useBorrowers({ page: 1, pageSize: 100 });

  const availableBooks = useMemo(() => books.data?.items || [], [books.data]);
  const allBorrowers = useMemo(
    () => borrowers.data?.items || [],
    [borrowers.data]
  );

  useEffect(() => {
    if (!bookId && initialBookId) setBookId(initialBookId);
  }, [bookId, initialBookId]);

  async function handleSubmit(e) {
    e.preventDefault();
    setError(null);
    if (!bookId || !borrowerId) {
      setError({ message: "Please select both a book and a borrower." });
      return;
    }
    setSubmitting(true);
    try {
      const txn = await transactionService.borrow({ bookId, borrowerId });
      notify.success("Book borrowed.");
      navigate(`${ROUTES.TRANSACTIONS}#${txn.transaction_id}`);
    } catch (err) {
      setError(err);
    } finally {
      setSubmitting(false);
    }
  }

  if (books.loading || borrowers.loading) {
    return <Loader label="Loading..." />;
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Borrow a book</h1>
          <p className="page-header__subtitle">
            Only books currently marked available are shown below.
          </p>
        </div>
      </header>

      {error && <Alert kind="danger">{error.message}</Alert>}

      <form className="card" style={{ maxWidth: 760 }} onSubmit={handleSubmit}>
        <div className="form">
          <div className="form__group">
            <label className="form__label" htmlFor="book">
              Book
            </label>
            <select
              id="book"
              className="form__select"
              value={bookId}
              onChange={(e) => setBookId(e.target.value)}
              required
            >
              <option value="">Select a book...</option>
              {availableBooks.map((b) => (
                <option key={b.book_id} value={b.book_id}>
                  {b.title} — {b.author} ({b.isbn})
                </option>
              ))}
            </select>
            {availableBooks.length === 0 && (
              <span className="form__hint">
                No available books. Try returning a borrowed one first.
              </span>
            )}
          </div>

          <div className="form__group">
            <label className="form__label" htmlFor="borrower">
              Borrower
            </label>
            <select
              id="borrower"
              className="form__select"
              value={borrowerId}
              onChange={(e) => setBorrowerId(e.target.value)}
              required
            >
              <option value="">Select a borrower...</option>
              {allBorrowers.map((b) => (
                <option key={b.borrower_id} value={b.borrower_id}>
                  {b.borrower_name} ({b.email})
                </option>
              ))}
            </select>
            {allBorrowers.length === 0 && (
              <span className="form__hint">
                No borrowers on file yet. Add one first.
              </span>
            )}
          </div>

          <div className="form__actions">
            <button
              type="submit"
              className="btn btn--primary"
              disabled={
                submitting ||
                availableBooks.length === 0 ||
                allBorrowers.length === 0
              }
            >
              {submitting ? "Submitting..." : "Borrow"}
            </button>
          </div>
        </div>
      </form>
    </section>
  );
}
