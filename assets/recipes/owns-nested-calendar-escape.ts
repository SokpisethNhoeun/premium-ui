/** Version-scoped HeroUI v3 / actual React Aria in-dialog calendar.
 * Treat a still-retiring inner popup with stranded inner focus as the owner of
 * this Escape. Do not swallow an ordinary outer close after real retirement,
 * or a deliberate Escape when a connected outer control owns focus.
 * Call inside the current outer Dialog's actual onEscapeKeyDown handler.
 */
export function ownsNestedCalendarEscape({
  current, open, portal,
}: {
  current: boolean; open: boolean; portal: HTMLElement | null;
}): boolean {
  if (!current || !portal?.isConnected) return false;
  if (open) return true;
  const retiring=portal.querySelector('.date-range-picker__popover[data-exiting="true"]');
  if (!retiring?.isConnected) return false;
  const doc=portal.ownerDocument;
  const active=doc.activeElement;
  return retiring.contains(active) || active===doc.body || active===portal;
}
