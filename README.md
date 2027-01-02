# Premium UI

**A design-and-build skill for polished, accessible, high-quality web interfaces.**

[![MIT License](https://img.shields.io/badge/License-MIT-2ea44f)](LICENSE) [![Agent Skill](https://img.shields.io/badge/Agent%20Skill-SKILL.md-171717)](SKILL.md)

Skill name: `premium-ui`

For the stable production skill, see [PRODUCTION.md](PRODUCTION.md) and the verified [production branch](https://github.com/SokpisethNhoeun/premium-ui/tree/production).

A catalog-first agent skill for building polished, responsive, interactive web products from scratch or improving existing apps. It uses [Premium UI Components](https://premiumui.shop/) as the first source for compatible components, blocks, AI demos and statistics, with narrow maintained fallbacks only for genuine gaps.

**Looking for installable React components?** See the [Premium UI Components documentation and source sample](components/README.md) or explore [premiumui.shop](https://premiumui.shop/).

Premium UI is an independent open-source skill with its own quality standards, designed to adapt to each product's identity and workflows.

## What it does

- Converts product requirements and known backend/API contracts into coherent flows, design tokens, and reusable components.
- Maps each UI need to an exact available Premium UI component or block, checks its editable code and installed dependencies, and preserves working existing owners. Uses maintained alternatives only when the catalog cannot meet the actual requirement.
- Guides AI and interactive UI: choice pickers, cards, forms, charts, tables, date ranges, action feedback and more.
- Checks mobile and desktop interactions, dark/light themes, accessible focus, layout stability, loading/error states, and reduced motion.
- Provides a research-backed catalog of 20 advanced UX techniques, including optimistic updates, undo, interruptible motion, and safe retry semantics.

## Use

Copy or clone this directory into the skills directory configured by your agent's host, or import it as a personal skill in a compatible application. Keep `SKILL.md` alongside its `references/` directory. The skill doesn't require installing every recommended library.

For Codex or compatible agents, invoke `$premium-ui` followed by a description of the website and the important workflows. For example:

> Use premium-ui to build an admin dashboard with an AI assistant, order list, payment review and responsive navigation. Use fictional fixtures and verify real interactions in light and dark mode.

For an existing app, provide the source and, when available, an authorized preview/test URL. Ask for a focused UI upgrade or an explicitly scoped full presentation-layer redesign. The agent selects the routine mode automatically and asks before broad replacement unless you already authorized that exact scope. The skill does not grant authorization to deploy, connect live backends or modify production.

## Catalog-first selection

1. Identify the needed components and blocks from the product workflows.
2. Search [the published Premium UI catalog](https://premiumui.shop/) or run `python scripts/find_premium_ui.py "select input"` from the skill folder to locate exact install IDs in the bundled snapshot.
3. Shortlist the relevant variants and blocks by specific user needs; compare actual previews and Get Code before choosing. Adapt the best-fitting source to the product contract, then verify actual interactions.
4. For a genuinely missing or incompatible capability, document the gap and choose a maintained compatible fallback.
5. Treat user examples and corrections as patterns to investigate across the product: identify equivalent occurrences, preserve intentional differences and existing contracts, and fix/test every affected in-scope component, block and workflow. Do not make the user report the same recurring issue one route at a time.

Illustrative candidates, not fixed defaults: bounded single Select `shared-select` vs multi-select with Clear `select-33`; orders register `datatable-example-03` vs orders export `datatable-export-02`; two-plan billing switch `pricing-component-01` vs four-plan comparison `pricing-component-05`. Choose based on actual requirements. See the [selection guide](references/premium-ui-catalog.md) for more.

## Automatic project modes

| Mode | Start with | Main approach | Acceptance |
| --- | --- | --- | --- |
| Fresh build | Product brief and user jobs | Choose compatible stack, tokens, components and workflows | Rendered usability and complete task paths |
| UI maintenance | Existing source + authorized rendered baseline | Retain working stack and contracts, fix or restyle affected components | Original behavior and targeted regression pass |
| Full UI redesign | Existing source + baseline + explicit agreed replacement scope | Choose compatible UI stack, map old/new components, migrate in isolated or incremental slices | Verify preserved backend/API/data/permissions, intentional UI differences and rollback readiness |

The agent chooses the approach and libraries automatically; material scope or stack migrations require user agreement. See [existing-project workflow](references/existing-projects.md). React, Vue, Svelte, Angular and other frameworks can use their compatible component systems under the same quality gates.

## Build workflow

![Premium UI workflow: discover, select, build, verify, deliver and refine](assets/workflow-mint.svg)

<details>
<summary>View the editable decision flow</summary>

```mermaid
flowchart TD
    A[Product brief and user goals] --> M{Existing implementation?}
    M -->|No| B[Discover API and map workflows]
    M -->|Yes| X[Audit source + authorized browser baseline]
    X --> Y{Broad UI replacement requested or justified?}
    Y -->|No| C[Agree palette and choose tokens/libraries]
    Y -->|Yes| Z[Agree replacement scope and migration plan]
    Z --> C
    B --> C
    C --> D[Build accessible interactive UI]
    D --> E[Browser QA: mobile and desktop]
    E --> F{Acceptance checks pass?}
    F -->|No| G[Reproduce and fix the defect]
    G --> E
    F -->|Yes| H[Deliver verified result]
    H --> I[Record reusable lessons]
    I --> J[Improve skill and references]
    J --> A
```

</details>

### Four quality dimensions

The skill integrates four complementary quality dimensions. Each points to the actual rule owner and observable acceptance checks.

| Visual/motion focus | UX guidance | General guidance | Real interaction QA |
| --- | --- | --- | --- |
| [Design review and local WebPs](references/design-review.md): hierarchy, alignment, typography, neutral/secondary roles, light/dark composition; first-party Premium UI gallery only. | [Advanced UX patterns](references/advanced-ux-patterns.md): select patterns that solve a real user need; feedback, recovery, discoverability. | [Existing-project modes](references/existing-projects.md), [API discovery](references/api-discovery.md), and [libraries](references/libraries.md): clarify scope, preserve contracts and select maintained primitives. | [Interaction quality](references/interaction-quality.md): exercise actual rendered click, keyboard, touch where available, viewport, focus, state change, failure and recovery; log observed outcomes. |
| [Motion feedback acceptance](references/interaction-quality.md): visible press, selection, reveal, close and feedback, with reduced-motion equivalents. | [Generative UI](references/generative-ui.md) and interaction quality: clear choice, next action, accessible labels, safe Undo and status. | One shared design system and rule precedence; selectively retrieve relevant references, not entire external skills. | Compare actual normal/reduced interaction states, stable bounding boxes and real outcomes; record pass/fail/not tested rather than infer from source. |

### Quality gates

| Gate | Evidence |
| --- | --- |
| Design | Coherent tokens, typography, spacing and a product-specific layout; rendered visual hard stops |
| API contract | Confirmed request/response schemas, roles, validation and edge states; explicit mock scope when no backend exists |
| Interaction | Real controls; loading, empty, error, confirmation and recovery states |
| Stability | Neighboring control geometry stays stable during selection and loading |
| Consistency | Per-product token and variant alignment, mixed-height row centerlines, icon/label grouping and stable feedback |
| Accessibility | Keyboard, focus, reduced motion, contrast and touch targets |
| Responsive | Verify at 320/360/390/430 CSS px and desktop; contain intentional table scroll |


1. Understand users, workflows and missing UX.
2. Choose a compatible library stack and coherent visual language.
3. Implement accessible component behavior and tests.
4. Exercise the rendered app on phone and desktop, including edge states.
5. Refine using observed defects and report what was actually verified.

## Reference files

- [Library catalog](references/libraries.md)
- [Existing project audit, maintenance and redesign](references/existing-projects.md)
- [Backend and API discovery](references/api-discovery.md)
- [Generative UI](references/generative-ui.md)
- [Interaction quality and layout stability](references/interaction-quality.md)
- [Regression and Learning Catalog](references/regression-catalog.md) — first-pass failures, evidence, prevention and verification status
- [Design review and repeatability](references/design-review.md)
- [Premium UI live gallery capture references](assets/visual-references/premium-ui/) — optional authentic first-party snapshots; compare live behavior and choose domain-fit variants.
- [20 advanced UX patterns](references/advanced-ux-patterns.md)

## Update log

| Version | Changes |
| --- | --- |
| Requirement-specific catalog and recurring-pattern audit | All 3,107 pinned public installer IDs discoverable; compare matching component, block, AI and statistics variants using actual requirements, not a universal ID. Apply user examples/corrections across all equivalent in-scope callers and preserve intentional differences. Live preview observations: multi-select with Clear selected two values and cleared them; avatar Select, sales orders export, four-plan comparison and command approval detail pages inspected. These are scoped gallery checks, not proof of every example or fresh app transfer. |
| Passive focus reveal and calendar header paint | Actual clipped exact target 1.6s→14–16ms controlled; true occlusion waits for paint; scoped HeroUI single Calendar header/nav contrast12/12. |
| Clean loaded drafts and actual overlay focus | Reload/no-edit corruption0/12→12/12 controlled; same/alternate guard exact H1 controlled24/24; first phone menu4/8→8/8; passive expiry independently verified. |
| Actual action discovery and focus/receipt lifecycle | Four new caller-audit tests; controlled rapid guard12/12, full narrow receipt bounds12/12 and same expanded Next→Undo12/12. Independent KPI/guard paths each12/12. |
| Full multiline selected label and semantic continuation | Actual four-line Select and stable neighbor geometry 8/12→12/12 controlled; expanded journal route 12/12, account logical return 12/12 pointer/keyboard. Early timing 11/12 qualified. |
| KPI glyph separation and nested logical focus | Actual narrow KPI ranges8/12→12/12 controlled; nested Keep0/12→12/12; mobile account menu/return with scoped layer correction12/12 pointer and keyboard. |
| Stationary menu motion and keyboard focus clearance | Actual normal menu movement corrected8/8, rapid and dirty/keyboard paths verified; sticky toolbar genuine Tab and Enter had covered focus12/12→unobscured12/12. Added named focus checker and narrow optimizer compatibility. |
| Same-value Select branch and independent durable history | Frozen body lock/same-value misses24/24; controlled actual changed/same pointer/Enter36/36 exact Hold. Two independent durable-history and first-day-focus matrices passed. |
| First-open calendar focus and direct Sheet composition gate | Actual nested first focus0/24 selected →24/24 controlled, exact inner/outer return24/24; safe shared-motion top Sheet preflight10/11→11/11 on unchanged source. |
| Durable recovery after newer receipt; safe compiled selector grouping | Actual original transient restricted after second write; controlled durable history24/24, stale same-record disabled12/12. Accept only the exact known merged closed owner selectors. |
| Compound Select geometry and late owner focus | Actual label/icon containment16/24 frozen →24/24 controlled, exact Hold24/24. Short-height calendar arrows/Apply12/12; old guard Keep/Leave and new input8/8 each controlled. |
| Actual Sileo adapter binding and ordinary date return | Frozen narrow receipt clipped and four Undo targets unreachable; controlled full paint and exact actual Undo12/12, ordinary date Escape focus12/12. Added direct host/import/emitted CSS check. |
| Logical mobile sidebar provider and stable feedback lane | Fresh mobile menu crash8/8; controlled actual open8/8, rapid reopen16/16, Keep/Leave8/8 each; direct Audit early/painted24/24, exact 320 lane stability8/8; wider lane shifts remain. Added narrow direct source diagnostic, runtime transfer pending. |
| Whole interactive containment and nested reopen focus | Measured header/trigger/popup geometry48/48 controlled, actual no-op glyph12/12, rapid nested owner focus24/24; local ordinary Select24/24. |
| Same-value Select and safe immediate continuation | Scoped all-close Select48/48 controlled; measured full source/continuation lane36/36, narrow date trigger12/12 and nested retirement Escape/Apply6/6 controlled. |
| Per-owner committed Select and later consequential action coverage | Actual caller/hook/stylesheet preflight; controlled immediate Select→Hold12/12 and keyboard lifecycle12/12. Later dependency physical lane corrected12/12, exact original Undo refusal; ordinary date-dialog reentry corrected12/12. |
| Ordinary Sheet exit and actual focus settlement | Actual dual-layer ordinary caller preflight, controlled immediate/+240ms physical reopen16/16 with correct new Escape and preserved draft. Separate actual retirement from a premature timing sample. |
| Version-aware modal release and compact editor/header geometry | Actual guarded H1 corrected16/16 controlled; scoped short-phone whole editor16/16 and full stable source inverse. Installed pointer policy diagnostic and 320px header/hover controlled fixes; fresh ownership32+48 and direct input transfer. |
| Recovery live-draft ownership and full origin bounds | Frozen correct persisted inverse but wrong visible editor rejected16/16; controlled clean/dirty other editor recovery32/32 with actual clean no-op. Full visible source action and receipt chain16/16 after measured short-height spacing. |
| Scope closed-layer pointers and full-action lanes | Global closed trigger rejected; controlled actual choice/reopen16/16, direct full typing16/16; measured receipt reserve and actual flank16/16 after genuine local reveal. Fresh no-op and numeral reach16/16 each in two apps; remaining modality/first-target gaps open. |
| Stable choice ownership, visible status and calendar sizing | Controlled disjoint Select domain26/26; actual visible no-op glyph/clip gate rejected eight frozen cases then passed13/13 corrected; actual physical late-date calendar13/13 after scoped width. Fresh scope and durable focus qualified; separate transfer gaps remain. |
| Durable keyboard focus, calendar and guard transfer | Separate actual status target corrects post-Restore focus13/13; fresh confirmed mobile Keep/Leave and visible calendar numerals transfer. Fresh date opener and unintended destination scope defects remain open. |
| Event-time recovery identity | Frozen wrong inverse13/13 rejected; actual named durable pointer13/13 and reload→Tab→Enter13/13 accepted, preserving later edits. Transient collapsed before final click12/13, not credited as transient recovery. |
| Logical ordinary guard focus and receipt identity | Exact controlled removed mobile invoker → original editor8/8; accepted Leave H1 8/8 with nonempty confirmed data. A separate fresh receipt action was rebound to a later operation13/13 despite five-point hits; semantic identity gate strengthened; controlled correction pending. |
| Externally opened Sheet occurrence | Generation-scoped actual keyed Sheet root; controlled changed-route input, ordinary return, immediate and 240ms re-open each8/8. |
| Stable compound Select action lane | Optional local container-query grid/stack strategy; controlled medium and longest visible names12/12 each, exact old-center accepted mutation. |
| Accepted guard focus binding audit | Named actual captured owner, begin/commit/release and close callback preflight; controlled H1 24/24 and immediate editor focus 24/24. Fresh actual receipt and whole leaf matrices13/13 and14/14. |
| Pre-activation receipt lane verification | Actual trusted source pointer against settled wrapper/paint, stable clip and named same-painted pointer continuation; controlled 12 short reserved and one tall direct lane. Guard focus and late calendar/leaf containment evidence recorded. |
| Optional receipt-safe scrollport | Measured non-overlapping workspace scrollport; controlled active receipt next/input/Save/Undo12/12 physical and12/12 keyboard, with genuine local reveal only for clipped targets. |
| Hit-safe ordinary guard animation | Scoped closed guard pointer-only marker and actual selected wrapper/compiled CSS audit. Normal mounted physical guard reentry12/12, reduced retired12/12; exact saved draft and H1. |
| Actual dual-layer overlay release binding | Added explicit caller and owner-wrapper preflight; controlled immediate destination input8/8 and date Apply→old opener12/12; independent durable recovery/no-op12/12 in each fresh app. |
| Actual unchanged submit and complete record recovery | Typed whole-record replacement; new real no-op outcome gate separates untouched storage from successful UI acknowledgement. Controlled no-op 12/12, full later-write + recovery desktop4/4. |
| Actual calendar style binding and journal identity | Added named real caller/entry+compiled CSS preflight and local immutable event allocator. Controlled selected state pixel proof12/12 and same-label distinct-write exact recovery12/12; fresh transfer pending. |
| Committed owner release and actual month-day reveal | Bundled scoped Content/Overlay retirement and HeroUI real month-arrow local-scroll starter; controlled immediate destination typing 8/8 and early-day after month change + immediate date reopen 12/12. Distinguish true retirement from mounted overlap. |
| Named guarded route acceptance | Actual old owner overlap, exact new occurrence, destination H1 after true release and nonempty persisted authority; controlled same/different matrix24/24. 248 Python tests plus 8 Node inverse tests. |
| Capture the full business-record inverse | Bundled pure record-field delta helper, exact controlled browser 12/12 inverse/reload/no-op plus 12/12 dependent refusal. Eight Node helper tests; server transaction and fresh transfer still require independent proof. |
| Actual guard ownership and readable calendar states | Bundled Dialog occurrence hook (24/24 controlled real decisions), HeroUI 3.2.9 contrast pairs (two controlled apps, all observed enabled roles ≥6.64:1), and actual aliased Cell content preflight. 240 helper tests; fresh transfer remains pending. |
| Named action clearance during active feedback | Added [surface checker](scripts/check_feedback_surface.py): predeclared navigation/dialog destination, actual same painted receipt, true local wheel reveal for clipped controls, exact no-write authority. Controlled 24/24; independent transfer pending. 236 skill tests. |
| Ready-to-use Sileo 0.1.6 owner adapter | Bundled original scoped CSS validated in two controlled applications: paint/contrast/exact Undo 24/24, mounted theme 16/16, real normal and reduced expiry motion 8/8 each. Replaces misleading width-only starter. |
| Destination actions with prior receipt | New named destination-action matrix with trusted physical events and exact event history; actual freeze 4/12 vs corrected 12/12 after route. 189 helper tests. |
| Protected next target and real editor typing | Five-point expanded-feedback clearance checker; 12/12 actual corrected geometry vs 0/12 frozen, four unintended Undo clicks reproduced; 12/12 per-keystroke identity/save/reload controlled. 186 helper tests. |
| Real owner closure, calendar layering and readable feedback | Controlled mobile shortcut 12/12 plus desktop 4/4; account route close 8/8; cross-month calendar 8/8; full toast bounds and exact Undo 16/16; guarded heading focus 4/4. Independent transfer remains pending. |
| Stable next control and modal feedback layers | Actual selection-status insertion and active modal/toast overlap regression; controlled 12/12 stable previous targets and 4/4 full navigation/recovery workflows; fresh independent transfer pending |
| Progressive rule retrieval | Complete 42-rule quick index, targeted extraction without reading the full interaction reference, three index tests |
| Cross-screen workflow evidence | Durable Undo after route/expiry and dependent eligibility state→option→mutation proof; two new observation checks |
| Mobile overlay transform | Tailwind v4 individual translate reset via component class merge; production bounds and pointer checks at four widths; official source transfer verified |
| Durable recovery tokens | Created-then-canceled record tested after real toast expiry; exact target restore, consumed token and conflict preservation |
| Action toast reachability | Prevent active notifications covering mobile navigation or next controls; five viewport pointer/Undo checks |
| Owner implementation binding | Check actual component code and apparent runtime imports, not library installation or reference notes alone; seven new tests and two source audits |
| Component-owner preflight | Verify selected local source, package declarations and installed versions before scaffolding; prevent unapproved native substitution; added 11 focused checker tests |
| Chart tooltip hoverability | Added R99 point preservation while pointer enters the tooltip; tested collision-clamped edge points and Escape |
| Free component catalog | Own reusable code catalog first; rendered hover, palette propagation, unrelated-control isolation and code-panel containment checks (R92–R98) |\n| Statistics references | Added portable 28-preview anatomy/geometry atlas with exact public links and explicit access limits |
| Async rejection | Added R90 precise field attribution and pending draft/focus gates; recorded R16 and R42 recurrences |
| Modal validation | Strengthened R27/A06 active-dialog errors, field association and real correction focus |
| Decimal quantity | Added R89 exact-decimal parsing and unit-specific validation; verified R88 scoped independent transfer |
| Responsive navigation | Verified R28/Q04 mobile focus and breakpoint ownership candidate; independent transfer pending |
| Numeric editor | Added R88 field-specific step base and rendered integer acceptance checks |
| In-card reflow | Added R87 responsive full-bleed inset and internal card overflow verification |
| Variant-level acceptance | Exact variant ID and source inventory, size/variant contrast, primitive nesting, alignment and route-owned state isolation; R83–R86 documented with directed evidence |
| Initial release | Library-first workflow, design review, generative UI and interaction-quality gates; 20 advanced UX patterns |
| Documentation | Added a visual build flow and explicit quality gates |
| Premium UI | Renamed skill and added automatic library selection based on task fit, compatibility, accessibility, cost and maintenance |
| Workflow canvas | Added a responsive, illustrated workflow with subtle animated connectors and a reduced-motion fallback |
| Visual refinement | Adopted a consistent charcoal-and-mint palette and versioned the image to ensure reliable rendered updates |
| Generative UI reliability | Preserve conversation, draft, and selected actions across navigation; cancel stale replies on reset; validate prompt routes |
| State consistency | Explicit linked record IDs, single-source derived counts, and cross-screen regression checks |
| Safe Undo | Targeted status deltas, stale-conflict guard, persistent accessible alternative, stable controls and keyboard/touch regression |
| Async workflow prevention | Confirmed-state preservation, repeat-submit guard, cancel/stale callback suppression, accessible retry, stable loading/error geometry, portable product-wide regression gates |
| Filter recovery | Preserve zero-count selection, distinct no-match state, direct reset, result announcements and keyboard focus fallback |
| Project modes | Auto-detect fresh/maintenance/redesign, authorized rendered baseline, cross-framework library fit, contract-preserving migration and regression |
| Form reliability | Preserve raw text; distinguish missing from zero; accessible error/focus, validation and cancel/save regression checks |
| Measurable visual consistency | Shared token and variant audits, cross-axis alignment checks, icon/label grouping, fixed feedback slots and responsive comparison |
| Independent identity | Premium UI product language, with official libraries identified by their actual package names |
| Action hierarchy | Global conversation commands in the header; compact completed choice, stable action row and logical focus |
| Regression learning catalog | 49 evidence-based issues/gaps; intrinsic overflow, visible action feedback, proactive Undo, choice controls, prices and ongoing independent evaluation |
| Neutral default palette | Monochrome product chrome and tables, scoped semantic/brand color and visual parity checks |
| Pre-build acceptance contracts | Define visual, action, choice, responsive and recovery release gates before implementation; distinguish build from rendered QA |
| Radio geometry recovery | Verify real indicator aspect ratio and icon slots, document local choice/Undo/price tests separately from first-pass results |
| Contract-first quality | Backend/API discovery, agreed theme tokens, explicit rule precedence, 320px reflow and rendered visual release gate; independent verification remains ongoing |
| Cross-screen acceptance | 60 initial-render mobile width checks across two independent apps; documented peer metric misalignment and incomplete mutation recovery, with fresh verification pending |
| Date context, confirmation and contrast | Multi-date list labels, accessible in-app confirmation and ordinary selection defaults, measured WCAG contrast; documented three new first-pass failures and a recurrence |
| Controlled dialogue focus | Documented lost-opener focus and explicit controlled-modal restoration; independently observed aligned metrics and accessible styled choice menus |
| Reopened responsive and focus regressions | Verified isolated table containing-block fix across 12 failing route/width combinations; documented invalid field association, hidden drawer tab order, safe reset and removed-opener focus |
| Existing-project parity | Independent presentation-only maintenance and redesign preserved mock model/test hashes and replayed functional workflows; former mobile overflow and focus failures verified corrected on the maintenance copy |
| Contract-first accessibility and conflict gates | Two local HTTP-backed ecosystem builds tested. 56/56 route-width checks passed; recurrent palette, modal, focus, validation and contrast gaps plus date-range and stale-capacity defects documented. Strengthened acceptance; fresh transfer verification pending. |
| Measured contrast and query-scoped recovery | Controlled fresh retest: 60/60 route-width checks, version and capacity conflict reconciliation improved, invalid date distinguished from empty. New cross-query stale-read failure documented; optional opaque contrast pair checker passed 7 tests. Remaining contrast, focus and navigation gates stay open. |
| Bilingual records and media controls | Independent Khmer/English multi-currency and media builds: 52/52 scoped mobile widths, precise separate currency values, real missing-image fallback and scoped favorite recovery. Repeated Undo, intra-row overflow, shortcut-hint and focus/contrast recurrence documented; new prevention gates await retest. |
| Independent project and itinerary checks | 60/60 scoped mobile route-width checks; local optimistic rollback, single-use Undo and draft recovery observed. Repeated native selection, focus, palette and history gaps; stronger competing-version fixture and route-history gates. |
| Measured geometry and responsive semantics | 56/56 scoped route-width checks across two local HTTP-backed apps, with retry/conflict and unnamed mobile icon regressions. Added dependency-free geometry checker (9 tests), live sampled containment/target checks and stronger fixture/retry/accessible-name gates. |
| Matched retest and combined-state quality | 56/56 route-width and 48/48 selected row-containment checks; independent outputs differed in safe retry, mobile control names and focus. Documented hover/selected contrast, lossless draft feedback, loading and overlay recovery. |
| Programmatic choice state and durable acceptance | Two independent HTTP-backed editorial/workshop evaluations passed 60/60 route-width checks, safe retry and scoped Undo; selected-hover contrast improved. Actual mobile semantics, draft acknowledgement and focus gaps remain; new stable evidence gate. |
| Replay receipt and domain-invariant acceptance | Independent local event fixture exposed an impossible linked state after a simulated competing write, plus a historical replay receipt/current-record distinction. Added two portable checks. Browser verification and fresh transfer remain pending. |
| Rendered event and research retest | Event routes 32/32 measured widths passed; research 29/29 measured widths overflowed, 3 unmeasured. Isolated positioned table wrapper passed 6/6 measured widths, 2 unmeasured. Semantic choice transfer passed; invariant, draft, focus and contrast regressions remain open. |
| Early component gate and receipt reconciliation | Independent grant and asset builds: 62/64 measured phone width checks passed. Two-tab historical replay was correct in one app and stale in another; changed-payload idempotency mismatch was not rejected in the asset fixture. Added early reusable component acceptance and exact receipt/current-state checks. |
| Matched replay and responsive retest | Two fresh matched-domain builds passed 64/64 measured phone widths. Two-tab replay kept latest canonical record on both, same-key mismatch rejected, and linked prerequisite conflict reconciled. Mobile overlay focus/Escape remained incomplete, so strengthened modal/nonmodal distinction. |
| Board and exhibit interaction QA | 60/60 measured mobile route widths. Board dirty-close Keep editing unexpectedly saved a draft (isolated prevention probe passed click/keyboard); exhibit reviewed alternative text did not reach actual image semantics. Both documented as open fresh-transfer gates. |

| Retry state ownership and media semantics | Matched board: 28/28 loaded phone route widths; matched exhibit: 32/32 measured narrower mobile views. Informative image names followed saved alt text in preview and gallery; scoped media regression verified. Newer draft loss and mobile overlay Escape recurred; added pre-build state ownership matrix and modal navigation classification. |

| Cross-record recovery and inverse-surface action | 64/64 loaded mobile route-width checks across two independent ecosystems. Exact retry preserved newer drafts, two-record saves and scoped Undo passed; remaining cross-record feedback failed to identify the original target. A blank inverse-panel CTA measured 1:1 foreground/fill at desktop and phone. Isolated corrected normal/hover pairs measured 15.54:1 and 13.11:1; fresh transfer pending. |

| Matched recovery and semantic review | 64/64 loaded mobile route widths. Fresh target-named cross-record retry and inverse CTA contrast transfer passed; actual visitor artwork was still hidden from assistive technology despite metadata, unlabeled switch and inline navigation order/focus defects observed. Strengthened media, switch and navigation gates; fresh transfer pending. |

| Semantic observation gate | 64/64 loaded mobile route widths and keyboard in-app choice transfer. Recurrent hidden informative artwork, stale navigation badge, ambiguous cross-module retry and dependent eligibility were documented. Added an optional dependency-free checker for actual named-role, count, target-message and focus observations, with 7 helper tests. Not a comprehensive accessibility audit. |

| Entity-scoped review and media semantics | Independent rendered apps confirmed meaningful equivalent media descriptions; changing the selected record revealed stale review completion across records. Added entity- and revision-scoped review acceptance. Fresh review-state transfer remains pending. |

| Concise acceptance routing | 64/64 loaded mobile widths across two independent apps. Replaced repetitive operative bullets with six decision-and-test gates linked to owner references; strengthened rejected-draft preservation on record switches. All existing helper tests pass; fresh independent transfer pending. |

| Scoped review transfer and history recovery | 64/64 loaded mobile route-width checks. Independent review/checklist scopes and linked counts passed; pending editor history reset and rejected-write focus recurred. Added explicit draft re-entry and focus rules plus consistent fixture clock chronology after a rendered date-order defect. Fresh transfer pending. |

| Draft lineage observation | 64/64 loaded mobile width checks. Actual paired tests verified fixture chronology, but one app discarded failed and separate unsaved drafts on record switch. Extended semantic checker with exact confirmed/draft/identity and visible state checks; 10 semantic helper tests. Fresh transfer remains mixed. |

| Shell and form action geometry | 56/64 measured loaded width checks; narrow header overflow and stretched primary form action found. Isolated rendered component probes restored 305/305 header width and 44px action height. Also verified scoped cache race and read-only prefetch in a controlled fixture; fresh app transfer pending. |

| Negative intent-replay contract gate | Independent local fixtures yielded mixed results: exact replay succeeded once; a direct route-handler check found changed field or target incorrectly returned the original success. Required separate negative assertions and authoritative record/event reads, plus scope checks for delayed mutation-triggered refresh. Browser and transport acceptance remain separate. |

| Optional replay observation checker | Nine focused helper tests passed. Independently observed synthetic route handlers yielded 3/3 and 1/3 replay gates, respectively; the checker detects false success, missing negative cases and unexpected state/event changes. This is an isolated edit oracle, not a network or browser test. |

| Focus-path observations and mobile transfer | 64/64 loaded mobile widths across two independent HTTP-backed synthetic workspaces; scoped delayed read/write behavior held. Existing native selector and inline navigation tab-order/retry-focus defects recurred. Optional focus-path checker validates actual ordered role/name and visibility observations; 37 helper tests pass. |

| Adjacent mutation draft ownership | 68/68 loaded mobile widths across two independent ecosystems. Actual separate receipt/review actions exposed revision-keyed draft loss and unintended text submission. Added stable draft identity/base-version reconciliation and operation-owned fields; action-fields checker catches unintended confirmed-field changes. 39 helper tests pass; fresh transfer pending. |

| Current-revision evidence and action grouping | 64/64 loaded mobile widths and independent content/status workflows preserved drafts and operation-owned fields. A new revision still reused stale individual checklist evidence; concrete negative test added. Two projects had 0px gap between separate stacked actions; isolated rendered group achieved 8px, aligned width, and 44px controls. 41 helper tests pass; fresh checklist and action-group transfer pending. |

| Semantic no-op protection | 64/64 loaded mobile widths on independent readiness and editorial desks. Current-revision checks invalidated correctly after real edits. An unchanged Save nevertheless reopened review and added an event; added contract-specific dirty/no-op guards and optional observation check. 43 helper tests pass; fresh no-op transfer pending. |

| Scroll boundary and no-op transfer | Independent bilingual and archive desks passed 52/64 loaded mobile widths; archive table pages reproduced document overflow despite an inner scroll wrapper. An isolated real browser experiment restored 320/320 page width, kept 690px table width, and verified keyboard activation through local scrolling. Two no-op save workflows preserved readiness and history. Added the optional scroll-boundary observation check; 45 helper tests pass. Fresh table containment transfer remains pending. |

| Same-view choice focus and current review evidence | Two independent apps passed 56/64 loaded mobile widths; one far-column table action reached by local keyboard scrolling, the other reproduced hidden-header overflow. A scope radio focus-loss defect reproduced and isolated correction preserved consecutive arrows and Tab/Shift+Tab. A changed amount still reused stale budget checks; the optional review-invalidation checker correctly rejected that observed case and passed the independent workshop review. 47 helper tests pass; fresh after-rule transfer remains pending. |

| Responsive scope and cancelled selection integrity | Independent collection and editorial desks passed 63/64 loaded mobile widths; one retained scope keyboard focus and rechecked current evidence, the other hid the mobile scope selector and left its displayed selection inconsistent after cancelled navigation. Two isolated browser cases verified compact scope access and immediate restore of committed choice. Optional scope-identity checker correctly separates failures and passes; 49 helper tests pass. Fresh transfer pending. |

| Dirty-scope guard transfer | 64/64 loaded mobile widths; both independent apps preserved visible scope selection and local table scrolling. The media in-app guard retained committed selection and dirty caption on cancel, then changed scope only after explicit discard. An independent native-confirm flow still showed the wrong scope after cancellation. Strengthened the pre-reuse dirty-scope guard criterion; 49 helper tests pass. |

| Mobile overlay and observable interaction motion | Direct review feedback identified normal-flow mobile menu displacement and missing animation on two independent first passes. Source corroborated both. Required top-anchored global menu overlay, shared normal-motion tokens and reduced-motion equivalent feedback, with optional overlay-stability and motion-feedback observation checks. 53 helper tests pass; fresh rendered validation remains pending. |

| Historical neutral foundation + purposeful secondary accent (superseded) | Refined the visual direction following review feedback: preserve neutral core chrome and dominant primary actions, allow one coordinated accent ink/tint for secondary actions, selection, key information and data, independent semantic colors, explicit state contrast and non-hue signals. Sample opaque color pairs 5/5 numeric checks pass; rendered fresh transfer remains pending. |

| Revision-bound approval intent | Independent synthetic models exposed an important negative case: a review captured before a competing content edit must not attest to a later unseen revision. Enforce the observed revision at the authoritative mutation boundary, reject stale never-accepted approval without changing state or history, and require new review of the current revision. Model-level defect and guarded candidate verified; rendered/HTTP transfer still pending. |

| Rendered overlay, normal motion and secondary accent validation | Two independent demos passed 64 route/width measurements. Actual menu and selection intermediate transitions plus secondary accent contrast passed scoped checks. Focus escaped the modal drawer and a controlled dialog returned focus to the body; require composed trigger/close-focus ownership and closed-menu exclusion before reuse. Reduced-motion and rapid interruption coverage remain open. |

| Active overlay hit-test gate | Independent archive review exposed a dirty confirmation obscured by a navigation drawer, so the intended Cancel button hit an underlying menu item. Require coordinated overlay ownership and actual pointer hit/Cancel/Confirm tests. Separate top-layer candidate passed 8/8 hit checks and four-width Cancel/Confirm/focus outcomes. New semantic helper detects occlusion; 56 tests pass. Frozen first-pass regression preserved. |

| Clean scope-switch draft binding | A rendered synthetic service editor reused North content after a clean switch to South with the same record ID/revision and accepted a wrong-scope save. Require loaded-snapshot/draft ownership checks, matching identity at dispatch and clean scope-switch negative tests. Isolated candidate prevented foreign draft/late response and preserved separately parked drafts. Added clean-scope-editor checker; 58 tests pass. Fresh independent transfer pending. |

| Wide-table containment preflight and current independent transfer | Two isolated current-pin projects verified clean scope draft binding and nested confirmation pointer interactions. A wide-table build still leaked absolute hidden header/action labels: 20 width failures. Separate one-line local positioned-wrapper experiment restored all 20 and preserved keyboard access to far-side actions. Require explicit containing-block preflight on every wide table, not card-only coverage. 58 helper tests pass; fresh unmodified table retest pending. |

| Computed modal accessible names | The newest two independent wide-table builds passed targeted rendered containment and far-side keyboard actions. A native menu and nested confirmation in one build remained unnamed in the accessibility tree despite visible text. Require actual computed modal role/name on every composed entry point. Isolated three-dialog example exposes distinct names; semantic helper treats explicit absence as negative. 59 tests pass; fresh naming transfer pending. |

| Actual focus cycle and scrolled top-overlay acceptance | Two current independent builds exposed all six expected modal names. Native reverse Tab still reached body and one global menu defaulted to centered geometry. Isolated top-anchored callback with scoped first/last cycling preserved the actual background scroll at four widths and returned focus; keyboard testing used the focused opener without programmatic refocus. Fresh unmodified scrolled/wrap transfer remains pending. |

- **Scrolled overlay stability:** independent React/Next tests exposed complementary geometry/focus gaps; require stable scroll and root width while open, not only after dismissal, and actual focus wrapping in the same implementation. Added `overlay-scroll` geometry check with 61 helper tests passing.

- **Measurement correction:** stable gutter can preserve the rendered layout even as document clientWidth changes. Measure the same actual layout box and background landmark while open; fresh candidate passed all four widths, frozen original failed all four. Independent transfer pending.

- **Independent revision-bound release test:** a previously unaccepted stale approval was rejected by a real rendered workflow; fresh review accepted exactly once. Two independent model suites agree. Mobile navigation still needs a visibly reachable scrolled opener, and compensation must be evaluated against actual body/content landmarks.

- **Named scroll surfaces:** geometry and far-action success do not establish semantic grouping. Added an appropriate named region/group gate, grounded in WAI-ARIA and confirmed with an isolated browser comparison; independent composed transfer pending.

- **Form coverage and overlay composition:** actual first passes exposed loss of an unregistered secondary form draft and duplicated scrollbar compensation. Require every editable surface to have a scoped draft contract, and select one scroll-lock compensation owner. Isolated corrected overlay passed four actual widths; fresh transfer pending.

- **Header and record-action consistency:** verified scoped secondary-form draft retention in two independent builds. Added nonshrinking icon targets and stable selector tracks, and distinct action+target accessible names. Isolated header candidate passed both labels at all four phone widths; independent transfer pending.

- **Review and navigation integrity:** two independent builds verified named record actions. New rendered regressions reveal an accepted decision retaining stale supporting evidence and a row action navigating before dirty confirmation. Require versioned review-bearing inputs and one atomic pending navigation intent; isolated corrective cases passed the targeted decision and route checks, further transfer pending.

- **Real settings and eligibility:** fresh independent evidence uncovered an accepted incomplete-prerequisite decision and a density selection with no rendered effect. Added authoritative negative-case checks and actual downstream preference measurement; isolated corrections preserved action target size and blocked incomplete readiness. Reopened repeated queue action naming where the earlier scoped register pass did not generalize.

- Independent League/Procurement QA confirms functional density and prerequisite gating; generic confirmation copy now has an explicit intent check. 63 helper tests pass.

- Curated the five external skills and standards into self-contained design rules; external prompts are no longer part of normal implementation context. Source comparison and conflict decisions documented below.

- Museum and Residency validate material-edit decision invalidation; actual contextual tab navigation lost a draft, so all navigation origins must exercise the draft guard.

- Historically added four original WebP visual reference boards (now retired) for task-first responsive layout, controls, overlays and forms. Agents open only the relevant image; actual browser verification remains mandatory.

- Two independent agents viewed the selective WebP reference and produced distinct workflows. Scrolled decision feedback is now checked in the actual action viewport, including rejection, success, repeated no-op, and scope reset.

- Historically curated two finished visual examples (now retired) after inspecting the actual Unslop reference gallery; audited the folder architecture of five skills and added focused rule lookup plus an asset-integrity validator with tests.

- Added observed duplicate-decision prevention: two separate confirmations of an unchanged scoped reviewed outcome must not append another business event unless intentional re-submission is part of the contract. Verified private model and browser retest; independent transfer pending.

- Added clean scope-change destination acceptance: clearing a detail target must return a useful scoped view or explicit recovery, not an empty shell. Private test preserved dirty guard and same-ID scope independence.

- Added role-aware CTA intent and first-view operational action acceptance: start/create must lead to a distinct creation workflow, not a staff register; a main task below the initial viewport requires a meaningful reachable shortcut. Private examples verify scoped creation/cancel and keyboard task reach.

- Added independent lifecycle-status dimensions (readiness, review, assignment), reviewed-state no-op, and role-surface metric-grid containment. Private actual candidate verified truthful Assigned filter and reflow at all four phone widths.

The diagram and update log are maintained alongside substantive skill changes. See [commit history](https://github.com/SokpisethNhoeun/premium-ui/commits/main/) for detailed revisions.

## Independent ecosystem evaluation findings (2027-01-02)

Two isolated frontend teams used the same frozen catalog-first skill. Relay AI used actual dashboard-sidebar-08 group owner inside a customized shell; Sentinel Lab adapted application-shell-02. Similar early visual identity showed why no historical screen or fixed layout may become a template. User specifies white/black/gray default when no brand is provided; distinguish products via information architecture, typography, density and real workflows, not invented accents. Repeated clipping/diagram readability and discrete geometry changes motivated first-party visual-only reference replacement, explicit actual source ownership vs custom-gap inventory, product-specific design intent, position interpolation evidence, and exact label/diagram gates. Relay repaired QA: 21 selection, 16 navigation and 20 motion browser cases; Sentinel repaired topology: 25 route/viewport cases. These are scoped frontend observations, not exhaustive production or backend assurance.

## Whole-catalog ownership audit

[Screen-to-block and AI routing](references/catalog-screen-routing.md) and [capability map](references/catalog-capability-map.json) reconcile all 3,107 canonical installable IDs across 376 grouped rows: 74 base component families, 90 block families, 130 original Premium families, 199 AI elements and 28 statistics. The map is metadata-based, not a claim of universal browser validation. `python scripts/check_catalog_coverage.py` fails incomplete, duplicate or stale coverage; `python scripts/find_premium_ui.py --list-groups` browses the task groups. The [mandatory pre-implementation plan](references/pre-implementation-plan.md) analyzes product scope, roles, screen requirements, gaps and tradeoffs, catalogs all block/component choices and plans observable tests before coding. The [reuse evidence gate](references/catalog-reuse-gate.md) validates plan and release stages; it requires screen/component inventory, whole-block screening, actual source ownership/consumer and a browser evidence record for every decision. Avoid hand-building matching blocks or passing off imported fragments as full source reuse. Real source diff review and user interaction QA remain mandatory.

## Visual reference library

Only actual first-party Premium UI gallery screenshots are bundled, with exact live catalog IDs and capture provenance. Compare pertinent live variants by user requirement, role and behavior; do not copy the same look or structure into different products.

[Reference index and live links](references/design-review.md#visual-reference-boards-optional-selective) • [Manifest](assets/visual-references/manifest.json)

The former external and fictional-app reference boards are retired (available only in repository history).

## Research provenance and curation

Premium UI contains its own practical guidance. The sources below were reviewed for transferable techniques; implementing agents do **not** need to load the original skills, their prompts, datasets or scripts. Each contribution is rewritten in Premium UI's own terminology, reconciled with its existing rules and tested independently. No third-party skill was installed or executed as part of this research.

| Source reviewed | Useful practice adapted | What was intentionally excluded or constrained |
| --- | --- | --- |
| [Unslop](https://github.com/heydamir/unslop/blob/main/skills/unslop/SKILL.md) and [token reference](https://github.com/heydamir/unslop/blob/main/skills/unslop/references/tokens.md), Damir Sokolovsky (@heydamir), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | Product-specific detail, neutral operational surfaces, disciplined grouping and hierarchy, consistent figures, visual review by issue. | Fixed aesthetic recipes, tiny desktop target sizes carried into touch UI, prescribed pass order or cap on verification, compulsory hero visuals. |
| [Anthropic frontend-design](https://github.com/anthropics/skills/blob/main/skills/frontend-design/SKILL.md), [license](https://github.com/anthropics/skills/blob/main/skills/frontend-design/LICENSE.txt) | Distinctive composition from real subject matter; check for template-like visual choices; title and structural details should convey information. | No wholesale prompt, mandatory visual style or unnecessary decorative risk. Preserve the customer's existing brand and UX. |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/main/.claude/skills/ui-ux-pro-max/SKILL.md), [MIT](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/blob/main/LICENSE) | One durable system with controlled page exceptions, independent density/motion/composition choices, outcome-first guidance then compatible stack. | No bulk style/palette dataset, installer, search script, forced stack or generated token replacement. |
| [OpenAI frontend-app-builder](https://github.com/openai/plugins/blob/main/plugins/build-web-apps/skills/frontend-app-builder/SKILL.md) | Purposeful first viewport, simpler controls and container composition, exact accepted colors/content, meaningful component/section continuity. | No mandatory image generation, hero for every application, private branding imitation or tool-specific dependencies. |
| [OpenAI Design QA](https://github.com/openai/plugins/blob/main/plugins/product-design/skills/design-qa/SKILL.md) | Equivalent-state visual comparison, normalized viewport and scale, full plus focused-region review, prioritized findings and fresh evidence after corrections. | No false pass from screenshots alone or requirements for a fabricated visual target on a fresh project. |
| [Carbon buttons](https://www.carbondesignsystem.com/building-blocks/core/components/button/guidelines) and [notifications](https://www.carbondesignsystem.com/building-blocks/core/components/notification/guidelines) | Principal action with coherent secondary grouping; close-to-task feedback and durable recovery paths. | No automatic focus stealing for ordinary success, forced identical widths for unrelated controls, or mandatory Carbon dependency. |
| [W3C Reflow](https://www.w3.org/WAI/WCAG22/Understanding/reflow) and [W3C status role](https://www.w3.org/WAI/WCAG22/Techniques/aria/ARIA22) | Narrow content reflow, deliberate local scroll for appropriate data, programmatic noninterrupting status messages. | No implication of full accessibility conformance from a sampled viewport or status checker. |

### Repository structure audit

We reviewed the actual files and directories at pinned revisions, not only source descriptions. In particular, these are architectural decisions, not additional prompts for implementing agents.

| Source / reviewed revision | Relevant organization | Premium UI decision |
| --- | --- | --- |
| [Unslop](https://github.com/heydamir/unslop/tree/86c7e48a902b3ebab404a79489efdf16ae068773/skills/unslop) | Focused reference modules, five finished WebP compositions, example HTML, snapshot/story scripts and corresponding tests. | Distinguish original control boards from finished-composition examples. Historical architecture research only; former external visual examples retired. Active visual references are first-party Premium UI only. |
| [Anthropic frontend-design](https://github.com/anthropics/skills/tree/719bc4d770751e89b8937629f83a2f87bcdef070/skills/frontend-design) | Very compact SKILL.md plus license; direction, critique and purposeful product writing. | Keep the entrypoint actionable; avoid indiscriminate context loading and preserve product-specific direction. |
| [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill/tree/c5bf3c9af7498dd38ffc0cf74b3c244208d42ea6/.claude/skills/ui-ux-pro-max) | Structured local data, stack-specific catalogs, search/design-system scripts, validation and fixture tests. | Keep local topic routing, one rule owner, source-aware asset manifest and dependency-free validation; retain the smaller curated library catalog rather than import a huge style/palette dataset or another search system. |
| [OpenAI frontend-app-builder](https://github.com/openai/plugins/tree/e9ae26d8afef9899c8e7cf6b3d50b1755d337cf3/plugins/build-web-apps/skills/frontend-app-builder) | Focused entrypoint and separate concept-briefing reference; concepts at full-surface and legible detail levels. | Review full composition plus the highest-risk section/state; generate only necessary assets and preserve coded interactions. |
| [OpenAI Design QA](https://github.com/openai/plugins/tree/e9ae26d8afef9899c8e7cf6b3d50b1755d337cf3/plugins/product-design/skills/design-qa) | Separate QA rubric with fidelity categories and evidence-based findings. | Preserve Premium UI's own rendered acceptance ledger, targeted rule routing, and proof from real interactions rather than screenshot-only quality claims. |

Visual-reference packaging is checked with `python3 scripts/check_visual_references.py` (local paths, exact hashes, container signature, index consistency). This validates the bundle, not the appearance or accessibility of a generated UI. First-party gallery capture IDs and exact preview routes are also checked; no external visual boards remain.

**Conflict policy:** authorized product behavior and accessible data integrity win over visual defaults; shared tokens prevail over per-page inventions except documented purposeful deviations. Keep the white/black/gray default unless explicitly branded; allow necessary semantic/data colors only, library-first controls, visible but restrained motion, mobile comfort and actual interaction acceptance. External source attribution is documentation, not required agent context. When a gap remains, look up only the relevant official component/API detail instead of reading all linked skills.

## License and credits

MIT license for the original skill text. Written guidance is independently synthesized; third-party materials retain their respective licenses. Historical third-party examples are no longer bundled; their original licenses remain in repository history. In particular, [Unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky is CC BY 4.0 and credited in [Design review](references/design-review.md). This repository contains no copied third-party skill code, private application source, or credentials.

Contributions with reproducible UI failures, concrete before/after evidence, and improvements to the acceptance criteria are welcome.

- **Version-specific composition:** compile the installed HeroUI major and exercise actual date/calendar pointer hit, nested Escape and focus before route repetition; see [temporal and mobile-overlay recipes](references/temporal-overlay-recipes.md).

- **Complete record recovery:** use the typed whole-record inverse return when replacing a record, not a partial patch cast; verify all fields, identity and reload.

Latest acceptance refinements: test actual short-height month-boundary navigation and exact Apply, selected-editor no-op acknowledgement, and destination-heading focus after dirty navigation separately from route correctness.

Latest owner refinements: scoped enabled range navigation color pair; exact inner-calendar Escape return and opt-in local outcome reveal recipes. Repeated independently frozen defects stay open despite controlled fixes.

Latest range ownership improvement: explicit non-clipping Dialog, separate scrolling form body and live portal sibling, calibrated short-height placement/sticky header, and actual caller/compiled CSS check. Guard and receipt rechecks remain evidence-driven.

Latest interaction refinements: explicit stationary reduced-motion top Sheet entry and optional measured durable recovery tail travel with one-time owned reveal. Continue verifying actual receipt paint and simultaneous consequential actions.

Latest refinements: actual same-dialog sibling trigger return, date-field opt-in fit, measured normal Sileo action pacing with its library morph preserved. Independent composition failures remain tracked.

Latest integration safeguards: consistent direct/sibling date-modal preflight and explicit actionable receipt host/ref/marker checks; optional scoped immediate retirement for an explicitly accepted Keep when real rapid reentry fails.

Latest checks: measure full positioned calendar bounds separately from date success, use the opt-in exact inner-Escape caller preflight for the literal return recipe, and verify actual actionable receipt bindings before passive focus QA.

Latest safeguards: verify installed client React runtime identity before component expansion, and measure the first eligible reduced receipt backing, actual Undo and concurrent foreground actions.

Latest acceptance additions: raw first-eligible receipt frame observation (full painted SVG and simultaneous editor/actions), actual normal pacing binding diagnostic, and product-specific short-height foreground clearance.

Latest acceptance additions: exact released-editor selection fast path and activation-anchored Sheet departure trace separating first pointer clearance from first exact H1 and later focus.

Latest acceptance hardening: original source-center feedback activation must maintain uninterrupted initial readiness for 150ms. Native continuation traces can require exact immutable receipt lineage (`--exact-token`), and controlled compact command lanes must preserve the later Save/Restore/dependency workflow rather than merely relocating the overlap.

Latest overlay acceptance addition: actual native Content/Overlay release binding for aliased maintained owners, separate from destination focus and real interaction. Verify ordinary dismissal and deliberate accepted Keep separately.

Latest focus hardening: preserve exact accepted close decision after pending focus is consumed; audit actual old unmount autofocus and retain callback obligations independently from optional detached-owner first-frame heading release.

Latest dependent-confirmation QA: exact old layers release, real local wheel and immediate native same-token refusal, with a fresh visible local status and unchanged authority.

Latest recovery quality: paired full-authority same-record and distinct-record inverse/no-op cases; keep a reserved original actionable receipt through later Save, with a separate durable exact recovery for that later operation.

Latest evidence: bind the actual rendered receipt to its originating accepted journal event; scope product structural CSS to named owner classes so it cannot inadvertently resize portal-library viewports. Keep first eligible foreground geometry, native refusal and actual route handoff as separate checks.

Latest interaction hardening: whole-workflow error monitoring after accepted writes, actual fixed-selector token lookup, and stationary durable recovery identity through subsequent operations. Capture real mounted Sileo viewport CSSOM before expanding a slice.
