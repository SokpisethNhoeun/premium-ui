import { useLayoutEffect } from "react";

/**
 * HeroUI 3.2.9: after a genuine activation of an actual month navigation
 * button, never retain a prior month's local grid scroll below its sticky header.
 * No effect on grid keyboard navigation, ordinary dates, opening or document scroll.
 * The actual popup/heading must live under the supplied current portal owner.
 */
export function useRangeMonthReveal(portal: HTMLElement | null, open: boolean) {
  useLayoutEffect(() => {
    if (!open || !portal) return;
    let pending: { popup: HTMLElement; heading: string } | null = null;
    const headingOf = (popup: HTMLElement) =>
      popup.querySelector(".range-calendar__heading")?.textContent?.trim();
    function arm(event: Event) {
      if (!event.isTrusted) return;
      pending = null;
      if (event.type === "keydown" && !["Enter", " "].includes((event as KeyboardEvent).key)) return;
      const el = event.target instanceof Element ? event.target : null;
      const button = el?.closest<HTMLElement>(".range-calendar__nav-button");
      const popup = button?.closest<HTMLElement>(".date-range-picker__popover");
      if (!button || !popup || !portal?.contains(popup) || button.matches(":disabled,[aria-disabled=true],[data-disabled=true]")) return;
      const heading = headingOf(popup);
      if (heading) pending = { popup, heading };
    }
    function inspect() {
      if (!pending) return;
      if (!pending.popup.isConnected || !portal?.contains(pending.popup)) {
        pending = null;
        return;
      }
      const heading = headingOf(pending.popup);
      if (heading && heading !== pending.heading) {
        pending.popup.scrollTop = 0;
        pending = null;
      }
    }
    const observer = new MutationObserver(inspect);
    observer.observe(portal, { subtree: true, childList: true, characterData: true });
    portal.addEventListener("pointerdown", arm, true);
    portal.addEventListener("keydown", arm, true);
    return () => {
      observer.disconnect();
      portal.removeEventListener("pointerdown", arm, true);
      portal.removeEventListener("keydown", arm, true);
      pending = null;
    };
  }, [portal, open]);
}
