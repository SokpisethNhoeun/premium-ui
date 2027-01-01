import {test} from "node:test";
import assert from "node:assert/strict";
import {createSingleActionableReceiptSlot as create} from "../assets/recipes/single-actionable-receipt-slot.ts";
test("a second accepted Save cannot replace original pending or witnessed slot",()=>{
 const s=create();assert.deepEqual(s.claim("one"),{publish:true});s.observe([]);
 assert.deepEqual(s.claim("two"),{publish:false,retainedToken:"one"});
 s.observe(["one"]);assert.deepEqual(s.claim("two"),{publish:false,retainedToken:"one"});
});
test("actual observed disappearance frees only witnessed owner",()=>{
 const s=create();s.claim("a");s.observe([]);assert.equal(s.token,"a");
 s.observe(["a"]);s.observe([]);assert.equal(s.token,null);assert.deepEqual(s.claim("b"),{publish:true});
});
test("explicit exact release never clears a newer token",()=>{
 const s=create();s.claim("a");assert.equal(s.release("a"),true);s.claim("b");assert.equal(s.release("a"),false);assert.equal(s.token,"b");
});
test("a collapsed mounted marker remains reserved",()=>{
 const s=create();s.claim("a");s.observe(["a"]);s.observe(["a"]);assert.equal(s.claim("later").publish,false);
});
test("invalid token is rejected, actual other receipt is not the original",()=>{
 const s=create();assert.throws(()=>s.claim(""));s.claim("a");s.observe(["other"]);assert.equal(s.token,"a");s.observe(["a"]);s.observe(["other"]);assert.equal(s.token,null);
});
