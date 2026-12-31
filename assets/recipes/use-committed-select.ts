"use client";

import { useState } from "react";

/**
 * One instance per owning Radix Select; mark only an accepted local selection.
 * This does not confirm a backend mutation or bypass the active modal.
 */
export function useCommittedSelect() {
  const [committed, setCommitted] = useState(false);

  return {
    onOpenChange(open: boolean) {
      if (open) setCommitted(false);
    },
    markCommitted() {
      setCommitted(true);
    },
    contentClassName: committed ? "premium-select-committed" : undefined,
  };
}
