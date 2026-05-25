/**
 * Sidebar navigation. Hides labels when collapsed.
 */
import { NavLink } from "react-router-dom";
import { ROUTES } from "../utils/constants";

const LINKS = [
  { to: ROUTES.DASHBOARD, label: "Dashboard", icon: "▦", end: true },
  { to: ROUTES.BOOKS, label: "Books", icon: "📚" },
  { to: ROUTES.BORROWERS, label: "Borrowers", icon: "👥" },
  { to: ROUTES.TRANSACTIONS, label: "Transactions", icon: "🔁" },
  { to: ROUTES.BORROW, label: "Borrow a book", icon: "→" },
  { to: ROUTES.RETURN, label: "Return a book", icon: "↩" },
  { to: ROUTES.SEARCH, label: "Search", icon: "🔍" },
  { to: ROUTES.ANALYTICS, label: "Analytics", icon: "📊" },
];

export default function Sidebar() {
  return (
    <aside className="sidebar" aria-label="Sidebar navigation">
      <nav>
        {LINKS.map((link) => (
          <NavLink
            key={link.to}
            to={link.to}
            end={link.end}
            className={({ isActive }) =>
              `sidebar__link${isActive ? " is-active" : ""}`
            }
            title={link.label}
          >
            <span className="sidebar__icon" aria-hidden="true">
              {link.icon}
            </span>
            <span className="sidebar__label">{link.label}</span>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}
