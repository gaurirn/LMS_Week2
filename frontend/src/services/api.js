/**
 * Centralised Axios instance.
 *
 * Every service module imports this, so we configure base URL,
 * timeouts and interceptors exactly once. Responses are unwrapped
 * to `data.data` (the API envelope payload) and errors are
 * normalised into `{ message, status, fieldErrors, raw }`.
 */

import axios from "axios";
import { API_BASE_URL } from "../utils/constants";

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

// ---- Response interceptors -------------------------------------------
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error?.response?.status ?? 0;
    const payload = error?.response?.data ?? {};
    return Promise.reject({
      message:
        payload?.message ||
        error?.message ||
        "Unexpected error. Please try again.",
      status,
      fieldErrors: payload?.data?.errors ?? [],
      raw: payload,
    });
  }
);

// ---- Unwrap helper ---------------------------------------------------
export function unwrap(response) {
  const payload = response?.data ?? {};
  return payload.data ?? null;
}

export default api;
