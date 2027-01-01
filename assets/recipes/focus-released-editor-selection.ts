/**
 * Optional exact accepted Keep fast path, only after the real maintained
 * guard Content has actually unmounted and body modality has released.
 * Invoke after the caller's synchronous committed close when measured
 * callback-only focus loses a rapid new intent. No global body or animation
 * mutations. Keep the real occurrence-bound close callback as fallback;
 * never steal a newer connected target or bypass a still-mounted focus trap.
 */
export function focusReleasedEditorSelection({
  current, departedContent, editor, start, end, direction,
}: {
  current: boolean;
  departedContent: HTMLElement | null;
  editor: HTMLInputElement | HTMLTextAreaElement | null;
  start: number;
  end: number;
  direction?: "forward" | "backward" | "none" | null;
}): boolean {
  if (!current || !departedContent || departedContent.isConnected || !editor?.isConnected) return false;
  const doc=editor.ownerDocument;
  if (departedContent.ownerDocument!==doc || !doc.defaultView ||
      doc.defaultView.getComputedStyle(doc.body).pointerEvents!=="auto" ||
      editor.matches(":disabled,[aria-disabled=true],[readonly]") ||
      editor.closest("[inert],[hidden]") ||
      !editor.getClientRects().length ||
      !Number.isInteger(start)||!Number.isInteger(end)||start<0||end<start||end>editor.value.length) return false;
  const active=doc.activeElement;
  if (active?.isConnected && active!==doc.body && active!==editor) return false;
  editor.focus({preventScroll:true});
  if (doc.activeElement!==editor) return false;
  editor.setSelectionRange(start,end,direction??undefined);
  return editor.selectionStart===start&&editor.selectionEnd===end;
}
