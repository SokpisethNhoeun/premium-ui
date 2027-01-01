"use client";
import { useCallback, useRef, useState } from "react";
import {
  advanceNestedPopoverOccurrence,
  initialNestedPopoverOccurrence,
} from "./nested-popover-occurrence";

/** Bind occurrence.open to the actual controlled picker and key only the
 * actual Popover. Fence any scheduled old focus restoration against readOpen()
 * and isCurrent(generation); use the actual outer owner guard as well.
 * No focus is forced here: verify installed maintained auto-focus/return.
 */
export function useNestedPopoverOccurrence() {
  const live = useRef(initialNestedPopoverOccurrence);
  const [occurrence, render] = useState(initialNestedPopoverOccurrence);
  const onOpenChange = useCallback((nextOpen: boolean) => {
    const next = advanceNestedPopoverOccurrence(live.current, nextOpen);
    if (next === live.current) return false;
    live.current = next;
    render(next);
    return true;
  }, []);
  const readOpen = useCallback(() => live.current.open, []);
  const isCurrent = useCallback((generation: number) => live.current.generation === generation, []);
  return { occurrence, onOpenChange, readOpen, isCurrent };
}
