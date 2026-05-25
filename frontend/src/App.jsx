/**
 * Top-level layout: navbar, collapsible sidebar, routed page content,
 * toast container.
 */

import Navbar from "./components/Navbar";
import Sidebar from "./components/Sidebar";
import ToastContainer from "./components/ToastContainer";
import AppRoutes from "./routes/AppRoutes";
import { useApp } from "./context/AppContext";

export default function App() {
  const { collapsed } = useApp();
  return (
    <div className={`app-shell${collapsed ? " is-collapsed" : ""}`}>
      <Navbar />
      <div className="app-body">
        <Sidebar />
        <main className="app-main" role="main">
          <div className="container">
            <AppRoutes />
          </div>
        </main>
      </div>
      <footer className="app-footer">
        © {new Date().getFullYear()} Library Management System — Capstone Project
      </footer>
      <ToastContainer />
    </div>
  );
}
