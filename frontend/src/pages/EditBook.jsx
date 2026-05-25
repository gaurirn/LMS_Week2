/** Edit book page. */

import { useState } from "react";
import { useNavigate, useParams } from "react-router-dom";
import Alert from "../components/Alert";
import BookForm from "../components/BookForm";
import Loader from "../components/Loader";
import { useApp } from "../context/AppContext";
import { useAsyncAction } from "../hooks/useAsyncData";
import { useBook } from "../hooks/useBooks";
import bookService from "../services/bookService";
import { ROUTES } from "../utils/constants";

export default function EditBook() {
  const { id } = useParams();
  const navigate = useNavigate();
  const { notify } = useApp();
  const { data, loading, error } = useBook(id);
  const [serverErrors, setServerErrors] = useState([]);
  const { execute, loading: saving, error: saveError } = useAsyncAction(
    (payload) => bookService.update(id, payload)
  );

  if (loading) return <Loader label="Loading book..." />;
  if (error) return <Alert kind="danger">{error.message}</Alert>;
  if (!data) {
    return (
      <div className="empty-state">
        <h3>Book not found</h3>
      </div>
    );
  }

  async function handleSubmit(payload) {
    setServerErrors([]);
    const result = await execute(payload);
    if (result.ok) {
      notify.success("Book updated.");
      navigate(ROUTES.BOOKS);
    } else {
      setServerErrors(result.error?.fieldErrors || []);
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Edit book</h1>
          <p className="page-header__subtitle">{data.title}</p>
        </div>
      </header>

      {saveError && (!serverErrors || serverErrors.length === 0) && (
        <Alert kind="danger">{saveError.message}</Alert>
      )}

      <div className="card" style={{ maxWidth: 760 }}>
        <BookForm
          initialValues={{
            title: data.title,
            author: data.author,
            category: data.category,
            isbn: data.isbn,
          }}
          submitLabel="Save changes"
          onSubmit={handleSubmit}
          busy={saving}
          serverErrors={serverErrors}
        />
      </div>
    </section>
  );
}
