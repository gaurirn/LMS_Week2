/**
 * Top navigation bar with sidebar toggle + brand + quick action.
 */
import { Link } from "react-router-dom";
import { useApp } from "../context/AppContext";
import { ROUTES } from "../utils/constants";

export default function Navbar() {
  const { toggleSidebar } = useApp();
  return (
    <header className="navbar">
      <button
        type="button"
        className="navbar__toggle"
        onClick={toggleSidebar}
        aria-label="Toggle sidebar"
        title="Toggle sidebar"
      >
        ☰
      </button>
      <Link to={ROUTES.DASHBOARD} className="navbar__brand">
        <span className="navbar__brand-mark">L</span>
        <span>Library Manager</span>
      </Link>
      <div className="navbar__spacer" />
      <Link to={ROUTES.SEARCH} className="btn btn--small">
        Search
      </Link>
      <Link to={ROUTES.BORROW} className="btn btn--small btn--primary">
        + Borrow
      </Link>
    </header>
  );
}
