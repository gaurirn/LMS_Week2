/** Borrower API service layer. */

import api, { unwrap } from "./api";

const borrowerService = {
  async list({ page = 1, pageSize = 20, keyword } = {}) {
    const params = { page, page_size: pageSize };
    if (keyword) params.keyword = keyword;
    return unwrap(await api.get("/borrowers", { params }));
  },

  async getById(id) {
    return unwrap(await api.get(`/borrowers/${id}`));
  },

  async create(payload) {
    return unwrap(await api.post("/borrowers", payload));
  },

  async update(id, payload) {
    return unwrap(await api.put(`/borrowers/${id}`, payload));
  },

  async remove(id) {
    return unwrap(await api.delete(`/borrowers/${id}`));
  },
};

export default borrowerService;
