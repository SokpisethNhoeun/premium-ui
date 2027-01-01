"use client";
import { useLayoutEffect } from "react";

type Inputs = {
  request: number | null;
  status: { current: HTMLElement | null };
  scrollport: { current: HTMLElement | null };
  actionRow: { current: HTMLElement | null };
  clearance?: number;
};

/** Opt in only for a live, locally accepted/rejected action outcome.
 * Give the actual action row and its nearby accessible status a measured
 * common scrollport; don't auto-scroll every unrelated global toast.
 */
export function useOwnedStatusReveal({ request, status, scrollport, actionRow, clearance = 8 }: Inputs) {
  useLayoutEffect(() => {
    const n = status.current, port = scrollport.current, row = actionRow.current;
    if (request === null || !n?.isConnected || !row?.isConnected ||
        !port?.contains(n) || !port.contains(row)) return;
    const active = n.ownerDocument.activeElement;
    // A genuinely newer connected focus outside the source action owns view.
    if (active?.isConnected && active !== n.ownerDocument.body && !row.contains(active)) return;
    const feedback = n.getBoundingClientRect(), clip = port.getBoundingClientRect();
    const actions = row.getBoundingClientRect();
    const groupTop = Math.min(actions.top, feedback.top);
    const groupBottom = Math.max(actions.bottom, feedback.bottom);
    if (groupBottom - groupTop > clip.height - 2 * clearance) return;
    if (groupBottom > clip.bottom - clearance) {
      port.scrollBy({ top: groupBottom - clip.bottom + clearance, behavior: "instant" });
    } else if (groupTop < clip.top + clearance) {
      port.scrollBy({ top: groupTop - clip.top - clearance, behavior: "instant" });
    }
  }, [request, status, scrollport, actionRow, clearance]);
}
