type AcceptedMode = "route" | "keep";
type Classification =
  | { kind: "stale" | "ordinary"; finishPending: false }
  | { kind: AcceptedMode; finishPending: boolean };

/**
 * One persistent decision record per maintained keyed Dialog owner.
 * This record is deliberately separate from any pending focus request: the
 * request can already be consumed before the old primitive emits close-auto-
 * focus. Keep the accepted decision for the exact occurrence even after that
 * callback, so a repeated callback cannot fall through to ordinary focus.
 * The caller must supply its authoritative current occurrence check.
 */
export function createAcceptedDialogCloseDecision() {
  let accepted: { id: number; mode: AcceptedMode } | null = null;
  function record(id: number, mode: AcceptedMode, current: boolean): boolean {
    if (!current || !Number.isSafeInteger(id) || id <= 0 ||
        (mode !== "route" && mode !== "keep")) return false;
    if (accepted && id < accepted.id) return false;
    if (accepted?.id === id) return accepted.mode === mode;
    accepted = { id, mode };
    return true;
  }
  function classify(id: number, current: boolean, pendingOwnerId?: number | null): Classification {
    if (!current || !Number.isSafeInteger(id) || id <= 0 ||
        (accepted && id < accepted.id)) return { kind: "stale", finishPending: false };
    if (accepted?.id !== id) return { kind: "ordinary", finishPending: false };
    return { kind: accepted.mode, finishPending: pendingOwnerId === id };
  }
  return { record, classify };
}
