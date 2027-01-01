import {test} from "node:test";
import assert from "node:assert/strict";
import {focusReleasedEditorSelection as focus} from "../assets/recipes/focus-released-editor-selection.ts";
function fixture(){
  const body={isConnected:true}, doc={body,activeElement:body,defaultView:{getComputedStyle:()=>({pointerEvents:"auto"})}};
  const departedContent={ownerDocument:doc,isConnected:false},editor={ownerDocument:doc,isConnected:true,value:"draft value",matches:()=>false,closest:()=>null,getClientRects:()=>[{}],focus(o){this.focusOpts=o;doc.activeElement=this},setSelectionRange(s,e,d){this.selectionStart=s;this.selectionEnd=e;this.selectionDirection=d}};
  return {doc,body,editor,departedContent,req:{current:true,departedContent,editor,start:2,end:5,direction:"backward"}};
}
test("actual released editor acquires exact selection and direction",()=>{const {doc,editor,req}=fixture();assert.equal(focus(req),true);assert.equal(doc.activeElement,editor);assert.deepEqual(editor.focusOpts,{preventScroll:true});assert.equal(editor.selectionDirection,"backward")});
test("still mounted guard or body pointer lock cannot be bypassed",()=>{let f=fixture();f.departedContent.isConnected=true;assert.equal(focus(f.req),false);f=fixture();f.doc.defaultView.getComputedStyle=()=>({pointerEvents:"none"});assert.equal(focus(f.req),false)});
test("stale occurrence and newer connected foreground do not steal",()=>{let f=fixture();assert.equal(focus({...f.req,current:false}),false);f.doc.activeElement={isConnected:true};assert.equal(focus(f.req),false)});
test("hidden/readonly/missing target and invalid selection do not focus",()=>{const f=fixture();assert.equal(focus({...f.req,start:-1}),false);assert.equal(focus({...f.req,end:999}),false);f.editor.matches=()=>true;assert.equal(focus(f.req),false);assert.equal(focus({...f.req,editor:null}),false)});
test("a still-active focus trap that refuses focus does not set selection",()=>{const f=fixture();f.editor.focus=()=>{};assert.equal(focus(f.req),false);assert.equal(f.editor.selectionStart,undefined)});
