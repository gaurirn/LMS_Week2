/** Custom hooks for analytics data. */

import { useCallback, useEffect, useState } from "react";
import analyticsService from "../services/analyticsService";

function useAsyncAnalytics(fetcher) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await fetcher();
      setData(result);
    } catch (err) {
      setError(err?.message || "Failed to load analytics data.");
    } finally {
      setLoading(false);
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => { load(); }, [load]);

  return { data, loading, error, reload: load };
}

export function useAnalyticsSummary() {
  return useAsyncAnalytics(() => analyticsService.getSummary());
}

export function useMostBorrowed(limit = 10) {
  return useAsyncAnalytics(() => analyticsService.getMostBorrowed(limit));
}

export function useCategoryStats() {
  return useAsyncAnalytics(() => analyticsService.getCategoryStats());
}

export function useMonthlyTrends(months = 12) {
  return useAsyncAnalytics(() => analyticsService.getMonthlyTrends(months));
}

export function useOverdue() {
  return useAsyncAnalytics(() => analyticsService.getOverdue());
}

export function useEtlHistory() {
  return useAsyncAnalytics(() => analyticsService.getEtlHistory());
}
