#!/usr/bin/env python3
"""Check catalog choice, local binding and recorded browser evidence, not actual rendering."""
import argparse
import hashlib
import json
import re
from pathlib import Path

BLOCK_KINDS = {"block-demo", "statistics-demo", "premium-original-demo"}
MODES = {"full", "adapted", "fragment", "fallback", "manual"}
REUSE_EXTENTS = {"full", "adapted", "fragment"}
SCREEN_SCANS = {"shell_navigation", "content_data", "inputs_actions", "states_recovery",
                "responsive_accessibility_motion", "domain_integrations"}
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


def planned_cases(row):
    need(row.get("planned_owner"), "planned installed source owner/adaptation")
    cases = rows(row.get("qa_plan"), "planned QA cases")
    if not cases:
        raise ValueError("planned QA cases must be nonempty")
    result = {}
    for case in cases:
        record(case, "planned QA case")
        cid = need(case.get("id"), "planned QA case ID")
        if cid in result:
            raise ValueError("duplicate planned QA case ID: " + cid)
        result[cid] = (need(case.get("action"), "planned user action"),
                       need(case.get("expected"), "planned observable result"))
    return result


def check_evidence(root, row, expected_catalog_id, planned):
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
    page_errors = rows(ev.get("page_errors"), "observed uncaught page_errors")
    if page_errors:
        raise ValueError("browser release evidence contains uncaught page errors")
    mount = record(ev.get("route_mount"), "observed route mount")
    if mount.get("visible") is not True:
        raise ValueError("expected route landmark/heading was not visibly mounted")
    need(mount.get("locator"), "route landmark/heading locator")
    expected = need(mount.get("expected_name"), "expected route landmark/heading name")
    observed = need(mount.get("observed_name"), "observed route landmark/heading name")
    if " ".join(expected.split()) != " ".join(observed.split()):
        raise ValueError("visible route landmark/heading name does not match expected route")
    need(ev.get("locator"), "observed locator")
    need(ev.get("viewport"), "observed viewport")
    need(ev.get("observation"), "observed behavior")
    cases = rows(ev.get("cases"), "browser cases")
    if not cases:
        raise ValueError("at least one relevant browser case required")
    covered = set()
    for case in cases:
        record(case, "browser case")
        cid = need(case.get("qa_id"), "browser planned QA case ID")
        if cid in covered or cid not in planned:
            raise ValueError("duplicate/unknown browser QA case: " + cid)
        if (need(case.get("action"), "browser action"),
                need(case.get("expected"), "browser expected result")) != planned[cid]:
            raise ValueError("browser case action/expected mismatch for planned QA: " + cid)
        need(case.get("observed"), "browser observed result")
        if case.get("status") != "pass":
            raise ValueError("browser case has no recorded pass")
        covered.add(cid)
    if covered != set(planned):
        raise ValueError("browser evidence misses planned QA cases: " + ", ".join(sorted(set(planned)-covered)))


def check_no_match(value, catalog, candidates, queries, *, block=False):
    """Validate declared alternate search coverage, not whether observations are true."""
    proof = record(value, "structured no-match evidence")
    searches = rows(proof.get("searches"), "no-match searches")
    methods, distinct, families = set(), set(), set()
    known_families = {i.get("family") for i in catalog.values()
                      if i.get("family") and (not block or i["kind"] in BLOCK_KINDS)}
    for search in searches:
        record(search, "no-match search")
        method = search.get("method")
        if method not in {"index", "gallery", "source"}:
            raise ValueError("no-match search method must be index, gallery or source")
        query = need(search.get("query"), "no-match query")
        if query not in queries:
            raise ValueError("no-match query not recorded in decision queries")
        family = search.get("family")
        if family is not None:
            if family not in known_families:
                raise ValueError("unknown no-match search family")
            families.add(family)
        need(search.get("observed"), "specific no-match search observation")
        found = rows(search.get("catalog_ids"), "no-match observed IDs")
        if len(found) != len(set(found)) or any(cid not in candidates or
                (block and catalog[cid]["kind"] not in BLOCK_KINDS) for cid in found):
            raise ValueError("no-match observed IDs must identify screened applicable candidates")
        methods.add(method)
        distinct.add(query.casefold().strip())
    if len(distinct) < 2 or "index" not in methods or not (methods & {"gallery", "source"}) or not families:
        raise ValueError("no-match evidence needs two distinct queries, known neighboring family, index and gallery/source observations")
    if "gallery" not in methods:
        need(proof.get("gallery_unavailable_reason"), "why live gallery could not be inspected")
    need(proof.get("conclusion"), "specific no-match conclusion")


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
    screen_keys, covered_roles = set(), set()
    for screen in screens:
        record(screen, "screen")
        route = need(screen.get("route"), "planned route")
        role = need(screen.get("role"), "screen role")
        if role not in role_names:
            raise ValueError("unknown planned screen role")
        if (route, role) in screen_keys:
            raise ValueError("duplicate planned screen route/role")
        screen_keys.add((route, role))
        covered_roles.add(role)
        need(screen.get("job"), "screen user job")
        ids = rows(screen.get("requirements"), "screen requirements")
        if not ids:
            raise ValueError("screen must enumerate requirements")
        scan = record(screen.get("scan"), "screen capability scan")
        if set(scan) != SCREEN_SCANS:
            raise ValueError("screen scan must cover all named capability categories")
        mapped = set()
        for category, disposition in scan.items():
            if isinstance(disposition, list):
                if not disposition or any(rid not in ids for rid in disposition):
                    raise ValueError("applicable scan category needs screen requirement IDs: " + category)
                mapped.update(disposition)
            else:
                disposition = record(disposition, "scan exclusion")
                need(disposition.get("not_applicable"), "why scan category is not applicable: " + category)
        if mapped != set(ids):
            raise ValueError("screen capability scan misses requirements")
        for rid in ids:
            if rid in seen or rid not in requirements:
                raise ValueError("duplicate/unknown screen requirement")
            seen[rid] = route
    if covered_roles != role_names:
        raise ValueError("plan has in-scope roles without screens")
    if set(seen) != set(requirements):
        raise ValueError("plan screen inventory misses requirements")
    for key in ("assumptions", "gaps_and_tradeoffs", "out_of_scope"):
        for entry in rows(plan.get(key), key):
            need(entry, key+" item")
    return seen


def check_children(root, row, req, decision_by_id, planned, phase):
    """Check the declared material child census, not semantic discovery of omitted controls."""
    census = record(row.get("child_inventory"), "material child inventory")
    if "parent_catalog_id" not in census or census["parent_catalog_id"] != row.get("catalog_id"):
        raise ValueError("child inventory parent catalog ID mismatch")
    parent_symbol = need(census.get("parent_symbol"), "planned parent source symbol")
    need(census.get("source_review"), "actual parent source/control review")
    controls = rows(census.get("controls"), "material child controls")
    if not controls:
        need(census.get("no_material_children_reason"), "why this block has no material child owner")
    if phase == "release" and parent_symbol != row["binding"]["exported_symbol"]:
        raise ValueError("child inventory parent symbol mismatch with actual binding")
    seen, linked = set(), {}
    # A single real scenario may exercise multiple controls; each needs explicit evidence.
    for child in controls:
        record(child, "material child")
        cid = need(child.get("id"), "child control ID")
        if cid in seen:
            raise ValueError("duplicate material child control ID: " + cid)
        seen.add(cid)
        need(child.get("family"), "child capability family")
        need(child.get("behavior"), "distinct required child behavior/state")
        need(child.get("variant"), "actual child variant/anatomy")
        symbol = need(child.get("source_symbol"), "child source symbol or inline expression")
        need(child.get("source_observation"), "actual child source observation")
        case_ids = rows(child.get("qa_ids"), "child QA case IDs")
        if not case_ids or len(case_ids) != len(set(case_ids)) or any(q not in planned for q in case_ids):
            raise ValueError("child QA IDs must be distinct and link to planned parent cases")
        for q in case_ids:
            linked.setdefault(q, set()).add(cid)
        owner = child.get("owner")
        if owner == "parent-owned":
            if row.get("catalog_id") is None:
                raise ValueError("local fallback block cannot claim a catalog-owned child")
            if child.get("child_requirement_id") is not None:
                raise ValueError("parent-owned child must not claim a separate component decision")
        elif owner == "separate-decision":
            target = child.get("child_requirement_id")
            chosen = decision_by_id.get(target)
            if (target not in req or req[target]["scope"] != "component" or not chosen
                    or chosen.get("route") != row.get("route")):
                raise ValueError("separate child must link to same-route component requirement and decision")
            if "catalog_id" not in child or child["catalog_id"] != chosen.get("catalog_id"):
                raise ValueError("separate child exact selected catalog ID mismatch")
            if phase == "release" and symbol != chosen.get("binding", {}).get("exported_symbol"):
                raise ValueError("separate child source symbol mismatch")
        else:
            raise ValueError("child owner must be parent-owned or separate-decision")
    if phase == "release" and linked:
        ev = record(json.loads(project_file(root, row.get("browser_evidence"), "browser_evidence").read_text()),
                    "browser evidence")
        cases = {c["qa_id"]: c for c in ev["cases"]}
        for qa_id, expected_children in linked.items():
            observations = rows(cases[qa_id].get("child_observations"), "child browser observations")
            observed = set()
            for obs in observations:
                record(obs, "child observation")
                cid = need(obs.get("id"), "observed child ID")
                if cid in observed or cid not in expected_children:
                    raise ValueError("duplicate or unlinked observed child ID")
                observed.add(cid)
                need(obs.get("locator"), "actual child browser locator")
                need(obs.get("observed"), "observed child state/interaction")
                if obs.get("status") != "pass":
                    raise ValueError("child interaction has no recorded pass")
            if observed != expected_children:
                raise ValueError("browser evidence misses linked material children for QA: " + qa_id)


def checked_fidelity_files(root, items, label):
    result = {}
    for entry in rows(items, label):
        record(entry, label + " entry")
        path = project_file(root, entry.get("path"), label + " path")
        sha = need(entry.get("sha256"), label + " SHA-256")
        if not re.fullmatch(r"[0-9a-f]{64}", sha) or hashlib.sha256(path.read_bytes()).hexdigest() != sha:
            raise ValueError(label + " SHA-256 mismatch")
        if path in result:
            raise ValueError("duplicate " + label + " path")
        result[path] = path.read_text()
    if not result:
        raise ValueError(label + " must be nonempty")
    return result


def check_source_fidelity(root, row, extent, version):
    """Validate declared original/product evidence, not similarity or semantic fidelity."""
    evidence = record(row.get("source_fidelity"), "source fidelity evidence")
    if evidence.get("catalog_id") != row["catalog_id"] or evidence.get("catalog_version") != version:
        raise ValueError("source fidelity catalog ID/version mismatch")
    need(evidence.get("acquisition"), "reproducible pinned Get Code/CLI acquisition")
    originals = checked_fidelity_files(root, evidence.get("original_files"), "pristine original files")
    products = checked_fidelity_files(root, evidence.get("product_files"), "current product files")
    if originals.keys() & products.keys():
        raise ValueError("pristine original and actual product files must be distinct")
    original_owner = project_file(root, evidence.get("original_owner_source"), "pristine original owner")
    actual_owner = project_file(root, row["binding"]["owner_source"], "actual selected owner")
    if original_owner not in originals or actual_owner not in products:
        raise ValueError("source fidelity manifests must include both actual owner sources")
    dimensions = {"structure", "behavior", "style"}
    reviewed = set()
    retained = set()
    retained_core = False
    children = {x["id"] for x in row.get("child_inventory", {}).get("controls", [])
                if x.get("owner") == "parent-owned"}
    reviewed_children = set()
    for item in rows(evidence.get("regions"), "source fidelity regions"):
        record(item, "source fidelity region")
        need(item.get("region"), "named source region")
        dimension = item.get("dimension")
        if dimension not in dimensions:
            raise ValueError("unknown fidelity dimension")
        reviewed.add(dimension)
        disposition = item.get("disposition")
        if disposition not in {"retained", "adapted", "replaced", "not_applicable"}:
            raise ValueError("unknown fidelity region disposition")
        if disposition == "replaced" and extent in {"full", "adapted"}:
            raise ValueError("substantially replaced source region requires fragment/gap, not full/adapted")
        if disposition != "retained":
            need(item.get("reason"), "specific change or non-applicability reason")
        related = rows(item.get("child_ids", []), "fidelity child IDs")
        if any(c not in children for c in related):
            raise ValueError("fidelity region links unknown parent-owned child")
        if disposition == "not_applicable":
            if related:
                raise ValueError("non-applicable fidelity region cannot cover a child owner")
            continue
        original = project_file(root, item.get("original_file"), "region original file")
        product = project_file(root, item.get("product_file"), "region product file")
        old = need(item.get("original_excerpt"), "original source excerpt")
        new = need(item.get("product_excerpt"), "current product excerpt")
        if original not in originals or product not in products or old not in originals[original] or new not in products[product]:
            raise ValueError("fidelity source excerpts must exist in the hashed original/product files")
        if disposition == "retained":
            if old != new:
                raise ValueError("retained region excerpts do not match")
            retained.add(dimension)
            if dimension == "structure" and original == original_owner and product == actual_owner:
                retained_core = True
        reviewed_children.update(related)
    if reviewed != dimensions:
        raise ValueError("source fidelity must account for structure, behavior and style")
    if not retained or (extent in {"full", "adapted"} and not retained_core):
        raise ValueError("source fidelity requires actual retained source/JSX regions, not an all-rewritten owner")
    if reviewed_children != children:
        raise ValueError("source fidelity misses parent-owned child regions")
    comparison = record(evidence.get("browser_comparison"), "original/product browser comparison")
    if comparison.get("method") != "browser":
        raise ValueError("source fidelity requires actual browser comparison")
    before = record(comparison.get("original"), "original browser state")
    after = record(comparison.get("product"), "product browser state")
    for state in (before, after):
        for field in ("route", "viewport", "theme", "state", "observation"):
            need(state.get(field), "comparison " + field)
    for field in ("viewport", "theme", "state"):
        if before[field] != after[field]:
            raise ValueError("source fidelity comparison must use same viewport/theme/state")
    if after["route"] != row["route"]:
        raise ValueError("source fidelity product route mismatch")
    if project_file(root, before.get("artifact"), "original browser artifact") == project_file(root, after.get("artifact"), "product browser artifact"):
        raise ValueError("source fidelity needs distinct original/product browser artifacts")
    need(comparison.get("differences"), "observed allowed differences and rationale")
    reviewer = record(evidence.get("reviewer"), "independent fidelity reviewer")
    need(reviewer.get("name"), "reviewer identity")
    if reviewer.get("independent") is not True or reviewer.get("disposition") != extent:
        raise ValueError("independent source fidelity disposition must match reuse extent")
    need(reviewer.get("observation"), "independent review of source and same-state browser fidelity")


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
    plan_routes = check_plan(ledger, req)
    seen, errors = set(), []
    decision_by_id = {r.get("requirement_id"): r for r in decisions if isinstance(r, dict)}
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
            # Complex bindings do not grant a new reuse extent or waive block screening.
            extent = row.get("reuse_extent") if mode == "manual" else mode
            if mode == "manual" and extent not in REUSE_EXTENTS:
                raise ValueError("manual binding requires explicit full/adapted/fragment reuse_extent")
            need(row.get("route"), "consumer route")
            if row["route"] != plan_routes[rid]:
                raise ValueError("decision route does not match planned screen")
            planned = planned_cases(row)
            binding = record(row.get("binding"), "binding") if phase == "release" else None
            screens = rows(row.get("screened"), "screened variants")
            candidates = {}
            for screen in screens:
                record(screen, "screening")
                cid = need(screen.get("catalog_id"), "screened catalog ID")
                if cid not in catalog or cid in candidates:
                    raise ValueError("unknown/duplicate screened catalog ID: " + cid)
                if screen.get("result") not in {"fit", "fragment-fit", "gap"}:
                    raise ValueError("screened candidate must have fit/fragment-fit/gap result")
                need(screen.get("source_observation"), "source observation")
                need(screen.get("behavior_observation"), "behavior observation")
                if screen["result"] in {"gap", "fragment-fit"}:
                    need(screen.get("behavior_gap"), "specific behavior gap")
                if screen["result"] == "fragment-fit":
                    if catalog[cid]["kind"] not in BLOCK_KINDS:
                        raise ValueError("fragment-fit is for partially fitting catalog blocks; screen a standalone leaf for its actual behavior")
                    need(screen.get("fragment_source"), "specific retained fragment source")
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
                if len(block_ids) != len(set(block_ids)):
                    raise ValueError("duplicate full-block candidate IDs")
                if set(block_ids) != {cid for cid in candidates if catalog[cid]["kind"] in BLOCK_KINDS}:
                    raise ValueError("full-block screening omits screened catalog block candidates")
                if not block_ids:
                    need(full.get("no_match_reason"), "full-block no-match reason")
                    check_no_match(full.get("no_match_evidence"), catalog, candidates,
                                   searched, block=True)
                if extent in {"fallback", "fragment"}:
                    if any(candidates[cid]["result"] == "fit" for cid in block_ids):
                        raise ValueError("fitting complete block was bypassed")
            if extent == "fallback":
                if selected is not None:
                    raise ValueError("fallback must not claim catalog ID")
                if any(c["result"] == "fit" for c in candidates.values()):
                    raise ValueError("fallback bypasses a screened compatible catalog item")
                need(row.get("fallback_reason"), "fallback behavior gap or no-match reason")
                need(row.get("fallback_owner"), "fallback owner")
                if not candidates and req[rid]["scope"] != "block":
                    check_no_match(row.get("no_match_evidence"), catalog, candidates, searched)
                # External/local fallback still has an actual recorded code consumer.
                if phase == "release":
                    check_binding(root, binding, "manual" if binding.get("manual_trace") else "full")
            else:
                if selected not in candidates:
                    raise ValueError("selected exact catalog ID must be screened and fit")
                result = candidates[selected]["result"]
                if extent == "fragment" and catalog[selected]["kind"] in BLOCK_KINDS:
                    if result != "fragment-fit":
                        raise ValueError("selected catalog block fragment must be screened as fragment-fit")
                elif result != "fit":
                    raise ValueError("selected exact catalog ID must be screened and fit; fragment-fit cannot claim full/adapted reuse")
                if req[rid]["scope"] == "block" and extent in {"full", "adapted"} and (catalog[selected]["kind"] not in BLOCK_KINDS or selected not in block_ids):
                    raise ValueError("full or adapted block reuse needs selected full-block screening ID")
                provenance = record(row.get("provenance"), "catalog provenance")
                if provenance.get("catalog_id") != selected:
                    raise ValueError("provenance ID mismatch")
                need(provenance.get("source"), "public Get Code/CLI source")
                need(provenance.get("retained"), "retained source behavior/anatomy")
                if extent in {"adapted", "fragment"} or mode == "manual":
                    need(provenance.get("changes"), "adaptation/fragment/manual changes")
                if extent == "fragment":
                    need(row.get("fragment_reason"), "fragment rather than full block reason")
                if phase == "release":
                    check_binding(root, binding, "manual" if binding.get("manual_trace") or mode == "manual" else extent)
            if phase == "release":
                check_evidence(root, row, selected, planned)
            if req[rid]["scope"] == "block":
                check_children(root, row, req, decision_by_id, planned, phase)
            if phase == "release" and extent != "fallback":
                check_source_fidelity(root, row, extent, ledger["catalog_version"])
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
