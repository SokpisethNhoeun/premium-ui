"use client";

import { useEffect, useRef, type RefObject } from "react";

/**
 * One instance for a stable, actual Sileo 0.1.6 Toaster host.
 * Each receipt must carry a data-recovery-token marker inside its owner.
 * Resolver may return an explicit eligible exact control plus a same-context
 * fallback. Do not discard a valid exact target merely because its own older
 * receipt still paints above it. The helper reveals a clipped eligible action once, then waits for actual owner changes only if still obstructed.
 * Legacy HTMLElement/null callers retain their behavior. No authority writes.
 * Verify the installed owner's actual state/focus and unobscured target.
 */
export type ReceiptFocusPlan = { exact: HTMLElement | null; fallback: HTMLElement | null; revealOwnedObstruction?: boolean };

export function useReceiptFocusHandoff(
  hostRef: RefObject<HTMLElement | null>,
  resolveFocus: (token: string) => HTMLElement | ReceiptFocusPlan | null,
) {
  const resolver = useRef(resolveFocus);
  resolver.current = resolveFocus;

  useEffect(() => {
    const host = hostRef.current;
    if (!host) return;
    let tracked: { button: HTMLElement; token: string; receipt: Element | null; revealed: boolean; occlusionRevealed: boolean } | null = null;
    let frame = 0;

    const onFocus = (event: FocusEvent) => {
      const element = event.target;
      if (!(element instanceof HTMLElement)) return;
      const action = element.closest<HTMLElement>("[data-sileo-button]");
      if (action && host.contains(action)) {
        const marker = action.closest("[data-sileo-toast]")?.querySelector("[data-recovery-token]");
        const token = marker?.getAttribute("data-recovery-token");
        tracked = token ? { button: action, token, receipt: action.closest("[data-sileo-toast]"), revealed: false, occlusionRevealed: false } : null;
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
            const measure = () => {
              const rect=exact.getBoundingClientRect();
              let left=0, top=0, right=innerWidth, bottom=innerHeight;
              for(let parent=exact.parentElement;parent&&parent!==document.body&&parent!==document.documentElement;parent=parent.parentElement){
                const style=getComputedStyle(parent), r=parent.getBoundingClientRect();
                const clip=(v:string)=>/^(auto|scroll|hidden|clip|overlay)$/.test(v);
                if(clip(style.overflowX)){left=Math.max(left,r.left+parent.clientLeft);right=Math.min(right,r.left+parent.clientLeft+parent.clientWidth)}
                if(clip(style.overflowY)){top=Math.max(top,r.top+parent.clientTop);bottom=Math.min(bottom,r.top+parent.clientTop+parent.clientHeight)}
              }
              const clipped=rect.left<left-.25||rect.top<top-.25||rect.right>right+.25||rect.bottom>bottom+.25;
              const hit=document.elementFromPoint(rect.x+rect.width/2,rect.y+rect.height/2);
              return {clipped,visible:!clipped&&exact.contains(hit),covered:!!hit&&!!owner.receipt?.contains(hit)};
            };
            let status=measure();
            // Natural Tab traversal can leave the exact eligible recovery outside
            // its own scrollport. Reveal once on owned expiry, not every frame.
            if(status.clipped&&!owner.revealed){
              owner.revealed=true;
              exact.scrollIntoView({block:"center",inline:"nearest",behavior:"instant"});
              if(tracked!==owner)return;
              const active=document.activeElement;
              if(active!==owner.button&&active!==document.body&&active!==document.documentElement){tracked=null;return;}
              status=measure();
            }
            // A fully in-clip exact target can still sit behind its own receipt.
            // At most once, reveal above that actual obstruction. No repeated
            // scroll loops; measure and recheck actual focus ownership afterward.
            if (plan.revealOwnedObstruction && !status.visible && status.covered && !owner.occlusionRevealed) {
              owner.occlusionRevealed = true;
              exact.scrollIntoView({block:"start",inline:"nearest",behavior:"instant"});
              if(tracked!==owner)return;
              const active=document.activeElement;
              if(active!==owner.button&&active!==document.body&&active!==document.documentElement){tracked=null;return;}
              status=measure();
            }
            // Only after the scoped reveal do we distinguish actually obstructed
            // from merely offscreen; a genuinely covered exact action waits for
            // the actual receipt exit. Do not consume it by forcing a fallback.
            if(!status.visible&&owner.receipt?.isConnected)return;
            destination = status.visible ? exact : plan.fallback;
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
