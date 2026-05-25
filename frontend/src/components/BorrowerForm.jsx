/**
 * Reusable Borrower form (create + edit).
 */
import { useEffect, useState } from "react";
import { FIELD_LIMITS } from "../utils/constants";

const EMPTY = { borrower_name: "", email: "", phone: "" };

function validate(values) {
  const errors = {};
  if (
    !values.borrower_name ||
    values.borrower_name.trim().length < FIELD_LIMITS.borrowerNameMin
  ) {
    errors.borrower_name = `Name must be at least ${FIELD_LIMITS.borrowerNameMin} characters.`;
  } else if (values.borrower_name.length > FIELD_LIMITS.borrowerNameMax) {
    errors.borrower_name = `Name must be at most ${FIELD_LIMITS.borrowerNameMax} characters.`;
  }

  const emailRe = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
  if (!values.email) errors.email = "Email is required.";
  else if (!emailRe.test(values.email))
    errors.email = "Email is not a valid address.";

  const phone = (values.phone || "").trim();
  if (!phone) errors.phone = "Phone is required.";
  else if (phone.length < FIELD_LIMITS.phoneMin || phone.length > FIELD_LIMITS.phoneMax)
    errors.phone = `Phone must be ${FIELD_LIMITS.phoneMin}–${FIELD_LIMITS.phoneMax} characters.`;

  return errors;
}

export default function BorrowerForm({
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
    setTouched({ borrower_name: true, email: true, phone: true });
    if (Object.keys(v).length === 0) {
      onSubmit({
        borrower_name: values.borrower_name.trim(),
        email: values.email.trim(),
        phone: values.phone.trim(),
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
          <label className="form__label" htmlFor="borrower_name">
            Borrower name
          </label>
          <input
            id="borrower_name"
            name="borrower_name"
            className="form__control"
            value={values.borrower_name}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={FIELD_LIMITS.borrowerNameMax}
            required
          />
          {showError("borrower_name")}
        </div>
        <div className="form__group">
          <label className="form__label" htmlFor="email">
            Email
          </label>
          <input
            id="email"
            type="email"
            name="email"
            className="form__control"
            value={values.email}
            onChange={handleChange}
            onBlur={handleBlur}
            required
          />
          {showError("email")}
        </div>
        <div className="form__group">
          <label className="form__label" htmlFor="phone">
            Phone
          </label>
          <input
            id="phone"
            name="phone"
            className="form__control"
            value={values.phone}
            onChange={handleChange}
            onBlur={handleBlur}
            maxLength={FIELD_LIMITS.phoneMax}
            required
          />
          {showError("phone")}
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
