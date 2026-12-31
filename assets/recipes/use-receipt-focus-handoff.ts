"use client";

import { useEffect, useRef, type RefObject } from "react";

/**
 * One instance for a stable, actual Sileo 0.1.6 Toaster host.
 * Each receipt must carry a data-recovery-token marker inside its owner.
 * Resolver must return a currently eligible, visible exact recovery control,
 * or the appropriate same-context fallback; it must never mutate authority.
 * Verify the installed owner's actual state/focus and unobscured target.
 */
export function useReceiptFocusHandoff(
  hostRef: RefObject<HTMLElement | null>,
  resolveFocus: (token: string) => HTMLElement | null,
) {
  const resolver = useRef(resolveFocus);
  resolver.current = resolveFocus;

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    let tracked: { button: HTMLElement; token: string } | null = null;
    let frame = 0;

    const onFocus = (event: FocusEvent) => {
      const element = event.target;
      if (!(element instanceof HTMLElement)) return;
      const action = element.closest<HTMLElement>("[data-sileo-button]");
      if (action && host.contains(action)) {
        const marker = action.closest("[data-sileo-toast]")?.querySelector("[data-recovery-token]");
        const token = marker?.getAttribute("data-recovery-token");
        tracked = token ? { button: action, token } : null;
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
        const destination = resolver.current(owner.token);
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
