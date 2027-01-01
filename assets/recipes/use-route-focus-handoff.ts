"use client";

import { useEffect, useRef } from "react";

type Owner = { key: string; element: HTMLElement | null };
type Request = {
  destination: string;
  invoker: Element | null;
  owners: Owner[];
};
type Intent = {
  id: number;
  request: Request;
  waiting: Set<string>;
  heading: HTMLElement | null;
  cancelled: boolean;
};

/**
 * One instance per persistent workspace, not per route page.
 * Caller supplies the committed semantic destination; no router assumptions.
 * Record each *actual* departing modal owner before requesting the route.
 * Generation-specific release returns true only for an owned close callback:
 * caller then prevents that old primitive's default opener restoration.
 * Same-view dismissal must not begin a changed-route intent.
 */
export function useRouteFocusHandoff(
  currentDestination: () => string,
  isForeground: (target: Element) => boolean,
) {
  const current = useRef(currentDestination);
  const foreground = useRef(isForeground);
  current.current = currentDestination;
  foreground.current = isForeground;
  const serial = useRef(0);
  const intent = useRef<Intent | null>(null);
  // Old actual close callbacks must still suppress obsolete opener restoration
  // after a newer intent replaces them. Owners are bounded by actual releases.
  const releases = useRef(new Map<number, Set<string>>());

  function finish(p: Intent) {
    if (intent.current !== p || !p.heading || p.waiting.size) return;
    intent.current = null;
    if (p.cancelled || current.current() !== p.request.destination ||
        !p.heading.isConnected) return;
    const active = document.activeElement;
    const safe = !active || !active.isConnected ||
      active === document.body || active === document.documentElement ||
      active === p.heading || active === p.request.invoker ||
      p.request.owners.some(owner => owner.element?.contains(active));
    if (safe) p.heading.focus({ preventScroll: true });
  }

  function begin(request: Request) {
    const id = ++serial.current;
    if (request.owners.some(owner => !owner.key) ||
        new Set(request.owners.map(owner => owner.key)).size !== request.owners.length)
      throw new Error("Unique actual focus owners are required");
    const waiting = new Set(request.owners.map(owner => owner.key));
    if (waiting.size) releases.current.set(id, waiting);
    intent.current = { id, request, waiting, heading: null, cancelled: false };
    return id;
  }

  function commit(id: number, destination: string, heading: HTMLElement) {
    const p = intent.current;
    if (!p || p.id !== id || p.request.destination !== destination ||
        current.current() !== destination) return false;
    p.heading = heading;
    finish(p);
    return true;
  }

  function release(id: number, owner: string) {
    const waiting = releases.current.get(id);
    if (!waiting?.delete(owner)) return false;
    if (!waiting.size) releases.current.delete(id);
    const p = intent.current;
    if (p?.id === id) finish(p);
    return true;
  }

  function cancel(id: number) {
    const p = intent.current;
    if (p?.id !== id) return;
    // Keep actual release obligations registered; cancellation of heading
    // autofocus is not permission for an outgoing layer to steal focus.
    p.cancelled = true;
    finish(p);
  }

  useEffect(() => {
    const onInput = (event: Event) => {
      const p = intent.current;
      const target = event.target;
      if (!p || !event.isTrusted || !(target instanceof Element) ||
          current.current() !== p.request.destination) return;
      const outgoing = p.request.owners.some(owner => owner.element?.contains(target));
      // A trusted foreground action or actual newer focus supersedes pending
      // autofocus. A Tab that still leaves focus on BODY/old content is not
      // evidence of an acquired destination control.
      if (!outgoing && target !== p.request.invoker && target !== p.heading && foreground.current(target)) {
        p.cancelled = true;
        finish(p);
      }
    };
    document.addEventListener("pointerdown", onInput, true);
    document.addEventListener("keydown", onInput, true);
    document.addEventListener("focusin", onInput, true);
    return () => {
      document.removeEventListener("pointerdown", onInput, true);
      document.removeEventListener("keydown", onInput, true);
      document.removeEventListener("focusin", onInput, true);
      intent.current = null;
      releases.current.clear();
    };
  }, []);

  return { begin, commit, release, cancel };
}
