import { test } from "node:test";
import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync, symlinkSync } from "node:fs";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { checkReactRuntime } from "./check_react_runtime.mjs";

function pkg(base,name,version,blocked=false) {
  const dir=join(base,"node_modules",name);
  mkdirSync(dir,{recursive:true});
  writeFileSync(join(dir,"package.json"),JSON.stringify({name,version,main:"index.js", ...(blocked?{exports:{".":"./index.js"}}:{})}));
  writeFileSync(join(dir,"index.js"),"throw new Error('must never execute owner source');");
  return dir;
}
function fixture(t) {
  const root=mkdtempSync(join(tmpdir(),"premium-react-runtime-"));
  t.after(()=>rmSync(root,{recursive:true,force:true}));
  const app=join(root,"app");mkdirSync(app);
  writeFileSync(join(app,"package.json"),'{"name":"fixture","private":true}');
  pkg(app,"react","19.2.3");pkg(app,"react-dom","19.2.3");pkg(app,"owner","1.0.0",true);
  return {root,app};
}
test("one actual React identity across root, renderer and blocked owner manifest",t=>{
  const {app}=fixture(t);assert.equal(checkReactRuntime(app,["owner"]).pass,true);
});
test("different version through an actual linked package, despite root matching",t=>{
  const {root,app}=fixture(t);const foreign=join(root,"foreign");
  pkg(foreign,"react","19.3.1");
  const owner=pkg(foreign,"linked-owner","1.0.0",true);
  symlinkSync(owner,join(app,"node_modules","linked-owner"),"dir");
  const r=checkReactRuntime(app,["linked-owner"]);
  assert.equal(r.pass,false);assert.match(r.errors[0],/different React package identity/);
});
test("same version from distinct actual package location is not one dispatcher",t=>{
  const {app}=fixture(t);pkg(join(app,"node_modules","owner"),"react","19.2.3");
  const r=checkReactRuntime(app,["owner"]);assert.equal(r.pass,false);
});
test("missing actual named owner is not a pass",t=>{
  const {app}=fixture(t);assert.equal(checkReactRuntime(app,["missing"]).pass,false);
});
test("mismatched renderer package version is not a pass",t=>{
  const {app}=fixture(t);pkg(app,"react-dom","19.3.1");
  assert.match(checkReactRuntime(app,["owner"]).errors[0],/versions differ/);
});
test("reject traversal, duplicate and empty owner lists",t=>{
  const {app}=fixture(t);
  for (const list of [[],["owner","owner"],["../owner"],["react"]]) assert.throws(()=>checkReactRuntime(app,list));
});
