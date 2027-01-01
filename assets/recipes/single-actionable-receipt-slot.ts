/**
 * Policy for one transient actionable receipt and persistently named exact
 * recovery per accepted operation. Reserve before publish to avoid a second
 * mutation racing React's first mount. A later accepted operation still needs
 * local visible acknowledgement and its own durable recovery. Do not publish
 * its transient into the reserved slot or claim both are available.
 */
export function createSingleActionableReceiptSlot() {
  let owner: { token: string; witnessed: boolean } | null = null;
  function claim(token: string): { publish: true } | { publish: false; retainedToken: string } {
    if (typeof token!=="string" || !token.trim()) throw new Error("An immutable operation token is required");
    if (owner) return { publish: false, retainedToken: owner.token };
    owner={token,witnessed:false};return {publish:true};
  }
  // Observe the actual live host's token markers, including collapsed but
  // mounted receipts. An empty first render must not clear a pending publish.
  function observe(tokens: readonly string[]) {
    if (!owner) return;
    if (tokens.includes(owner.token)) owner.witnessed=true;
    else if (owner.witnessed) owner=null;
  }
  // On a real rejected publication or explicit successful recovery/dismissal,
  // clear only the exact reserved token; a stale exit cannot clear a newer slot.
  function release(token: string) {
    if (owner?.token!==token)return false;
    owner=null;return true;
  }
  return {claim,observe,release,get token(){return owner?.token??null}};
}
export type SingleActionableReceiptSlot=ReturnType<typeof createSingleActionableReceiptSlot>;

/** Bind to one real persistent actionable host, not document-wide selectors.
 * Invoke on mount; cleanup disconnects the observer only. The actual
 * caller must keep local status and exact durable recovery for every Save. */
export function watchActionableReceiptSlot(host: HTMLElement,slot: SingleActionableReceiptSlot) {
  const sync=()=>slot.observe(Array.from(host.querySelectorAll<HTMLElement>("[data-sileo-toast] [data-recovery-token]"),e=>e.dataset.recoveryToken??"").filter(Boolean));
  sync();
  const observer=new MutationObserver(sync);
  observer.observe(host,{subtree:true,childList:true,attributes:true,attributeFilter:["data-recovery-token"]});
  return ()=>observer.disconnect();
}
