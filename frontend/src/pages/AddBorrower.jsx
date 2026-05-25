/** Add borrower page. */

import { useState } from "react";
import { useNavigate } from "react-router-dom";
import Alert from "../components/Alert";
import BorrowerForm from "../components/BorrowerForm";
import { useApp } from "../context/AppContext";
import { useAsyncAction } from "../hooks/useAsyncData";
import borrowerService from "../services/borrowerService";
import { ROUTES } from "../utils/constants";

export default function AddBorrower() {
  const navigate = useNavigate();
  const { notify } = useApp();
  const [serverErrors, setServerErrors] = useState([]);
  const { execute, loading, error } = useAsyncAction(borrowerService.create);

  async function handleSubmit(payload) {
    setServerErrors([]);
    const result = await execute(payload);
    if (result.ok) {
      notify.success(`Added ${result.data.borrower_name}.`);
      navigate(ROUTES.BORROWERS);
    } else {
      setServerErrors(result.error?.fieldErrors || []);
    }
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Add a borrower</h1>
          <p className="page-header__subtitle">
            Borrowers can be assigned to active loans once created.
          </p>
        </div>
      </header>

      {error && (!serverErrors || serverErrors.length === 0) && (
        <Alert kind="danger">{error.message}</Alert>
      )}

      <div className="card" style={{ maxWidth: 760 }}>
        <BorrowerForm
          submitLabel="Create borrower"
          onSubmit={handleSubmit}
          busy={loading}
          serverErrors={serverErrors}
        />
      </div>
    </section>
  );
}
