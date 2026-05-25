/** Centralised route table. */

import { Route, Routes } from "react-router-dom";
import AddBook from "../pages/AddBook";
import AddBorrower from "../pages/AddBorrower";
import AnalyticsPage from "../pages/AnalyticsPage";
import BooksPage from "../pages/BooksPage";
import BorrowBook from "../pages/BorrowBook";
import BorrowersPage from "../pages/BorrowersPage";
import Dashboard from "../pages/Dashboard";
import EditBook from "../pages/EditBook";
import NotFound from "../pages/NotFound";
import ReturnBook from "../pages/ReturnBook";
import SearchPage from "../pages/SearchPage";
import TransactionsPage from "../pages/TransactionsPage";
import { ROUTES } from "../utils/constants";

export default function AppRoutes() {
  return (
    <Routes>
      <Route path={ROUTES.DASHBOARD} element={<Dashboard />} />
      <Route path={ROUTES.BOOKS} element={<BooksPage />} />
      <Route path={ROUTES.ADD_BOOK} element={<AddBook />} />
      <Route path="/books/:id/edit" element={<EditBook />} />
      <Route path={ROUTES.BORROWERS} element={<BorrowersPage />} />
      <Route path={ROUTES.ADD_BORROWER} element={<AddBorrower />} />
      <Route path={ROUTES.TRANSACTIONS} element={<TransactionsPage />} />
      <Route path={ROUTES.BORROW} element={<BorrowBook />} />
      <Route path={ROUTES.RETURN} element={<ReturnBook />} />
      <Route path={ROUTES.SEARCH} element={<SearchPage />} />
      <Route path={ROUTES.ANALYTICS} element={<AnalyticsPage />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  );
}
