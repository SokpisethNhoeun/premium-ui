"use client";

import { useEffect, useRef, type RefObject } from "react";

/**
 * One instance for a stable, actual Sileo 0.1.6 Toaster host.
 * Each receipt must carry a data-recovery-token marker inside its owner.
 * Resolver may return an explicit eligible exact control plus a same-context
 * fallback. Do not discard a valid exact target merely because its own older
 * receipt still paints above it. The helper waits for actual owner changes.
 * Legacy HTMLElement/null callers retain their behavior. No authority writes.
 * Verify the installed owner's actual state/focus and unobscured target.
 */
export type ReceiptFocusPlan = { exact: HTMLElement | null; fallback: HTMLElement | null };

export function useReceiptFocusHandoff(
  hostRef: RefObject<HTMLElement | null>,
  resolveFocus: (token: string) => HTMLElement | ReceiptFocusPlan | null,
) {
  const resolver = useRef(resolveFocus);
  resolver.current = resolveFocus;

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    let tracked: { button: HTMLElement; token: string; receipt: Element | null } | null = null;
    let frame = 0;

    const onFocus = (event: FocusEvent) => {
      const element = event.target;
      if (!(element instanceof HTMLElement)) return;
      const action = element.closest<HTMLElement>("[data-sileo-button]");
      if (action && host.contains(action)) {
        const marker = action.closest("[data-sileo-toast]")?.querySelector("[data-recovery-token]");
        const token = marker?.getAttribute("data-recovery-token");
        tracked = token ? { button: action, token, receipt: action.closest("[data-sileo-toast]") } : null;
      } else if (element !== document.body && element !== document.documentElement) {
        tracked = null;
        cancelAnimationFrame(frame);
        frame = 0;
      }
    };

    const observer = new MutationObserver(() => {
      const owner = tracked;
      if (!owner || frame) return;
      const root = owner.button.closest("[data-sileo-toast]");
      const content = owner.button.closest("[data-sileo-content]");
      if (
        owner.button.isConnected && root && content &&
        root.getAttribute("data-expanded") !== "false" &&
        root.getAttribute("data-exiting") !== "true" &&
        content.getAttribute("data-visible") !== "false"
      ) return;

      frame = requestAnimationFrame(() => {
        frame = 0;
        if (tracked !== owner) return;
        const focus = document.activeElement;
        if (focus !== owner.button && focus !== document.body && focus !== document.documentElement) {
          tracked = null;
          return;
        }
        const plan = resolver.current(owner.token);
        // Compatibility: older callers return a checked HTMLElement/null.
        // Structured callers distinguish eligible exact recovery from fallback.
        let destination: HTMLElement | null = null;
        if (plan instanceof HTMLElement || plan === null) {
          destination = plan;
        } else {
          const exact = plan.exact;
          if (exact?.isConnected && exact.getClientRects().length &&
              !exact.matches(":disabled,[aria-disabled=true]") &&
              getComputedStyle(exact).visibility !== "hidden") {
            const rect = exact.getBoundingClientRect();
            const hit = document.elementFromPoint(rect.x + rect.width / 2, rect.y + rect.height / 2);
            const visible = rect.left >= 0 && rect.top >= 0 &&
              rect.right <= innerWidth && rect.bottom <= innerHeight && exact.contains(hit);
            // A collapsing/exiting receipt may temporarily cover its own
            // valid durable action. Do not consume the intent by focusing H1.
            // Observer will run again as that actual receipt changes/removes.
            if (!visible && owner.receipt?.isConnected) return;
            destination = exact;
          } else {
            destination = plan.fallback;
          }
        }
        if (destination?.isConnected) {
          tracked = null;
          destination.focus();
        }
      });
    });
    document.addEventListener("focusin", onFocus);
    observer.observe(host, { childList: true, attributes: true, subtree: true });
    return () => {
      observer.disconnect();
      document.removeEventListener("focusin", onFocus);
      cancelAnimationFrame(frame);
    };
  }, [hostRef]);
}
