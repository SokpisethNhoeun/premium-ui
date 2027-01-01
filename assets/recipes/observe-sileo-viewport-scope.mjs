/** Read-only browser observation: page.evaluate(observeSileoViewportScope, hostSelector).
 * Invoke after an actual maintained Sileo owner has mounted. No CSS is changed,
 * no interaction is synthesized. Uninspectable sheets/conditional contexts are
 * explicitly recorded; do not treat a missing match as proof of absence.
 */
export function observeSileoViewportScope(hostSelector) {
  const hosts=document.querySelectorAll(hostSelector);
  if(hosts.length!==1) throw new Error("Select one actual mounted feedback host");
  const owners=hosts[0].querySelectorAll("[data-sileo-viewport]");
  if(owners.length!==1) throw new Error("Select one actual Sileo viewport");
  const owner=owners[0],rules=[],inaccessible=[],unresolved=[];
  const seen=new Set();
  function inspectSheet(sheet,context="") {
    if (!sheet || seen.has(sheet) || sheet.disabled) return;
    seen.add(sheet);
    const media=sheet.media?.mediaText;
    if(media&&!matchMedia(media).matches)return;
    const href=sheet.href??context??"(inline)";
    let entries;
    try{entries=sheet.cssRules}catch(error){inaccessible.push({href,error:String(error)});return;}
    const matched=[];
    function walk(entries,uncertain=false){
      for(const r of entries){
        if (r instanceof CSSImportRule){
          if(!r.media?.mediaText||matchMedia(r.media.mediaText).matches)inspectSheet(r.styleSheet,href);
          continue;
        }
        if (typeof CSSMediaRule!=="undefined"&&r instanceof CSSMediaRule){if(matchMedia(r.conditionText).matches)walk(r.cssRules,uncertain);continue;}
        if (typeof CSSSupportsRule!=="undefined"&&r instanceof CSSSupportsRule){if(CSS.supports(r.conditionText))walk(r.cssRules,uncertain);continue;}
        if(r.selectorText&&r.style){
          try{
            if(owner.matches(r.selectorText)){
              const entry=[r.selectorText,r.style.cssText];
              if(uncertain)unresolved.push({href,rule:entry});else matched.push(entry);
            }
          }catch(error){unresolved.push({href,selector:r.selectorText,error:String(error)});}
        }
        if(r.cssRules?.length){
          // Layers group styles without a runtime condition. Container/scope
          // and nested style rules need owner-specific inspection.
          const isLayer=typeof CSSLayerBlockRule!=="undefined"&&r instanceof CSSLayerBlockRule;
          walk(r.cssRules,uncertain||!isLayer);
        }
      }
    }
    walk(entries);if(matched.length)rules.push({href,rules:matched});
  }
  for(const sheet of [...document.styleSheets,...(document.adoptedStyleSheets??[])])inspectSheet(sheet);
  const computed=getComputedStyle(owner);
  return {tag:owner.tagName,attributes:owner.outerHTML.slice(0,owner.outerHTML.indexOf(">")+1),
    matchesSection:owner.matches("section"),rect:owner.getBoundingClientRect().toJSON(),
    computed:{position:computed.position,height:computed.height,width:computed.width,bottom:computed.bottom,right:computed.right},
    rules,inaccessible,unresolved};
}
