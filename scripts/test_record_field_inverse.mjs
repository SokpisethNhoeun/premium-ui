import { test } from "node:test";
import assert from "node:assert/strict";
import {captureRecordDelta,inverseRecordPatch} from "../assets/recipes/record-field-inverse.ts";

test("captures every changed field from the complete business projection",()=>{
  const before={status:"Requested",instrument:"Microscope",note:"old"};
  const accepted={...before,status:"Authorized",instrument:"Spectrometer"};
  const delta=captureRecordDelta(before,accepted);
  assert.deepEqual(delta.map(x=>x.field),["status","instrument"]);
  const current={...accepted,note:"later independent edit"};
  const patch=inverseRecordPatch(current,delta);
  assert.deepEqual(patch,{status:"Requested",instrument:"Microscope"});
  assert.deepEqual({...current,...patch},{...before,note:"later independent edit"});
  assert.equal(current.status,"Authorized");
});
test("rejects whole inverse when one changed field is stale",()=>{
  const delta=captureRecordDelta({status:"Requested",equipment:"A"},{status:"Accepted",equipment:"B"});
  const current={status:"Accepted",equipment:"C"};
  assert.equal(inverseRecordPatch(current,delta),null);
  assert.deepEqual(current,{status:"Accepted",equipment:"C"});
});
test("nested JSON snapshots are detached, object key order is insignificant",()=>{
  const before={item:{place:"A",labels:["one","two"]}},accepted={item:{labels:["three"],place:"B"}};
  const delta=captureRecordDelta(before,accepted);
  before.item.labels.push("old modified");
  accepted.item.labels.push("new modified");
  const patch=inverseRecordPatch({item:{place:"B",labels:["three"]}},delta);
  assert.deepEqual(patch,{item:{place:"A",labels:["one","two"]}});
  patch.item.labels.push("patch modified");
  assert.deepEqual(delta[0].before,{place:"A",labels:["one","two"]});
});
test("array order is meaningful and null must not equal absent",()=>{
  const delta=captureRecordDelta({items:[1,2],optional:null},{items:[2,1],optional:"set"});
  assert.equal(inverseRecordPatch({items:[1,2],optional:"set"},delta),null);
  assert.throws(()=>captureRecordDelta({a:null},{}),TypeError);
  assert.equal(inverseRecordPatch({items:[2,1]},delta),null);
});
test("unchanged operation and duplicate fields cannot produce a patch",()=>{
  assert.deepEqual(captureRecordDelta({x:1},{x:1}),[]);
  assert.equal(inverseRecordPatch({x:1},[]),null);
  const d=captureRecordDelta({x:0},{x:1});
  assert.equal(inverseRecordPatch({x:1},[d[0],d[0]]),null);
});
test("rejects nonfinite, non-JSON, cyclic, sparse or schema-changing values",()=>{
  for(const invalid of [NaN,Infinity,undefined,new Date(),[,,1]]){
    assert.throws(()=>captureRecordDelta({x:1},{x:invalid}),TypeError);
  }
  const cyclic={};cyclic.self=cyclic;
  assert.throws(()=>captureRecordDelta({x:1},{x:cyclic}),TypeError);
  assert.throws(()=>captureRecordDelta({x:1},{x:1,y:2}),TypeError);
});
test("refuses unsafe metadata-like field names in patches",()=>{
  const before=JSON.parse('{"__proto__":"a"}'),accepted=JSON.parse('{"__proto__":"b"}');
  assert.throws(()=>captureRecordDelta(before,accepted),TypeError);
  assert.equal(inverseRecordPatch(accepted,[{field:"__proto__",before:"a",accepted:"b"}]),null);
});
test("reverses changes from trusted projection including nullable nested values",()=>{
  const delta=captureRecordDelta({date:null,size:0},{date:"2027-01-01",size:0});
  assert.deepEqual(inverseRecordPatch({date:"2027-01-01",size:5},delta),{date:null});
});

import {restoreWholeRecord} from "../assets/recipes/record-field-inverse.ts";
test("whole-record replacement preserves identity, unchanged and later edited fields",()=>{
  const before={id:"H-21",status:"Requested",crew:"A",priority:"Normal",note:"earlier",dates:["2027-01-01","2027-01-03"]};
  const accepted={...before,status:"Assigned",crew:"B",priority:"Urgent"};
  const delta=captureRecordDelta(before,accepted);
  const current={...accepted,note:"later"};
  const result=restoreWholeRecord(current,delta);
  assert.deepEqual(result,{...before,note:"later"});
  assert.deepEqual(Object.keys(result).sort(),Object.keys(current).sort());
  assert.equal(current.status,"Assigned");
  assert.equal(restoreWholeRecord({...current,crew:"C"},delta),null);
});
