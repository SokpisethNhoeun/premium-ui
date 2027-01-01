/**
 * Pure scoped JSON business-record delta (not a database transaction).
 *
 * Pass the COMPLETE business projection of ONE record, not its event log,
 * token registry, version counters or whole application state. Those are
 * authority metadata maintained by the caller. Every changed field is captured.
 * The caller must validate the current record ID, active single-use token,
 * dependency/conflict rules and permissions atomically with accepting an inverse.
 */
export type JsonValue = null | boolean | number | string | JsonValue[] | { [key: string]: JsonValue };
export type BusinessRecord = Record<string, JsonValue>;
export type FieldChange = Readonly<{ field: string; before: JsonValue; accepted: JsonValue }>;
export type RecordDelta = readonly FieldChange[];

const safeField = (key: string) => key.length > 0 && !["__proto__", "prototype", "constructor"].includes(key);
const own = (value: object, key: string) => Object.prototype.hasOwnProperty.call(value, key);
function plainRecord(value: unknown): value is BusinessRecord {
  if (value === null || typeof value !== "object" || Array.isArray(value)) return false;
  const proto = Object.getPrototypeOf(value);
  return proto === Object.prototype || proto === null;
}
function json(value: unknown, ancestors = new Set<object>()): value is JsonValue {
  if (value === null || typeof value === "boolean" || typeof value === "string") return true;
  if (typeof value === "number") return Number.isFinite(value);
  if (typeof value !== "object" || ancestors.has(value)) return false;
  if (!Array.isArray(value) && !plainRecord(value)) return false;
  ancestors.add(value);
  const valid = Array.isArray(value)
    ? Array.from({ length: value.length }, (_, i) => i).every(i => own(value, String(i)) && json(value[i], ancestors))
    : Object.keys(value).every(k => json((value as BusinessRecord)[k], ancestors));
  ancestors.delete(value);
  return valid;
}
function equal(a: JsonValue, b: JsonValue): boolean {
  if (a === b) return true;
  if (Array.isArray(a)) return Array.isArray(b) && a.length === b.length && a.every((v, i) => equal(v, b[i]));
  if (plainRecord(a) && plainRecord(b)) {
    const keys = Object.keys(a);
    return keys.length === Object.keys(b).length && keys.every(k => own(b, k) && equal(a[k], b[k]));
  }
  return false;
}

/** Reject schema-changing updates; explicitly normalize optional-field presence
 * in the authoritative projection rather than silently mixing missing and null. */
export function captureRecordDelta(before: BusinessRecord, accepted: BusinessRecord): RecordDelta {
  if (!plainRecord(before) || !plainRecord(accepted) || !json(before) || !json(accepted))
    throw new TypeError("Complete finite JSON record projections are required");
  const keys = Object.keys(before);
  if (!keys.length || keys.length !== Object.keys(accepted).length || keys.some(k => !safeField(k) || !own(accepted, k)))
    throw new TypeError("Record projection schema must stay constant");
  return keys.filter(k => !equal(before[k], accepted[k])).map(field => ({
    field, before: structuredClone(before[field]), accepted: structuredClone(accepted[field]),
  }));
}

/** Return only the inverse patch, or null on any stale/invalid field.
 * Never overwrite unmodified later fields. A zero-change receipt is invalid.
 * Does not consume the token or authorize a database write. */
export function inverseRecordPatch(current: BusinessRecord, delta: RecordDelta): BusinessRecord | null {
  if (!plainRecord(current) || !json(current) || !Array.isArray(delta) || !delta.length) return null;
  const seen = new Set<string>();
  for (const change of delta) {
    if (!plainRecord(change) || typeof change.field !== "string" || !safeField(change.field) ||
        !own(current, change.field) || seen.has(change.field) ||
        !json(change.before) || !json(change.accepted) || equal(change.before, change.accepted) ||
        !equal(current[change.field], change.accepted)) return null;
    seen.add(change.field);
  }
  return Object.fromEntries(delta.map(change => [change.field, structuredClone(change.before)]));
}

/**
 * Safer default when the caller replaces one complete authoritative record
 * (e.g. inside records.map). Returns the current complete typed projection
 * merged with the validated inverse patch, or null. Do not replace a whole
 * application store with this record. The caller still owns token consumption,
 * dependency checks and the atomic write. Use inverseRecordPatch only when
 * the write interface explicitly expects a partial patch.
 */
export function restoreWholeRecord<T extends BusinessRecord>(current: T, delta: RecordDelta): T | null {
  const patch = inverseRecordPatch(current, delta);
  return patch === null ? null : { ...current, ...patch };
}
