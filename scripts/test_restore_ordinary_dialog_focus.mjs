import { test } from "node:test";
import assert from "node:assert/strict";
import { restoreOrdinaryDialogFocus as restore } from "../assets/recipes/restore-ordinary-dialog-focus.ts";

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
