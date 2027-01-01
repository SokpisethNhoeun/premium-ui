import {test} from "node:test";
import assert from "node:assert/strict";
import {advanceNestedPopoverOccurrence as advance,initialNestedPopoverOccurrence as initial} from "../assets/recipes/nested-popover-occurrence.ts";
test("first actual open advances one generation",()=>assert.deepEqual(advance(initial,true),{generation:1,open:true}));
test("duplicate open preserves identity and generation",()=>{const open=advance(initial,true);assert.equal(advance(open,true),open)});
test("ordinary close preserves old generation for its exit",()=>assert.deepEqual(advance(advance(initial,true),false),{generation:1,open:false}));
test("duplicate closed signal cannot churn the key",()=>assert.equal(advance(initial,false),initial));
test("reopen after close always gets a distinct owner even before old retirement",()=>{let first=advance(initial,true),closed=advance(first,false),second=advance(closed,true);assert.equal(second.generation,first.generation+1);assert.notEqual(second,first);assert.equal(second.open,true)});
