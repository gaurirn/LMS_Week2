/** Search books by title / author / category / keyword. */

import { useState } from "react";
import Alert from "../components/Alert";
import BookCard from "../components/BookCard";
import Loader from "../components/Loader";
import SearchBar from "../components/SearchBar";
import { useBookSearch } from "../hooks/useBooks";
import { DEFAULT_PAGE_SIZE } from "../utils/constants";

export default function SearchPage() {
  const [keyword, setKeyword] = useState("");
  const [title, setTitle] = useState("");
  const [author, setAuthor] = useState("");
  const [category, setCategory] = useState("");
  const [page, setPage] = useState(1);

  const { data, loading, error } = useBookSearch({
    keyword,
    title,
    author,
    category,
    page,
    pageSize: DEFAULT_PAGE_SIZE,
  });

  const items = data?.items || [];
  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / DEFAULT_PAGE_SIZE));

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Search</h1>
          <p className="page-header__subtitle">
            Mix and match any of the fields below. All are partial matches.
          </p>
        </div>
      </header>

      <div className="card mb-2">
        <div className="form-grid">
          <SearchBar
            value={keyword}
            onChange={(v) => {
              setPage(1);
              setKeyword(v);
            }}
            placeholder="Keyword (any field)..."
          />
          <SearchBar
            value={title}
            onChange={(v) => {
              setPage(1);
              setTitle(v);
            }}
            placeholder="Title..."
          />
          <SearchBar
            value={author}
            onChange={(v) => {
              setPage(1);
              setAuthor(v);
            }}
            placeholder="Author..."
          />
          <SearchBar
            value={category}
            onChange={(v) => {
              setPage(1);
              setCategory(v);
            }}
            placeholder="Category..."
          />
        </div>
      </div>

      {error && <Alert kind="danger">{error.message}</Alert>}

      {loading ? (
        <Loader label="Searching..." />
      ) : items.length === 0 ? (
        <div className="empty-state">
          <h3>No matches</h3>
          <p>Try a different keyword or clear the filters.</p>
        </div>
      ) : (
        <>
          <p className="muted">
            {total} {total === 1 ? "match" : "matches"}.
          </p>
          <div className="grid grid--cards">
            {items.map((b) => (
              <BookCard key={b.book_id} book={b} />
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
    </section>
  );
}
