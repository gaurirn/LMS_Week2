/** Custom hooks for Transactions and Dashboard. */

import transactionService from "../services/transactionService";
import useAsyncData from "./useAsyncData";

export function useTransactions({
  page = 1,
  pageSize = 20,
  activeOnly,
  bookId,
  borrowerId,
} = {}) {
  return useAsyncData(
    () =>
      transactionService.list({
        page,
        pageSize,
        activeOnly,
        bookId,
        borrowerId,
      }),
    [page, pageSize, activeOnly, bookId, borrowerId]
  );
}

export function useDashboard(recentLimit = 5) {
  return useAsyncData(
    () => transactionService.dashboardStats(recentLimit),
    [recentLimit]
  );
}
