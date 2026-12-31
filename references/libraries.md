# Library selection catalog

Choose automatically by role, not quantity.

## Automatic selection
1. Inspect the existing framework, dependencies, supported browsers, workflow and accessibility requirements. Preserve a compatible existing stack for maintenance; for an explicitly authorized full UI redesign, choose a compatible replacement using the existing-project migration guidance.
2. Map the task to needed capabilities, then compare only relevant maintained candidates: functional fit, framework/runtime compatibility, accessibility, theming/composability, performance and bundle cost, licensing and maintenance. Choose one owner per capability; do not rank every library or require manual selection.
3. Check primary docs for current version and APIs. Select the smallest interoperable set and explain the decisions when delivering. Obtain input only for material unresolved architecture, cost, privacy or workflow choices; respect explicit user-selected technologies.
4. Verify actual rendered interaction, accessibility, theme and performance; replace a component only if evidence warrants it.

## Framework fit before package selection
The React table below is a candidate set for compatible React projects, not a mandate. For Vue/Nuxt explore [Reka UI](https://reka-ui.com/docs/overview/introduction); for Svelte/SvelteKit consider [Bits UI](https://bits-ui.com/docs/introduction); for Angular consider [Angular Material/CDK](https://material.angular.dev/) if the project's design and version fit. For server-rendered or other frameworks, prefer native accessible controls and the established compatible design system; evaluate suitable maintained primitives only when needed. Check actual versions, SSR/hydration, focus management, theme/token capabilities, license and build integration in primary docs. No package or framework substitution without a material reason. The same interaction-quality checks apply regardless of technology.

## Candidates Check installed versions, current upstream docs, compatibility, licensing and accessibility; preserve the existing stack where it works. Prefer the first compatible family that suits the task, then use specialized complementary libraries.

| Role | Preferred candidates |
|---|---|
| Primary UI controls (buttons, radio, select, inputs, dialogs, menus, tabs and navigation) | [shadcn/ui](https://ui.shadcn.com/) — default for fresh compatible React/Next web apps. Use its supported [Button](https://ui.shadcn.com/docs/components/radix/button), [Radio Group](https://ui.shadcn.com/docs/components/radix/radio-group) and [Select](https://ui.shadcn.com/docs/components/radix/select) composition, styled with shared Premium UI tokens. Choose one compatible shadcn primitive family per app. [OpenAI Apps SDK UI](https://github.com/openai/apps-sdk-ui) is a candidate when the actual host/widget or established project calls for it, not a second general UI kit. |
| Calendar, date-only, time and date/time ranges | [HeroUI DatePicker](https://heroui.com/en/docs/react/components/date-picker), [DateRangePicker](https://heroui.com/en/docs/react/components/date-range-picker) and [TimeField](https://heroui.com/en/docs/react/components/time-field) are the preferred compatible React/Next temporal specialist. Use the current installed major’s official API (v3 composed DateField/Calendar/TimeField; v2 DatePicker/DateRangePicker/TimeInput when compatible). Keep a single date/time adapter and token mapping. |
| Sidebar, Sheet, command, dialog | [shadcn/ui](https://ui.shadcn.com/) — use supported component source and composition. For a multi-module dashboard sidebar, prefer the [sidebar-07 block](https://ui.shadcn.com/view/new-york-v4/sidebar-07) with its compatible [Sidebar primitives](https://ui.shadcn.com/docs/components/radix/sidebar): grouped menu, nested destinations, icon-collapse and footer account control; adapt to actual user roles/routes. [HeroUI](https://www.heroui.com/) and [Radix](https://www.radix-ui.com/primitives) are alternatives or gap fillers. Match theme; avoid duplicate controls. |
| Icons | [Lucide React](https://lucide.dev/guide/react/) — SVG icons, consistent size and stroke, accessible labels for icon-only buttons. No emoji as UI icons. |
| Motion | [Motion for React](https://motion.dev/docs/react) — layout animation, gestures, AnimatePresence and MotionConfig reducedMotion="user". Use CSS transitions where sufficient. |
| AI/backend toolkit | [Vercel AI SDK](https://ai-sdk.dev/docs/ai-sdk-ui/generative-user-interfaces) — streaming, structured outputs, tool calling; compatible provider and backend. |
| AI chat presentation | [assistant-ui](https://www.assistant-ui.com/docs/tools/tool-ui) — tool UI and chat primitives; [ChatKit](https://developers.openai.com/api/docs/guides/chatkit-widgets) for OpenAI-supported chat/widget integration when requested. |
| Host applications / MCP-hosted widgets | [Apps SDK examples](https://github.com/openai/openai-apps-sdk-examples) and [ChatKit Widget Builder](https://widgets.chatkit.studio/components) (different integration surfaces; verify host support). |
| Charts | [Recharts](https://recharts.org/) — responsive chart, tooltip, data series, legends; label unit, time range and currency. Provide text/table alternative. |
| Tables | [TanStack Table](https://tanstack.com/table/latest) — sorting, filtering, pagination and row selection; optionally virtualize large local datasets. |
| Forms, validation | [React Hook Form](https://react-hook-form.com/) + [Zod](https://zod.dev/) or existing equivalents; validate server as well as client. |
| Remote data | [TanStack Query](https://tanstack.com/query/latest) — handles loading, errors, cache, mutation reconciliation and cancellation. |
| State | React state for small scopes; Zustand only for justified cross-feature client state. Server is authoritative for actual shared/account data. |
| Browser tests | [Playwright](https://playwright.dev/) — actual interaction and responsive viewport assertions. |

**Default ownership decision for fresh React/Next apps:** shadcn is the general control owner; HeroUI is the date/time exception, not a second general design system. Verify peer dependencies, actual installed major, theme CSS ordering/provider and portal behavior before combining. Map HeroUI field, focus, radius, border, overlay and light/dark tokens to the same design roles; do not globally import competing resets or duplicate calendar/select/button systems. Use official source/API for a compatible version, not copied v2 snippets in v3. Preserve existing compatible controls in maintenance unless redesign is authorized; use an equivalent for non-React or a documented incompatibility.

Use a single shared semantic token layer (surface, text, muted, border, accent, semantic status), one component style and one icon family. Compose familiar library components into domain flows rather than recreating primitives. If a library does not support the necessary behavior, prefer its own accessible primitives, then a narrow audited fallback. Do not mix every candidate simply to increase dependency count.

