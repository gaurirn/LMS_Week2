/**
 * Reusable Book form (create + edit).
 * Validates against the same constraints as the backend.
 */
import { useEffect, useState } from "react";
import { FIELD_LIMITS } from "../utils/constants";

const EMPTY = { title: "", author: "", category: "", isbn: "" };

function validate(values) {
  const errors = {};
  if (!values.title?.trim()) errors.title = "Title is required.";
  else if (values.title.length > FIELD_LIMITS.titleMax)
    errors.title = `Title must be at most ${FIELD_LIMITS.titleMax} characters.`;

  if (!values.author?.trim()) errors.author = "Author is required.";
  else if (values.author.length > FIELD_LIMITS.authorMax)
    errors.author = `Author must be at most ${FIELD_LIMITS.authorMax} characters.`;

  if (!values.category?.trim()) errors.category = "Category is required.";
  else if (values.category.length > FIELD_LIMITS.categoryMax)
    errors.category = `Category must be at most ${FIELD_LIMITS.categoryMax} characters.`;

  const isbn = values.isbn?.trim() || "";
  if (!isbn) errors.isbn = "ISBN is required.";
  else if (isbn.length < FIELD_LIMITS.isbnMin || isbn.length > FIELD_LIMITS.isbnMax)
    errors.isbn = `ISBN must be ${FIELD_LIMITS.isbnMin}–${FIELD_LIMITS.isbnMax} characters.`;

  return errors;
}

export default function BookForm({
  initialValues,
  onSubmit,
  submitLabel = "Save",
  busy = false,
  serverErrors = [],
}) {
  const [values, setValues] = useState({ ...EMPTY, ...(initialValues || {}) });
  const [errors, setErrors] = useState({});
  const [touched, setTouched] = useState({});

  useEffect(() => {
    if (initialValues) setValues((c) => ({ ...c, ...initialValues }));
  }, [initialValues]);

  useEffect(() => {
    if (!serverErrors?.length) return;
    const next = {};
    serverErrors.forEach((err) => {
      if (err.field) next[err.field] = err.message;
    });
    setErrors((c) => ({ ...c, ...next }));
  }, [serverErrors]);

  function handleChange(e) {
    const { name, value } = e.target;
    setValues((c) => ({ ...c, [name]: value }));
  }

  function handleBlur(e) {
    setTouched((t) => ({ ...t, [e.target.name]: true }));
    setErrors(validate({ ...values, [e.target.name]: e.target.value }));
  }

  function handleSubmit(e) {
    e.preventDefault();
    const v = validate(values);
    setErrors(v);
    setTouched({ title: true, author: true, category: true, isbn: true });
    if (Object.keys(v).length === 0) {
      onSubmit({
        title: values.title.trim(),
        author: values.author.trim(),
        category: values.category.trim(),
        isbn: values.isbn.trim(),
      });
    }
  }

  const showError = (f) =>
    touched[f] && errors[f] ? (
      <span className="form__error">{errors[f]}</span>
    ) : null;

  return (
    <form className="form" onSubmit={handleSubmit} noValidate>
      <div className="form-grid">
        <div className="form__group">
          <label className="form__label" htmlFor="title">
            Title
          </label>
          <input
            id="title"
            name="title"
            className="form__control"
            value={values.title}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={FIELD_LIMITS.titleMax}
            required
          />
          {showError("title")}
        </div>
        <div className="form__group">
          <label className="form__label" htmlFor="author">
            Author
          </label>
          <input
            id="author"
            name="author"
            className="form__control"
            value={values.author}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={FIELD_LIMITS.authorMax}
            required
          />
          {showError("author")}
        </div>
        <div className="form__group">
          <label className="form__label" htmlFor="category">
            Category
          </label>
          <input
            id="category"
            name="category"
            className="form__control"
            value={values.category}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={FIELD_LIMITS.categoryMax}
            required
          />
          {showError("category")}
        </div>
        <div className="form__group">
          <label className="form__label" htmlFor="isbn">
            ISBN
          </label>
          <input
            id="isbn"
            name="isbn"
            className="form__control"
            value={values.isbn}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={FIELD_LIMITS.isbnMax}
            required
          />
          {showError("isbn")}
        </div>
      </div>

      <div className="form__actions">
        <button type="submit" className="btn btn--primary" disabled={busy}>
          {busy ? "Saving..." : submitLabel}
        </button>
      </div>
    </form>
  );
}
