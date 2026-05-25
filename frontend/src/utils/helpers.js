/** Misc frontend helpers. */

import { AVAILABILITY_LABELS } from "./constants";

export function formatDate(iso) {
  if (!iso) return "";
  try {
    return new Date(iso).toLocaleString(undefined, {
      dateStyle: "medium",
      timeStyle: "short",
    });
  } catch {
    return iso;
  }
}

export function availabilityLabel(value) {
  return AVAILABILITY_LABELS[value] || value;
}

export function truncate(text, max = 140) {
  if (!text) return "";
  return text.length > max ? `${text.slice(0, max - 3)}…` : text;
}

export function classNames(...parts) {
  return parts.filter(Boolean).join(" ");
}
