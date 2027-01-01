/**
 * QA only. Capture the two actual open maintained owner nodes before a trusted
 * accepted command. Do not use generic document queries to rediscover outgoing
 * nodes after another owner mounts. Arm via page.evaluate, then physically
 * activate the named real command. The captured trace does not click, focus,
 * scroll or change the UI. Only for the bundled release class recipe.
 */
export function startCommittedOverlayObservation({content,overlay,command,kind,durationMs=450}){
 if(!["route","keep","confirm"].includes(kind)||durationMs<250||durationMs>2000)throw Error("Specify committed route/Keep/confirm and a 250–2000ms observation window.");
 const one=s=>{const nodes=document.querySelectorAll(s);if(nodes.length!==1)throw Error("Name exactly one actual "+s);return nodes[0]};
 const c=one(content),o=one(overlay),a=one(command);
 if(c===o||!c.contains(a)||c.dataset.state!=="open"||o.dataset.state!=="open")throw Error("Capture separate actual open Content, Overlay, and contained accepted command.");
 const marker=kind==="keep"?"premium-guard-keep-release":"premium-committed-release";
 const describe=n=>({connected:n.isConnected,state:n.dataset.state??null,marker:n.classList.contains(marker),motionOwner:n.classList.contains("premium-overlay-motion-owner"),pointer:n.isConnected?getComputedStyle(n).pointerEvents:null,animation:n.isConnected?getComputedStyle(n).animationName:null});
 const result={kind,command,distinct:c!==o,pre:{content:describe(c),overlay:describe(o)},events:[],frames:[],mutations:[],complete:false};
 window.__premiumCommittedOverlay=result;
 let started=false,start=0,observer;
 const sample=(type,ms)=>({type,ms,content:describe(c),overlay:describe(o),bodyPointer:getComputedStyle(document.body).pointerEvents});
 const listener=e=>{
  if(!a.contains(e.target))return;
  result.events.push({type:e.type,trusted:e.isTrusted,target:command});
  if(e.type!=="click"||started)return;
  started=true;start=performance.now();
  observer=new MutationObserver(records=>{
   const list=records.map(r=>({owner:r.target===c?"content":r.target===o?"overlay":"other",attribute:r.attributeName,old:r.oldValue}));
   result.mutations.push({...sample("mutation",performance.now()-start),attributes:list});
  });
  for(const n of [c,o])observer.observe(n,{attributes:true,attributeOldValue:true,attributeFilter:["class","data-state"]});
  const tick=()=>{const ms=performance.now()-start;result.frames.push(sample("frame",ms));if(ms<durationMs)requestAnimationFrame(tick);else{observer.disconnect();for(const type of ["pointerdown","pointerup","click"])document.removeEventListener(type,listener,true);result.complete=true;}};
  requestAnimationFrame(tick);
 };
 for(const type of ["pointerdown","pointerup","click"])document.addEventListener(type,listener,true);
}
