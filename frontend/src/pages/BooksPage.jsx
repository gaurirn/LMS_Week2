/** Books management page — list, filter, add, edit, delete. */

import { useCallback, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import Alert from "../components/Alert";
import BookCard from "../components/BookCard";
import ConfirmDialog from "../components/ConfirmDialog";
import Loader from "../components/Loader";
import SearchBar from "../components/SearchBar";
import { useApp } from "../context/AppContext";
import { useBookSearch } from "../hooks/useBooks";
import bookService from "../services/bookService";
import { AVAILABILITY, DEFAULT_PAGE_SIZE, ROUTES } from "../utils/constants";

export default function BooksPage() {
  const navigate = useNavigate();
  const { notify } = useApp();
  const [keyword, setKeyword] = useState("");
  const [availability, setAvailability] = useState("");
  const [page, setPage] = useState(1);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [actionBusy, setActionBusy] = useState(false);

  const { data, loading, error, refetch } = useBookSearch({
    keyword,
    page,
    pageSize: DEFAULT_PAGE_SIZE,
  });

  // Client-side availability filter (search endpoint returns all matches).
  const items = (data?.items || []).filter((b) =>
    availability ? b.availability_status === availability : true
  );
  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / DEFAULT_PAGE_SIZE));

  const handleBorrow = useCallback(
    (book) => navigate(`${ROUTES.BORROW}?bookId=${book.book_id}`),
    [navigate]
  );

  const handleDelete = useCallback(async () => {
    if (!confirmDelete) return;
    setActionBusy(true);
    try {
      await bookService.remove(confirmDelete.book_id);
      notify.success(`Deleted "${confirmDelete.title}".`);
      setConfirmDelete(null);
      refetch();
    } catch (err) {
      notify.error(err.message || "Failed to delete book.");
    } finally {
      setActionBusy(false);
    }
  }, [confirmDelete, notify, refetch]);

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Books</h1>
          <p className="page-header__subtitle">
            {total} {total === 1 ? "book" : "books"} matching your filters.
          </p>
        </div>
        <Link to={ROUTES.ADD_BOOK} className="btn btn--primary">
          + Add book
        </Link>
      </header>

      <div className="toolbar">
        <SearchBar
          value={keyword}
          onChange={(v) => {
            setPage(1);
            setKeyword(v);
          }}
          placeholder="Search by title, author, category or ISBN..."
        />
        <select
          className="form__select"
          style={{ maxWidth: 200 }}
          value={availability}
          onChange={(e) => setAvailability(e.target.value)}
        >
          <option value="">All books</option>
          <option value={AVAILABILITY.AVAILABLE}>Available</option>
          <option value={AVAILABILITY.BORROWED}>Borrowed</option>
        </select>
        {(keyword || availability) && (
          <button
            type="button"
            className="btn btn--ghost btn--small"
            onClick={() => {
              setKeyword("");
              setAvailability("");
              setPage(1);
            }}
          >
            Clear
          </button>
        )}
      </div>

      {error && <Alert kind="danger">{error.message}</Alert>}

      {loading ? (
        <Loader label="Loading books..." />
      ) : items.length === 0 ? (
        <div className="empty-state">
          <h3>No books found</h3>
          <p>Try adjusting your filters or add a new book.</p>
          <Link to={ROUTES.ADD_BOOK} className="btn btn--primary">
            Add a book
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid--cards">
            {items.map((book) => (
              <BookCard
                key={book.book_id}
                book={book}
                onBorrow={handleBorrow}
                onDelete={(b) => setConfirmDelete(b)}
                busy={actionBusy}
              />
            ))}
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

      <ConfirmDialog
        open={Boolean(confirmDelete)}
        title="Delete book?"
        message={
          confirmDelete
            ? `"${confirmDelete.title}" will be removed. This cannot be undone.`
            : ""
        }
        confirmLabel="Delete"
        busy={actionBusy}
        onConfirm={handleDelete}
        onCancel={() => setConfirmDelete(null)}
      />
    </section>
  );
}
