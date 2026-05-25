/** Transaction / borrow / return / dashboard API service layer. */

import api, { unwrap } from "./api";

const transactionService = {
  async list({ page = 1, pageSize = 20, activeOnly, bookId, borrowerId } = {}) {
    const params = { page, page_size: pageSize };
    if (activeOnly != null) params.active_only = activeOnly;
    if (bookId) params.book_id = bookId;
    if (borrowerId) params.borrower_id = borrowerId;
    return unwrap(await api.get("/transactions", { params }));
  },

  async borrow({ bookId, borrowerId }) {
    return unwrap(
      await api.post("/borrow", {
        book_id: Number(bookId),
        borrower_id: Number(borrowerId),
      })
    );
  },

  async returnBook({ transactionId }) {
    return unwrap(
      await api.post("/return", { transaction_id: Number(transactionId) })
    );
  },

  async dashboardStats(recentLimit = 5) {
    return unwrap(
      await api.get("/dashboard/stats", { params: { recent_limit: recentLimit } })
    );
  },
};

export default transactionService;
