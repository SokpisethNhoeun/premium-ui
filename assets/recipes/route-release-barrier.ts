export type RouteOwner = {
  key: string;
  element: HTMLElement | null;
  /** Optional actual independent Overlay captured while the named owner is open.
   * Enables the exact detached-owner fast path; absence means callback-only. */
  overlay?: HTMLElement | null;
};

/**
 * A single accepted route occurrence has two independent obligations:
 * wait for pointer/focus release, and suppress the old actual autofocus callback.
 * They must not share one mutable Set: actual early physical retirement may let
 * the new heading acquire focus while the old callback is still scheduled.
 */
export function createRouteReleaseBarrier(owners: readonly RouteOwner[]) {
  const keys=owners.map(o=>o.key);
  if(keys.some(k=>!k)||new Set(keys).size!==keys.length)throw Error("Unique actual focus owners are required");
  const waiting=new Set(keys),callbacks=new Set(keys);
  const captured=owners.filter(o=>{
    const c=o.element,a=o.overlay;
    return !!c&&!!a&&c!==a&&c.isConnected&&a.isConnected&&
      c.ownerDocument===a.ownerDocument&&c.dataset.state==="open"&&a.dataset.state==="open";
  });
  function release(key:string) {
    if(!callbacks.delete(key))return false;
    waiting.delete(key);
    return true;
  }
  function releaseDisconnected(doc:Document) {
    if(!doc.defaultView||doc.defaultView.getComputedStyle(doc.body).pointerEvents!=="auto")return [];
    const early:string[]=[];
    for(const o of captured){
      if(waiting.has(o.key)&&o.element!.ownerDocument===doc&&o.overlay!.ownerDocument===doc&&
        !o.element!.isConnected&&!o.overlay!.isConnected){
        waiting.delete(o.key);early.push(o.key);
      }
    }
    return early;
  }
  return {release,releaseDisconnected, get waitingCount(){return waiting.size},get callbackCount(){return callbacks.size}};
}
export type RouteReleaseBarrier=ReturnType<typeof createRouteReleaseBarrier>;
