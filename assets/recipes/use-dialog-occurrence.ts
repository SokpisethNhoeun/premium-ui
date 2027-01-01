import { useCallback, useRef, useState } from "react";

export type DialogOccurrence<T> = Readonly<{
  id: number;
  payload: T | null;
}>;

/**
 * One immutable request identity for a maintained controlled Dialog root.
 * Render the actual Dialog with key={occurrence.id}, and capture that exact id
 * in close, confirm and close-autofocus callbacks. This does not manage the
 * primitive's actual Content/Overlay pointer, focus, or exit lifecycle.
 */
export function useDialogOccurrence<T>() {
  const next = useRef(0);
  const current = useRef<DialogOccurrence<T>>({ id: 0, payload: null });
  const [occurrence, render] = useState(current.current);

  const begin = useCallback((payload: T) => {
    const value: DialogOccurrence<T> = { id: ++next.current, payload };
    current.current = value;
    render(value);
    return value.id;
  }, []);

  // A retired callback may never clear a newer request.
  const close = useCallback((id: number) => {
    if (current.current.id !== id || current.current.payload === null) return false;
    const value: DialogOccurrence<T> = { id, payload: null };
    current.current = value;
    render(value);
    return true;
  }, []);

  // Focus restoration may belong to the currently closed occurrence.
  const isCurrent = useCallback((id: number) => current.current.id === id, []);

  // Read the authoritative payload only if this specific occurrence is open.
  // Use this at confirm time, before navigating or mutating.
  const readOpen = useCallback((id: number): T | null => {
    return current.current.id === id ? current.current.payload : null;
  }, []);

  return { occurrence, begin, close, isCurrent, readOpen };
}
