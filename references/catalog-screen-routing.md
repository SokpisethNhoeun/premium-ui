# Screen-to-block and AI workflow routing

## Application-level requirement routing (priority candidate sets, not fixed IDs)

The following exact metadata matches illustrate whole-screen discovery before fragment lookup. These are not accepted for every app; compare neighboring listed variants and use the right set for the real requirement.

### Global workspace shell and role-aware nav

[application-shell-02](https://premiumui.shop/#application-shell-02) — Administration application shell, [application-shell-06](https://premiumui.shop/#application-shell-06) — Workspace application shell, [application-shell-24](https://premiumui.shop/#application-shell-24) — Studio split workbench application shell, [dashboard-shell-02](https://premiumui.shop/#dashboard-shell-02) — Administration dashboard shell

Compare nested versus flat nav, pane ownership, workspace switching, role visibility, narrow overlay, content scope.

### Auth and account lifecycle

[login-page-01](https://premiumui.shop/#login-page-01) — Sign in · Account selector, [register-01](https://premiumui.shop/#register-01) — Create account · Account selector, [forgot-password-01](https://premiumui.shop/#forgot-password-01) — Recover password · Account selector, [reset-password-01](https://premiumui.shop/#reset-password-01) — Reset password · Account selector, [verify-email-01](https://premiumui.shop/#verify-email-01) — Verify email · Account selector, [two-factor-authentication-01](https://premiumui.shop/#two-factor-authentication-01) — Two-factor authentication · Account selector, [account-settings-01](https://premiumui.shop/#account-settings-01) — Account Settings 01

Actual session and account contracts, password recovery, verification, MFA and permission; never simulate successful authentication.

### Dashboards and admin reports

[dashboard-shell-01](https://premiumui.shop/#dashboard-shell-01) — Analytics dashboard shell, [dashboard-shell-04](https://premiumui.shop/#dashboard-shell-04) — eCommerce dashboard shell, [dashboard-shell-14](https://premiumui.shop/#dashboard-shell-14) — Security monitoring dashboard shell, [statistics-component-09](https://premiumui.shop/#statistics-9) — Six heterogeneous mini-chart cards, [statistics-component-27](https://premiumui.shop/#statistics-27) — Support analytics with nested metric cards

Whole dashboard vs app shell + scoped metrics. Compare data domain, charts, drilldowns, filters, actual log authority.

### AI chat workspace

[ai-agent-application-01](https://premiumui.shop/#ai-agent-application-01) — AI agent chat workspace, [ai-assistant-04](https://premiumui.shop/#ai-assistant-04) — Chat workspace, [application-shell-31](https://premiumui.shop/#application-shell-31) — Studio AI application shell, [ai-chat-panel](https://premiumui.shop/#ai-chat-panel) — Chat Panel, [ai-thread-list](https://premiumui.shop/#ai-thread-list) — Thread List, [ai-composer](https://premiumui.shop/#ai-composer) — Composer

Start with whole shell that covers threads/drafts/streaming/tool regions; then fill precise missing capability. Preserve conversation state and cancel stale stream.

### AI agent builder and configuration

[ai-agent-application-02](https://premiumui.shop/#ai-agent-application-02) — AI agent configuration workspace, [workflow-builder-04](https://premiumui.shop/#workflow-builder-04) — Renewal agent graph, [ai-agent-plan](https://premiumui.shop/#ai-agent-plan) — Agent Plan, [ai-model-selector](https://premiumui.shop/#ai-model-selector) — Model Selector, [ai-mcp-config](https://premiumui.shop/#ai-mcp-config) — Mcp Config, [ai-settings-panel](https://premiumui.shop/#ai-settings-panel) — Settings Panel

Agent behavior/guidance/source settings; graph/model UI where required; validate real graph and configuration schema and permission. A mock label picker does not execute LLM.

### Run details, live status, graphs and logs

[workflow-builder-02](https://premiumui.shop/#workflow-builder-02) — Simulated workflow run view, [workflow-builder-06](https://premiumui.shop/#workflow-builder-06) — Pipeline task editor, [ai-run-activity](https://premiumui.shop/#ai-run-activity) — Run Activity, [ai-trace-waterfall](https://premiumui.shop/#ai-trace-waterfall) — Trace Waterfall, [ai-agent-status](https://premiumui.shop/#ai-agent-status) — Agent Status, [ai-subagent-list](https://premiumui.shop/#ai-subagent-list) — Subagent List, [ai-tool-timeline](https://premiumui.shop/#ai-tool-timeline) — Tool Timeline, [ai-terminal-block--failed](https://premiumui.shop/#ai-terminal-block--failed) — Terminal Block / Failed

Run view, pipeline editor, stable run/step/span identity, timing, stop/error/retry; distinguish recorded logs from local progress fixtures.

### Tools and approvals

[ai-assistant-02](https://premiumui.shop/#ai-assistant-02) — Tool approval, [ai-tool-call](https://premiumui.shop/#ai-tool-call) — Tool Call, [ai-tool-group](https://premiumui.shop/#ai-tool-group) — Tool Group, [ai-approval-card--command](https://premiumui.shop/#ai-approval-card--command) — Approval Card / Command, [ai-approval-card--destructive](https://premiumui.shop/#ai-approval-card--destructive) — Approval Card / Destructive, [ai-permission-grant](https://premiumui.shop/#ai-permission-grant) — Permission Grant, [ai-tool-error](https://premiumui.shop/#ai-tool-error) — Tool Error, [ai-tool-fallback--receipt](https://premiumui.shop/#ai-tool-fallback--receipt) — Tool Fallback / Receipt

Whole demonstrated approval workflow if matching; map target/action scope and server authorization, receipt and retry semantics; never execute external tool solely from UI state.

### MCP / providers / management

[ai-mcp-config](https://premiumui.shop/#ai-mcp-config) — Mcp Config, [ai-mcp-server-panel](https://premiumui.shop/#ai-mcp-server-panel) — Mcp Server Panel, [ai-permission-grant](https://premiumui.shop/#ai-permission-grant) — Permission Grant, [ai-connection-state](https://premiumui.shop/#ai-connection-state) — Connection State, [app-integration-01](https://premiumui.shop/#app-integration-01) — Connect your favourite tools

Provider list, config, connection, granted scope and real revoke, masked credentials; distinguish UI connection indication from actual server validation.

### Data register and filtering/export

[datatable-example-03](https://premiumui.shop/#datatable-example-03) — Sales orders, [datatable-advanced-01](https://premiumui.shop/#datatable-advanced-01) — Work orders, [datatable-filtering-01](https://premiumui.shop/#datatable-filtering-01) — Transactions, [datatable-export-01](https://premiumui.shop/#datatable-export-01) — Stock inventory, [data-table-01](https://premiumui.shop/#data-table-01) — Default data table

Use actual table states, scope, field permission, pagination and export; no fake file.

### Product billing and subscription comparison

[pricing-component-01](https://premiumui.shop/#pricing-component-01) — Monthly and yearly plans, [pricing-component-05](https://premiumui.shop/#pricing-component-05) — Four-plan comparison, [pricing-component-21](https://premiumui.shop/#pricing-component-21) — Individual and team pricing tabs, [application-shell-05](https://premiumui.shop/#application-shell-05) — Payment application shell, [dashboard-shell-05](https://premiumui.shop/#dashboard-shell-05) — Payment dashboard shell

Plan count, monthly/annual mode, tier comparison and account entitlement; actual prices and billing contracts required.

### Marketing site and conversion

[landing-page-01](https://premiumui.shop/#landing-page-01) — Studio team, [landing-page-02](https://premiumui.shop/#landing-page-02) — Creative portfolio, [landing-page-03](https://premiumui.shop/#landing-page-03) — Headphone product, [hero-section-02](https://premiumui.shop/#hero-section-02) — Travel search hero, [pricing-component-01](https://premiumui.shop/#pricing-component-01) — Monthly and yearly plans, [faq-component-01](https://premiumui.shop/#faq-component-01) — Single accordion FAQ

Start with full page if its content architecture meets need; choose coherent compatible sections otherwise. Real CTA destinations, claims, form submissions, consent.

### Commerce browsing and purchase

[application-shell-04](https://premiumui.shop/#application-shell-04) — eCommerce application shell, [dashboard-shell-04](https://premiumui.shop/#dashboard-shell-04) — eCommerce dashboard shell, [product-overview-01](https://premiumui.shop/#product-overview-01) — Leather jacket product overview, [shopping-cart-01](https://premiumui.shop/#shopping-cart-01) — Shopping Cart 01, [checkout-page-01](https://premiumui.shop/#checkout-page-01) — Checkout Page 01, [order-summary-01](https://premiumui.shop/#order-summary-01) — Order Summary 01

Distinguish catalog/checkout and operational admin workflows; bind actual cart, stock, currency, tax, shipping, payment and refund states.


## What a genuine gap report should prove

For each absent or unsuitable region, list the expected user job/role, real data/action state and interaction; family and alternate-family search terms; exact candidates and Get Code/source inspected; observed fit versus missing capability and incompatibility; whether a whole block or a partial adapter met the need; selected code/owner and precise fallback. A lexical query miss, fixed example ID, screenshot similarity or generic design claim does not establish a gap. In particular, no complete production agent builder, real observability stack, payment engine, auth provider, or transport is proven by the source inventory; these require separately authorized product integration.

## Exhaustive capability coverage

The [capability map](catalog-capability-map.json) partitions every one of the 3,107 pinned installer IDs by source family and task group. The [canonical index](premium-ui-index.json) contains exact preview routes and metadata evidence; the previous seven identifier-only blocks now have source-backed titles and browser-confirmed detail routes/headings and shared-select is CLI only. Do not invent URLs. Use the group inventory, then compare matching families and candidates. 90 block families, 199 AI elements and 28 statistics layouts are included. Inspect live previews and source of the plausible shortlist; this audit does not claim to have exercised all 3,107 variants in-browser.
