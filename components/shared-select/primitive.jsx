'use client';
import React,{forwardRef,useRef,useState} from 'react';
import * as S from '@radix-ui/react-select';

// Accept the same option / optgroup children as a native select. Keep option
// values as strings, matching HTMLSelectElement.value, including numeric values.
function readOptions(children,groupDisabled=false){
 return React.Children.toArray(children).flatMap(child=>{
  if(!React.isValidElement(child))return [];
  const p=child.props;
  if(child.type==='optgroup')return [{group:String(p.label),options:readOptions(p.children,groupDisabled||p.disabled)}];
  if(child.type!== 'option')return [];
  const label=p.label??p.children;
  const text=Array.isArray(label)?label.join(''):String(label??'');
  return [{value:String(p.value??text),label:text,disabled:Boolean(groupDisabled||p.disabled)}];
 });
}
const flatten=groups=>groups.flatMap(x=>x.options?flatten(x.options):[x]);
// A nested portalled Select remains part of its owning parent popup. Match only
// the actual menu ID controlled by a trigger inside that parent, never an unrelated menu.
export function sharedSelectOwnsTarget(parent,target){
 if(!parent||!(target instanceof Element))return false;
 const menu=target.closest('.pu-shared-select-menu[id]');
 return Boolean(menu&&[...parent.querySelectorAll('button.pu-shared-select[aria-expanded="true"][aria-controls]')].some(trigger=>trigger.getAttribute('aria-controls')===menu.id));
}
function assign(ref,node){if(typeof ref==='function')ref(node);else if(ref)ref.current=node}
function Chevron(){return <svg className="pu-shared-select-chevron" aria-hidden="true" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8"><path d="m6 9 6 6 6-6"/></svg>}
function theme(node){
 if(!node)return {};
 const cs=getComputedStyle(node),pick=(a,b,fallback)=>cs.getPropertyValue(a).trim()||cs.getPropertyValue(b).trim()||fallback;
 return {'--pu-select-bg':pick('--popover-bg','--panel','#fff'),'--pu-select-fg':pick('--popover-text','--text','#171717'),'--pu-select-border':pick('--border','--input','#ddd'),'--pu-select-hover':pick('--theme-hover','--soft','#f3f3f3'),'--pu-select-focus':pick('--focus','--primary','#1976d2'),fontFamily:cs.fontFamily,fontSize:cs.fontSize};
}
// Use native mode for intentional native examples and form-associated or
// multi-value controls until their custom form contracts are separately tested.
// Custom mode has genuine Radix keyboard/pointer/focus semantics.
export const SharedSelect=forwardRef(function SharedSelect({children,value,defaultValue,onValueChange,onChange,mode='custom',multiple,size,name,required,form,autoComplete,disabled,placeholder,className='',preferBelow=false,renderOptionIcon,...props},ref){
 const groups=readOptions(children),flat=flatten(groups),first=flat.find(x=>!x.disabled)?.value??'';
 const [local,setLocal]=useState(()=>String(defaultValue??first)),[menuTheme,setMenuTheme]=useState({}),[belowHeight,setBelowHeight]=useState(null);
 const trigger=useRef(null),current=String(value??local);
 const blank=flat.find(x=>x.value==='');
 const native=mode==='native'||onChange!=null||multiple||size!=null||name!=null||required||form!=null||autoComplete!=null||Boolean(blank&&!blank.disabled)||flat.length===0;
 const update=next=>{if(value===undefined)setLocal(next);onValueChange?.(next)};
 if(native)return <select {...props} ref={ref} className={['pu-shared-native',className].filter(Boolean).join(' ')} value={value} defaultValue={value===undefined?defaultValue:undefined} multiple={multiple} size={size} name={name} required={required} form={form} autoComplete={autoComplete} disabled={disabled} onChange={e=>{onChange?.(e);onValueChange?.(e.target.value)}}>{children}</select>;
 function optionIcon(value){const icon=renderOptionIcon?.(value);return icon?<span className="pu-shared-select-leading-icon" aria-hidden="true">{icon}</span>:null}
 function item(o){if(!o.value)return null;return <S.Item key={o.value} className="pu-shared-select-item" value={o.value} textValue={o.label} disabled={o.disabled}>{renderOptionIcon?<span className="pu-shared-select-item-main">{optionIcon(o.value)}<S.ItemText>{o.label}</S.ItemText></span>:<S.ItemText>{o.label}</S.ItemText>}<S.ItemIndicator className="pu-shared-select-check" aria-hidden="true">✓</S.ItemIndicator></S.Item>}
 function opened(open){if(!open)return;const node=trigger.current;setMenuTheme(theme(node));if(!preferBelow||!node){setBelowHeight(null);return}
  // Limit intrinsic height before Floating UI's collision check. Prefer a
  // scrollable menu under the trigger even when it cannot fit all 300px.
  // When no usable option row fits below (e.g. a very short viewport), retain
  // Radix's safe collision fallback rather than clipping or jumping the page.
  const viewport=window.visualViewport,base=document.documentElement.clientHeight||window.innerHeight;
  const bottom=viewport?Math.min(base,viewport.offsetTop+viewport.height):base;
  let available=Math.floor(bottom-node.getBoundingClientRect().bottom-5-8);
  // A very short viewport can put the trigger on its last pixel. Reveal only
  // enough room for a few rows, not a page-top reset; if scrolling is impossible
  // leave Radix's ordinary collision fallback available.
  if(available<50){
   window.scrollBy({top:Math.max(0,112-available),behavior:'instant'});
   available=Math.floor(bottom-node.getBoundingClientRect().bottom-5-8);
  }
  setBelowHeight(available>=50?Math.min(302,available):null);
 }
 return <S.Root value={current} disabled={disabled} onValueChange={update} onOpenChange={opened}>
 <S.Trigger {...props} ref={node=>{trigger.current=node;assign(ref,node)}} type="button" className={['pu-shared-select',className].filter(Boolean).join(' ')} data-value={current}>{renderOptionIcon?<span className="pu-shared-select-value">{optionIcon(current)}<S.Value placeholder={placeholder??blank?.label??'Select an option'}/></span>:<S.Value placeholder={placeholder??blank?.label??'Select an option'}/>}<S.Icon asChild><Chevron/></S.Icon></S.Trigger>
 <S.Portal><S.Content onEscapeKeyDown={event=>event.stopPropagation()} position="popper" side="bottom" sideOffset={5} collisionPadding={8} align="start" collisionStrategy={belowHeight!==null?'shift':'flip'} data-prefer-below={belowHeight!==null||undefined} className="pu-shared-select-menu" style={belowHeight!==null?{...menuTheme,'--pu-select-preferred-height':belowHeight+'px'}:menuTheme}><S.Viewport className="pu-shared-select-viewport">{groups.map(g=>g.options?<S.Group key={g.group}><S.Label className="pu-shared-select-label">{g.group}</S.Label>{flatten(g.options).map(item)}</S.Group>:item(g))}</S.Viewport></S.Content></S.Portal>
 </S.Root>;
});
