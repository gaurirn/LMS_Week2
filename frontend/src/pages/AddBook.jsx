/** Add book page. */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Alert from "../components/Alert";
import BookForm from "../components/BookForm";
import { useApp } from "../context/AppContext";
import { useAsyncAction } from "../hooks/useAsyncData";
import bookService from "../services/bookService";
import { ROUTES } from "../utils/constants";

export default function AddBook() {
  const navigate = useNavigate();
  const { notify } = useApp();
  const [serverErrors, setServerErrors] = useState([]);
  const { execute, loading, error } = useAsyncAction(bookService.create);

  async function handleSubmit(payload) {
    setServerErrors([]);
    const result = await execute(payload);
    if (result.ok) {
      notify.success(`"${result.data.title}" added.`);
      navigate(ROUTES.BOOKS);
    } else {
      setServerErrors(result.error?.fieldErrors || []);
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Add a book</h1>
          <p className="page-header__subtitle">
            New books default to <em>available</em> and can be borrowed
            immediately.
          </p>
        </div>
      </header>

      {error && (!serverErrors || serverErrors.length === 0) && (
        <Alert kind="danger">{error.message}</Alert>
      )}

      <div className="card" style={{ maxWidth: 760 }}>
        <BookForm
          submitLabel="Create book"
          onSubmit={handleSubmit}
          busy={loading}
          serverErrors={serverErrors}
        />
      </div>
    </section>
  );
}
