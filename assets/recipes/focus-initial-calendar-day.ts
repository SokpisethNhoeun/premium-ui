/** Use within the actual current modal's synchronous open-autofocus event.
 * The caller resolves the intended enabled day from the real calendar value/
 * focus state (selected day, focused range endpoint, or today's valid date).
 * This helper does not select dates, infer a day from a text label, or schedule
 * another focus request. Prevent the primitive default ONLY if it returns true.
 */
export function focusInitialCalendarDay({
  current, owner, target,
}: {
  current: boolean;
  owner: HTMLElement | null;
  target: HTMLElement | null;
}): boolean {
  if (!current || !owner?.isConnected || !target?.isConnected ||
      !owner.contains(target) || !target.getClientRects().length ||
      target.matches(':disabled,[aria-disabled="true"],[data-disabled="true"],[data-unavailable="true"]') ||
      target.closest('[hidden],[inert],[aria-hidden="true"]')) return false;
  // Natural browser focus can reveal the day in its real local scroll owner.
  // Acceptance must still measure the background and effective local clip.
  target.focus();
  return owner.ownerDocument.activeElement === target;
}
