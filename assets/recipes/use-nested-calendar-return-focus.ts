"use client";
import { useLayoutEffect, useRef } from "react";

type Inputs = {
  outerOpen: boolean;
  innerOpen: boolean;
  portal: HTMLElement | null;
  trigger: { current: HTMLButtonElement | null };
};

/** HeroUI 3.2.x calendar inside actual Radix dialog.
 * Pair with ownsNestedCalendarEscape in the real DialogContent handler.
 * Call markInnerEscape only on the accepted current open inner Escape.
 * Call invalidate on actual new root or inner occurrence; do not call on
 * automatic close after selection or on ordinary outer Escape.
 */
export function useNestedCalendarReturnFocus({ outerOpen, innerOpen, portal, trigger }: Inputs) {
  const generation = useRef(0);
  const pending = useRef<number | null>(null);
  function invalidate() { pending.current = null; generation.current++; }
  function markInnerEscape() { pending.current = ++generation.current; }

  useLayoutEffect(() => {
    if (!outerOpen || innerOpen || pending.current === null || !portal) return;
    const observed = pending.current, doc = portal.ownerDocument;
    const dialogOwner = portal.closest<HTMLElement>('[role="dialog"]');
    const originalTrigger = trigger.current;
    if (!dialogOwner?.isConnected || !originalTrigger?.isConnected ||
        originalTrigger.closest('[role="dialog"]') !== dialogOwner) return;
    let raf = 0;
    const cleanup = () => {
      cancelAnimationFrame(raf);
      doc.removeEventListener("pointerdown", newer, true);
      doc.removeEventListener("keydown", newer, true);
    };
    const newer = (event: Event) => {
      if (!event.isTrusted) return;
      pending.current = null;
      cleanup();
    };
    const check = () => {
      if (pending.current !== observed || generation.current !== observed || !portal.isConnected || !dialogOwner.isConnected || portal.closest('[role="dialog"]') !== dialogOwner) {
        cleanup();
        return;
      }
      if (portal.querySelector(".date-range-picker__popover")) {
        raf = requestAnimationFrame(check);
        return;
      }
      const target = trigger.current, active = doc.activeElement;
      // A parent FocusScope may legitimately return to its container; it is
      // never a substitute for the exact trigger that opened this calendar.
      if (target === originalTrigger && target.isConnected && target.closest('[role="dialog"]') === dialogOwner &&
          (active === doc.body || active === portal || active === target ||
           active === dialogOwner || !active?.isConnected)) {
        target.focus({ preventScroll: true });
      }
      pending.current = null;
      cleanup();
    };
    doc.addEventListener("pointerdown", newer, true);
    doc.addEventListener("keydown", newer, true);
    raf = requestAnimationFrame(check);
    return cleanup;
  }, [outerOpen, innerOpen, portal, trigger]);

  return { invalidate, markInnerEscape };
}
