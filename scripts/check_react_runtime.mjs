#!/usr/bin/env node
/**
 * Preflight for an installed client React dependency graph. Resolve real package
 * identities from the application's root and each named actual owner without
 * importing or executing a package. Bundler aliases/dedupe, framework RSC
 * graphs and custom resolvers need a separate emitted-client/runtime trace.
 */
import { createRequire } from "node:module";
import { readFileSync, realpathSync } from "node:fs";
import { resolve, join } from "node:path";
import { pathToFileURL } from "node:url";

const validName = /^(?:@[a-zA-Z0-9_.-]+\/)?[a-zA-Z0-9_.-]+$/;
function manifest(req, name) {
  // React exports package.json; some owners do not. Owner resolution below
  // falls back to the actual entry or direct installed package manifest.
  const path = realpathSync(req.resolve(name + "/package.json"));
  const data = JSON.parse(readFileSync(path, "utf8"));
  if (data.name !== name || typeof data.version !== "string") throw new Error("unexpected manifest for " + name);
  return { path, version: data.version };
}

function ownerEntry(req, root, name) {
  try { return realpathSync(req.resolve(name + "/package.json")); }
  catch {
    try { return realpathSync(req.resolve(name)); }
    catch {
      const path = realpathSync(join(root, "node_modules", name, "package.json"));
      const m = JSON.parse(readFileSync(path, "utf8"));
      if (m.name !== name) throw new Error("unexpected installed owner manifest");
      return path;
    }
  }
}

export function checkReactRuntime(project, owners) {
  if (!Array.isArray(owners) || !owners.length ||
      new Set(owners).size !== owners.length ||
      owners.some(n => typeof n !== "string" || !validName.test(n) || n.split("/").some(x=>x==="."||x==="..") || n==="react" || n==="react-dom")) {
    throw new Error("provide distinct actual client owner package names other than react/react-dom");
  }
  const root = realpathSync(resolve(project));
  const rootManifest = join(root, "package.json");
  JSON.parse(readFileSync(rootManifest, "utf8"));
  const req = createRequire(rootManifest);
  const findings = [], errors = [];
  let base, renderer;
  try { base = manifest(req, "react"); renderer = manifest(req, "react-dom"); }
  catch(e) { return {pass:false, findings, errors:["root React/ReactDOM unavailable: "+e.message]}; }
  if (base.version !== renderer.version) errors.push("root React and ReactDOM versions differ");
  for (const name of ["react-dom", ...owners]) {
    try {
      const source = ownerEntry(req, root, name);
      const actual = manifest(createRequire(source), "react");
      findings.push({ owner:name, source, react:actual });
      if (actual.path !== base.path) errors.push(name+" resolves a different React package identity ("+actual.version+" vs "+base.version+")");
    } catch (e) { errors.push(name+" unresolved actual owner or React dependency: "+e.message); }
  }
  return { pass: errors.length===0, rootReact:base, rootReactDOM:renderer, findings, errors,
    scope: "installed Node resolution identities; verify client bundler resolution, actual owner opening and browser page errors separately" };
}
if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try {
    if (process.argv.length < 4) throw new Error("usage: node check_react_runtime.mjs PROJECT OWNER [OWNER ...]");
    const result = checkReactRuntime(process.argv[2],process.argv.slice(3));
    console.log(JSON.stringify(result,null,2));
    process.exitCode = result.pass ? 0 : 1;
  } catch (error) { console.error("INVALID: "+error.message); process.exitCode=2; }
}
