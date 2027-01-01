import {test} from "node:test";
import assert from "node:assert/strict";
import {findExactDurableRecovery as find} from "../assets/recipes/exact-recovery-marker.ts";
const element=(token,connected=true)=>({isConnected:connected,getAttribute:k=>k==="data-restore"?token:null});
const root=(nodes)=>({querySelectorAll(selector){assert.equal(selector,"[data-restore]");return nodes}});
test("opaque arbitrary token is compared as data, never interpolated into selector",()=>{
 const token='a"\\]# :😀',a=element(token),b=element("another");
 assert.equal(find(root([a,b]),token),a);assert.equal(find(root([b]),token),null);
});
test("duplicate active exact markers fail closed; retired nodes are not candidates",()=>{
 const a=element("x"),b=element("x"),retired=element("x",false);
 assert.equal(find(root([a,b]),"x"),null);assert.equal(find(root([a,retired]),"x"),a);
});
test("missing root and empty token safely refuse",()=>{
 assert.equal(find(null,"x"),null);assert.equal(find(root([])," "),null);
});
