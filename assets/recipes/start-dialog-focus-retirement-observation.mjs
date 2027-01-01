/** QA only: capture the actual old maintained guard and its native close
 * autofocus signal, after a genuine accepted Leave. Observe untouched focus
 * without redirecting it, re-querying the departing owner, scrolling or
 * clicking. The first committed destination frame is audited separately. */
export function startDialogFocusRetirementObservation({guard,command,routeRoot,routeAttribute,destination,heading,headingText,durationMs=400}){
 if(!Number.isFinite(durationMs)||durationMs<250||durationMs>2000)throw Error("Specify a 250–2000ms observation window.");
 const one=s=>{const a=document.querySelectorAll(s);if(a.length!==1)throw Error("Select exactly one actual "+s);return a[0]};
 const old=one(guard),button=one(command);
 if(old.dataset.state!=="open"||!old.contains(button))throw Error("Capture actual open guard and contained Leave.");
 const result={command,destination,headingText,openGuard:true,events:[],complete:false};
 window.__premiumDialogFocusRetirement=result;
 let start=null, observers=[];
 const snapshot=(type,e)=>{
  const root=document.querySelector(routeRoot),target=document.querySelector(heading);
  const route=root?.getAttribute(routeAttribute)??null;
  const exact=!!target&&route===destination&&target.textContent?.trim()===headingText;
  result.events.push({type,ms:start===null?null:performance.now()-start,
   trusted:e?.isTrusted??null,commandTarget:!!e&&button.contains(e.target),
   targetHeading:exact&&e?.target===target,activeHeading:exact&&document.activeElement===target,
   route,headingText:target?.textContent?.trim()??null,
   active:document.activeElement?.id||document.activeElement?.tagName||null,
   oldConnected:old.isConnected,oldState:old.dataset.state??null,bodyPointer:getComputedStyle(document.body).pointerEvents});
 };
 const add=(target,type,fn)=>{target.addEventListener(type,fn,true);observers.push(()=>target.removeEventListener(type,fn,true));};
 for(const type of ["pointerdown","pointerup","click"]) add(document,type,e=>{
  if(start===null&&!button.contains(e.target))return;
  if(type==="click"&&button.contains(e.target)&&start===null){
   start=performance.now();snapshot(type,e);
   const tick=()=>{if(performance.now()-start>=durationMs){snapshot("end",null);for(const stop of observers)stop();result.complete=true}else requestAnimationFrame(tick)};
   requestAnimationFrame(tick);
  }else snapshot(type,e);
 });
 for(const type of ["focusin","focusout"])add(document,type,e=>{if(start!==null)snapshot(type,e)});
 // This is the real focus-scope CustomEvent on the exact old captured node.
 // Its isTrusted flag is false by design; the preceding accepted pointer is native.
 add(old,"focusScope.autoFocusOnUnmount",e=>{if(start!==null&&e.target===old)snapshot("old-autofocus",e)});
}
