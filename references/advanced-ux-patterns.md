# Advanced UX patterns: choose by user need

A research-backed catalog requested for a high-polish product. Select patterns by actual workflow, platform, and data risk; do not add all libraries or animations indiscriminately. For every adopted pattern specify the user benefit, how failure behaves, and the observable acceptance test.

## Perceived speed and data integrity
1. **Skeleton loaders**: use kit skeletons with the actual content geometry and accessible loading status; reserve space so data does not move neighboring controls. Test slow, failed and fast responses; skip artificial delay.
2. **Optimistic updates**: for reversible low-risk actions show pending state immediately; cancel competing stale queries, snapshot, roll back on error and reconcile from server. Never indicate a real payment, permission change or destructive action succeeded before confirmation.
3. **Stale-while-revalidate**: prefer existing query cache (TanStack Query or SWR); keep relevant cached content while refreshing, indicate last refresh or stale state where it matters, invalidate after writes. Scope cache to account/tenant, never display another user's stale data; require fresh facts for consequential decisions.
4. **Pre-rendering/prefetching**: use framework-native static rendering for safe public/shared shells and intent-based prefetch for likely navigation. Keep private data request-scoped; measure initial render, navigation, freshness and bandwidth.
5. **BlurHash placeholders**: for image-heavy products use an image placeholder library where worthwhile; serve a real hash generated from the authorized image plus dimensions; lazy load offscreen images, avoid layout shifts, test broken/slow URLs. Wolt's BlurHash is MIT; check actual selected package license.
6. **Idempotency keys**: for real non-idempotent writes, reuse the same unique key for retries of one business operation; backend must atomically deduplicate and validate same payload/account, persist result and handle concurrent requests. This is an API/database contract, not a disabled-button or frontend-only guarantee. Never add payment/authentication integration just to demonstrate.

Sources: [TanStack Query optimistic updates](https://tanstack.com/query/latest/docs/framework/react/guides/optimistic-updates), [placeholder data](https://tanstack.com/query/latest/docs/framework/react/guides/placeholder-query-data), [prefetching](https://tanstack.com/query/latest/docs/framework/react/guides/prefetching), [defaults](https://tanstack.com/query/latest/docs/framework/react/guides/important-defaults), [Next.js rendering and navigation](https://nextjs.org/docs/app/getting-started/linking-and-navigating), [BlurHash source](https://github.com/woltapp/blurhash), [MDN Idempotency-Key](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Idempotency-Key).

## Discoverability and recovery
7. **Command menu**: use existing accessible command/dialog primitive or shadcn/ui Command (cmdk) for searching meaningful screens/actions. Support keyboard, arrows, Escape, no results, focus restoration, authorization and a discoverable click target on mobile.
8. **Shortcut hints**: show actual OS-aware shortcuts (Ctrl/⌘), tooltips and accessible labels, never override browser/system keys or fire global destructive actions while typing.
9. **Undo toasts**: provide a real reversible action with a clear scope, durable state and accessible alternative outside a transient toast. Test undo and expiry, concurrent edits, failed undo and repeat taps. Never offer a fake undo for irreversible delivery/payment; require confirmation before such actions.
10. **One-time-code autofill**: only when authentication exists. Use proper autocomplete one-time-code, allow paste, use inputmode numeric when codes are numeric (not number inputs that lose leading zero), support manual entry, server validation, expiry and limits. Never expose/log real codes or simulate authentication success to claim production support.
11. **Hit slop**: make the actual pointer/touch target larger than its glyph (aim 44 CSS px when practical; WCAG 2.2 minimum 24 CSS px and exceptions). Avoid overlapping interactive hit regions. Test adjacent actions with touch, mouse and keyboard.
12. **Amazon safe triangle**: for nested desktop hover menus that close on diagonal pointer travel, use maintained collision-aware hover intent (e.g. Floating UI safePolygon) rather than fragile timers. Preserve ability to switch between neighboring triggers; support click/keyboard/touch without hover.

Sources: [shadcn Command](https://ui.shadcn.com/docs/components/command), [Radix Toast](https://www.radix-ui.com/primitives/docs/components/toast), [MDN OTP](https://developer.mozilla.org/en-US/docs/Web/Security/Authentication/OTP), [WCAG target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum), [Floating UI useHover](https://floating-ui.com/docs/usehover).

## Motion and mobile navigation
13. **View transitions**: use native View Transition API or existing motion library with reduced-motion and unsupported-browser fallback; animate navigation, not every state change. Preserve focus/history and do not delay interaction.
14. **Swipe-to-dismiss sheets**: use a maintained sheet/gesture primitive; preserve scroll, visible close, keyboard Escape, focus restore, and unsaved changes confirmation. Cancel a short/incomplete swipe, do not conflict with content scrolling.
15. **Interruptible animations**: latest interaction wins; animations can reverse or retarget from current state. Test rapid open→close→open, navigation during exit, and reduced motion; avoid input-blocking state or duplicate overlays.
16. **Predictive back**: native Android should use supported system back API. Web equivalents use genuine history/navigation state, preserving form edits and returning to previous scroll/selection; respect native browser/system gestures, do not hijack back or promise native gesture previews.
17. **Safe-area insets**: keep sticky headers, bottom controls, toasts and sheets clear of notches, keyboards and system bars using env(safe-area-inset-*) with appropriate fallback. Test landscape, narrow viewport, keyboard and real hardware when available.

Sources: [MDN ViewTransition](https://developer.mozilla.org/en-US/docs/Web/API/ViewTransition), [Motion animation](https://motion.dev/docs/react-animation), [reduced motion](https://developer.mozilla.org/en-US/docs/Web/CSS/@media/prefers-reduced-motion), [Android predictive back](https://developer.android.com/design/ui/mobile/guides/patterns/predictive-back), [MDN environment variables](https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Environment_variables/Using).

## Typography and shape
18. **Tabular numbers**: use font-variant-numeric: tabular-nums for fluctuating KPIs, amounts and aligned columns when supported by the font; test negative/long amounts and currency formatting.
19. **Balanced headlines**: use text-wrap: balance for short headings where supported, preserve semantic hierarchy and readable wrapping for Khmer and other scripts. No forced line breaks just for one screenshot.
20. **Continuous corners**: use coherent radius tokens first. Progressive enhancement with supported CSS corner-shape (e.g. squircle) only if it fits the design and does not compromise focus/contrast; rounded border-radius fallback.

Sources: [MDN font variant numeric](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/font-variant-numeric), [text-wrap](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/text-wrap), [corner-shape](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/corner-shape).

## Acceptance
Pick the applicable subset during planning and demonstrate it with real interactions, not decorative mock controls. On slow/error/rapid repeated interactions retain stable layout, correct state, accessibility and feedback. For an isolated demo, implement and label safe local simulations, not live side effects, and distinguish documented patterns from behavior actually tested. Review installed-library compatibility and licenses before introducing dependencies.
