/**
 * Frontend constants.
 *
 * Mirrors backend `constants.py`. Centralising prevents magic strings
 * from leaking into components.
 */

export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "/api/v1";

export const AVAILABILITY = {
  AVAILABLE: "available",
  BORROWED: "borrowed",
};

export const AVAILABILITY_LABELS = {
  available: "Available",
  borrowed: "Borrowed",
};

export const ROUTES = {
  DASHBOARD: "/",
  BOOKS: "/books",
  ADD_BOOK: "/books/new",
  EDIT_BOOK: (id) => `/books/${id}/edit`,
  BORROWERS: "/borrowers",
  ADD_BORROWER: "/borrowers/new",
  TRANSACTIONS: "/transactions",
  BORROW: "/borrow",
  RETURN: "/return",
  SEARCH: "/search",
  ANALYTICS: "/analytics",
};

export const FIELD_LIMITS = {
  titleMax: 200,
  authorMax: 150,
  categoryMax: 100,
  isbnMin: 10,
  isbnMax: 20,
  borrowerNameMin: 2,
  borrowerNameMax: 120,
  phoneMin: 7,
  phoneMax: 25,
};

export const DEFAULT_PAGE_SIZE = 20;
