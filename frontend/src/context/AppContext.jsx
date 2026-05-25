/**
 * Application-wide context.
 *
 * Provides:
 *   - sidebar collapsed state (persists in localStorage)
 *   - toast/notification queue
 *
 * Keeping these in context means any component can trigger toasts or
 * toggle the sidebar without prop-drilling.
 */

import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";

const AppContext = createContext(null);
const STORAGE_KEY = "lms.sidebar.collapsed";

export function AppProvider({ children }) {
  const [collapsed, setCollapsed] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_KEY) || "false");
    } catch {
      return false;
    }
  });
  const [toasts, setToasts] = useState([]);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(collapsed));
    } catch {
      /* ignore */
    }
  }, [collapsed]);

  const pushToast = useCallback((toast) => {
    const id = Date.now() + Math.random();
    const entry = { id, kind: "info", duration: 4000, ...toast };
    setToasts((curr) => [...curr, entry]);
    if (entry.duration > 0) {
      setTimeout(() => {
        setToasts((curr) => curr.filter((t) => t.id !== id));
      }, entry.duration);
    }
    return id;
  }, []);

  const dismissToast = useCallback((id) => {
    setToasts((curr) => curr.filter((t) => t.id !== id));
  }, []);

  const value = useMemo(
    () => ({
      collapsed,
      toggleSidebar: () => setCollapsed((c) => !c),
      setCollapsed,
      toasts,
      pushToast,
      dismissToast,
      notify: {
        success: (message) => pushToast({ kind: "success", message }),
        error: (message) => pushToast({ kind: "danger", message }),
        info: (message) => pushToast({ kind: "info", message }),
      },
    }),
    [collapsed, toasts, pushToast, dismissToast]
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) {
    throw new Error("useApp must be used within <AppProvider>");
  }
  return ctx;
}
