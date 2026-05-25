/** Renders toasts from AppContext. */

import { useApp } from "../context/AppContext";

export default function ToastContainer() {
  const { toasts, dismissToast } = useApp();
  if (!toasts.length) return null;
  return (
    <div className="toast-container" aria-live="polite" aria-atomic="true">
      {toasts.map((t) => (
        <div key={t.id} className={`toast toast--${t.kind}`} role="status">
          <span>{t.message}</span>
          <button
            type="button"
            className="btn btn--ghost btn--small"
            style={{ marginLeft: "auto" }}
            onClick={() => dismissToast(t.id)}
            aria-label="Dismiss"
          >
            ×
          </button>
        </div>
      ))}
    </div>
  );
}
