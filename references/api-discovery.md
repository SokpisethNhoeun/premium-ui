# Backend and API discovery

Ground the UI in the actual business and data contract before selecting screens and controls. This is a discovery and frontend acceptance workflow, not permission to build or modify a backend.

## Resolve the contract before design
1. Inspect available source, API client/types, OpenAPI/Swagger or equivalent schema, existing fixtures and authorized staging documentation. Establish whether there is a real backend, a partially implemented API, or a UI-only project. Request only missing material information: API documentation or sanitized request/response JSON, environment, authorization roles, relevant workflows and constraints. Do not request credentials in chat.
2. Map each route/action to its method/path, request parameters/body, response shape, nullable/missing fields, identifiers, units, currency/date/time-zone rules, pagination/filter/search/sort, permissions and supported error statuses. Note what is confirmed versus assumed.
3. Map each operation to UI states: initial, pending, confirmed success, empty, filtered-empty, validation error, authorization failure, network/server failure, stale/conflict and cancel/retry. Keep field validation and server errors distinct. Preserve draft and confirmed state; never infer that clicking a button means a real write succeeded.
4. If the product has no backend, agree the mock contract and scope, use typed adapters and deterministic sanitized fixtures. Clearly label the mock, including auth/payment/AI simulations. Reuse the same view-model boundary for future integration; do not invent production endpoints, real data or server-side guarantees.
5. Preserve existing endpoint semantics and business rules in maintenance/redesign. Treat idempotency, tenant isolation, authorization and persistence as server contracts; a frontend button guard alone cannot guarantee any of them.

## Acceptance example (fictional)
For a stock adjustment, define a request with item ID, quantity and operation identity; confirm the response supplies resulting count or requires a refetch. Validate blank versus zero and permitted quantity from the actual contract. UI: visible pending status, explicit verified count on success, field error with preserved input, non-mutation on failure, controlled retry and reconciliation. Test with a delayed successful response, validation failure, network failure, duplicate attempt, and stale response; check the inventory and related totals. If mocked, say these checks establish simulated frontend behavior only, not backend correctness.

## Deliverable for a real project
Maintain a compact contract table: screen/action | endpoint or mock | request/schema | success/error shape | UI state | verification. Add only applicable scenarios to the acceptance checklist and mark missing evidence not tested. Protect credentials, access tokens and sensitive data; do not log or embed them in frontend code.

Source: [OpenAPI specification](https://spec.openapis.org/oas/latest.html) (operations, request bodies, responses, parameters and schemas); [W3C status messages](https://www.w3.org/WAI/WCAG22/Understanding/status-messages); [TanStack Query mutation guidance](https://tanstack.com/query/latest/docs/framework/react/guides/mutations). Use applicable guidance rather than assuming every framework has the same APIs.
