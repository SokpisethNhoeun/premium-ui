# Library selection catalog

Choose by role, not quantity. Check installed versions, current upstream docs, compatibility, licensing and accessibility; preserve the existing stack where it works. Prefer the first compatible family that suits the task, then use specialized complementary libraries.

| Role | Preferred candidates |
|---|---|
| ChatGPT-inspired design tokens and controls | [OpenAI Apps SDK UI](https://github.com/openai/apps-sdk-ui) — [component gallery](https://openai.github.io/apps-sdk-ui/); React 18/19 + Tailwind 4; use public package, not private ChatGPT code. |
| Sidebar, Sheet, command, date range, dialog | [shadcn/ui](https://ui.shadcn.com/) — use the supported component source and composition. [HeroUI](https://www.heroui.com/) and [Radix](https://www.radix-ui.com/primitives) are alternatives or gap fillers. Match theme; avoid duplicate controls. |
| Icons | [Lucide React](https://lucide.dev/guide/react/) — SVG icons, consistent size and stroke, accessible labels for icon-only buttons. No emoji as UI icons. |
| Motion | [Motion for React](https://motion.dev/docs/react) — layout animation, gestures, AnimatePresence and MotionConfig reducedMotion="user". Use CSS transitions where sufficient. |
| AI/backend toolkit | [Vercel AI SDK](https://ai-sdk.dev/docs/ai-sdk-ui/generative-user-interfaces) — streaming, structured outputs, tool calling; compatible provider and backend. |
| AI chat presentation | [assistant-ui](https://www.assistant-ui.com/docs/tools/tool-ui) — tool UI and chat primitives; [ChatKit](https://developers.openai.com/api/docs/guides/chatkit-widgets) for OpenAI-supported chat/widget integration when requested. |
| ChatGPT apps / MCP-hosted widgets | [Apps SDK examples](https://github.com/openai/openai-apps-sdk-examples) and [ChatKit Widget Builder](https://widgets.chatkit.studio/components) (different integration surfaces; verify host support). |
| Charts | [Recharts](https://recharts.org/) — responsive chart, tooltip, data series, legends; label unit, time range and currency. Provide text/table alternative. |
| Tables | [TanStack Table](https://tanstack.com/table/latest) — sorting, filtering, pagination and row selection; optionally virtualize large local datasets. |
| Forms, validation | [React Hook Form](https://react-hook-form.com/) + [Zod](https://zod.dev/) or existing equivalents; validate server as well as client. |
| Remote data | [TanStack Query](https://tanstack.com/query/latest) — handles loading, errors, cache, mutation reconciliation and cancellation. |
| State | React state for small scopes; Zustand only for justified cross-feature client state. Server is authoritative for actual shared/account data. |
| Browser tests | [Playwright](https://playwright.dev/) — actual interaction and responsive viewport assertions. |

Use a single shared semantic token layer (surface, text, muted, border, accent, semantic status), one component style and one icon family. Compose familiar library components into domain flows rather than recreating primitives. If a library does not support the necessary behavior, prefer its own accessible primitives, then a narrow audited fallback. Do not mix every candidate simply to increase dependency count.

