/** Pure occurrence transition: ordinary close keeps the same owner for exit;
 * a genuine new open gets a new key so React Aria's old retained popover
 * cannot be re-used with a stranded active element. Duplicate callback
 * notifications do not churn the key. Only key the actual nested Popover,
 * not its external trigger, controlled value, or outer dialog.
 */
export type NestedPopoverOccurrence = Readonly<{ generation: number; open: boolean }>;
export const initialNestedPopoverOccurrence: NestedPopoverOccurrence = { generation: 0, open: false };
export function advanceNestedPopoverOccurrence(
  previous: NestedPopoverOccurrence,
  nextOpen: boolean,
): NestedPopoverOccurrence {
  if (previous.open === nextOpen) return previous;
  return { generation: previous.generation + (nextOpen ? 1 : 0), open: nextOpen };
}
