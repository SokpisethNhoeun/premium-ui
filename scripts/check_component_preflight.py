#!/usr/bin/env python3
"""Check selected component owners' local prerequisites before scaffolding.

The manifest is an agent-recorded plan, not a dependency resolver. A pass proves
selected component files/direct package declarations and installed metadata only.
Optional --bindings checks named code files, apparent non-type-only import specifiers and explicit static JSX caller tags. Top-sheet bindings support the documented centered Dialog adapter or explicit sheet-side-top kind with named actual owner source/import. Neither mode proves API compatibility, runtime use, hydration, build, licensing or UI.
"""
import argparse
import json
import re
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

PACKAGE = re.compile(r"^(?:@[a-z0-9_.-]+/)?[a-z0-9_.-]+$")

CODE_SUFFIXES = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte", ".html"}
IMPORT = re.compile(r"""(?:\b(?:import|export)(?!\s+type\b)\s*(?:[^;]*?\bfrom\s*)?|\b(?:import|require)\s*\(\s*)['"]([^'"]+)['"]""")

def source_path(root, relative):
    if not isinstance(relative, str) or not relative:
        raise ValueError("A source path must be a nonempty string")
    path = Path(relative)
    target = (root / path).resolve()
    if path.is_absolute() or ".." in path.parts or not target.is_relative_to(root):
        raise ValueError(f"Component source must remain in the selected project: {relative}")
    return target

def without_comments(text):
    # Deliberately a lexical check, not a JavaScript/TypeScript parser.
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    return re.sub(r"(?m)^\s*//[^\n]*", "", text)


def apparent_imports(text):
    return set(IMPORT.findall(without_comments(text)))


def render_binding_errors(root, bindings):
    """Static JSX caller hints; aliases/dynamic wrappers need manual trace."""
    if not isinstance(bindings, list):
        raise ValueError("render_bindings must be a list")
    errors = []
    for binding in bindings:
        if not isinstance(binding, dict) or set(binding) != {"source", "import", "tag"}:
            raise ValueError("render_binding requires source, import and tag")
        tag, import_name = binding["tag"], binding["import"]
        if not isinstance(tag, str) or not re.fullmatch(r"[A-Z][A-Za-z0-9_$]*(?:\.[A-Za-z_$][A-Za-z0-9_$]*)*", tag):
            raise ValueError("render_binding.tag must be a static component JSX name")
        if not isinstance(import_name, str) or not import_name.strip():
            raise ValueError("render_binding.import must be nonempty")
        path = source_path(root, binding["source"])
        if not path.is_file() or path.suffix.lower() not in CODE_SUFFIXES:
            errors.append(f"{binding['source']}: JSX caller source missing")
            continue
        source = path.read_text()
        imported = apparent_imports(source)
        if not any(x == import_name or x.startswith(import_name + "/") for x in imported):
            errors.append(f"{import_name}: no apparent runtime import in {binding['source']}")
        if not re.search(r"<" + re.escape(tag) + r"(?=[\s/>])", without_comments(source)):
            errors.append(f"<{tag}>: no apparent static JSX invocation in {binding['source']}")
    return errors

def stylesheet_binding_errors(root, bindings, packages):
    """Lexical verification of planned package CSS imports; not build or animation proof."""
    if not isinstance(bindings, list):
        raise ValueError("stylesheet_bindings must be a list")
    errors = []
    for binding in bindings:
        if not isinstance(binding, dict) or set(binding) != {"source", "import"}:
            raise ValueError("stylesheet_binding requires source and import")
        name = binding["import"]
        if not isinstance(name, str) or not name.strip():
            raise ValueError("stylesheet_binding.import must be nonempty")
        if not any(name == package or name.startswith(package + "/") for package in packages):
            errors.append(f"{name}: stylesheet package/version not recorded in owner plan")
        file = source_path(root, binding["source"])
        if not file.is_file() or file.suffix.lower() != ".css":
            errors.append(f"{binding['source']}: planned CSS source missing")
            continue
        source = re.sub(r"/\*.*?\*/", "", file.read_text(), flags=re.S)
        imports = re.findall(r"""@import\s+(?:url\(\s*)?['"]([^'"]+)['"]""", source)
        if name not in imports:
            errors.append(f"{name}: no apparent CSS @import in {binding['source']}")
    return errors


def jsx_opening_tags(text, tag):
    """Static opening tag scanner; respect quoted attributes and JSX braces.
    Not a JS parser; dynamic/ambiguous callers still need manual proof.
    """
    tags=[]
    for m in re.finditer(r"<"+re.escape(tag)+r"(?=[\s/>])",text):
        quote=None; escaped=False; depth=0
        for i in range(m.end(),len(text)):
            c=text[i]
            if quote:
                if escaped:escaped=False
                elif c=="\\":escaped=True
                elif c==quote:quote=None
            elif c in ("'",'"','`'):quote=c
            elif c=="{":depth+=1
            elif c=="}":depth=max(0,depth-1)
            elif c==">" and depth==0:
                tags.append(text[m.start():i+1]);break
    return tags

def direct_sheet_top_class_tokens(tag,text):
    """Literal class, unique immutable string, or supported shared-motion const + suffix.
    Only existing non-positioning motion classes are allowed in the shared
    constant. Arbitrary conditional classes need actual manual tracing.
    """
    literal=re.search(r"""\bclassName\s*=\s*(['"])(.*?)\1""",tag,re.S)
    if literal:return literal[2].split()
    composed=re.search(r"""\bclassName\s*=\s*\{\s*([A-Za-z_$][\w$]*)\s*\+\s*(['"])(.*?)\2\s*\}""",tag,re.S)
    if not composed:
        # Static product prefix + unique shared motion literal + exact
        # open-owner committed branch. No arbitrary expression evaluation.
        prefix=re.search(r"""\bclassName\s*=\s*\{\s*(['"])([^'"]*)\1\s*\+\s*([A-Za-z_$][\w$]*)\s*\+\s*\(\s*[A-Za-z_$][\w$]*\s*\?\s*(['"])([^'"]*)\4\s*:\s*(['"])([^'"]*)\6\s*\)\s*\}""",tag)
        if prefix:
            literal,name,yes,no=prefix[2],prefix[3],prefix[5],prefix[7]
            if not literal or not literal[-1].isspace() or yes!=" premium-committed-release" or no!="":return None
            if len(re.findall(r"\b(?:const|let|var)\s+"+re.escape(name)+r"\b",text))!=1:return None
            declarations=re.findall(r"\bconst\s+"+re.escape(name)+r"\s*=\s*([^;\n]+);",text)
            if len(declarations)!=1:return None
            value=re.fullmatch(r"""(['"])([^'"]*)\1""",declarations[0].strip())
            if not value:return None
            shared=value[2].split()
            if not shared or not set(shared)<={"premium-overlay-motion-owner","premium-guard-exit-owner"}:return None
            return literal.split()+shared+yes.split()
        # A unique immutable plain string has the same static semantics as a
        # direct literal. Never resolve arbitrary expressions or mutable aliases.
        direct=re.search(r"\bclassName\s*=\s*\{\s*([A-Za-z_$][\w$]*)\s*\}",tag)
        if not direct:return None
        name=direct[1]
        if len(re.findall(r"\b(?:const|let|var)\s+"+re.escape(name)+r"\b",text))!=1:return None
        declarations=re.findall(r"\bconst\s+"+re.escape(name)+r"\s*=\s*([^;\n]+);",text)
        if len(declarations)!=1:return None
        value=re.fullmatch(r"""(['"])([^'"]*)\1""",declarations[0].strip())
        if not value:return None
        return value[2].split()
    name,suffix=composed[1],composed[3]
    if not suffix or not suffix[0].isspace():return None
    if len(re.findall(r"\b(?:const|let|var)\s+"+re.escape(name)+r"\s*=",text))!=1:return None
    declarations=re.findall(r"\bconst\s+"+re.escape(name)+r"\s*=\s*([^;\n]+);",text)
    if len(declarations)!=1:return None
    expr=declarations[0].strip()
    match=re.fullmatch(r"""(['"])([^'"]*)\1(?:\s*\+\s*\(\s*[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*)*\s*\?\s*(['"])([^'"]*)\3\s*:\s*(['"])([^'"]*)\5\s*\))?""",expr)
    if not match:return None
    base,yes,no=match[2],match[4] or "",match[6] or ""
    if any(branch and not branch[0].isspace() for branch in (yes,no)):return None
    allowed={"premium-overlay-motion-owner","premium-guard-exit-owner","premium-committed-release"}
    tokens=(base+" "+yes+" "+no).split()
    if not tokens or not set(tokens)<=allowed:return None
    return tokens+suffix.split()

def sheet_side_top_errors(root,binding):
    """Compatible official static SheetContent side=top binding, not centered Dialog adapter."""
    if set(binding)!={"source","marker","kind","owner_source","owner_import"}:
        raise ValueError("sheet-side-top requires source, marker, kind, owner_source, owner_import")
    marker=binding["marker"]; imp=binding["owner_import"]
    if not isinstance(marker,str) or not marker or any(c.isspace() for c in marker):
        raise ValueError("top-sheet marker must be one class token")
    if not isinstance(imp,str) or not imp:
        raise ValueError("owner_import must be nonempty")
    caller=source_path(root,binding["source"]);owner=source_path(root,binding["owner_source"])
    if not caller.is_file() or not owner.is_file():return ["Sheet top caller or named owner source missing"]
    stem=owner.with_suffix("")
    if imp.startswith("@/"):
        mapped=(root/imp[2:]).resolve()
    elif imp.startswith("."):
        mapped=(caller.parent/imp).resolve()
    else:
        return ["Sheet owner alias requires manual source resolution"]
    if mapped!=stem:return ["Sheet owner import does not resolve to the named source"]
    t=without_comments(caller.read_text());o=without_comments(owner.read_text())
    imports=re.findall(r"""\bimport\s*\{([^}]*)\}\s*from\s*(['"])"""+re.escape(imp)+r"""\2""",t,re.S)
    imported=any(any(part.strip()=="SheetContent" for part in names.split(",")) for names,_ in imports)
    errors=[]
    if not imported:errors.append("Actual caller lacks unaliased named SheetContent import from named owner")
    matches=[]
    for tag in jsx_opening_tags(t,"SheetContent"):
        tokens=direct_sheet_top_class_tokens(tag,t)
        if tokens and marker in tokens:matches.append((tag,tokens))
    if len(matches)!=1:return errors+["Expected exactly one literal, immutable string or supported direct shared-motion SheetContent top marker caller"]
    tag,tokens=matches[0]
    if not re.search(r"""\bside\s*=\s*(['"])top\1""",tag):
        errors.append("Actual SheetContent must specify literal side=top")
    # Verify the actual maintained owner's declared top-specific positioning branch.
    sides=re.findall(r"""\bside\s*===\s*(['"])top\1\s*&&\s*(['"])(.*?)\2""",o,re.S)
    if not re.search(r"\bfunction\s+SheetContent\b",o) or len(sides)!=1:
        errors.append("Named owner lacks a single statically verifiable SheetContent top branch")
    else:
        branch=set(sides[0][2].split())
        if not any(x.startswith("top-") for x in branch) or not ("inset-x-0" in branch or (any(x.startswith("left-") for x in branch) and any(x.startswith("right-") for x in branch))):
            errors.append("Named top-side owner branch lacks explicit top and lateral anchoring")
    if any(("-50%" in x or "-1/2" in x) and x.startswith(("translate-","top-","left-")) for x in tokens):
        errors.append("Sheet top caller still declares center translation/position")
    return errors

def top_sheet_errors(root, binding):
    """Lexical guard for the documented static shadcn Dialog caller variant.
    Does not parse dynamic class composition or establish rendered geometry.
    """
    if not isinstance(binding, dict):
        raise ValueError("top_sheet_binding must be an object")
    if binding.get("kind")=="sheet-side-top":
        return sheet_side_top_errors(root,binding)
    if set(binding) != {"source", "marker"}:
        raise ValueError("Dialog top_sheet_binding requires source and marker; use sheet-side-top kind for documented SheetContent")
    marker = binding["marker"]
    if not isinstance(marker, str) or not marker or any(c.isspace() for c in marker):
        raise ValueError("top_sheet_binding.marker must be one class token")
    path = source_path(root, binding["source"])
    if not path.is_file():
        return ["Top-sheet caller source missing"]
    # Match literal className directly on DialogContent; dynamic variants require manual verification.
    text = re.sub(r"/\*.*?\*/", "", path.read_text(), flags=re.S)
    text = re.sub(r"(?m)^\s*//[^\n]*", "", text)
    matches = [m[1].split() for m in re.findall(r"""<DialogContent\b[^>]*?\bclassName\s*=\s*(['"])(.*?)\1""", text, flags=re.S) if marker in m[1].split()]
    if len(matches) != 1:
        return ["Expected exactly one literal DialogContent caller with top-sheet marker; dynamic/ambiguous variant requires manual verification"]
    tokens = set(matches[0])
    errors = []
    for token in ("translate-x-0", "translate-y-0", "w-auto"):
        if token not in tokens:
            errors.append(f"Top-sheet caller missing {token}; do not layer CSS transform/translate over centered defaults")
    for prefix in ("top-", "left-", "right-", "max-w-"):
        if not any(t.startswith(prefix) for t in tokens):
            errors.append(f"Top-sheet caller missing explicit {prefix} variant")
    if any("-50%" in t and (t.startswith("translate-") or t.startswith("top-") or t.startswith("left-")) for t in tokens):
        errors.append("Top-sheet caller still declares a center translation/position")
    return errors


def checks(root, rows, require_bindings=False):
    root = Path(root).resolve()
    package_file = root / "package.json"
    package = json.loads(package_file.read_text()) if package_file.is_file() else {}
    declared = {**package.get("dependencies", {}), **package.get("devDependencies", {})}
    results = []
    for row in rows:
        if not isinstance(row, dict):
            raise ValueError("Each capability must be an object")
        if "deviation_approved" in row and not isinstance(row["deviation_approved"], bool):
            raise ValueError("deviation_approved must be a boolean")
        if not isinstance(row.get("packages", {}), dict) or not isinstance(row.get("sources", []), list):
            raise ValueError("packages must be an object; sources must be a list")
        owner = row.get("owner")
        if not isinstance(owner, str) or not owner.strip():
            raise ValueError("Each capability requires a named owner")
        capability = row.get("capability")
        if not isinstance(capability, str) or not capability.strip():
            raise ValueError("Each owner requires a capability")
        errors = []
        if "stylesheet_bindings" in row:
            errors.extend(stylesheet_binding_errors(root, row["stylesheet_bindings"], row.get("packages", {})))
        if "top_sheet_binding" in row:
            errors.extend(top_sheet_errors(root, row["top_sheet_binding"]))
        for name, expected in row.get("packages", {}).items():
            if not isinstance(name, str) or not PACKAGE.fullmatch(name) or any(part in {".", ".."} for part in name.split("/")):
                raise ValueError(f"Invalid package name: {name}")
            if not isinstance(expected, str) or not expected.strip() or expected == "*":
                raise ValueError(f"{name}: record the actual selected version, not a wildcard")
            if name not in declared:
                errors.append(f"{name}: missing direct declaration")
            meta = root / "node_modules" / name / "package.json"
            if not meta.is_file():
                errors.append(f"{name}: installed metadata not found")
            else:
                installed = json.loads(meta.read_text()).get("version")
                if installed != expected:
                    errors.append(f"{name}: installed {installed!r}, planned {expected!r}")
        for relative in row.get("sources", []):
            target = source_path(root, relative)
            if not target.is_file():
                errors.append(f"{relative}: selected component source missing")
        if "source_required" in row and not isinstance(row["source_required"], bool):
            raise ValueError("source_required must be a boolean")
        if row.get("source_required") and not any(source_path(root, p).suffix.lower() in CODE_SUFFIXES for p in row.get("sources", [])):
            errors.append("Selected source-distributed owner requires actual component code, not a reference note")
        if require_bindings:
            implementation = row.get("implementation_sources", [])
            expected_imports = row.get("required_imports", [])
            if not isinstance(implementation, list) or not isinstance(expected_imports, list):
                raise ValueError("implementation_sources and required_imports must be lists")
            observed = set()
            if not implementation:
                errors.append("No implementation source recorded")
            for relative in implementation:
                path = source_path(root, relative)
                if not path.is_file() or path.suffix.lower() not in CODE_SUFFIXES:
                    errors.append(f"{relative}: implementation code file missing or not code")
                else:
                    observed.update(apparent_imports(path.read_text()))
            if (row.get("packages") or row.get("source_required")) and not expected_imports:
                errors.append("No required runtime owner imports recorded")
            for name in expected_imports:
                if not isinstance(name, str) or not name.strip():
                    raise ValueError("Required import names must be nonempty strings")
                if not any(item == name or item.startswith(name + "/") for item in observed):
                    errors.append(f"{name}: no apparent runtime import in named implementation sources")
            if "render_bindings" in row:
                errors.extend(render_binding_errors(root, row["render_bindings"]))
        if not row.get("packages") and not row.get("sources") and owner.lower() != "native":
            errors.append("No local component source or package prerequisite recorded")
        if row.get("required_owner") and row["required_owner"] != owner and not row.get("deviation_approved"):
            errors.append(f"Required owner {row['required_owner']!r} is not selected")
        results.append((capability, not errors, errors))
    return results

def inventory_coverage_errors(rows, required):
    """Compare named capability plan to a separately authored feature inventory.

    Does not infer all UI controls from source or prove the inventory complete.
    """
    if not isinstance(required, list) or not required or any(not isinstance(x, str) or not x.strip() for x in required):
        raise ValueError("Inventory must be a nonempty list of capability names")
    if len(set(required)) != len(required):
        raise ValueError("Inventory capability names must be unique")
    planned = [r["capability"] for r in rows]
    duplicates = sorted({name for name in planned if planned.count(name) > 1})
    errors = [f"Duplicate owner plan capability: {name}" for name in duplicates]
    errors.extend(f"Missing owner plan for applicable capability: {name}" for name in required if name not in planned)
    return errors


def direct_import_locals(text, specifier):
    """Narrow lexical names actually bound by ordinary static value imports.

    Do not credit a side-effect, type-only import, or separately rendered name
    merely because the module's specifier appears in the caller. Dynamic and
    ambiguous bindings require a manual trace.
    """
    names = set()
    identifier = r"[A-Za-z_$][A-Za-z0-9_$]*"
    text = without_comments(text)
    pattern = r"""\bimport\s+(?!type\b)([^;\n'"]*?(?:\{[^}]*\}[^;\n'"]*)?)\s+from\s*(['"])""" + re.escape(specifier) + r"\2"
    for match in re.finditer(pattern, text):
        clause = match[1].strip()
        default = re.match(r"^(" + identifier + r")(?:\s*,|$)", clause)
        if default:
            names.add(default[1])
        namespace = re.search(r"\*\s+as\s+(" + identifier + r")", clause)
        if namespace:
            names.add(namespace[1])
        named = re.search(r"\{([^}]*)\}", clause, re.S)
        if named:
            for item in named[1].split(","):
                # Ignore TypeScript's inline type specifiers.
                if re.match(r"\s*type\s+", item):
                    continue
                binding = re.fullmatch(r"\s*(" + identifier + r")(?:\s+as\s+(" + identifier + r"))?\s*", item)
                if binding:
                    names.add(binding[2] or binding[1])
    return names


def catalog_shell_errors(root, family, row, catalog, require_bindings):
    """Verify narrow first-party shell plan; this is not semantic browser evidence."""
    if root is None or not require_bindings:
        return ["catalog shell requires --bindings and named actual source"]
    if not isinstance(catalog, dict) or not isinstance(catalog.get("items"), list):
        return ["catalog shell requires --catalog-index for the pinned public catalog"]
    selected = row.get("catalog_id")
    families = {
        "workspace-sidebar": {"application shell", "dashboard shell", "dashboard sidebar"},
        "mobile-navigation": {"application shell", "dashboard shell", "dashboard sidebar", "sheet", "drawer"},
        "account-menu": {"application shell", "dashboard shell", "dashboard dropdown", "dropdown menu"},
    }
    matches = [x for x in catalog["items"] if isinstance(x, dict) and x.get("id") == selected]
    if not isinstance(selected, str) or len(matches) != 1:
        return ["catalog ID absent, ambiguous, or not a recognized shell-family candidate"]
    candidate = matches[0].get("family")
    if not isinstance(candidate, str) or candidate.strip().casefold() not in families[family]:
        return ["catalog family not a recognized static shell-family candidate; review actual alternate composition"]
    index_source = catalog.get("source")
    if not isinstance(index_source, dict) or row.get("catalog_version") != index_source.get("version") or not row.get("catalog_version"):
        return ["catalog version must match the pinned index"]
    root = Path(root).resolve()
    sources = row.get("sources", [])
    if not row.get("source_required") or not sources:
        return ["catalog shell requires selected local source-distributed owner"]
    owned = {source_path(root, p) for p in sources
             if selected in Path(p).parts and Path(p).suffix.lower() in CODE_SUFFIXES}
    if not owned or any(not p.is_file() for p in owned):
        return ["catalog shell requires actual selected-ID source code"]
    bindings = row.get("render_bindings")
    if not bindings:
        return ["catalog shell requires actual caller render bindings"]
    errors = render_binding_errors(root, bindings)
    for binding in bindings:
        caller = source_path(root, binding["source"])
        specifier = binding["import"]
        if binding["source"] not in row.get("implementation_sources", []) or specifier not in row.get("required_imports", []):
            errors.append("catalog shell caller and import must be included in the owner plan")
        # Direct relative imports only; ambiguous aliases/wrappers need a separately reviewed route.
        if not specifier.startswith("."):
            errors.append("catalog shell requires a direct relative import of selected local owner")
            continue
        target = (caller.parent / specifier).resolve()
        candidates = {target} | {Path(str(target) + suffix) for suffix in CODE_SUFFIXES} | {target / ("index" + suffix) for suffix in CODE_SUFFIXES}
        actual_candidates = {p for p in candidates if p.is_file()}
        if len(actual_candidates) != 1 or not actual_candidates <= owned:
            errors.append("catalog shell caller must import named selected local owner source unambiguously")
        if caller.is_file() and binding["tag"].split(".")[0] not in direct_import_locals(caller.read_text(), specifier):
            errors.append("catalog shell JSX tag must be directly bound by the selected owner's value import")
    return errors


def workspace_shell_errors(rows, account=False, root=None, catalog=None, require_bindings=False):
    """Canonical coverage gate for a fresh compatible React/Next workspace shell.

    This checks declared families and binding intent, not framework inference,
    actual rendered reachability, or truth of claimed approval. Pair with independent
    feature inventory, --bindings, and real browser tests.
    """
    required = {"workspace-sidebar": {"SidebarProvider", "Sidebar"},
                "mobile-navigation": {"Sheet", "SheetContent", "Dialog", "DialogContent", "Sidebar"}}
    if account:
        required["account-menu"] = {"DropdownMenu", "DropdownMenuContent"}
    errors = []
    catalog_bindings = set()
    for family, tags in required.items():
        matches = [r for r in rows if r.get("family") == family]
        if len(matches) != 1:
            errors.append(f"{family}: expected exactly one dedicated owner row (found {len(matches)})")
            continue
        row = matches[0]
        if "catalog_id" in row:
            findings = catalog_shell_errors(root, family, row, catalog, require_bindings)
            errors.extend(f"{family}: {e}" for e in findings)
            # A single generic invocation is not a plan for each distinct owner.
            for binding in row.get("render_bindings") or []:
                signature = (binding.get("source"), binding.get("import"), binding.get("tag"))
                if signature in catalog_bindings:
                    errors.append(f"{family}: catalog render binding duplicates another family")
                catalog_bindings.add(signature)
            continue
        if row.get("deviation_approved") is True:
            if not isinstance(row.get("deviation_reason"), str) or not row["deviation_reason"].strip():
                errors.append(f"{family}: approved deviation needs scoped reason")
            if not row.get("render_bindings"):
                errors.append(f"{family}: alternative still needs actual caller binding plan")
            continue
        if "shadcn" not in row.get("owner", "").lower():
            errors.append(f"{family}: use maintained shadcn owner or record approved deviation")
        bindings = row.get("render_bindings", [])
        actual = {x.get("tag", "").split(".")[-1] for x in bindings if isinstance(x, dict) and isinstance(x.get("tag"), str)}
        if family == "workspace-sidebar":
            if not tags.issubset(actual): errors.append(f"{family}: SidebarProvider AND Sidebar caller bindings required")
        elif not actual.intersection(tags):
            errors.append(f"{family}: matching actual owner caller binding required")
    return errors

def temporal_modal_errors(root, rows):
    """Narrow lexical guard for documented HeroUI 3 / shadcn RangePicker integration.

    Only use for a fresh compatible HeroUI v3 picker nested in Radix Dialog.
    A different maintained integration needs explicit reviewed manual evidence.
    Actual pointer, focus, clipping and calendar semantics still require browser QA.
    """
    matches=[r for r in rows if r.get("family")=="date-range-picker"]
    if len(matches)!=1: return ["HeroUI v3 modal: exactly one date-range-picker owner row required"]
    row=matches[0]
    if row.get("deviation_approved") is True:
        if not isinstance(row.get("deviation_reason"),str) or not row["deviation_reason"].strip() or not row.get("render_bindings"):
            return ["HeroUI v3 modal: approved alternative requires scoped reason and caller bindings"]
        return []
    version=row.get("packages",{}).get("@heroui/react","")
    if not isinstance(version,str) or not re.match(r"^3\.",version): return ["HeroUI v3 modal: actual compatible installed major3 version required"]
    b=row.get("temporal_modal_binding")
    if not isinstance(b,dict) or set(b)!={"source","portal_ref","portal_setter"}:return ["HeroUI v3 modal: actual temporal_modal_binding source/portal_ref/portal_setter required"]
    ref,setter=b["portal_ref"],b["portal_setter"]
    if any(not isinstance(x,str) or not re.fullmatch(r"[A-Za-z_$][A-Za-z0-9_$]*",x) for x in (ref,setter)):raise ValueError("Temporal portal names must be simple JSX binding identifiers")
    source=source_path(Path(root).resolve(),b["source"])
    if not source.is_file():return ["HeroUI v3 modal: caller source missing"]
    text=without_comments(source.read_text());r=re.escape(ref);s=re.escape(setter);errors=[]
    if not re.search(r"\[\s*"+r+r"\s*,\s*"+s+r"\s*\]\s*=\s*useState",text):errors.append("temporal portal ref/setter state binding missing")
    content=jsx_opening_tags(text,"DialogContent")
    direct=r"\bref\s*=\s*\{\s*"+s+r"\s*\}"
    # Restrict alternatives to a simple, statically apparent callback forwarding
    # the same node; this is not a generic TypeScript/JSX parser.
    forward=r"\bref\s*=\s*\{\s*\(?\s*([A-Za-z_$][A-Za-z0-9_$]*)\s*\)?\s*=>\s*"+s+r"\s*\(\s*\1\s*\)\s*\}"
    bound=[t for t in content if re.search(direct,t) or re.search(forward,t)]
    # Both documented topologies are supported: actual direct Content ref,
    # or the explicit non-clipping outer owner and in-dialog portal sibling.
    # Reuse the dedicated lexical sibling gate instead of contradicting it.
    sibling=[t for t in content if re.search(r"""\bclassName\s*=\s*["'][^"']*\bpremium-range-dialog-owner\b""",t)]
    if not bound and sibling:
        from check_range_dialog_owner import source_errors
        errors.extend(source_errors(text,expected_ref=ref,expected_setter=setter))
        bound=sibling
    elif not bound:
        unsafe=any(re.search(r"\bref\s*=\s*\{\s*"+s+r"\s+as\s+any\s*\}",t) for t in content)
        errors.append("actual DialogContent setter found via as any; use a type-compatible ref or explicit forwarding callback and verify actual portal" if unsafe else "actual DialogContent or explicit sibling portal setter binding missing or not statically recognized")
    if not jsx_opening_tags(text,"DialogTrigger") and not any(re.search(r"\bonCloseAutoFocus\s*=",t) for t in bound):
        errors.append("actual temporal outer opener has no apparent maintained DialogTrigger or explicit close-autofocus binding; verify exact return")

    if not re.search(r"<DateRangePicker\.Popover\b[^>]*\bUNSTABLE_portalContainer\s*=\s*\{\s*"+r+r"(?:\s*\?\?\s*undefined)?\s*\}",text):errors.append("actual nested DateRangePicker.Popover portal binding missing")
    return errors

def range_cell_content_errors(root, sources):
    """Detect a concrete HeroUI compound Cell with decorative-only children.

    Explicit actual caller sources required; named imports and direct JSX only.
    A pass is not rendered text, custom-content, or accessibility proof.
    """
    if not isinstance(sources,list) or not sources or len(set(sources))!=len(sources):
        raise ValueError("Distinct actual range-calendar caller sources required")
    errors=[]
    for relative in sources:
        path=source_path(Path(root).resolve(),relative)
        if not path.is_file():
            errors.append(f"{relative}: actual range-calendar caller missing");continue
        text=without_comments(path.read_text())
        aliases=[]
        for imports in re.findall(r"""\bimport\s*\{([^{}]*)\}\s*from\s*['"]@heroui/react['"]""",text,re.S):
            for part in imports.split(","):
                match=re.fullmatch(r"\s*RangeCalendar(?:\s+as\s+([A-Za-z_$][\w$]*))?\s*",part)
                if match:aliases.append(match.group(1) or "RangeCalendar")
        found=False
        for alias in aliases:
            tag=re.escape(alias)
            if re.search(r"<"+tag+r"\.Cell(?=[\s/>])",text):found=True
            # Narrow direct indicator-only children, possibly multiple indicators.
            # The official Cell renders formattedDate only when children is absent.
            pattern=(r"<"+tag+r"\.Cell\b(?!\.)[^>]*>(?:\s*<"+tag+
                     r"\.CellIndicator\b[^>]*?/>\s*)+</"+tag+r"\.Cell\s*>")
            if re.search(pattern,text,re.S):
                errors.append(f"{relative}: actual <{alias}.Cell> has only decorative CellIndicator children; default formatted day numeral is replaced")
        if not found:
            errors.append(f"{relative}: no direct named HeroUI RangeCalendar.Cell caller found; trace custom/namespace wrapper manually")
    return errors


def range_style_binding_errors(root, callers, entries):
    """Narrow static preflight for the exact bundled 3.2.9 range adapter.

    Require explicit real caller and application entry sources. Follow only
    direct local CSS imports, not arbitrary project file presence. Require a
    literal adapter class on the actual named/aliased RangeCalendar root.
    A parent-scope or dynamic composition needs an explicit manual DOM trace.
    Runtime paint, build, version, contrast and state distinction remain separate.
    """
    root=Path(root).resolve()
    errors=[]
    for values,label in ((callers,"caller"),(entries,"entry")):
        if not isinstance(values,list) or not values or len(set(values))!=len(values):
            raise ValueError(f"Distinct actual calendar {label} sources required")
    for relative in callers:
        path=source_path(root,relative)
        if not path.is_file():
            errors.append(f"{relative}: actual RangeCalendar caller missing");continue
        text=without_comments(path.read_text());aliases=[]
        for imports in re.findall(r"""\bimport\s*\{([^{}]*)\}\s*from\s*['"]@heroui/react['"]""",text,re.S):
            for part in imports.split(","):
                match=re.fullmatch(r"\s*RangeCalendar(?:\s+as\s+([A-Za-z_$][\w$]*))?\s*",part)
                if match:aliases.append(match.group(1) or "RangeCalendar")
        tags=[(alias,tag) for alias in aliases for tag in jsx_opening_tags(text,alias)]
        if not tags:
            errors.append(f"{relative}: no direct actual named RangeCalendar root; trace wrapper manually")
        for alias,tag in tags:
            cls=re.search(r"""\bclassName\s*=\s*(?:\{\s*)?(['"])(.*?)\1""",tag,re.S)
            if not cls or "premium-range-contrast" not in cls[2].split():
                errors.append(f"{relative}: actual <{alias}> lacks literal premium-range-contrast binding; file presence is not a bound scope")
    base_names={"@heroui/react/styles","@heroui/styles/css"}
    seen=set();base=False;adapter=False
    def visit(path):
        nonlocal base,adapter
        if path in seen:return
        seen.add(path)
        if not path.is_file():
            errors.append(f"{path.relative_to(root)}: declared stylesheet or entry missing");return
        text=without_comments(path.read_text())
        if path.suffix.lower()==".css":
            imports=set(re.findall(r"""@import\s+(?:url\(\s*)?['"]([^'"]+)['"]""",text))
        else:
            imports=apparent_imports(text)
        if imports & base_names or (path.suffix.lower()==".css" and "@heroui/styles" in imports):base=True
        if path.name=="heroui-3.2-range-contrast.css" and path.suffix==".css":
            # Reached through a stylesheet import; merely supplying this file as
            # a root is not sufficient. Marked on visiting the import below.
            if ".premium-range-contrast" not in text or ".range-calendar__cell-button" not in text:
                errors.append(f"{path.relative_to(root)}: adapter stylesheet missing actual scoped selectors")
        for imp in imports:
            if not imp.startswith(".") or not imp.endswith(".css"):continue
            target=(path.parent/imp).resolve()
            if not target.is_relative_to(root):
                errors.append(f"{path.relative_to(root)}: stylesheet import escapes project");continue
            if target.name=="heroui-3.2-range-contrast.css" and target.is_file():adapter=True
            visit(target)
    for relative in entries:visit(source_path(root,relative))
    if not base:errors.append("Actual declared entry stylesheet graph lacks supported HeroUI base stylesheet import")
    if not adapter:errors.append("Actual declared entry stylesheet graph lacks local bundled range contrast adapter import")
    return errors


def range_built_style_errors(root, outputs):
    """Check explicitly named actual browser CSS artifacts, not source CSS."""
    if not isinstance(outputs,list) or not outputs or len(set(outputs))!=len(outputs):
        raise ValueError("Distinct built browser CSS outputs required")
    root=Path(root).resolve();errors=[];texts=[]
    for relative in outputs:
        path=source_path(root,relative)
        if not path.is_file() or path.suffix.lower()!=".css":
            errors.append(f"{relative}: actual built CSS missing");continue
        text=without_comments(path.read_text());texts.append(text)
        if re.search(r"@apply\b",text):
            errors.append(f"{relative}: unresolved @apply in browser CSS; verify actual Tailwind/style compilation")
    joined="\n".join(texts)
    if ".premium-range-contrast" not in joined or ".range-calendar__cell-button" not in joined or ".range-calendar__header-cell" not in joined:
        errors.append("Actual built CSS lacks apparent scoped adapter or maintained range roles")
    return errors

def range_linked_style_outputs(root, html_outputs):
    """Enumerate actual directly linked local browser CSS in emitted HTML.

    Relative and root-relative Vite assets resolve inside the emitted HTML
    directory. Lazy route CSS still needs explicitly supplied built outputs.
    This verifies the built entry, not network loading or an arbitrary HTML source.
    """
    if not isinstance(html_outputs, list) or not html_outputs or len(set(html_outputs)) != len(html_outputs):
        raise ValueError("Distinct built HTML entries required")
    root = Path(root).resolve()
    outputs = []
    errors = []
    class StyleLinks(HTMLParser):
        def __init__(self):
            super().__init__()
            self.hrefs = []
        def handle_starttag(self, tag, attrs):
            a = dict(attrs)
            if tag == "link" and "stylesheet" in (a.get("rel") or "").lower().split():
                self.hrefs.append(a.get("href"))
    for relative in html_outputs:
        path = source_path(root, relative)
        if not path.is_file() or path.suffix.lower() != ".html":
            errors.append(f"{relative}: actual emitted HTML missing")
            continue
        links = StyleLinks()
        links.feed(path.read_text())
        if not links.hrefs:
            errors.append(f"{relative}: no directly linked browser stylesheet; use explicit emitted CSS for a dynamic owner")
        for href in links.hrefs:
            if not href:
                errors.append(f"{relative}: stylesheet link lacks href")
                continue
            try:
                url = urlsplit(href)
                local = unquote(url.path)
                if url.scheme or url.netloc or not local or "\\" in local or Path(local).suffix.lower() != ".css":
                    raise ValueError("not a local emitted CSS link")
                target = (path.parent / local.lstrip("/")).resolve()
                if not target.is_relative_to(path.parent) or not target.is_relative_to(root):
                    raise ValueError("stylesheet escapes the emitted HTML directory")
                if not target.is_file():
                    raise ValueError("linked stylesheet missing")
                item = str(target.relative_to(root))
                if item not in outputs:
                    outputs.append(item)
            except (ValueError, OSError) as error:
                errors.append(f"{relative}: {href}: {error}")
    return outputs, errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("plan", type=Path, help="JSON list: capability, owner, packages{name:actual version}, sources[relative paths], optional required_owner/deviation_approved")
    parser.add_argument("--bindings", action="store_true", help="Also check named implementation_sources and required_imports after build")
    parser.add_argument("--inventory", type=Path, help="Independent JSON list of applicable capability names from the screen/action inventory")
    parser.add_argument("--catalog-index", type=Path, help="Pinned Premium UI metadata index for explicit catalog_id shell owners")
    parser.add_argument("--workspace-shell", action="store_true", help="Require distinct canonical sidebar and mobile-navigation owner rows for a fresh compatible workspace")
    parser.add_argument("--account-menu", action="store_true", help="Also require distinct account-menu owner row; implies workspace-shell")
    parser.add_argument("--heroui-v3-range-modal", action="store_true", help="Require actual documented HeroUI v3 range popover portal binding inside a maintained Radix modal")
    parser.add_argument("--heroui-range-cell-source", action="append", help="Actual HeroUI RangeCalendar caller source; repeat per source, detects direct indicator-only children")
    parser.add_argument("--heroui-range-style-caller", action="append", help="Actual direct RangeCalendar caller using the bundled contrast adapter; repeat")
    parser.add_argument("--heroui-range-style-entry", action="append", help="Actual application entry source or imported root stylesheet; trace only local CSS imports")
    parser.add_argument("--heroui-range-built-css", action="append", help="Explicit actual browser CSS output; checks unresolved @apply and apparent range scope/roles (after build)")
    parser.add_argument("--heroui-range-built-html", action="append", help="Actual emitted HTML entry; enumerate directly linked local CSS, plus optional explicit lazy route CSS")
    args = parser.parse_args(argv)
    try:
        rows = json.loads(args.plan.read_text())
        if not isinstance(rows, list) or not rows:
            raise ValueError("Plan requires at least one capability")
        results = checks(args.project, rows, require_bindings=args.bindings)
        coverage = inventory_coverage_errors(rows, json.loads(args.inventory.read_text())) if args.inventory else []
        if args.workspace_shell or args.account_menu:
            coverage.extend(workspace_shell_errors(rows, account=args.account_menu, root=args.project, catalog=json.loads(args.catalog_index.read_text()) if args.catalog_index else None, require_bindings=args.bindings))
        if args.heroui_v3_range_modal:
            coverage.extend(temporal_modal_errors(args.project, rows))
        if args.heroui_range_cell_source:
            coverage.extend(range_cell_content_errors(args.project,args.heroui_range_cell_source))
        if args.heroui_range_style_caller or args.heroui_range_style_entry:
            coverage.extend(range_style_binding_errors(args.project,args.heroui_range_style_caller,args.heroui_range_style_entry))
        browser_outputs = list(args.heroui_range_built_css or [])
        if args.heroui_range_built_html:
            linked, link_errors = range_linked_style_outputs(args.project,args.heroui_range_built_html)
            coverage.extend(link_errors)
            browser_outputs.extend(item for item in linked if item not in browser_outputs)
        if browser_outputs:
            coverage.extend(range_built_style_errors(args.project,browser_outputs))
    except (ValueError, TypeError, OSError) as error:
        print(f"Invalid preflight plan: {error}")
        return 2
    for capability, passed, errors in results:
        detail = '; '.join(errors) or ('local prerequisites and apparent owner imports present' if args.bindings else 'local prerequisites present')
        print(f"{'PASS' if passed else 'BLOCKED'} {capability}: {detail}")
    scope = 'local prerequisite and lexical import' if args.bindings else 'local prerequisite'
    print(f"{sum(x[1] for x in results)}/{len(results)} {scope} gates passed; runtime use/build/render not verified.")
    for error in coverage:
        print(f"BLOCKED inventory: {error}")
    if args.inventory:
        print("Separate named inventory coverage " + ("failed" if coverage else "passed") + "; inventory completeness must be reviewed manually.")
    return 0 if all(x[1] for x in results) and not coverage else 1

if __name__ == "__main__":
    raise SystemExit(main())
