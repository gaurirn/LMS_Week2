/** Custom hooks for Book resources. */

import bookService from "../services/bookService";
import useAsyncData from "./useAsyncData";

export function useBooks({ page = 1, pageSize = 20, availability } = {}) {
  return useAsyncData(
    () => bookService.list({ page, pageSize, availability }),
    [page, pageSize, availability]
  );
}

export function useBook(id) {
  return useAsyncData(
    () => (id ? bookService.getById(id) : Promise.resolve(null)),
    [id]
  );
}

export function useBookSearch({
  keyword = "",
  title = "",
  author = "",
  category = "",
  page = 1,
  pageSize = 20,
} = {}) {
  return useAsyncData(
    () =>
      bookService.search({ keyword, title, author, category, page, pageSize }),
    [keyword, title, author, category, page, pageSize]
  );
}
