/** Small local-fixture append-only journal helper.
 * The caller commits business authority and this journal atomically, only
 * after a real accepted state change. No-op and rejected attempts do not append.
 * A real API owns identity/version/idempotency/concurrency and persistence.
 */
export type JournalInput = Readonly<{
  kind: string;
  recordId: string;
  label: string;
  operationToken?: string;
}>;
export type JournalEvent = Readonly<JournalInput & { id: string; sequence: number }>;
export type Journal = Readonly<{
  streamId: string;
  nextSequence: number;
  events: readonly JournalEvent[];
}>;
const validCounter = (n: unknown): n is number =>
  typeof n === "number" && Number.isSafeInteger(n) && n > 0;
const nonempty = (s: unknown): s is string => typeof s === "string" && !!s.trim();

/** Allocate a new occurrence identity independently of the display label,
 * record ID, or shared operation token. Do not migrate/rewrite old event IDs.
 * A retained history can have gaps, but must remain ordered and unique;
 * the next counter must be persisted even when earlier events are archived.
 */
export function appendJournalEvent(journal: Journal, data: JournalInput): Journal {
  if (!nonempty(journal.streamId) || !/^[A-Za-z0-9][A-Za-z0-9_-]*$/.test(journal.streamId) ||
      !validCounter(journal.nextSequence) || journal.nextSequence >= Number.MAX_SAFE_INTEGER ||
      !Array.isArray(journal.events))
    throw new TypeError("Valid persistent journal namespace and counter required");
  if (!nonempty(data.kind) || !nonempty(data.recordId) || !nonempty(data.label) ||
      (data.operationToken !== undefined && !nonempty(data.operationToken)))
    throw new TypeError("Event kind, record and display label are required");
  let last = 0;
  for (const item of journal.events) {
    if (!validCounter(item.sequence) || item.sequence <= last ||
        item.id !== `${journal.streamId}:${item.sequence}` ||
        !nonempty(item.kind) || !nonempty(item.recordId) || !nonempty(item.label) ||
        (item.operationToken !== undefined && !nonempty(item.operationToken)))
      throw new TypeError("Existing journal identities must remain ordered and unique");
    last = item.sequence;
  }
  if (journal.nextSequence <= last) throw new TypeError("Journal counter would reuse an existing event identity");

  const sequence = journal.nextSequence;
  const event: JournalEvent = Object.freeze({
    id: `${journal.streamId}:${sequence}`, sequence,
    kind: data.kind, recordId: data.recordId, label: data.label,
    ...(data.operationToken === undefined ? {} : { operationToken: data.operationToken })
  });
  return { streamId: journal.streamId, nextSequence: sequence + 1, events: [...journal.events, event] };
}
