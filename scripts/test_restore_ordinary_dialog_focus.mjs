import { test } from "node:test";
import assert from "node:assert/strict";
import { restoreOrdinaryDialogFocus as restore, deferOrdinaryDialogFocus as defer } from "../assets/recipes/restore-ordinary-dialog-focus.ts";

function fixture() {
  const doc = { body: { isConnected: true }, activeElement: null };
  doc.activeElement = doc.body;
  const node = (options = {}) => ({
    ownerDocument: doc, isConnected: true, calls: [],
    matches: () => false, closest: () => null, getClientRects: () => [{}],
    focus(arg) { this.calls.push(arg); doc.activeElement = this; },
    ...options,
  });
  return { doc, node };
}
test("current ordinary close focuses the still-connected original invoker", () => {
  const { doc, node } = fixture();
  const invoker = node(), fallback = node();
  assert.equal(restore({current:true, invoker, fallback}), true);
  assert.equal(doc.activeElement, invoker);
  assert.deepEqual(invoker.calls, [{preventScroll:true}]);
  assert.equal(fallback.calls.length, 0);
});
test("removed Sheet nav item returns to the explicitly supplied logical editor", () => {
  const { doc, node } = fixture();
  const invoker = node({isConnected:false}), fallback = node();
  assert.equal(restore({current:true, invoker, fallback}), true);
  assert.equal(doc.activeElement, fallback);
  assert.equal(invoker.calls.length, 0);
});
test("a stale occurrence is never allowed to restore focus", () => {
  const { doc, node } = fixture();
  const invoker = node(), fallback = node();
  assert.equal(restore({current:false, invoker, fallback}), false);
  assert.equal(doc.activeElement, doc.body);
});
test("a separate connected foreground focus is not stolen", () => {
  const { doc, node } = fixture();
  const invoker = node({isConnected:false}), fallback = node(), foreground = node();
  doc.activeElement = foreground;
  assert.equal(restore({current:true, invoker, fallback}), false);
  assert.equal(doc.activeElement, foreground);
});
test("missing, hidden, disabled or zero-rect target fails closed", () => {
  const { node } = fixture();
  const invoker = node({isConnected:false});
  for (const fallback of [null,node({isConnected:false}),node({matches:()=>true}),node({closest:()=>({})}),node({getClientRects:()=>[]})]) {
    assert.equal(restore({current:true, invoker, fallback}), false);
  }
});

test("callback-bound deferred restore waits for synchronous parent reactivation",async()=>{
 const {doc,node}=fixture(), invoker=node();let activeScope=false;
 invoker.focus=function(){this.calls.push({preventScroll:true});if(activeScope)doc.activeElement=this};
 const pending=defer({isCurrent:()=>true,invoker,fallback:null});
 assert.equal(doc.activeElement,doc.body);
 activeScope=true;
 assert.equal(await pending,true);assert.equal(doc.activeElement,invoker);
});
test("new occurrence between callback and microtask fences the old return",async()=>{
 const {doc,node}=fixture(),invoker=node();let current=true;
 const pending=defer({isCurrent:()=>current,invoker,fallback:null});current=false;
 assert.equal(await pending,false);assert.equal(doc.activeElement,doc.body);
});
test("real newer connected focus is not stolen by the deferred return",async()=>{
 const {doc,node}=fixture(),invoker=node(),newer=node();const pending=defer({isCurrent:()=>true,invoker,fallback:null});doc.activeElement=newer;
 assert.equal(await pending,false);assert.equal(doc.activeElement,newer);
});
