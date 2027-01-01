/**
 * QA only: pass this function to page.evaluate(startReceiptFrameObservation,
 * {host, editor, save, restore, durationMs}). Start before the genuine
 * mutation click. Read window.__premiumReceiptFrames after durationMs.
 * It records frame data without waiting for a hit, scrolling, clicking,
 * changing owner eligibility or writing business data. Named selectors must
 * identify the real intended targets in this scenario, not generic matches.
 */
export function startReceiptFrameObservation({host, editor, save, restore, durationMs=1000}) {
  const doc = document, win = window;
  if (typeof durationMs !== "number" || !Number.isFinite(durationMs) || durationMs < 650 || durationMs > 3000)
    throw new Error("Capture 650–3000ms before any later deliberate interaction.");
  const hosts = doc.querySelectorAll(host);
  if (hosts.length !== 1) throw new Error("Select one actual Toaster host.");
  const ownerHost=hosts[0], viewport={left:0,top:0,right:win.innerWidth,bottom:win.innerHeight};
  const targets={editor,save,restore};
  for(const [name,selector] of Object.entries(targets))
    if(typeof selector!=="string"||!selector) throw new Error("Select the real "+name+" target.");
  if(ownerHost.querySelector("[data-sileo-toast]:not([data-exiting=true])")) throw new Error("Capture must start before this receipt exists.");
  const rect=e=>{
    if(!e)return null;
    const r=e.getBoundingClientRect();
    return {left:r.left,top:r.top,right:r.right,bottom:r.bottom};
  };
  const valid=r=>r&&r.right>r.left&&r.bottom>r.top;
  const geom=(node,name)=>{
    const r=rect(node);
    if(!valid(r))return null;
    const clip={...viewport};
    for(let a=node.parentElement;a&&a!==doc.body&&a!==doc.documentElement;a=a.parentElement){
      const b=a.getBoundingClientRect(),s=getComputedStyle(a);
      const sx=a.offsetWidth?b.width/a.offsetWidth:1, sy=a.offsetHeight?b.height/a.offsetHeight:1;
      const l=b.left+a.clientLeft*sx,t=b.top+a.clientTop*sy;
      if(/^(auto|scroll|hidden|clip|overlay)$/.test(s.overflowX)){clip.left=Math.max(clip.left,l);clip.right=Math.min(clip.right,l+a.clientWidth*sx);}
      if(/^(auto|scroll|hidden|clip|overlay)$/.test(s.overflowY)){clip.top=Math.max(clip.top,t);clip.bottom=Math.min(clip.bottom,t+a.clientHeight*sy);}
    }
    const w=r.right-r.left,h=r.bottom-r.top;
    const hits=Object.entries({center:[.5,.5],left:[.15,.5],right:[.85,.5],top:[.5,.15],bottom:[.5,.85]}).map(([point,[fx,fy]])=>{
      const x=r.left+w*fx,y=r.top+h*fy,a=doc.elementFromPoint(x,y);
      return {point,x,y,target:a&&node.contains(a)?name:"other:"+(a?.getAttribute("data-test")||a?.getAttribute("data-slot")||a?.tagName||"none")};
    });
    return {rect:r,clip,hits};
  };
  const opacity=node=>{
    if(!node)return 0;
    let n=1;
    for(let a=node;a&&a!==doc.documentElement;a=a.parentElement)n*=Number(getComputedStyle(a).opacity);
    return n;
  };
  const unique=selector=>{const a=doc.querySelectorAll(selector);return a.length===1?a[0]:null;};
  const frames=[], start=performance.now();
  const observe=t=>{
    const owners=ownerHost.querySelectorAll("[data-sileo-toast]:not([data-exiting=true])");
    if(owners.length>1)throw new Error("Scenario must identify one current receipt, not conflate owners.");
    const owner=owners[0], content=owner?.querySelector("[data-sileo-content]"), action=owner?.querySelector("[data-sileo-button]"), body=owner?.querySelector("[data-sileo-body]"), pill=owner?.querySelector("[data-sileo-pill]");
    const style=action?getComputedStyle(action):null;
    const flags={expanded:owner?.getAttribute("data-expanded")==="true",declared_visible:content?.getAttribute("data-visible")==="true",
      css_visible:style?.visibility==="visible"&&style?.display!=="none",pointer_enabled:!!style&&style.pointerEvents!=="none",
      enabled:!!action&&action.isConnected&&!action.matches(":disabled,[aria-disabled=true]")&&!action.closest("[inert]")};
    const token=owner?.querySelector("[data-recovery-token]")?.getAttribute("data-recovery-token")??null;
    const frame={time_ms:t-start,owner_present:!!owner,token,flags,scroll_y:win.scrollY};
    if(owner){
      const ar=rect(action);let fill=null;
      if(valid(ar)&&body instanceof SVGGeometryElement){
        const ctm=body.getScreenCTM()?.inverse();
        if(ctm)fill=[[ar.left+1,ar.top+1],[ar.right-1,ar.top+1],[ar.left+1,ar.bottom-1],[ar.right-1,ar.bottom-1]]
          .map(([x,y])=>body.isPointInFill(new DOMPoint(x,y).matrixTransform(ctm)));
      }
      frame.paint={root:opacity(owner),body:opacity(body),content:opacity(content),backing:rect(body),pill:rect(pill),action_fill:fill};
      frame.targets={undo:geom(action,"undo")};
      for(const [name,selector] of Object.entries(targets))frame.targets[name]=geom(unique(selector),name);
    }
    frames.push(frame);
  };
  window.__premiumReceiptFrames={viewport,frames,complete:false};
  observe(start);
  const tick=()=>{const t=performance.now();observe(t);if(t-start<durationMs)requestAnimationFrame(tick);else window.__premiumReceiptFrames.complete=true;};
  requestAnimationFrame(tick);
}
