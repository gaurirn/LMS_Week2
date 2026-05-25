/** Analytics API service layer. */

import api, { unwrap } from "./api";

const analyticsService = {
  async getSummary() {
    return unwrap(await api.get("/analytics/summary"));
  },

  async getMostBorrowed(limit = 10) {
    return unwrap(await api.get("/analytics/most-borrowed", { params: { limit } }));
  },

  async getCategoryStats() {
    return unwrap(await api.get("/analytics/category-stats"));
  },

  async getMonthlyTrends(months = 12) {
    return unwrap(await api.get("/analytics/monthly-trends", { params: { months } }));
  },

  async getOverdue() {
    return unwrap(await api.get("/analytics/overdue"));
  },

  async getEtlHistory(limit = 10) {
    return unwrap(await api.get("/analytics/etl-history", { params: { limit } }));
  },
};

export default analyticsService;
