import {test} from "node:test";
import assert from "node:assert/strict";
import {createRouteReleaseBarrier as create} from "../assets/recipes/route-release-barrier.ts";
function fixture(){
 let pointer="auto";
 const doc={body:{},defaultView:{getComputedStyle:()=>({pointerEvents:pointer})}};
 const c={ownerDocument:doc,isConnected:true,dataset:{state:"open"}},a={ownerDocument:doc,isConnected:true,dataset:{state:"open"}};
 return{doc,c,a,setPointer:x=>pointer=x,owner:{key:"sheet",element:c,overlay:a}};
}
test("both real retired nodes release heading wait but retain actual callback suppression",()=>{
 const f=fixture(),b=create([f.owner]);f.c.isConnected=f.a.isConnected=false;
 assert.deepEqual(b.releaseDisconnected(f.doc),["sheet"]);assert.equal(b.waitingCount,0);
 assert.equal(b.callbackCount,1);assert.equal(b.release("sheet"),true);assert.equal(b.callbackCount,0);assert.equal(b.release("sheet"),false);
});
test("old overlay still connected or body lock cannot be bypassed",()=>{
 const f=fixture(),b=create([f.owner]);f.c.isConnected=false;assert.deepEqual(b.releaseDisconnected(f.doc),[]);
 f.a.isConnected=false;f.setPointer("none");assert.deepEqual(b.releaseDisconnected(f.doc),[]);
 assert.equal(b.waitingCount,1);assert.equal(b.release("sheet"),true);assert.equal(b.waitingCount,0);
});
test("missing overlay or not open at capture preserves callback-only behavior",()=>{
 for(const make of [f=>({...f.owner,overlay:undefined}),f=>{f.a.dataset.state="closed";return f.owner},f=>({...f.owner,overlay:f.c})]){
 const f=fixture(),b=create([make(f)]);f.c.isConnected=f.a.isConnected=false;
 assert.deepEqual(b.releaseDisconnected(f.doc),[]);assert.equal(b.release("sheet"),true);}
});
test("other document and unregistered callback cannot release",()=>{
 const f=fixture(),b=create([f.owner]);f.c.isConnected=f.a.isConnected=false;
 const g=fixture();assert.deepEqual(b.releaseDisconnected(g.doc),[]);assert.equal(b.release("new-owner"),false);assert.equal(b.waitingCount,1);
});
test("separate owners independently cross physical and callback milestones",()=>{
 const f=fixture(),c={ownerDocument:f.doc,isConnected:true,dataset:{state:"open"}},a={...c};
 const b=create([f.owner,{key:"guard",element:c,overlay:a}]);f.c.isConnected=f.a.isConnected=false;
 assert.deepEqual(b.releaseDisconnected(f.doc),["sheet"]);assert.equal(b.waitingCount,1);assert.equal(b.callbackCount,2);
 assert.equal(b.release("guard"),true);assert.equal(b.waitingCount,0);assert.equal(b.callbackCount,1);assert.equal(b.release("sheet"),true);
});
test("reject duplicate keys",()=>{const f=fixture();assert.throws(()=>create([f.owner,f.owner]));});
