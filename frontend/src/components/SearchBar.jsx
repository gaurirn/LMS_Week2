/**
 * Debounced search input.
 */
import { useEffect, useState } from "react";

export default function SearchBar({
  value = "",
  onChange,
  placeholder = "Search...",
  delay = 300,
}) {
  const [internal, setInternal] = useState(value);

  useEffect(() => {
    setInternal(value);
  }, [value]);

  useEffect(() => {
    const handle = setTimeout(() => {
      if (internal !== value) onChange?.(internal);
    }, delay);
    return () => clearTimeout(handle);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [internal]);

  return (
    <div className="toolbar__search">
      <input
        type="search"
        className="form__control"
        placeholder={placeholder}
        value={internal}
        onChange={(e) => setInternal(e.target.value)}
        aria-label="Search"
      />
    </div>
  );
}
