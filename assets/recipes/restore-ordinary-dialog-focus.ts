/**
 * Ordinary close only, from the actual primitive's close-auto-focus callback.
 * The caller must fence the occurrence and any newer owner, and deliberately
 * choose the logical fallback from the unchanged workflow (not a new route).
 */
export function restoreOrdinaryDialogFocus({
  current, invoker, fallback,
}: {
  current: boolean;
  invoker: HTMLElement | null;
  fallback: HTMLElement | null;
}): boolean {
  if (!current) return false;
  const doc = invoker?.ownerDocument ?? fallback?.ownerDocument;
  if (!doc) return false;
  const active = doc.activeElement;
  if (active && active.isConnected && active !== doc.body && active !== invoker) {
    return false; // A new deliberate foreground target owns focus.
  }
  const target = invoker?.isConnected ? invoker : fallback;
  if (!target || !target.isConnected || target.ownerDocument !== doc ||
      target.matches(":disabled,[aria-disabled=true]") ||
      target.closest("[inert],[hidden]") ||
      !target.getClientRects().length) return false;
  target.focus({ preventScroll: true });
  return doc.activeElement === target;
}

/**
 * Optional event-bound microtask for a measured nested maintained modal
 * whose installed focus scope resumes its parent after dispatching the actual
 * close-autofocus callback. Call only from that callback, after preventing
 * the obsolete default. Capture original owner/target and accepted-versus-
 * ordinary intent in the caller; recheck the exact current occurrence.
 * No arbitrary timer or repeat focus request.
 */
export function deferOrdinaryDialogFocus({
  isCurrent, invoker, fallback,
}: {
  isCurrent: () => boolean;
  invoker: HTMLElement | null;
  fallback: HTMLElement | null;
}): Promise<boolean> {
  if (!isCurrent()) return Promise.resolve(false);
  return Promise.resolve().then(() => restoreOrdinaryDialogFocus({
    current: isCurrent(), invoker, fallback,
  }));
}
