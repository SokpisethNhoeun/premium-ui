#!/usr/bin/env python3
"""Check catalog choice, local binding and recorded browser evidence, not actual rendering."""
import argparse
import json
import re
from pathlib import Path

BLOCK_KINDS = {"block-demo", "statistics-demo", "premium-original-demo"}
MODES = {"full", "adapted", "fragment", "fallback", "manual"}
IDENT = r"[A-Za-z_$][\w$]*"
CODE_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs"}


def need(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be nonempty text")
    return value.strip()


def rows(value, name):
    if not isinstance(value, list):
        raise ValueError(f"{name} must be a list")
    return value


def record(value, name):
    if not isinstance(value, dict):
        raise ValueError(f"{name} must be an object")
    return value


def project_file(root, value, name):
    value = need(value, name)
    p = Path(value)
    resolved = (root / p).resolve()
    if p.is_absolute() or ".." in p.parts or not resolved.is_relative_to(root):
        raise ValueError(f"{name} must stay inside the project")
    if not resolved.is_file():
        raise ValueError(f"{name} does not exist: {value}")
    return resolved


def clean(text):
    # Conservative lexical preflight. Complex wrappers use a recorded manual trace.
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?m)^\s*//[^\n]*", "", text)


def import_bindings(source, specifier):
    found = set()
    rx = r"\bimport(?!\s+type\b)\s*([^;]*?)\s*from\s*(['\"])" + re.escape(specifier) + r"\2"
    for clause, _ in re.findall(rx, source, re.S):
        named = re.search(r"\{([^}]*)\}", clause)
        if named:
            for item in named[1].split(","):
                m = re.fullmatch(r"\s*(" + IDENT + r")(?:\s+as\s+(" + IDENT + r"))?\s*", item)
                if m:
                    found.add((m[1], m[2] or m[1]))
        default = re.match(r"^\s*(" + IDENT + r")\s*(?:,|$)", clause)
        if default:
            found.add(("default", default[1]))
    return found


def exported(source, symbol):
    if symbol == "default":
        return bool(re.search(r"\bexport\s+default\b", source))
    if re.search(r"\bexport\s+(?:async\s+)?(?:function|const|let|var|class)\s+" + re.escape(symbol) + r"\b", source):
        return True
    for clause in re.findall(r"\bexport\s*\{([^}]*)\}", source):
        for item in clause.split(","):
            m = re.fullmatch(r"\s*(" + IDENT + r")(?:\s+as\s+(" + IDENT + r"))?\s*", item)
            if m and (m[2] or m[1]) == symbol:
                return True
    return False


def check_binding(root, binding, mode):
    owner = project_file(root, binding.get("owner_source"), "owner_source")
    caller = project_file(root, binding.get("consumer_source"), "consumer_source")
    if owner.suffix not in CODE_SUFFIXES or caller.suffix not in CODE_SUFFIXES:
        raise ValueError("owner and consumer must be code files")
    symbol = need(binding.get("exported_symbol"), "exported_symbol")
    local = need(binding.get("imported_symbol"), "imported_symbol")
    spec = need(binding.get("import_specifier"), "import_specifier")
    if not re.fullmatch(IDENT, symbol) or not re.fullmatch(IDENT, local):
        raise ValueError("symbol must be a named/default export or static local identifier")
    if mode == "manual":
        trace = project_file(root, binding.get("manual_trace"), "manual_trace")
        details = record(json.loads(trace.read_text()), "manual trace")
        for field in ("owner_source", "consumer_source", "exported_symbol", "imported_symbol", "import_specifier"):
            if details.get(field) != binding[field]:
                raise ValueError("manual trace binding mismatch: " + field)
        chain = rows(details.get("chain"), "manual import/render chain")
        if not chain:
            raise ValueError("manual trace needs actual import/render chain")
        paths = []
        for hop in chain:
            record(hop, "manual chain step")
            paths.append(project_file(root, hop.get("source"), "manual chain source"))
            need(hop.get("observation"), "manual chain observation")
        if paths[0] != caller or paths[-1] != owner:
            raise ValueError("manual trace must connect recorded consumer to owner")
        return
    if owner == caller:
        raise ValueError("record a separate imported consumer or use manual trace")
    if not spec.startswith("."):
        raise ValueError("alias/package/re-export imports require manual trace")
    raw = (caller.parent / spec).resolve()
    possible = {raw} | {raw.with_suffix(s) for s in CODE_SUFFIXES} | {raw / ("index" + s) for s in CODE_SUFFIXES}
    if owner not in possible or not raw.is_relative_to(root):
        raise ValueError("import specifier does not resolve to recorded owner")
    o, c = clean(owner.read_text()), clean(caller.read_text())
    if not exported(o, symbol):
        raise ValueError("recorded owner lacks apparent runtime export")
    if (symbol, local) not in import_bindings(c, spec):
        raise ValueError("recorded consumer lacks apparent imported symbol from owner")
    if not re.search(r"<" + re.escape(local) + r"(?=[\s/>])", c):
        raise ValueError("recorded consumer lacks apparent JSX invocation of imported symbol")


def check_evidence(root, row, expected_catalog_id):
    p = project_file(root, row.get("browser_evidence"), "browser_evidence")
    ev = record(json.loads(p.read_text()), "browser evidence")
    if ev.get("method") != "browser" or ev.get("status") != "pass":
        raise ValueError("browser evidence needs recorded browser pass; static screenshots/source alone do not pass")
    if ev.get("requirement_id") != row["requirement_id"] or ev.get("catalog_id") != expected_catalog_id:
        raise ValueError("browser evidence requirement/catalog ID mismatch")
    if need(ev.get("route"), "browser route") != row["route"]:
        raise ValueError("browser evidence route mismatch")
    if need(ev.get("consumer_source"), "browser consumer") != row["binding"]["consumer_source"]:
        raise ValueError("browser evidence consumer mismatch")
    need(ev.get("locator"), "observed locator")
    need(ev.get("viewport"), "observed viewport")
    need(ev.get("observation"), "observed behavior")
    cases = rows(ev.get("cases"), "browser cases")
    if not cases:
        raise ValueError("at least one relevant browser case required")
    for case in cases:
        record(case, "browser case")
        need(case.get("action"), "browser action")
        need(case.get("observed"), "browser observed result")
        if case.get("status") != "pass":
            raise ValueError("browser case has no recorded pass")


def check_plan(ledger, requirements):
    """Validate the pre-build screen/role inventory and mandatory acceptance plan."""
    plan = record(ledger.get("plan"), "pre-implementation plan")
    need(plan.get("product"), "product goal")
    need(plan.get("original_brief"), "original user brief")
    need(plan.get("scope"), "scope and boundary")
    need(plan.get("data_contract"), "data/API or clearly simulated contract")
    need(plan.get("design_direction"), "design direction and monochrome/brand decision")
    roles = rows(plan.get("roles"), "roles")
    if not roles:
        raise ValueError("plan roles must be nonempty")
    role_names = {need(r, "role") for r in roles}
    if len(role_names) != len(roles):
        raise ValueError("duplicate role")
    screens = rows(plan.get("screens"), "screen inventory")
    if not screens:
        raise ValueError("plan needs at least one screen")
    seen = {}
    for screen in screens:
        record(screen, "screen")
        route = need(screen.get("route"), "planned route")
        role = need(screen.get("role"), "screen role")
        if role not in role_names:
            raise ValueError("unknown planned screen role")
        need(screen.get("job"), "screen user job")
        ids = rows(screen.get("requirements"), "screen requirements")
        if not ids:
            raise ValueError("screen must enumerate requirements")
        for rid in ids:
            if rid in seen or rid not in requirements:
                raise ValueError("duplicate/unknown screen requirement")
            seen[rid] = route
    if set(seen) != set(requirements):
        raise ValueError("plan screen inventory misses requirements")
    for key in ("assumptions", "gaps_and_tradeoffs", "out_of_scope"):
        for entry in rows(plan.get(key), key):
            need(entry, key+" item")
    return seen


def verify(root, index, ledger, phase="release"):
    root = Path(root).resolve()
    items = index.get("items", [])
    catalog = {i["id"]: i for i in items}
    if len(catalog) != len(items):
        raise ValueError("duplicate catalog IDs in index")
    if ledger.get("catalog_version") != index.get("source", {}).get("version"):
        raise ValueError("catalog version does not match index")
    requirements = rows(ledger.get("requirements"), "requirements")
    decisions = rows(ledger.get("decisions"), "decisions")
    req = {}
    for item in requirements:
        record(item, "requirement")
        rid = need(item.get("id"), "requirement id")
        if rid in req:
            raise ValueError("duplicate requirement: " + rid)
        if item.get("scope") not in {"block", "component"}:
            raise ValueError("scope must be block or component")
        need(item.get("behavior"), "requirement behavior")
        req[rid] = item
    if not req:
        raise ValueError("requirement list must not be empty")
    if phase not in {"plan", "release"}:
        raise ValueError("phase must be plan or release")
    plan_routes = check_plan(ledger, req) if phase == "plan" or "plan" in ledger else None
    seen, errors = set(), []
    for row in decisions:
        record(row, "decision")
        rid = row.get("requirement_id")
        try:
            if rid not in req or rid in seen:
                raise ValueError("unknown/duplicate decision requirement")
            seen.add(rid)
            mode = row.get("mode")
            if mode not in MODES:
                raise ValueError("unknown reuse mode")
            need(row.get("route"), "consumer route")
            if plan_routes is not None and row["route"] != plan_routes[rid]:
                raise ValueError("decision route does not match planned screen")
            if phase == "plan":
                need(row.get("planned_owner"), "planned installed source owner/adaptation")
                cases = rows(row.get("qa_plan"), "planned QA cases")
                if not cases:
                    raise ValueError("planned QA cases must be nonempty")
                for case in cases:
                    record(case, "planned QA case")
                    need(case.get("action"), "planned user action")
                    need(case.get("expected"), "planned observable result")
            binding = record(row.get("binding"), "binding") if phase == "release" else None
            screens = rows(row.get("screened"), "screened variants")
            candidates = {}
            for screen in screens:
                record(screen, "screening")
                cid = need(screen.get("catalog_id"), "screened catalog ID")
                if cid not in catalog or cid in candidates:
                    raise ValueError("unknown/duplicate screened catalog ID: " + cid)
                if screen.get("result") not in {"fit", "gap"}:
                    raise ValueError("screened candidate must have fit/gap result")
                need(screen.get("source_observation"), "source observation")
                need(screen.get("behavior_observation"), "behavior observation")
                if screen["result"] == "gap":
                    need(screen.get("behavior_gap"), "specific behavior gap")
                candidates[cid] = screen
            searched = rows(row.get("queries"), "catalog search queries")
            if not searched:
                raise ValueError("record catalog search queries")
            for query in searched:
                need(query, "catalog query")
            selected = row.get("catalog_id")
            if req[rid]["scope"] == "block":
                full = record(row.get("full_block_screen"), "full block screening")
                need(full.get("query"), "full-block query")
                block_ids = rows(full.get("catalog_ids"), "full-block screened IDs")
                if any(cid not in candidates or catalog[cid]["kind"] not in BLOCK_KINDS for cid in block_ids):
                    raise ValueError("full-block screening must refer to inspected catalog block candidates")
                if not block_ids:
                    need(full.get("no_match_reason"), "full-block no-match reason")
                if mode != "full" and (mode == "fallback" or selected not in block_ids or mode == "fragment"):
                    if any(candidates[cid]["result"] == "fit" for cid in block_ids):
                        raise ValueError("fitting complete block was bypassed")
            if mode == "fallback":
                if selected is not None:
                    raise ValueError("fallback must not claim catalog ID")
                if any(c["result"] == "fit" for c in candidates.values()):
                    raise ValueError("fallback bypasses a screened compatible catalog item")
                need(row.get("fallback_reason"), "fallback behavior gap or no-match reason")
                need(row.get("fallback_owner"), "fallback owner")
                # External/local fallback still has an actual recorded code consumer.
                if phase == "release":
                    check_binding(root, binding, "manual" if binding.get("manual_trace") else "full")
            else:
                if selected not in candidates or candidates[selected]["result"] != "fit":
                    raise ValueError("selected exact catalog ID must be screened and fit")
                if req[rid]["scope"] == "block" and mode in {"full", "adapted"} and (catalog[selected]["kind"] not in BLOCK_KINDS or selected not in block_ids):
                    raise ValueError("full or adapted block reuse needs selected full-block screening ID")
                provenance = record(row.get("provenance"), "catalog provenance")
                if provenance.get("catalog_id") != selected:
                    raise ValueError("provenance ID mismatch")
                need(provenance.get("source"), "public Get Code/CLI source")
                need(provenance.get("retained"), "retained source behavior/anatomy")
                if mode in {"adapted", "fragment", "manual"}:
                    need(provenance.get("changes"), "adaptation/fragment/manual changes")
                if mode == "fragment":
                    need(row.get("fragment_reason"), "fragment rather than full block reason")
                if phase == "release":
                    check_binding(root, binding, mode)
            if phase == "release":
                check_evidence(root, row, selected)
        except (ValueError, KeyError, TypeError, OSError) as e:
            errors.append(f"{rid}: {e}")
    errors.extend(f"{rid}: missing reuse decision" for rid in sorted(req.keys() - seen))
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("project", type=Path)
    p.add_argument("ledger", type=Path)
    p.add_argument("--phase", choices=["plan", "release"], default="release", help="plan validates before coding; release requires actual local binding and browser evidence")
    p.add_argument("--index", type=Path, default=Path(__file__).resolve().parent.parent / "references/premium-ui-index.json")
    a = p.parse_args()
    try:
        errors = verify(a.project, json.loads(a.index.read_text()), json.loads(a.ledger.read_text()), phase=a.phase)
    except (ValueError, KeyError, TypeError, OSError) as e:
        errors = [str(e)]
    if errors:
        for error in errors:
            print("FAIL:", error)
        return 1
    if a.phase == "plan":
        print("PASS: planned scope, screen inventory, catalog screening and observable QA cases present; not implementation or runtime evidence.")
    else:
        print("PASS: catalog ledger, apparent binding or manual trace, and browser evidence records present. Not proof of provenance or actual runtime rendering.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
