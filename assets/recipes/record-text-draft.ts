/** Original optional controlled text-editor projection. The server or local
 * contract remains authoritative; this helper never writes, guesses loading
 * success, changes a revision or resolves an actual conflicting edit. */
export type ConfirmedText = { id: string; revision: string | number; note: string };
export type TextDraft = { recordId: string; baseRevision: string | number; value: string };
export function readRecordText(
  loaded: boolean, confirmed: ConfirmedText | null | undefined, draft: TextDraft | null,
): { ready: boolean; value: string; ownsDraft: boolean } {
  if (!loaded || !confirmed) return { ready: false, value: "", ownsDraft: false };
  const ownsDraft = draft?.recordId === confirmed.id;
  return { ready: true, value: ownsDraft ? draft.value : confirmed.note, ownsDraft };
}
export function planRecordTextSave(
  loaded: boolean, confirmed: ConfirmedText | null | undefined,
  draft: TextDraft | null, normalize: (value: string) => string,
): { kind: "blocked" | "noop" | "conflict" } | { kind: "change"; value: string; baseRevision: string | number } {
  if (!loaded || !confirmed) return { kind: "blocked" };
  if (!draft || draft.recordId !== confirmed.id) return { kind: "noop" };
  const value = normalize(draft.value);
  if (value === normalize(confirmed.note)) return { kind: "noop" };
  if (draft.baseRevision !== confirmed.revision) return { kind: "conflict" };
  return { kind: "change", value, baseRevision: confirmed.revision };
}
