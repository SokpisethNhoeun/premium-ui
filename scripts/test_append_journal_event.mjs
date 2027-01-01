import { test } from "node:test";
import assert from "node:assert/strict";
import { appendJournalEvent } from "../assets/recipes/append-journal-event.ts";

const seed=()=>({streamId:"fixture",nextSequence:1,events:[]});
const write={kind:"note.save",recordId:"B26",label:"Venue saved"};
test("same readable label yields two distinct immutable occurrence identities",()=>{
 const a=seed(),b=appendJournalEvent(a,write),c=appendJournalEvent(b,write);
 assert.deepEqual(c.events.map(e=>e.id),["fixture:1","fixture:2"]);
 assert.deepEqual(c.events.map(e=>e.label),["Venue saved","Venue saved"]);
 assert.equal(c.nextSequence,3);assert.equal(a.events.length,0);assert.equal(b.events.length,1);
 assert.ok(Object.isFrozen(c.events[1]));
});
test("same operation token can link two different accepted events",()=>{
 const a=appendJournalEvent(seed(),{kind:"approve",recordId:"R1",label:"Approved",operationToken:"T1"});
 const b=appendJournalEvent(a,{kind:"restore",recordId:"R1",label:"Restored",operationToken:"T1"});
 assert.notEqual(a.events[0].id,b.events[1].id);
 assert.equal(b.events[1].operationToken,"T1");
});
test("serialized reload retains persisted next sequence",()=>{
 const a=appendJournalEvent(seed(),write);
 const b=appendJournalEvent(JSON.parse(JSON.stringify(a)),write);
 assert.equal(b.events[1].id,"fixture:2");
});
test("retention gaps do not rewind the persistent counter",()=>{
 const a={...seed(),nextSequence:5,events:[]};
 assert.equal(appendJournalEvent(a,write).events[0].id,"fixture:5");
});
test("rejects counter rewind or duplicate historical identities",()=>{
 const a=appendJournalEvent(seed(),write);
 assert.throws(()=>appendJournalEvent({...a,nextSequence:1},write),TypeError);
 assert.throws(()=>appendJournalEvent({...a,events:[a.events[0],a.events[0]]},write),TypeError);
});
test("rejects foreign stream identities and invalid accepted-write fields",()=>{
 const a=appendJournalEvent(seed(),write);
 assert.throws(()=>appendJournalEvent({...a,streamId:"other"},write),TypeError);
 assert.throws(()=>appendJournalEvent(a,{...write,recordId:""}),TypeError);
 assert.throws(()=>appendJournalEvent(a,{...write,operationToken:""}),TypeError);
});
test("forbids missing or invalid stream/counter",()=>{
 assert.throws(()=>appendJournalEvent({...seed(),streamId:undefined},write),TypeError);
 assert.throws(()=>appendJournalEvent({...seed(),nextSequence:Number.MAX_SAFE_INTEGER},write),TypeError);
 assert.throws(()=>appendJournalEvent({...seed(),nextSequence:1.5},write),TypeError);
});
