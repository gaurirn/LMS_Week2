/** Book API service layer. */

import api, { unwrap } from "./api";

const bookService = {
  async list({ page = 1, pageSize = 20, availability } = {}) {
    const params = { page, page_size: pageSize };
    if (availability) params.availability = availability;
    return unwrap(await api.get("/books", { params }));
  },

  async getById(id) {
    return unwrap(await api.get(`/books/${id}`));
  },

  async create(payload) {
    return unwrap(await api.post("/books", payload));
  },

  async update(id, payload) {
    return unwrap(await api.put(`/books/${id}`, payload));
  },

  async remove(id) {
    return unwrap(await api.delete(`/books/${id}`));
  },

  async search({ keyword, title, author, category, page = 1, pageSize = 20 } = {}) {
    const params = { page, page_size: pageSize };
    if (keyword) params.keyword = keyword;
    if (title) params.title = title;
    if (author) params.author = author;
    if (category) params.category = category;
    return unwrap(await api.get("/search", { params }));
  },
};

export default bookService;
