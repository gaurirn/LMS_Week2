/**
 * Generic data-fetching hook used by `useBooks`, `useBorrowers`, etc.
 * Tracks loading/error/data state and re-runs when dependencies change.
 */

import { useCallback, useEffect, useRef, useState } from "react";

export default function useAsyncData(loader, deps = []) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const mounted = useRef(true);

  const run = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const result = await loader();
      if (mounted.current) setData(result);
    } catch (err) {
      if (mounted.current) setError(err);
    } finally {
      if (mounted.current) setLoading(false);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);

  useEffect(() => {
    mounted.current = true;
    run();
    return () => {
      mounted.current = false;
    };
  }, [run]);

  return { data, loading, error, refetch: run };
}

export function useAsyncAction(action) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const execute = useCallback(
    async (...args) => {
      setLoading(true);
      setError(null);
      try {
        const result = await action(...args);
        return { ok: true, data: result };
      } catch (err) {
        setError(err);
        return { ok: false, error: err };
      } finally {
        setLoading(false);
      }
    },
    [action]
  );

  return { execute, loading, error, reset: () => setError(null) };
}
