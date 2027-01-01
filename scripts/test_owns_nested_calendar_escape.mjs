import { test } from "node:test";
import assert from "node:assert/strict";
import { ownsNestedCalendarEscape as owns } from "../assets/recipes/owns-nested-calendar-escape.ts";
function fixture(){
  const body={},inner={},field={};
  const doc={body,activeElement:inner};
  const retiring={isConnected:true,contains:x=>x===inner};
  const portal={isConnected:true,ownerDocument:doc,querySelector:s=>s==='.date-range-picker__popover[data-exiting="true"]'?retiring:null};
  return {body,inner,field,doc,retiring,portal};
}
test("actual open current nested owner consumes Escape",()=>{const {portal}=fixture();portal.querySelector=()=>null;assert.equal(owns({current:true,open:true,portal}),true)});
test("retiring nested with inner focus or stranded body or portal consumes",()=>{const {portal,doc,inner,body}=fixture();for(const active of [inner,body,portal]){doc.activeElement=active;assert.equal(owns({current:true,open:false,portal}),true)}});
test("retired inner allows ordinary outer close",()=>{const {portal}=fixture();portal.querySelector=()=>null;assert.equal(owns({current:true,open:false,portal}),false)});
test("deliberate foreground outer focus is not swallowed",()=>{const {portal,doc,field}=fixture();doc.activeElement=field;assert.equal(owns({current:true,open:false,portal}),false)});
test("stale outer occurrence or disconnected portal is not eligible",()=>{const {portal}=fixture();assert.equal(owns({current:false,open:true,portal}),false);portal.isConnected=false;assert.equal(owns({current:true,open:true,portal}),false)});
