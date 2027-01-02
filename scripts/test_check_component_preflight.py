import json
import tempfile
import unittest
from pathlib import Path
from check_component_preflight import checks, inventory_coverage_errors

class PreflightTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "package.json").write_text(json.dumps({"dependencies": {"@radix-ui/react-select": "2.5.3"}}))
        self.meta = self.root / "node_modules/@radix-ui/react-select/package.json"
        self.meta.parent.mkdir(parents=True)
        self.meta.write_text(json.dumps({"version": "2.5.3"}))
        self.source = self.root / "components/ui/select.tsx"
        self.source.parent.mkdir(parents=True)
        self.source.write_text("// fixture")
        self.row = {"capability": "Select", "owner": "shadcn", "packages": {"@radix-ui/react-select": "2.5.3"}, "sources": ["components/ui/select.tsx"]}
    def tearDown(self):
        self.tmp.cleanup()
    def test_compatible_selected_sources(self):
        self.assertTrue(checks(self.root, [self.row])[0][1])
    def test_missing_installed_package(self):
        self.meta.unlink()
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_missing_direct_dependency(self):
        (self.root / "package.json").write_text("{}")
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_incompatible_installed_major(self):
        self.meta.write_text(json.dumps({"version": "1.0.0"}))
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_missing_component_source(self):
        self.source.unlink()
        self.assertFalse(checks(self.root, [self.row])[0][1])
    def test_native_substitution_not_approved(self):
        self.assertFalse(checks(self.root, [{"capability": "Select", "owner": "native", "required_owner": "shadcn"}])[0][1])
    def test_approved_native_is_not_fake_package(self):
        self.assertTrue(checks(self.root, [{"capability": "Select", "owner": "native", "required_owner": "shadcn", "deviation_approved": True}])[0][1])
    def test_reject_outside_source(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "sources": ["../outside.tsx"]}])
    def test_reject_version_wildcard(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "packages": {"@radix-ui/react-select": "*"}}])

    def test_reject_ambiguous_approval_string(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "deviation_approved": "yes"}])
    def test_reject_malformed_sources(self):
        with self.assertRaises(ValueError):
            checks(self.root, [{**self.row, "sources": "components/ui/select.tsx"}])
    def test_binding_requires_actual_implementation_source(self):
        self.assertFalse(checks(self.root, [self.row], require_bindings=True)[0][1])
    def test_installed_but_unimported_owner_fails_binding(self):
        self.source.write_text("export function Select() { return null; }")
        row = {**self.row, "implementation_sources": ["components/ui/select.tsx"], "required_imports": ["@radix-ui/react-select"]}
        self.assertFalse(checks(self.root, [row], require_bindings=True)[0][1])
    def test_compact_runtime_import_passes(self):
        self.source.write_text("import*as S from'@radix-ui/react-select'; export const X = S.Root;")
        row = {**self.row, "implementation_sources": ["components/ui/select.tsx"], "required_imports": ["@radix-ui/react-select"]}
        self.assertTrue(checks(self.root, [row], require_bindings=True)[0][1])
    def test_type_only_import_does_not_pass_binding(self):
        self.source.write_text("import type { SelectProps } from '@radix-ui/react-select';")
        row = {**self.row, "implementation_sources": ["components/ui/select.tsx"], "required_imports": ["@radix-ui/react-select"]}
        self.assertFalse(checks(self.root, [row], require_bindings=True)[0][1])
    def test_reference_note_is_not_component_source(self):
        note = self.root / "reference.txt"
        note.write_text("A source reference, not code")
        row = {**self.row, "sources": ["reference.txt"], "source_required": True}
        self.assertFalse(checks(self.root, [row])[0][1])
    def test_source_required_actual_component_file(self):
        self.assertTrue(checks(self.root, [{**self.row, "source_required": True}])[0][1])
    def test_comment_is_not_runtime_import(self):
        self.source.write_text("// import * as S from '@radix-ui/react-select';\n/* import x from '@radix-ui/react-select'; */")
        row = {**self.row, "implementation_sources": ["components/ui/select.tsx"], "required_imports": ["@radix-ui/react-select"]}
        self.assertFalse(checks(self.root, [row], require_bindings=True)[0][1])

    def test_top_sheet_literal_requires_caller_center_override(self):
        self.source.write_text('<DialogContent className="navsheet"/>')
        row = {**self.row, "top_sheet_binding":{"source":"components/ui/select.tsx","marker":"navsheet"}}
        self.assertFalse(checks(self.root,[row])[0][1])
    def test_top_sheet_literal_variant_passes(self):
        self.source.write_text('<DialogContent className="navsheet top-2 left-2 right-2 translate-x-0 translate-y-0 w-auto max-w-none"/>')
        row = {**self.row, "top_sheet_binding":{"source":"components/ui/select.tsx","marker":"navsheet"}}
        self.assertTrue(checks(self.root,[row])[0][1])
    def test_top_sheet_literal_rejects_residual_center(self):
        self.source.write_text('<DialogContent className="navsheet top-2 left-2 right-2 translate-x-0 translate-y-0 translate-x-[-50%] w-auto max-w-none"/>')
        row = {**self.row, "top_sheet_binding":{"source":"components/ui/select.tsx","marker":"navsheet"}}
        self.assertFalse(checks(self.root,[row])[0][1])

    def sheet_top_row(self,side="top",owner_branch="inset-x-0 top-0 h-auto"):
        self.source.write_text('function SheetContent({side}){return side === "top" && "'+owner_branch+'"}')
        caller=self.root/"sidebar.tsx"
        caller.write_text('import { SheetContent } from "./components/ui/select"; <SheetContent className="navsheet [&>button]:hidden" style={{width:1}} side="'+side+'"/>')
        return {**self.row,"top_sheet_binding":{"source":"sidebar.tsx","marker":"navsheet","kind":"sheet-side-top","owner_source":"components/ui/select.tsx","owner_import":"./components/ui/select"}}
    def test_sheet_side_top_official_literal(self):
        self.assertTrue(checks(self.root,[self.sheet_top_row()])[0][1])
    def test_sheet_side_right_rejected(self):
        self.assertFalse(checks(self.root,[self.sheet_top_row("right")])[0][1])
    def test_sheet_side_owner_top_branch_missing_anchor(self):
        self.assertFalse(checks(self.root,[self.sheet_top_row(owner_branch="bottom-0")])[0][1])
    def test_sheet_side_top_owner_import_mismatch(self):
        row=self.sheet_top_row();row["top_sheet_binding"]["owner_import"]="./components/ui/different"
        self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_wrong_alias(self):
        row=self.sheet_top_row();f=self.root/"sidebar.tsx";f.write_text(f.read_text().replace("{ SheetContent }","{ Another as SheetContent }"))
        self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_dynamic_variant_requires_manual(self):
        row=self.sheet_top_row();f=self.root/"sidebar.tsx";f.write_text(f.read_text().replace('side="top"','side={currentSide}'))
        self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_duplicate_marker(self):
        row=self.sheet_top_row();f=self.root/"sidebar.tsx";f.write_text(f.read_text()+'<SheetContent className="navsheet" side="top"/>')
        self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_residual_center(self):
        row=self.sheet_top_row();f=self.root/"sidebar.tsx";f.write_text(f.read_text().replace('navsheet','navsheet translate-x-[-50%]'))
        self.assertFalse(checks(self.root,[row])[0][1])

    def constant_sheet(self):
        row=self.sheet_top_row();f=self.root/"sidebar.tsx"
        f.write_text(f.read_text().replace('<SheetContent className="navsheet [&>button]:hidden"',
                      'const localSheet="navsheet premium-overlay-motion-owner premium-committed-release"; <SheetContent className={localSheet}'))
        return row,f
    def test_sheet_side_top_unique_plain_constant(self):
        row,f=self.constant_sheet()
        self.assertTrue(checks(self.root,[row])[0][1])
    def test_sheet_side_top_constant_rejects_dynamic_value_or_mutable(self):
        row,f=self.constant_sheet();text=f.read_text()
        for bad in [text.replace('const localSheet','let localSheet'),
                    text.replace('"navsheet premium-overlay-motion-owner premium-committed-release"','getClasses()'),
                    text+' const localSheet="navsheet";']:
            f.write_text(bad);self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_plain_constant_checks_position_and_literal_side(self):
        row,f=self.constant_sheet();text=f.read_text()
        for bad in [text.replace('navsheet premium','navsheet translate-y-[-50%] premium'),
                    text.replace('side="top"','side="right"'),
                    text.replace('side="top"','side={currentSide}')]:
            f.write_text(bad);self.assertFalse(checks(self.root,[row])[0][1])

    def composed_sheet(self,row):
        f=self.root/"sidebar.tsx"
        text=f.read_text().replace('<SheetContent className="navsheet [&>button]:hidden"', 'const shared="premium-overlay-motion-owner premium-guard-exit-owner"+(sheet.occurrence.committed?" premium-committed-release":""); <SheetContent className={shared+" navsheet [&>button]:hidden"}')
        f.write_text(text);return f
    def test_sheet_side_top_static_prefix_and_exact_release_branch(self):
        row=self.sheet_top_row();f=self.root/"sidebar.tsx"
        text=f.read_text().replace('<SheetContent className="navsheet [&>button]:hidden"',
            """const owner="premium-overlay-motion-owner premium-guard-exit-owner"; <SheetContent className={'navsheet premium-stationary-sheet-motion '+owner+(committedSheet?' premium-committed-release':'')}""")
        f.write_text(text)
        self.assertTrue(checks(self.root,[row])[0][1])
        for bad in [text.replace("motion '+owner","motion'+owner"),text.replace(" premium-committed-release"," translate-x-[-50%]"),text.replace('const owner="premium-overlay-motion-owner','const owner="translate-y-[-50%] premium-overlay-motion-owner'),text.replace('side="top"','side="right"')]:
            f.write_text(bad);self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_safe_direct_shared_motion_suffix(self):
        row=self.sheet_top_row();self.composed_sheet(row)
        self.assertTrue(checks(self.root,[row])[0][1])
    def test_sheet_side_top_composition_rejects_center_branch(self):
        row=self.sheet_top_row();f=self.composed_sheet(row)
        f.write_text(f.read_text().replace(' premium-committed-release',' translate-y-[-50%]'))
        self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_composition_rejects_glued_suffix_and_duplicate(self):
        row=self.sheet_top_row();f=self.composed_sheet(row);text=f.read_text()
        for bad in [text.replace('+" navsheet','+"navsheet'),text+'const shared="premium-overlay-motion-owner";']:
            f.write_text(bad);self.assertFalse(checks(self.root,[row])[0][1])
    def test_sheet_side_top_composition_rejects_dynamic_branch_or_side(self):
        row=self.sheet_top_row();f=self.composed_sheet(row);text=f.read_text()
        for bad in [text.replace('" premium-committed-release"', 'dynamicClass'),text.replace('side="top"','side={side}')]:
            f.write_text(bad);self.assertFalse(checks(self.root,[row])[0][1])

    def test_source_distributed_binding_requires_caller_import(self):
        row = {**self.row, "packages":{}, "source_required":True, "implementation_sources":["components/ui/select.tsx"]}
        self.assertFalse(checks(self.root,[row],require_bindings=True)[0][1])

    def render_row(self):
        return {**self.row,"implementation_sources":["app.tsx"],"required_imports":["./components/ui/select"],"render_bindings":[{"source":"app.tsx","import":"./components/ui/select","tag":"Select"}]}

    def test_installed_import_but_native_render_fails(self):
        (self.root/"app.tsx").write_text('import { Select } from "./components/ui/select"; export const Form=()=> <select/>')
        self.assertFalse(checks(self.root,[self.render_row()],require_bindings=True)[0][1])

    def test_static_selected_component_render_passes(self):
        (self.root/"app.tsx").write_text('import { Select } from "./components/ui/select"; export const Form=()=> <Select/>')
        self.assertTrue(checks(self.root,[self.render_row()],require_bindings=True)[0][1])

    def test_commented_invocation_is_not_evidence(self):
        (self.root/"app.tsx").write_text('import { Select } from "./components/ui/select"; /* <Select/> */ export const Form=()=> <select/>')
        self.assertFalse(checks(self.root,[self.render_row()],require_bindings=True)[0][1])

    def test_render_binding_caller_must_import_owner(self):
        (self.root/"app.tsx").write_text('export const Form=()=> <Select/>')
        self.assertFalse(checks(self.root,[self.render_row()],require_bindings=True)[0][1])

    def stylesheet_row(self, text):
        css = self.root / "globals.css"
        css.write_text(text)
        return {**self.row, "stylesheet_bindings": [{"source":"globals.css","import":"@radix-ui/react-select/styles.css"}]}

    def test_stylesheet_import_present(self):
        row = self.stylesheet_row('@import "@radix-ui/react-select/styles.css";')
        self.assertTrue(checks(self.root, [row])[0][1])

    def test_stylesheet_import_missing_or_commented(self):
        row = self.stylesheet_row('/* @import "@radix-ui/react-select/styles.css"; */')
        self.assertFalse(checks(self.root, [row])[0][1])

    def test_stylesheet_package_not_in_plan(self):
        row = self.stylesheet_row('@import "@radix-ui/react-select/styles.css";')
        row["packages"] = {}
        self.assertFalse(checks(self.root, [row])[0][1])

    def test_stylesheet_url_syntax(self):
        row = self.stylesheet_row('@import url("@radix-ui/react-select/styles.css");')
        self.assertTrue(checks(self.root, [row])[0][1])

    def test_inventory_detects_omitted_radio_owner(self):
        self.assertEqual(inventory_coverage_errors([self.row], ["Select", "RadioGroup"]), ["Missing owner plan for applicable capability: RadioGroup"])

    def test_inventory_covered(self):
        self.assertEqual(inventory_coverage_errors([self.row], ["Select"]), [])

    def test_inventory_duplicate_owner_blocked(self):
        self.assertEqual(inventory_coverage_errors([self.row,self.row], ["Select"]), ["Duplicate owner plan capability: Select"])

    def test_inventory_malformed_or_duplicate_rejected(self):
        for bad in ([], ["Select","Select"], [""], [42], "Select"):
            with self.assertRaises(ValueError): inventory_coverage_errors([self.row],bad)


class WorkspaceFamilyTests(unittest.TestCase):
    def test_merged_guard_navigation_does_not_cover_sidebar(self):
        from check_component_preflight import workspace_shell_errors
        rows=[{"capability":"guard and navigation","owner":"Radix Dialog"}]
        self.assertEqual(len(workspace_shell_errors(rows,account=True)),3)
    def test_distinct_families_and_binding_intent(self):
        from check_component_preflight import workspace_shell_errors
        rows=[{"family":"workspace-sidebar","owner":"shadcn sidebar-07","render_bindings":[{"tag":"S.SidebarProvider"},{"tag":"S.Sidebar"}]},{"family":"mobile-navigation","owner":"shadcn Sheet","render_bindings":[{"tag":"Sheet"}]},{"family":"account-menu","owner":"shadcn DropdownMenu","render_bindings":[{"tag":"DropdownMenu"}]}]
        self.assertEqual(workspace_shell_errors(rows,account=True),[])
        rows[0]["render_bindings"].pop()
        self.assertIn("SidebarProvider AND Sidebar",workspace_shell_errors(rows,account=True)[0])
    def test_reject_custom_named_family(self):
        from check_component_preflight import workspace_shell_errors
        errors=workspace_shell_errors([{"family":"workspace-sidebar","owner":"custom aside","render_bindings":[{"tag":"SidebarProvider"},{"tag":"Sidebar"}]}])
        self.assertTrue(any("maintained shadcn" in e for e in errors))
    def test_deviation_requires_reason_and_binding(self):
        from check_component_preflight import workspace_shell_errors
        errors=workspace_shell_errors([{"family":"workspace-sidebar","owner":"custom","deviation_approved":True}])
        self.assertTrue(any("scoped reason" in e for e in errors))
        self.assertTrue(any("caller binding" in e for e in errors))


class CatalogWorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.catalog = {"source": {"version": "0.1.27"}, "items": [
            {"id": "application-shell-02", "family":"Application Shell"}, {"id": "pricing-component-01", "family":"Pricing Component"}, {"id":"sheet","family":"Sheet"}, {"id":"dropdown-menu","family":"Dropdown Menu"}, {"id":"dashboard-sidebar-01","family":"Dashboard Sidebar"}
        ]}
        owner = self.root / "components/premium-ui/application-shell-02/index.jsx"
        owner.parent.mkdir(parents=True)
        owner.write_text("export function Nav(){return null}")
        self.caller = self.root / "App.jsx"
        self.spec = "./components/premium-ui/application-shell-02"
        self.caller.write_text(f'import {{Nav, Mobile, Account}} from "{self.spec}"; <Nav/><Mobile/><Account/>')

    def row(self, family, tag):
        return {"family": family, "capability": family, "owner": "Premium UI distributed source",
                "catalog_id": "application-shell-02", "catalog_version": "0.1.27",
                "source_required": True, "sources": ["components/premium-ui/application-shell-02/index.jsx"],
                "implementation_sources": ["App.jsx"], "required_imports": [self.spec],
                "render_bindings": [{"source": "App.jsx", "import": self.spec, "tag": tag}]}

    def errors(self, rows, **kwargs):
        from check_component_preflight import workspace_shell_errors
        return workspace_shell_errors(rows, account=True, root=self.root,
                                      catalog=self.catalog, require_bindings=True, **kwargs)

    def rows(self):
        return [self.row("workspace-sidebar", "Nav"),
                self.row("mobile-navigation", "Mobile"),
                self.row("account-menu", "Account")]

    def test_catalog_shell_separate_actual_bindings(self):
        self.assertEqual(self.errors(self.rows()), [])

    def test_mismatched_version_and_unrelated_id_rejected(self):
        rows = self.rows()
        rows[0]["catalog_version"] = "0.1.26"
        rows[1]["catalog_id"] = "pricing-component-01"
        errors = self.errors(rows)
        self.assertTrue(any("version" in e for e in errors))
        self.assertTrue(any("candidate" in e for e in errors))

    def test_wrong_or_duplicate_render_owner_rejected(self):
        rows = self.rows()
        rows[1]["render_bindings"][0]["tag"] = "Nav"
        rows[2]["render_bindings"][0]["tag"] = "Missing"
        errors = self.errors(rows)
        self.assertTrue(any("duplicates" in e for e in errors))
        self.assertTrue(any("no apparent static JSX invocation" in e for e in errors))

    def test_catalog_row_must_name_actual_source_and_import(self):
        rows = self.rows()
        rows[0]["sources"] = ["App.jsx"]
        rows[1]["required_imports"] = ["./other"]
        errors = self.errors(rows)
        self.assertTrue(any("selected-ID source code" in e for e in errors))
        self.assertTrue(any("included in the owner plan" in e for e in errors))

    def test_catalog_path_cannot_be_claimed_by_unrelated_import(self):
        rows = self.rows()
        other = self.root / "other.jsx"
        other.write_text("export default function Other(){return null}")
        self.caller.write_text('import Other from "./other"; <Other/>')
        rows[0]["render_bindings"][0].update({"import":"./other", "tag":"Other"})
        rows[0]["required_imports"] = ["./other"]
        self.assertTrue(any("import named selected local owner" in e for e in self.errors(rows)))

    def test_direct_family_ids_and_multiple_candidate_families(self):
        rows = self.rows()
        imports = []
        for row, selected, tag in zip(rows, ("dashboard-sidebar-01","sheet","dropdown-menu"), ("Nav","Mobile","Account")):
            source = f"components/premium-ui/{selected}/index.jsx"
            owner = self.root / source
            owner.parent.mkdir(parents=True, exist_ok=True)
            owner.write_text("export default function Example(){return null}")
            spec = "./components/premium-ui/" + selected
            row.update({"catalog_id": selected, "sources":[source], "required_imports":[spec],
                        "render_bindings":[{"source":"App.jsx","import":spec,"tag":tag}]})
            imports.append(f'import {tag} from "{spec}";')
        self.caller.write_text("\n".join(imports) + "<Nav/><Mobile/><Account/>")
        self.assertEqual(self.errors(rows), [])

    def test_wrong_value_import_is_not_a_render_binding(self):
        self.caller.write_text(f'import {{Nav, Mobile, Account as Other}} from "{self.spec}"; <Nav/><Mobile/><Account/>')
        self.assertTrue(any("directly bound" in e for e in self.errors(self.rows())))
    def test_ambiguous_relative_import_cannot_pass_source_binding(self):
        (self.root / "components/premium-ui/application-shell-02/index.tsx").write_text("export default function Other(){return null}")
        self.assertTrue(any("unambiguously" in e for e in self.errors(self.rows())))

    def test_type_only_and_side_effect_imports_are_not_value_bindings(self):
        from check_component_preflight import direct_import_locals
        self.assertEqual(direct_import_locals(f'import type {{ Nav }} from "{self.spec}"; import "{self.spec}";', self.spec), set())
        self.assertEqual(direct_import_locals(f'import Example, {{ type Props, Nav as Sidebar, Mobile }} from "{self.spec}";', self.spec), {"Example","Sidebar","Mobile"})
        self.assertEqual(direct_import_locals(f'import * as Shell from "{self.spec}";', self.spec), {"Shell"})

    def test_catalog_source_malformed_blocks_instead_of_crashing(self):
        self.catalog["source"] = []
        self.assertTrue(any("version" in e for e in self.errors(self.rows())))

    def test_catalog_route_requires_actual_binding_pass(self):
        from check_component_preflight import workspace_shell_errors
        errors = workspace_shell_errors(self.rows(), root=self.root, catalog=self.catalog)
        self.assertTrue(any("requires --bindings" in e for e in errors))


class TemporalModalBindingTests(unittest.TestCase):
    def test_actual_scoped_portal(self):
        from check_component_preflight import temporal_modal_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx";p.write_text("const [portal,setPortal]=useState(null); <DialogTrigger/><DialogContent ref={setPortal}><DateRangePicker.Popover UNSTABLE_portalContainer={portal ?? undefined}/></DialogContent>")
            row={"family":"date-range-picker","packages":{"@heroui/react":"3.2.9"},"temporal_modal_binding":{"source":"Range.tsx","portal_ref":"portal","portal_setter":"setPortal"}}
            self.assertEqual(temporal_modal_errors(td,[row]),[])
            p.write_text("const [portal,setPortal]=useState(null); <DialogContent ref={setPortal}><DateRangePicker.Popover/></DialogContent>")
            self.assertTrue(any("Popover portal" in e for e in temporal_modal_errors(td,[row])))
    def test_forwarded_node_and_explicit_close_binding(self):
        from check_component_preflight import temporal_modal_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx"
            row={"family":"date-range-picker","packages":{"@heroui/react":"3.2.9"},"temporal_modal_binding":{"source":"Range.tsx","portal_ref":"portal","portal_setter":"setPortal"}}
            p.write_text("const [portal,setPortal]=useState(null); <DialogContent ref={node=>setPortal(node)} onCloseAutoFocus={restoreOpener}><DateRangePicker.Popover UNSTABLE_portalContainer={portal??undefined}/></DialogContent>")
            self.assertEqual(temporal_modal_errors(td,[row]),[])
            p.write_text("const [portal,setPortal]=useState(null); <DialogContent ref={setPortal as any}><DateRangePicker.Popover UNSTABLE_portalContainer={portal??undefined}/></DialogContent>")
            errors=temporal_modal_errors(td,[row]);self.assertTrue(any("as any" in e for e in errors));self.assertTrue(any("outer opener" in e for e in errors))
            p.write_text("const [portal,setPortal]=useState(null); <DialogContent ref={node=>setPortal(elsewhere)}><DateRangePicker.Popover UNSTABLE_portalContainer={portal??undefined}/></DialogContent>")
            self.assertTrue(any("setter binding" in e for e in temporal_modal_errors(td,[row])))
    def test_explicit_sibling_portal_supported_without_conflicting_direct_ref_rule(self):
        from check_component_preflight import temporal_modal_errors
        import tempfile
        from pathlib import Path
        source = """const [portal,setPortal]=useState(null);
        <DialogTrigger/><DialogContent className="premium-range-dialog-owner">
        <div className="premium-range-dialog-body"><DateRangePicker><DateField.Group><DateField.Input slot="start"/><DateField.Input slot="end"/><DateRangePicker.Trigger/></DateField.Group>
        <DateRangePicker.Popover UNSTABLE_portalContainer={portal??undefined}/></DateRangePicker></div><div className="premium-range-portal-host" ref={setPortal}/></DialogContent>"""
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx"
            row={"family":"date-range-picker","packages":{"@heroui/react":"3.2.9"},"temporal_modal_binding":{"source":"Range.tsx","portal_ref":"portal","portal_setter":"setPortal"}}
            p.write_text(source)
            self.assertEqual(temporal_modal_errors(td,[row]),[])
            p.write_text(source.replace("ref={setPortal}","ref={otherSetter}"))
            self.assertTrue(temporal_modal_errors(td,[row]))
            p.write_text(source.replace("DateField.Group","div"))
            self.assertTrue(temporal_modal_errors(td,[row]))
    def test_missing_binding_does_not_pass(self):
        from check_component_preflight import temporal_modal_errors
        self.assertTrue(temporal_modal_errors('.', [{"family":"date-range-picker","packages":{"@heroui/react":"3.2.9"}}]))
    def test_version_scope(self):
        from check_component_preflight import temporal_modal_errors
        self.assertTrue(any("major3" in e for e in temporal_modal_errors('.', [{"family":"date-range-picker","packages":{"@heroui/react":"4.0.0"}}])))
    def test_documented_alternative_requires_reason(self):
        from check_component_preflight import temporal_modal_errors
        self.assertTrue(temporal_modal_errors('.', [{"family":"date-range-picker","deviation_approved":True}]))


class RangeCellContentTests(unittest.TestCase):
    def test_direct_alias_indicator_only_is_blocked(self):
        from check_component_preflight import range_cell_content_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx"
            p.write_text("import {RangeCalendar as C} from '@heroui/react'; <C.Cell date={date}><C.CellIndicator/></C.Cell>")
            self.assertTrue(any("decorative CellIndicator" in e for e in range_cell_content_errors(td,["Range.tsx"])))
            p.write_text("import {RangeCalendar as C} from '@heroui/react'; <C.Cell date={date}/>")
            self.assertEqual(range_cell_content_errors(td,["Range.tsx"]),[])
    def test_real_text_plus_indicator_requires_runtime_not_lexical_rejection(self):
        from check_component_preflight import range_cell_content_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx";p.write_text("import {RangeCalendar} from '@heroui/react'; <RangeCalendar.Cell date={date}>{date.day}<RangeCalendar.CellIndicator/></RangeCalendar.Cell>")
            self.assertEqual(range_cell_content_errors(td,["Range.tsx"]),[])
    def test_unknown_wrapper_is_not_pass(self):
        from check_component_preflight import range_cell_content_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx";p.write_text("import {RangeCalendar as C} from '@heroui/react'; <DateCell/>")
            self.assertTrue(range_cell_content_errors(td,["Range.tsx"]))
    def test_other_library_same_alias_is_not_proof(self):
        from check_component_preflight import range_cell_content_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"Range.tsx";p.write_text("import {RangeCalendar as C} from 'another-lib'; <C.Cell date={date}/>")
            self.assertTrue(range_cell_content_errors(td,["Range.tsx"]))


class RangeStyleBindingTests(unittest.TestCase):
    def setup_sources(self,td):
        from pathlib import Path
        p=Path(td)
        (p/"Range.tsx").write_text("import {RangeCalendar as C} from '@heroui/react'; <C className='premium-range-contrast'/>")
        (p/"entry.tsx").write_text("import './styles.css';")
        (p/"styles.css").write_text('@import "@heroui/styles/css"; @import "./heroui-3.2-range-contrast.css";')
        (p/"heroui-3.2-range-contrast.css").write_text(".premium-range-contrast .range-calendar__cell-button { color: black; }")
        return p
    def test_actual_alias_binding_and_real_css_graph(self):
        from check_component_preflight import range_style_binding_errors
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            self.setup_sources(td)
            self.assertEqual(range_style_binding_errors(td,["Range.tsx"],["entry.tsx"]),[])
    def test_unbound_actual_caller_despite_css(self):
        from check_component_preflight import range_style_binding_errors
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p=self.setup_sources(td);(p/"Range.tsx").write_text("import {RangeCalendar as C} from '@heroui/react'; <C/>")
            self.assertTrue(any("lacks literal" in e for e in range_style_binding_errors(td,["Range.tsx"],["entry.tsx"])))
    def test_missing_base_and_orphan_adapter(self):
        from check_component_preflight import range_style_binding_errors
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p=self.setup_sources(td);(p/"entry.tsx").write_text("import '@heroui/styles';")
            errors=range_style_binding_errors(td,["Range.tsx"],["entry.tsx"])
            self.assertTrue(any("base stylesheet" in e for e in errors))
            self.assertTrue(any("adapter import" in e for e in errors))
    def test_missing_one_of_two_direct_callers(self):
        from check_component_preflight import range_style_binding_errors
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p=self.setup_sources(td);(p/"Range.tsx").write_text("import {RangeCalendar} from '@heroui/react'; <RangeCalendar className='premium-range-contrast'/><RangeCalendar/>")
            self.assertTrue(range_style_binding_errors(td,["Range.tsx"],["entry.tsx"]))
    def test_css_root_vendor_and_local_adapter(self):
        from check_component_preflight import range_style_binding_errors
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p=self.setup_sources(td);(p/"styles.css").write_text('@import "@heroui/styles"; @import "./heroui-3.2-range-contrast.css";')
            self.assertEqual(range_style_binding_errors(td,["Range.tsx"],["styles.css"]),[])
    def test_compiled_browser_css_not_source(self):
        from check_component_preflight import range_built_style_errors
        import tempfile
        from pathlib import Path
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"built.css";p.write_text(".premium-range-contrast .range-calendar__cell-button{color:#000}.range-calendar__header-cell{color:#111}")
            self.assertEqual(range_built_style_errors(td,["built.css"]),[])
            p.write_text(".premium-range-contrast .range-calendar__cell-button{@apply text-foreground}.range-calendar__header-cell{color:#111}")
            self.assertTrue(any("unresolved @apply" in e for e in range_built_style_errors(td,["built.css"])))
    def test_comment_and_source_only_adapter_do_not_count(self):
        from check_component_preflight import range_style_binding_errors
        import tempfile
        with tempfile.TemporaryDirectory() as td:
            p=self.setup_sources(td);(p/"styles.css").write_text('/* @import "@heroui/styles/css"; */')
            self.assertTrue(range_style_binding_errors(td,["Range.tsx"],["entry.tsx"]))

class RangeLinkedBrowserBundleTests(unittest.TestCase):
    def test_actual_root_link_includes_bad_bundle_not_only_clean_explicit_subset(self):
        from check_component_preflight import range_linked_style_outputs, range_built_style_errors
        with tempfile.TemporaryDirectory() as td:
            p=Path(td); (p/"dist/assets").mkdir(parents=True)
            (p/"dist/index.html").write_text('<link rel="stylesheet" href="/assets/main.css?v=1"><link rel="stylesheet" href="./assets/lazy.css">')
            (p/"dist/assets/main.css").write_text(".premium-range-contrast .range-calendar__cell-button{color:black}.range-calendar__header-cell{color:black}")
            (p/"dist/assets/lazy.css").write_text(".range-calendar__cell{@apply w-full}")
            outputs,errors=range_linked_style_outputs(p,["dist/index.html"])
            self.assertEqual(errors,[])
            self.assertEqual(outputs,["dist/assets/main.css","dist/assets/lazy.css"])
            self.assertTrue(any("unresolved @apply" in x for x in range_built_style_errors(p,outputs)))
            (p/"dist/assets/lazy.css").write_text(".range-calendar__cell{width:100%}")
            self.assertEqual(range_built_style_errors(p,outputs),[])
    def test_missing_external_and_directory_escape_cannot_pass(self):
        from check_component_preflight import range_linked_style_outputs
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);(p/"dist").mkdir();(p/"outside.css").write_text("body{}")
            (p/"dist/index.html").write_text('<link rel="stylesheet" href="missing.css"><link rel="stylesheet" href="https://example.com/x.css"><link rel="stylesheet" href="../outside.css">')
            out,errors=range_linked_style_outputs(p,["dist/index.html"])
            self.assertEqual(out,[]);self.assertEqual(len(errors),3)
    def test_no_stylesheet_link_and_missing_html_are_not_proof(self):
        from check_component_preflight import range_linked_style_outputs
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);(p/"index.html").write_text('<link rel="preload" href="ok.css">')
            out,errors=range_linked_style_outputs(p,["index.html","absent.html"])
            self.assertEqual(out,[]);self.assertEqual(len(errors),2)
