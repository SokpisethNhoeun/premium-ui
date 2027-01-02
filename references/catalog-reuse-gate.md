# Catalog reuse ledger and evidence gate

Before implementing a new complete workflow, page or block, enumerate the required behavior and screen full catalog blocks first. Select a fitting actual source block, adapting its public code to the product's data, actions, accessibility and design. Only use a fragment, separately composed controls or a fallback after recording why the full block fails the required behavior, is unavailable, or genuinely conflicts with the product. Do not leave an installed example unused while recreating its appearance in unrelated code. This adds a source-ownership check to the existing browser acceptance workflow, not a substitute for it.

Inventory **all** required page/block workflows and important component owners; each inventory ID must have exactly one decision. Include all affected routes and interactions: split requirement IDs when the same control has different consumers/routes or behaviors. Screens, queries and evidence observations must reflect actual catalog inspection. A family name, asset count or guessed ID is not provenance. Record exact IDs from the pinned public index. If metadata is ambiguous, inspect actual previews, code and alternate family queries.

Before implementation, follow the [mandatory product and catalog plan](pre-implementation-plan.md) and use plan phase. Preserve the original brief; analyze missing behaviors, adjacent cases, data/roles, tradeoffs and safe in-scope improvements. Plan phase requires a top-level `plan` with `product`, `original_brief`, `scope`, `data_contract`, `design_direction`, `roles`, `screens` (each with route, role, job, requirements array of IDs), and explicit arrays `assumptions`, `gaps_and_tradeoffs`, `out_of_scope`. Each decision includes `planned_owner` and `qa_plan` array with action and expected observable outcome; full-block screening and source/behavior observations are still required. It does not require final files or runtime passes. Keep the same ledger and add real binding/evidence later.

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
  "requirements":[
    {"id":"orders-register","scope":"block","behavior":"Show actual orders with accessible filtering"}
  ],
  "decisions":[
    {
      "requirement_id":"orders-register",
      "route":"/orders",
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
- `screened`: list the actual considered exact IDs, source and behavior observations. When a candidate has `result:"gap"`, add `behavior_gap` spelling out what required behavior is unsupported or incompatible. A missing metadata search result is not proof of absence; use relevant alternate queries and live catalog. If no complete blocks can be screened, `full_block_screen.catalog_ids:[]` requires a concrete `no_match_reason` explaining actual search coverage.
- `mode`: `full` uses the complete selected source; `adapted` keeps its substantial structure and logic while adapting; `fragment` requires a specific `fragment_reason` explaining why full-block use is unsuitable, and provenance listing which source was retained; `fallback` requires `catalog_id:null`, `fallback_reason` and `fallback_owner` and cannot bypass a screened fitting item; `manual` means a selected catalog source with a complex import/render mapping, e.g. wrappers, dynamic loading, aliases, re-export or same-file composition. It requires `binding.manual_trace`, a project-local JSON review artifact with the same owner_source, consumer_source, exported_symbol, imported_symbol and import_specifier fields as the binding, plus an ordered chain of {source, observation} entries connecting the actual caller to the owner. Include intermediary wrappers and record how actual browser inspection confirms the binding. A fallback with complex binding can also record a manual trace. No mode permits a visual-only clone to claim reuse.
- For normal static JSX imports, the checker resolves relative imports against the consumer path, checks exported symbol and named/default/aliased local import and apparent JSX invocation. Do not use fake calls, comments, or unused imports. Manual trace is a review artifact; its presence does not prove the chain.
- Provenance describes the exact selected item's public source, retained code/behavior, meaningful changes. For a fragment, specify retained functions/sections rather than claiming an entire block. Retain reviewable source diff or acquisition notes; check the user's agreed visual fidelity and functional scope. Lexical validation cannot distinguish copied source from a merely renamed clone.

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
  "cases":[
    {"action":"Apply an order filter and clear it with keyboard","observed":"Matching order IDs only; clear resets filter and keeps focus","status":"pass"}
  ]
}
```

Record actual selected route, locator, caller/owner trace, viewport and observed results; retain browser logs, screenshots, interaction snapshots or equivalent trace separately where useful. Include each applicable acceptance case, state/variant, responsive viewport and input modality from the skill's existing quality workflow. The checker requires a recorded pass with at least one case; it cannot determine that every applicable case was included, or independently rerun the browser. A screenshot by itself, storybook demo disconnected from actual route, passing build, or imported-but-unused component does not establish rendered reuse. A fallback uses `catalog_id:null` for the browser record. Do not pass new implementation until the appropriate owner and real state/workflow acceptance are verified.
