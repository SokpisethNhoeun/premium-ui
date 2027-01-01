import test from 'node:test';
import assert from 'node:assert/strict';
import {focusInitialCalendarDay} from '../assets/recipes/focus-initial-calendar-day.ts';
function fixture(){
  const doc={activeElement:null};
  const target={isConnected:true,getClientRects:()=>[{}],matches:()=>false,closest:()=>null,focus(){doc.activeElement=this}};
  const owner={isConnected:true,contains:e=>e===target,ownerDocument:doc};
  return {current:true,owner,target};
}
test('focuses explicit current enabled day and verifies acquired focus',()=>{const f=fixture();assert.equal(focusInitialCalendarDay(f),true);assert.equal(f.owner.ownerDocument.activeElement,f.target)});
test('retired owner or unrelated target must not steal focus',()=>{const f=fixture();assert.equal(focusInitialCalendarDay({...f,current:false}),false);f.owner.contains=()=>false;assert.equal(focusInitialCalendarDay(f),false)});
test('missing or disconnected target/owner declines default override',()=>{const f=fixture();assert.equal(focusInitialCalendarDay({...f,target:null}),false);f.target.isConnected=false;assert.equal(focusInitialCalendarDay(f),false);f.target.isConnected=true;f.owner.isConnected=false;assert.equal(focusInitialCalendarDay(f),false)});
test('hidden disabled and zero-rect day leave primitive fallback',()=>{const f=fixture();f.target.closest=()=>({});assert.equal(focusInitialCalendarDay(f),false);f.target.closest=()=>null;f.target.matches=()=>true;assert.equal(focusInitialCalendarDay(f),false);f.target.matches=()=>false;f.target.getClientRects=()=>[];assert.equal(focusInitialCalendarDay(f),false)});
test('focus that is blocked does not suppress default',()=>{const f=fixture();f.target.focus=()=>{};assert.equal(focusInitialCalendarDay(f),false)});
