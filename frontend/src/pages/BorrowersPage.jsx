/** Borrowers management page — list, search, edit (inline modal), delete. */

import { useCallback, useState } from "react";
import { Link } from "react-router-dom";
import Alert from "../components/Alert";
import BorrowerCard from "../components/BorrowerCard";
import BorrowerForm from "../components/BorrowerForm";
import ConfirmDialog from "../components/ConfirmDialog";
import Loader from "../components/Loader";
import Modal from "../components/Modal";
import SearchBar from "../components/SearchBar";
import { useApp } from "../context/AppContext";
import { useBorrowers } from "../hooks/useBorrowers";
import borrowerService from "../services/borrowerService";
import { DEFAULT_PAGE_SIZE, ROUTES } from "../utils/constants";

export default function BorrowersPage() {
  const { notify } = useApp();
  const [keyword, setKeyword] = useState("");
  const [page, setPage] = useState(1);
  const [confirmDelete, setConfirmDelete] = useState(null);
  const [editTarget, setEditTarget] = useState(null);
  const [serverErrors, setServerErrors] = useState([]);
  const [actionBusy, setActionBusy] = useState(false);

  const { data, loading, error, refetch } = useBorrowers({
    page,
    pageSize: DEFAULT_PAGE_SIZE,
    keyword,
  });

  const items = data?.items || [];
  const total = data?.total ?? 0;
  const totalPages = Math.max(1, Math.ceil(total / DEFAULT_PAGE_SIZE));

  const handleDelete = useCallback(async () => {
    if (!confirmDelete) return;
    setActionBusy(true);
    try {
      await borrowerService.remove(confirmDelete.borrower_id);
      notify.success(`Deleted ${confirmDelete.borrower_name}.`);
      setConfirmDelete(null);
      refetch();
    } catch (err) {
      notify.error(err.message || "Failed to delete borrower.");
    } finally {
      setActionBusy(false);
    }
  }, [confirmDelete, notify, refetch]);

  const handleEditSubmit = useCallback(
    async (payload) => {
      setServerErrors([]);
      setActionBusy(true);
      try {
        await borrowerService.update(editTarget.borrower_id, payload);
        notify.success("Borrower updated.");
        setEditTarget(null);
        refetch();
      } catch (err) {
        setServerErrors(err.fieldErrors || []);
        if (!err.fieldErrors?.length) notify.error(err.message);
      } finally {
        setActionBusy(false);
      }
    },
    [editTarget, notify, refetch]
  );

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Borrowers</h1>
          <p className="page-header__subtitle">
            {total} {total === 1 ? "borrower" : "borrowers"} on file.
          </p>
        </div>
        <Link to={ROUTES.ADD_BORROWER} className="btn btn--primary">
          + Add borrower
        </Link>
      </header>

      <div className="toolbar">
        <SearchBar
          value={keyword}
          onChange={(v) => {
            setPage(1);
            setKeyword(v);
          }}
          placeholder="Search by name, email or phone..."
        />
      </div>

      {error && <Alert kind="danger">{error.message}</Alert>}

      {loading ? (
        <Loader label="Loading borrowers..." />
      ) : items.length === 0 ? (
        <div className="empty-state">
          <h3>No borrowers found</h3>
          <Link to={ROUTES.ADD_BORROWER} className="btn btn--primary">
            Add a borrower
          </Link>
        </div>
      ) : (
        <>
          <div className="grid grid--cards">
            {items.map((b) => (
              <BorrowerCard
                key={b.borrower_id}
                borrower={b}
                onEdit={(target) => {
                  setServerErrors([]);
                  setEditTarget(target);
                }}
                onDelete={(target) => setConfirmDelete(target)}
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
        title="Delete borrower?"
        message={
          confirmDelete
            ? `"${confirmDelete.borrower_name}" will be removed. This cannot be undone.`
            : ""
        }
        confirmLabel="Delete"
        busy={actionBusy}
        onConfirm={handleDelete}
        onCancel={() => setConfirmDelete(null)}
      />

      <Modal
        open={Boolean(editTarget)}
        title="Edit borrower"
        onClose={() => setEditTarget(null)}
      >
        {editTarget && (
          <BorrowerForm
            initialValues={{
              borrower_name: editTarget.borrower_name,
              email: editTarget.email,
              phone: editTarget.phone,
            }}
            submitLabel="Save changes"
            onSubmit={handleEditSubmit}
            busy={actionBusy}
            serverErrors={serverErrors}
          />
        )}
      </Modal>
    </section>
  );
}
