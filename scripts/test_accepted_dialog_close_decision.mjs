import {test} from "node:test";
import assert from "node:assert/strict";
import {createAcceptedDialogCloseDecision as create} from "../assets/recipes/accepted-dialog-close-decision.ts";
test("accepted Leave stays accepted after heading request consumed",()=>{
 const x=create();assert.equal(x.record(3,"route",true),true);
 assert.deepEqual(x.classify(3,true,3),{kind:"route",finishPending:true});
 assert.deepEqual(x.classify(3,true,null),{kind:"route",finishPending:false});
 assert.deepEqual(x.classify(3,true),{kind:"route",finishPending:false});
});
test("accepted Keep can finish only its exact pending editor occurrence",()=>{
 const x=create();x.record(2,"keep",true);
 assert.deepEqual(x.classify(2,true,2),{kind:"keep",finishPending:true});
 assert.deepEqual(x.classify(2,true,9),{kind:"keep",finishPending:false});
});
test("old callback cannot run a newer pending plan or ordinary fallback",()=>{
 const x=create();x.record(2,"keep",true);x.record(3,"route",true);
 assert.deepEqual(x.classify(2,false,3),{kind:"stale",finishPending:false});
 assert.deepEqual(x.classify(2,true,3),{kind:"stale",finishPending:false});
});
test("new ordinary dismissal still restores its own focus",()=>{
 const x=create();x.record(2,"route",true);
 assert.deepEqual(x.classify(3,true,null),{kind:"ordinary",finishPending:false});
});
test("reject stale, invalid and contradictory accepted decisions",()=>{
 const x=create();assert.equal(x.record(0,"route",true),false);
 assert.equal(x.record(5,"route",false),false);
 assert.equal(x.record(3,"keep",true),true);
 assert.equal(x.record(3,"keep",true),true);
 assert.equal(x.record(3,"route",true),false);
 assert.equal(x.record(2,"route",true),false);
 assert.deepEqual(x.classify(3,true,4),{kind:"keep",finishPending:false});
});
