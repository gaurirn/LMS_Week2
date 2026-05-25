/** Dashboard with totals + recent transactions. */

import { Link } from "react-router-dom";
import Loader from "../components/Loader";
import Alert from "../components/Alert";
import TransactionCard from "../components/TransactionCard";
import { useDashboard } from "../hooks/useTransactions";
import { ROUTES } from "../utils/constants";

export default function Dashboard() {
  const { data, loading, error, refetch } = useDashboard(6);

  if (loading) return <Loader label="Loading dashboard..." />;
  if (error) {
    return (
      <Alert kind="danger">
        {error.message || "Failed to load dashboard."}
        <button
          type="button"
          className="btn btn--small"
          style={{ marginLeft: "0.75rem" }}
          onClick={refetch}
        >
          Retry
        </button>
      </Alert>
    );
  }

  return (
    <section>
      <header className="page-header">
        <div>
          <h1 className="page-header__title">Dashboard</h1>
          <p className="page-header__subtitle">
            A live snapshot of the library’s books, borrowers and loans.
          </p>
        </div>
        <div className="row">
          <Link to={ROUTES.ADD_BOOK} className="btn">
            + Add book
          </Link>
          <Link to={ROUTES.BORROW} className="btn btn--primary">
            Borrow a book
          </Link>
        </div>
      </header>

      <div className="grid grid--cols-3">
        <div className="stat-tile">
          <span className="stat-tile__label">Total books</span>
          <span className="stat-tile__value">{data?.total_books ?? 0}</span>
          <span className="stat-tile__hint">in the catalogue</span>
        </div>
        <div className="stat-tile">
          <span className="stat-tile__label">Available</span>
          <span className="stat-tile__value">
            {data?.available_books ?? 0}
          </span>
          <span className="stat-tile__hint">ready to borrow</span>
        </div>
        <div className="stat-tile">
          <span className="stat-tile__label">Currently borrowed</span>
          <span className="stat-tile__value">
            {data?.borrowed_books ?? 0}
          </span>
          <span className="stat-tile__hint">awaiting return</span>
        </div>
      </div>

      <div className="grid grid--cols-2 dashboard-section">
        <div className="stat-tile">
          <span className="stat-tile__label">Total borrowers</span>
          <span className="stat-tile__value">{data?.total_borrowers ?? 0}</span>
        </div>
        <div className="stat-tile">
          <span className="stat-tile__label">Active loans</span>
          <span className="stat-tile__value">{data?.active_loans ?? 0}</span>
        </div>
      </div>

      <section className="dashboard-section">
        <div className="row row--between mb-1">
          <h2 style={{ margin: 0 }}>Recent activity</h2>
          <Link to={ROUTES.TRANSACTIONS} className="btn btn--small">
            View all
          </Link>
        </div>
        {data?.recent_transactions?.length ? (
          <div className="grid grid--cards">
            {data.recent_transactions.map((t) => (
              <TransactionCard key={t.transaction_id} transaction={t} />
            ))}
          </div>
        ) : (
          <div className="empty-state">
            <h3>No recent activity</h3>
            <p>Borrow a book to see activity here.</p>
            <Link to={ROUTES.BORROW} className="btn btn--primary">
              Borrow a book
            </Link>
          </div>
        )}
      </section>
    </section>
  );
}
