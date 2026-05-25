/** Custom hooks for Borrower resources. */

import borrowerService from "../services/borrowerService";
import useAsyncData from "./useAsyncData";

export function useBorrowers({ page = 1, pageSize = 20, keyword = "" } = {}) {
  return useAsyncData(
    () => borrowerService.list({ page, pageSize, keyword }),
    [page, pageSize, keyword]
  );
}

export function useBorrower(id) {
  return useAsyncData(
    () => (id ? borrowerService.getById(id) : Promise.resolve(null)),
    [id]
  );
}
