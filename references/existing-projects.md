# Existing projects: audit, upgrade and full redesign

Read before changing an existing site's frontend. The aim is a better UI with known behavioral parity, not a prettier rewrite that silently loses features. The same design language can use the project's own framework and component stack.

## 1. Decide scope from evidence

Prefer maintenance when the request is localized, the stack is viable, and the existing flow works. For broad modernization, mixed or obsolete UI systems, or an explicit new design language, evaluate a full presentation-layer redesign. A replacement UI library within the same framework is not automatically a framework rewrite. A change of framework, runtime, routing, server integration or authentication needs its own justification and confirmation when materially beyond the request.

If full replacement is plausible but not expressly authorized, ask one concrete scope question with a recommendation: retain and modernize the current UI stack, or replace the frontend UI layer with an AI-selected compatible stack? Describe the reason, affected pages, migration cost, risks, and fallback. Do not require users to rank packages. Preserve backend, business rules, API contracts and data unless the user separately requests changes. Confirm major business-flow changes, privacy, permissions or production effects before acting. When scope is already explicit, proceed without redundant confirmation.

Examples:
- "Fix the broken mobile filter" on a Vue site → maintenance; keep the Vue stack and repair the shared control.
- "Modernize the whole existing dashboard" → audit first; if replacing its entire UI library is beneficial, propose and obtain that scope before replacing.
- "Replace the UI kit across all pages, retain the API and auth" → full UI redesign is authorized; choose a compatible library, verify affected contracts and migrate incrementally. It does not authorize replacing API or auth.
- "Create a new site" with no applicable implementation → fresh-build flow; this reference is not required.

## 2. Capture the working baseline

1. Inspect repo structure, versions/lockfile, build and deployment scripts, routes, shared components, tokens/styles, layout breakpoints, state/data hooks, API clients, authentication and permissions, loading/empty/error, forms/actions, existing tests and uncommitted work. Identify the boundary between presentation and business logic.
2. Run the existing build and tests in an approved environment. Record pre-existing failures, rather than treating a failing baseline as a redesign regression. Preserve original source and test inputs; don't reset unrelated work.
3. Inspect the rendered existing app in a permitted local or staging environment with fictional or approved minimal test data. Audit major routes, mobile and desktop, theme(s), keyboard navigation and actual interactions. Observe screenshots as needed but execute the user journey and note expected business outcome, focus, scroll, and state. Browser access to the user's device/account needs explicit permission for the particular session if required; never use unrelated tabs, production writes, sensitive data or bypass credentials/access boundaries. If browser or test data is unavailable, request a test URL or approved access, continue safe source work, and label the missing evidence.
4. Record a concise inventory: route/component, current purpose and states, observed defect, expected behavior, contract/invariant, baseline test, proposed treatment (retain, restyle, replace or remove only if authorized). Prioritize primary user jobs and existing high-risk actions. Distinguish observed facts from assumptions and known missing coverage.

## 3. Design and select libraries

Make a coherent token layer, reusable component boundaries and route mapping rather than styling every page independently. Choose libraries by framework compatibility, supported runtime/build/SSR, accessible interaction, visual theming, performance/bundle, license and maintenance. Preserve specialized working capabilities unless evidence justifies replacement. For full redesign, list old-to-new component mappings, unsupported gaps and behavior adapters; plan rollback or staged coexistence, scope styles to prevent old/new CSS collisions, avoid two concurrent owners of the same control. Prefer incremental migration, a separate preview, feature flag or route-by-route rollout when supported; avoid simultaneous replacement of UI, data and server systems merely to achieve a visual style. Remove unused dependencies only after checking imports/build/tests; don't delete unrelated libraries.

Consider a different framework only for a concrete requirement that existing tools genuinely cannot support. For cross-framework library examples, see [libraries.md](libraries.md).

## 4. Implement, compare and release
- Maintenance: fix shared primitives/tokens first when evidence supports it; then affected workflows. Avoid a rewrite to solve a narrow defect.
- Full redesign: establish the new component system in isolation, validate a representative route against the baseline, migrate one feature or route at a time. Maintain route URLs/deep links, auth/permission checks, request/response payloads, validation, data and output semantics, error handling, and accessible interactions. Add or change only approved workflows.
- After each slice, run build and existing tests, targeted new regression checks, and browser interactions on affected and adjacent paths. For data actions compare inputs, visible status, counts and results to baseline fixtures (not just pixels). Keep actual API/backend testing separate from mocked UI.
- For visual regression, capture comparable screenshots in a stable viewport/theme/data state using existing test harness or an approved tool. Review intended visual deltas; don't blindly update snapshots or assume screenshot equality proves behavior. Use user-facing locators and wait for observable state, not fragile CSS position assumptions.
- At acceptance, check preserved features and documented changes, routes, mobile/desktop, theme, keyboard, motion, forms, zero-result/error and async recovery, responsive geometry, and shared component regressions. Include representative task assertions across distinct screens. Report baseline failures, new defects fixed, agreed differences, excluded coverage, and residual risks; no claim of complete parity without evidence.
- Publish only to the approved target/audience. When release or acceptance fails, keep the known-good version, preserve the user's changes, and explain the remaining blocker. Do not deploy a redesign to production merely for preview or test.

Use the normal [interaction-quality gate](interaction-quality.md) and [design review](design-review.md) after mapping the existing behavior. For a demo, use explicitly labeled fictional data; a successful demo does not establish production parity.

## Reference basis
- [React: add React to an existing project](https://react.dev/learn/add-react-to-an-existing-project) illustrates incremental component adoption without requiring a rewrite.
- [GOV.UK: migrating from legacy frontend products](https://frontend.design-system.service.gov.uk/v4/migrating-from-legacy-products/) illustrates component inventories, separate templates and old/new coexistence tradeoffs. The historical guide is a migration example, not a package/version recommendation.
- [Storybook interaction tests](https://storybook.js.org/docs/writing-tests/interaction-testing/) and [Playwright best practices](https://playwright.dev/docs/best-practices) illustrate behavioral assertions; [Playwright visual comparisons](https://playwright.dev/docs/test-snapshots) illustrates stable visual baselines. Use existing test infrastructure if appropriate; none of these tools is required universally.
