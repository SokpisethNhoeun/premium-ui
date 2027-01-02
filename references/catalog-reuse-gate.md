# Catalog reuse ledger and evidence gate

Before implementing a new complete workflow, page or block, enumerate the required behavior and screen full catalog blocks first. Select a fitting actual source block, adapting its public code to the product's data, actions, accessibility and design. Only use a fragment, separately composed controls or a fallback after recording why the full block fails the required behavior, is unavailable, or genuinely conflicts with the product. Do not leave an installed example unused while recreating its appearance in unrelated code. This adds a source-ownership check to the existing browser acceptance workflow, not a substitute for it.

Inventory **all** required page/block workflows and every applicable rendered component owner, block, section and control occurrence; each inventory ID must have exactly one decision. Include all affected routes and interactions: split requirement IDs when the same control has different consumers/routes or behaviors. Screens, queries and evidence observations must reflect actual catalog inspection. A family name, asset count or guessed ID is not provenance. Record exact IDs from the pinned public index. If metadata is ambiguous, inspect actual previews, code and alternate family queries.

Before implementation, follow the [mandatory product and catalog plan](pre-implementation-plan.md) and use plan phase. Preserve the original brief; analyze missing behaviors, adjacent cases, data/roles, tradeoffs and safe in-scope improvements. Plan phase requires a top-level `plan` with `product`, `original_brief`, `scope`, `data_contract`, `design_direction`, `roles`, `screens` (each with route, role, job, requirements array of IDs and a six-category `scan`), and explicit arrays `assumptions`, `gaps_and_tradeoffs`, `out_of_scope`. Each in-scope role needs at least one planned screen. Each scan category has an array of applicable requirement IDs or a `{"not_applicable":"specific reason"}` object; all screen requirement IDs must be represented. Each decision includes `planned_owner` and a `qa_plan` array with stable case ID, action and expected observable outcome; full-block screening and source/behavior observations are still required. It does not require final files or runtime passes. The release phase requires the retained plan and planned owner/QA records, plus matching observed results for every planned QA case. Keep the same ledger and add real binding/evidence later; preserve earlier plans and explain changed scope/QA in reviewable deviations.

Run plan before scaffolding and release after implementation:

```sh
python scripts/check_catalog_reuse.py /path/to/project /path/to/reuse-ledger.json --phase plan
python scripts/check_catalog_reuse.py /path/to/project /path/to/reuse-ledger.json --phase release
python -m unittest discover -s scripts -p 'test_check_catalog_reuse.py'
```

This standard-library checker validates inventory coverage, exact catalog IDs, candidate records, full-block screening, mode-specific data, local source resolution and recorded browser evidence. Its static checks are lexical heuristics, not a JavaScript/TypeScript parser; they deliberately do not prove runtime mounting, import provenance, original code reuse, data correctness, or complete behavior. Review the actual source diff and run actual browser interactions. Never fabricate a browser pass to satisfy the schema. If evidence is missing or inspection cannot be completed, report that gate as unpassed.

## Ledger schema

Example (IDs are placeholders; use real exact IDs and observations):

```json
{
  "catalog_version":"0.1.27",
  "plan":{
    "product":"Operations register",
    "original_brief":"Show orders with filter and clear",
    "scope":"Read-only orders workflow",
    "data_contract":"Clearly labeled local demo rows",
    "design_direction":"Monochrome",
    "roles":["operator"],
    "screens":[
      {
        "route":"/orders","role":"operator","job":"Review and filter orders",
        "requirements":["orders-register"],
        "scan":{
          "shell_navigation":{"not_applicable":"Single-route example; no navigation control"},
          "content_data":["orders-register"],
          "inputs_actions":["orders-register"],
          "states_recovery":["orders-register"],
          "responsive_accessibility_motion":["orders-register"],
          "domain_integrations":{"not_applicable":"Local fixture, no actual API"}
        }
      }
    ],
    "assumptions":[],"gaps_and_tradeoffs":[],"out_of_scope":["Real payment"]
  },
  "requirements":[
    {"id":"orders-register","scope":"block","behavior":"Show actual orders with accessible filtering"}
  ],
  "decisions":[
    {
      "requirement_id":"orders-register",
      "route":"/orders",
      "planned_owner":"Selected catalog register with product-owned row and filter props",
      "qa_plan":[
        {
          "id":"filter-clear",
          "action":"Apply an order filter and clear it with keyboard",
          "expected":"Matching order IDs only; clear resets filter and keeps focus"
        }
      ],
      "child_inventory":{
        "parent_catalog_id":"actual-block-id",
        "parent_symbol":"Orders",
        "source_review":"Exact selected source reviewed; status filter is retained; no duplicate Select owner installed",
        "controls":[
          {
            "id":"status-filter","family":"Select","variant":"Bounded status selector",
            "behavior":"Select one status and clear without losing unrelated row state",
            "owner":"parent-owned","source_symbol":"Orders status select expression",
            "source_observation":"Existing selected block status control and controlled value/clear retained",
            "qa_ids":["filter-clear"]
          }
        ]
      },
      "mode":"adapted",
      "catalog_id":"actual-block-id",
      "queries":["orders table","register filtering"],
      "screened":[
        {
          "catalog_id":"actual-block-id",
          "source_observation":"Inspected the exact public Get Code source and relevant data contract",
          "behavior_observation":"Actual preview supported the required filter interaction",
          "result":"fit"
        }
      ],
      "full_block_screen":{"query":"full orders register","catalog_ids":["actual-block-id"]},
      "provenance":{
        "catalog_id":"actual-block-id",
        "source":"Exact public Get Code URL or versioned CLI command",
        "retained":"Concrete source functions, component anatomy, event logic and interaction retained",
        "changes":"Replaced fixtures with typed product rows; wired real actions"
      },
      "binding":{
        "owner_source":"src/premium/Orders.tsx",
        "consumer_source":"src/routes/OrdersPage.tsx",
        "exported_symbol":"Orders",
        "imported_symbol":"CatalogOrders",
        "import_specifier":"../premium/Orders"
      },
      "browser_evidence":"reports/orders-browser-owner.json"
    }
  ]
}
```

- `scope`: `block` means inspect full block candidates first. A standalone AI element does not count as a whole AI workspace block; screen matching Ai Assistant/Ai Agent Application/Workflow Builder/Application Shell or other complete applicable block families first. The complete catalog workflow need not be one screen-sized component; break it into coherent block and owner requirements. `component` means an individual control need. Do not downgrade a complete page/block requirement to a component to avoid inspecting full source.
- `screened`: list the actual considered exact IDs, source and behavior observations. Record `result:"fit"` only when the candidate satisfies the entire requirement at its screened extent; a complete block fit must satisfy the whole workflow. Use `result:"fragment-fit"` for a catalog block with a genuinely useful, retainable source subregion but a concrete gap in the complete workflow. Include both `behavior_gap` (the unmet full-workflow behavior) and `fragment_source` (exact useful original JSX/logic/style region). `result:"gap"` requires `behavior_gap` for a candidate that does not fit the required extent. A standalone leaf may still be screened `fit` for its actual control behavior and selected as a justified fragment of a workflow. A missing metadata search result is not proof of absence; use relevant alternate queries and live catalog. The full-block list must include every screened block candidate. If no complete blocks can be screened, `full_block_screen.catalog_ids:[]` requires a concrete `no_match_reason` and structured `no_match_evidence` (below). An empty component fallback also requires this evidence on the decision row.
- `mode`: `full` uses the complete selected source; `adapted` keeps its substantial structure and logic while adapting; `fragment` requires a specific `fragment_reason` explaining why full-block use is unsuitable, and provenance listing which source was retained. A selected catalog block fragment must have `result:"fragment-fit"`; this is not a complete-block fit, but it still needs full block screening, concrete behavior gap, exact retained fragment source, and source-fidelity/actual QA evidence. A selected standalone leaf may use `result:"fit"` for the control. A competing complete block marked fit prohibits fragment/fallback; full/adapted cannot select fragment-fit. Do not relabel a genuinely complete fit merely to justify custom work; `fallback` requires `catalog_id:null`, `fallback_reason` and `fallback_owner` and cannot bypass a screened fitting item; `manual` means a selected catalog source with a complex import/render mapping, e.g. wrappers, dynamic loading, aliases, re-export or same-file composition. It requires a separate `reuse_extent` of `full`, `adapted` or `fragment` and applies exactly the selected extent's block and provenance checks. The same actual binding mechanism can also be declared on ordinary reuse modes. Manual binding requires `binding.manual_trace`, a project-local JSON review artifact with the same owner_source, consumer_source, exported_symbol, imported_symbol and import_specifier fields as the binding, plus an ordered chain of {source, observation} entries connecting the actual caller to the owner. Include intermediary wrappers and record how actual browser inspection confirms the binding. A fallback with complex binding can also record a manual trace. No mode permits a visual-only clone to claim reuse.
- For normal static JSX imports, the checker resolves relative imports against the consumer path, checks exported symbol and named/default/aliased local import and apparent JSX invocation. Do not use fake calls, comments, or unused imports. Manual trace is a review artifact; its presence does not prove the chain.
- Provenance describes the exact selected item's public source, retained code/behavior, meaningful changes. The additional release source-fidelity gate below is mandatory for full, adapted or fragment reuse, including manual bindings. For a fragment, specify retained functions/sections rather than claiming an entire block. Retain reviewable source diff or acquisition notes; check the user's agreed visual fidelity and functional scope. Lexical validation cannot distinguish copied source from a merely renamed clone.

## Structured no-match proof

When an applicable catalog search returns no screenable complete block, add `no_match_evidence` to `full_block_screen`; when a component fallback has no screened candidate, add it to the decision itself. Record at least two distinct actual alternative queries already listed in decision `queries`; include a known neighboring source family in at least one entry, inspection of the pinned index and of the current gallery (or actual source plus `gallery_unavailable_reason`), and concrete observations, including exact screened IDs when present. Example structure; replace illustrative values with actual findings, never fabricate a search:

```json
{
  "searches":[
    {
      "query":"specialized transaction editor",
      "family":"Form Layout",
      "method":"index",
      "observed":"Describe the actual returned results and which mandatory behavior they could not cover",
      "catalog_ids":[]
    },
    {
      "query":"domain editor complete screen",
      "family":"Form Layout",
      "method":"gallery",
      "observed":"Describe the actual neighboring family preview/source inventory and concrete mismatch",
      "catalog_ids":[]
    }
  ],
  "conclusion":"Explain the exact unresolved or absent behavior and narrow fallback"
}
```

All observed IDs must be among screened candidates (and block kinds for a full-block no-match). Uninspected, inaccessible or ambiguous metadata is not proof a capability is absent; disclose limitations and do not claim a gate passed without required inspection. The checker validates structured records; it cannot prove their truth or discover every omitted alternative.

## Material child census within blocks and shells

A whole fitted catalog block does not replace the requirement to analyze each distinct material child owner. Review each selected parent block's real source and preview, then fill `child_inventory` before implementation and retain it through release. Required: exact `parent_catalog_id` matching the parent decision, `parent_symbol` (the planned owner export, checked against release binding), `source_review`, and `controls` with a stable ID per meaningful distinct behavior/variant. An inline child can give a descriptive exact source expression instead of an invented exported symbol. A control can be repeated with the same owner/semantics, but different interaction or state results require different child entries. Include significant navigation, inputs, selectors, date/temporal controls, actions, table/selection/sort/filter, dialogs, feedback and recovery as applicable; do not inject every catalog family or list every repeated button instance.

- `owner:"parent-owned"`: the real selected catalog source already supplies the variant. Its exact distribution identity is the **parent** catalog ID; record the child family, variant/anatomy, mandatory behavior, source symbol/expression and observed source role rather than guessing an independent install ID. No redundant import or duplicate component decision.
- `owner:"separate-decision"`: the actual selected parent does not supply a matching child; record `child_requirement_id` for a same-route component requirement and its exact selected `catalog_id` (null only for its separately justified fallback), with the planned actual source/export symbol. It must pass its own component decision/binding/evidence; the parent census also proves it participates in the whole workflow.
- `qa_ids`: nonempty parent QA IDs linking each material child to observable workflow behavior. A single scenario may test several controls. In release, each linked case has `child_observations` for its exact child IDs, each containing an actual locator, observed state/interaction and pass status; no screenshot or generic parent pass stands in for child QA.
- A block with genuinely no distinct material child (e.g. standalone static informative section) can use `controls:[]` plus a specific `no_material_children_reason`; this is not appropriate for an interactive register, shell or form. A local fallback block cannot claim parent-owned catalog child source; link its separately inspected component decisions.
- This gate checks the declared census and links, not whether every relevant control was discovered or whether source/interaction observations are true. Inspect actual source and rendered route against the plan; report omitted owners and missing acceptance, do not invent evidence or add irrelevant features.

## Recorded browser evidence

Store one actual browser observation record per decision (path must be inside project). Example schema:

```json
{
  "method":"browser",
  "status":"pass",
  "requirement_id":"orders-register",
  "catalog_id":"actual-block-id",
  "route":"/orders",
  "consumer_source":"src/routes/OrdersPage.tsx",
  "locator":"role=table; accessible name=Orders",
  "viewport":"390x844 and 1440x900",
  "observation":"Rendered actual chosen caller; checked owner connection during instrumented browser run",
  "page_errors":[],
  "route_mount":{"locator":"role=heading; name=Orders","expected_name":"Orders","observed_name":"Orders","visible":true},
  "cases":[
    {"qa_id":"filter-clear","action":"Apply an order filter and clear it with keyboard","expected":"Matching order IDs only; clear resets filter and keeps focus","observed":"Matching order IDs only; clear resets filter and kept focus","status":"pass",
      "child_observations":[{"id":"status-filter","locator":"role=combobox; accessible name=Status","observed":"Selected a status and cleared it; exact row IDs and focus updated","status":"pass"}]}
  ]
}
```

Attach the browser's uncaught page-error listener **before** opening the actual product route and retain its observations through mount and the exercised QA cases. Record `page_errors` explicitly; release requires an observed empty list, not missing telemetry or a cleared error log. Record a visible, route-specific expected heading or accessible landmark with its actual observed name in `route_mount` (locator, expected_name, observed_name, visible=true). A blank route, app error boundary, unrelated route, hidden placeholder or visually present shell alone is not a mounted product screen. Record genuinely unrelated browser/devtools/tooling warnings separately (optional `tooling_errors`); do not move app exceptions, rejected promises or failed component mount errors into that field. Fix, reopen and retest the affected route and relevant shared consumers before pass. The checker verifies these declared observations, not actual browser instrumentation or semantic correctness.

Record actual selected route, locator, caller/owner trace, viewport and observed results; retain browser logs, screenshots, interaction snapshots or equivalent trace separately where useful. Include each applicable acceptance case, state/variant, responsive viewport and input modality from the skill's existing quality workflow. Each record must cover every planned QA ID exactly once with the same action and expected result and a concrete observed pass. If discovery adds applicable cases, amend the plan and document the change; do not substitute easier unrelated actions or drop failures. The checker cannot determine whether every applicable case was originally planned, authenticate plan history, or independently rerun the browser. A screenshot by itself, storybook demo disconnected from actual route, passing build, or imported-but-unused component does not establish rendered reuse. A fallback uses `catalog_id:null` for the browser record. Do not pass new implementation until the appropriate owner and real state/workflow acceptance are verified.

## Original-versus-product source fidelity

Before adaptation, retain a project-local pristine copy of the exact public pinned catalog artifact, owner source and applicable style modules, with reproducible acquisition reference (versioned CLI archive or exact Get Code steps). Do not overwrite that copy. Renaming the catalog file or keeping its import/export while replacing the sidebar, shell, JSX tree, state/event implementation or CSS treatment is not proof of reuse. Choose a better actual variant where needed. Meaningful partial reuse belongs to fragment, with explicit gap and retained source; a substantial replacement of a claimed region rejects full/adapted. Default to **no custom visual styling**; use the library’s supported monochrome/default theme tokens and keep the original catalog sidebar size and visual style unchanged, including width, row height, icon size, padding, visual anatomy, active/hover/focus treatment, layout behavior and interactions. Customize only when the user explicitly asks or an actual measured accessibility/responsive requirement makes a change necessary. In that case use narrowly scoped tokens/props/CSS for the required size/control change; do not resize for arbitrary aesthetic preference, rewrite JSX or invent palette changes. Adapt real navigation data, routes and role permissions while retaining the actual component owner. If the user deliberately selects another brand or accessibility requires a change, honor the explicit requirement and document the scoped reason. Avoid both arbitrary line-count thresholds and pixel-identical demands: product data/roles, accessibility, agreed brand/monochrome and appropriate token differences can justify adaptation if the real substantial source owner and behavior remain.

At release every full, adapted or fragment decision records:

- `source_fidelity.catalog_id`, `catalog_version`, and `acquisition` (exact, pinned, reproducible source acquisition). `original_owner_source` is the pristine owner path; the actual owner is the existing binding's `owner_source`.
- `original_files` and `product_files`: separate project-relative text file manifests, each entry `{"path":"...","sha256":"64 lowercase hexadecimal characters"}`. Include both actual owner sources and all relevant original/product style or helper files examined; SHA values are checked against current bytes. Do not copy current rewritten product source and pretend it is the pristine distributed original.
- `regions`: named original-versus-product audit regions. Each records `region`, `dimension` (structure, behavior or style), `disposition` (retained/adapted/replaced/not_applicable), `original_file`, `product_file`, `original_excerpt` and `product_excerpt` copied from hashed source files, and `child_ids` for any parent-owned material child covered. For adapted/replaced/not_applicable, require a specific `reason`; only not_applicable omits excerpts. Review substantive changed regions separately instead of one generic adaptation statement. Retained excerpts must actually match in both files. All three dimensions must be accounted for, all parent-owned child IDs covered, and full/adapted must retain a genuine structural region of the original owner in the actual product owner. Fragment must retain actual source. A closing tag or incidental import is not a substantive retained region; independent review decides significance.
- `browser_comparison`: `method:"browser"`, `original` and `product` objects each with actual `route`, matching `viewport`, `theme`, semantic `state`, `observation`, and distinct project-local screenshot or trace `artifact`. Product route must match the decision. `differences` explains observed and permitted visual/behavior differences. Compare the same interaction state (e.g. expanded sidebar, selected route, narrow menu, hover/focus) rather than a different screen; repeat appropriate states/widths where interaction requirements demand it.
- `reviewer`: independent human/agent reviewer `name`, `independent:true`, `disposition` matching actual extent (full, adapted or fragment), and concrete `observation` comparing original source/anatomy/behavior/styles and matched browser states. Review changed regions, child owners and all relevant source/style diffs. Reject unsupported claims and correct the extent; do not certify an all-rewritten owner as adapted merely because it retained the original filename.

Repeated uses of an identical selected owner/variant may reference the same immutable pristine files/hashes—do not duplicate copies. Each decision still records actual product source and consumer-route/state comparison evidence. A genuine fallback with proper no-match/gap evidence has no claimed original source and does not require fabricated fidelity artifacts. File hashes/excerpt matching and evidence records are preflight only; no percentage or textual check can prove semantic fidelity or authenticate the acquisition/reviewer/browser independently. Inspect real original, actual current product, and reviewer evidence. A missing pristine file, stale hash, absent retained source, unsupported replacement, unrelated screenshots or missing independent disposition means the fidelity gate is unpassed.

## Stateful catalog fidelity and actual hit geometry

A comparison of the default expanded sidebar alone cannot establish retained behavior. For each selected stateful owner (including rail/sidebar, accordion, popup, table selection, tabs and controls), preserve the relevant original state anatomy and compare the actual corresponding product states; for a collapsible sidebar measure original expanded and collapsed rail dimensions, actual icon/label visibility, center/flank target hits, focus, route outcomes and open/close frame behavior. Test direct deep link AND real sequential route navigation/back/forward, resize and rapid toggles in normal/reduced modes. A collapsed state that has a working toggle but a zero-width track or unreachable route icons fails regardless of expanded fidelity. Use exact original dimension tokens by default; preserve intended source declarations when correcting selector scope/specificity. Distinguish a full-page screenshot capture temporarily changing the viewport from actual steady viewport layout; use real viewport geometry before, during and after actual nav/resize, not a single differently sized screenshot. Record the affected state and exact source/observed geometry in the ledger and browser QA. Test analogous stateful components, not only the sidebar example.

## Original CSS owner boundary

A distributed block/demo stylesheet can contain broad selectors that accidentally style composed children from other catalog owners. Preserve its intended visual declarations, but isolate the stylesheet to the actual sidebar/header/control owner rather than every nested button, input or table in the workspace. For example, a shell rule targeting `.pu-sb-main button` sized unrelated embedded register/export and pager actions to 32×32; narrowing to the actual direct header descendants preserves intended source geometry without a custom restyle. Verify actual before/after computed dimensions, text/indicator containment and physical target on each affected family after shell/block composition, not just in standalone preview. Compare original and product at equivalent state and supported theme. Document a scoping adaptation and exact selector, not a new visual design; do not globally override catalog styles. Nested artwork/media rules must likewise target actual art containers, not all SVG/span descendants: a product review owner can apply 100% artwork width/height to a SharedSelect chevron, leaving its selected text at zero width. Check the real selected-value Range, indicator dimensions, control content box and visible hit targets on both untouched first-party preview and product, across widths and long labels. If the original preview itself has a real usability defect, compare other first-party variants or make only the specific owner-boundary correction and document it; preserving original style does not mean preserving an unusable field.

## Independent rendered census and pre-production video review

After adapting catalog source, inspect actual edited modules for unresolved local names, hooks, imports, callbacks and retained provider bindings. Run the project's lint/static checks (e.g. no-undef where supported) or review an explicit source trace for unresolved names; a successful bundler build alone can miss runtime unresolved hook identifiers. Open every actual planned route in a running product browser with error capture active, even when the build passes; verify expected visible route content before exercising interactions. A plan can be internally complete while an actual rendered route introduces new UI. Before certifying release, a separate QA reviewer walks every real route/role/section/state and reconciles the actual component/block inventory with the planned ledger, including each individual button/action, input/choice, navigation/overlay, card/identity, feedback/data/media and any domain-specific feature. Shared owner rows may cover equivalent consumers only when the precise variant and behavior match; enumerate paths and review their actual rendered state. A different behavior or owner needs a distinct decision. Record planned vs observed routes/sections, matched owners, explicit valid gaps, uncovered/unverified items, and resulting repairs. A missing or untested requirement is not a pass. User examples are prompts to discover patterns across the entire product, not the boundary of the inventory.

Record short silent actual browser interaction videos or direct measured frame traces for representative motion/high-risk interactions (not an assembly of still captures); retain actual hover, press/active, click, keyboard, close/reopen, position interpolation, responsive and reduced-motion outcomes. Pair them with exact route, viewport, action and measured result. For production skill changes, run clean-build and independent app QA before requesting readiness approval; after approved merge, independently retrieve the released main commit, build and repeat the same gates and relevant actual UI checks. Do not label branch tests as post-release tests.
