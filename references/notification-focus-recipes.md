# Sileo toast: actual keyboard and passive-focus recipe

For compatible Sileo 0.1.6, keep one Toaster and its real action controller. A top-right host can have an actual 350 px interactive toast even when its wrapper fits a 320 px viewport; the transparent part can block the header menu. If primary mobile navigation is at the top and no bottom toolbar conflicts, start from bottom-center and constrain the actual toast:

```css
@media(max-width:800px) {
  [data-sileo-toast] {
    --sileo-width: min(350px, calc(100vw - 24px));
  }
  [data-sileo-viewport][data-position="bottom-center"] {
    bottom: env(safe-area-inset-bottom, 0px);
  }
}
```

Use a tested responsive alternative when a bottom action occupies that area. Trigger real success and action notifications, wait for the actual modal close lifecycle, scroll the next control into view while toast remains active, prove pointer hit for both control and Undo. Do not hide the notification to pass.

The following is a tested starting point for a finite action in the installed version: use its actual button API and automatic expand, not a hover-only custom anchor or disabled autopilot. Title, stable ID and rollback behavior depend on the real contract. Keep persistent exact-record Restore even after expiry.

```tsx
// The scope/entity/operation token is captured when the cancellation commits.
const toastId = 'undo:' + scopeId + ':' + id + ':' + operationToken
if (activeUndoToastId.current) sileo.dismiss(activeUndoToastId.current)
activeUndoToastId.current = toastId
const options: SileoOptions & { id: string } = {
  id: toastId,
  title: id + ' canceled',
  duration: 6500,
  autopilot: { expand: 100, collapse: 6500 },
  description: <span data-recovery-record={id}>Restore this record any time from the register.</span>,
  button: { title: 'Undo cancellation', onClick: () => restoreLatest(scopeId, id, operationToken, toastId) }
}
sileo.action(options)
```

This duration was used only in the controlled fixture; select adequate timing for the product and preserve durable keyboard recovery. The library renders the action as a link; use its actual visible name/role and test genuine Tab/Enter. Do not infer accessibility from an eventual pointer hover.

## Passive removal and focus ownership

The Sileo viewport may not exist until a toast is rendered. Observe a stable, app-owned wrapper around the one Toaster, not an initially missing lazy viewport. Track a focused recovery action and exact record identity through the explicit description marker; clear ownership when focus enters a different genuine control. On the action's removal/hidden state, transfer focus only if it was the last owned action and current focus has fallen to the document, not if the user moved to a different control. Use the current record Restore button if still on its register, or a visible named current-destination heading. Never restore data merely because a passive timer expired.

The controlled fixture used a scoped MutationObserver on the stable wrapper, tracking focusin and watching child removal plus expanded/exiting/visible attributes. On an owned action disconnect or disappearance with BODY/document focus, a requestAnimationFrame verifies that focus is still on the document before focusing the stable target. Remove listeners and observer on unmount. If the owner supports a reliable pause-on-keyboard-focus behavior, preserving the action is also valid. Do not use a global query to forcibly take focus on any toast disappearance.

Actual 320/1280 results: auto-expanded Undo reached by three real Tabs with no pointer reveal; Enter restored exact booking and focused its surviving Cancel action. Passive expiry while action focused restored keyboard focus to the canceled record's Restore action without restoring data. Moving focus elsewhere first preserved the user's chosen control after actual expiry. New active toast and navigation hits were reachable in both tested widths. 14/14 selected controlled observations. These are not proof every Sileo animation, keyboard flow or accessibility criterion passes.

## Repeated and overlapping notification identity

In installed Sileo 0.1.6, runtime reads id but the exported SileoOptions type omits it. Import that type and use the structurally typed intersection shown above (only for the verified installed version); do not use an any cast, edit vendor declarations or blindly assume a later release behaves identically. Omitting id reuses the shared default slot, and dismissal schedules removal by that id after its exit animation. A rapid new operation can therefore disappear when the previous instance's removal fires. Give each independent committed recovery occurrence a unique notification ID tied to its immutable scope/entity/operation token; do not use only record ID or an implicit default. Deliberately reuse an ID only for an intended lifecycle update of one operation when the installed API supports it and it is not an exiting instance. Verify the current operation token before acting on a transient callback; old actions must never restore a later cancellation. Do not implement a fake global pointer workaround or mutate the library store.

Unique IDs can create stacked notifications. The tested older stack collapsed its own Undo link from the accessibility tree, so do not assume every stacked action is keyboard reachable. A single active transient recovery policy can dismiss the previous transient notification when a newer recovery is shown, provided all prior exact-record Restore actions remain durable and visible/reachable; use meaningful inline confirmation and don't dismiss the only recovery path. Products that require simultaneous independent transient actions need a tested accessible stack or durable recovery list. Test three immediate repeated cycles of cancel→real Tab/Enter Undo for the same record, then two distinct records in rapid succession, verify the newest transient and older durable recovery, next control hit and unaffected records. The controlled Farm replay: original six sequences all failed second or third because the new action disappeared (10 successful preceding activations); unique per-occurrence IDs plus single-active policy achieved 18/18 genuine rapid Undo activations and 2/2 distinct latest-transient/older-durable recoveries at 320/1280. Unique-ID-only stacked older action failed keyboard reach in both sizes. No independent transfer yet. Check the [Sileo React package repository](https://github.com/hiaaryan/sileo) and installed version's supported id/exit semantics; this is a version-specific observed behavior, not a universal library claim.

**Prompt handoff at collapse, not only DOM removal:** In the tested Sileo 0.1.6 implementation an action can still have a DOM node, nonzero client rects and apparent computed display/visibility after its enclosing toast has collapsed and it has lost real keyboard focus. Do not wait solely for node removal. Track the actual action while focused; on the installed owner's explicit unavailable state (here enclosing data-expanded="false" or data-exiting="true"), disconnect or hidden state, verify the tracked ownership and current focus (owned action itself or document fallback), then move to visible exact Restore or current destination. If focus has already moved elsewhere, do nothing; clear the ownership. Test the interval during collapse/exit using actual focus sampling, rather than only the eventual DOM-empty state. Controlled Waterline replay: frozen 320 had BODY for approximately 5 seconds between collapse and removal; desktop had a shorter BODY gap. Checking the actual owner flags moved focus to Restore by the first sampled collapsed state at both widths, while node remained connected; no passive data mutation. Four additional actual expiry checks (search focus or changed-route heading at 320/1280) preserved the chosen focus.

## Implementation-binding preflight after recurrence

An explicit Undo callback that focuses the restored record proves only *activation*. A second lifecycle path must exist for passive expiry. In the frozen Training Center build, Tab actually reached the visible action, then the timer removed the toast and keyboard focus fell to BODY while canceled state stayed valid; the durable Restore still worked. Require the stable Toaster wrapper and actual action-to-record focus owner before freezing the app. Confirm exact target and current route before transferring; never restore data on passive expiry. Test genuine Tab into the actual Undo, wait past the installed collapse/removal, confirm logical focus and unchanged data, then separately move focus onto another actual control before expiry and prove that focus survives. Exercise real short-phone and desktop normal/reduced paths. A scoped lifecycle callback/observer is acceptable; avoid a document-wide blind refocus or an arbitrary timer that may diverge from the library's actual exit. A readable/contained toast is not evidence of passive focus handling.

## Reduced-motion SVG owner paint, not just CSS declarations

The installed Sileo 0.1.6 uses explicit JavaScript motion.rect springs for SVG body/pill geometry. CSS transition/animation durations can be effectively zero under prefers-reduced-motion while its rendered body still traverses many intermediate heights. At the actual stable expanded target, sample the **rendered** geometry (e.g. SVG getBBox and computed opacity), not only the DOM attributes or CSS transition-duration. Keep meaningful normal motion; when the user requests reduced motion, remove nonessential visible spring movement while preserving the real owner's static placement, named action, focus, and expiry. Prefer a supported owner motion option if available in the installed release. Do not apply a global transform reset or patch node_modules.

For the verified installed 0.1.6 default roundness only, the controlled Observatory replay used CSS SVG geometry properties in a scoped reduced-motion media query to follow the owner's actual --_h, --_co, --_pw and --_px target values. Body height=max(0px, calc(var(--_h) - 40px)), opaque state=var(--_co); pill width=var(--_pw), translateX(var(--_px)), collapsed height40 and expanded height64 (verified default roundness16). These are internal version-specific values; inspect the installed owner before adapting; different roundness, geometry, positioning and future versions require their own verification. Do not blindly install this as a global stylesheet. After actual content measurement settles, the visible geometry should remain at its target without spring; actual internal attributes can still update, so this does not prove underlying JS animation/CPU suppression. Read the full rendered snapshot and use genuine Undo after both normal and reduced modes at short mobile and desktop.

Use scripts/check_motion_samples.py with actual chronological frame measurements for one stable target at a time. For the observed 600ms spring, collect at least 650ms from the first frame of the explicit expanded state, use measured timestamps and bounded gaps, expected final geometry from the known owner target, and a small tolerance; the checker distinguishes normal multiple intermediate levels from reduced stability after the initial layout-measurement grace. This is a scoped evidence check, not a browser sampler, permission to skip earlier frames, or full accessibility audit. The frozen Observatory measured 29/38 distinct rendered body heights at 320/1280 even while CSS transition was 0.00001s; controlled candidate visible geometry changed once from content measurement (50→112) then remained constant, opacity1, while normal retained 38 heights. Actual Undo hit and restored state in all six normal/reduced viewport cases. The checker independently rejects both frozen reduced traces and accepts controlled normal/reduced traces; no independent transfer claim.

## Match the final rendered feedback palette and hit size

Verify the actual painted SVG body and corresponding title, description AND action background/foreground after alpha compositing in each theme. A contrast-passing title does not prove Undo text is readable. For a scaled 350px vendor canvas, also measure the action's final CSS-pixel hit area after scaling; a 44px intrinsic button can become smaller. Use a scoped version-aware geometry/scale with a compensating min hit area where necessary (e.g. 44 / actual scale, not a fixed arbitrary width). Test the actual link center and real activation. Keep the exact recovery operation and durable Restore. Check adjacent controls while the toast is active; do not claim that scaling alone avoids occlusion.

**Measure hidden reduced content before the visible expansion target.** Solar React's actual pre-freeze stop gate found a late 50→112px body size step around50ms after the target, even with SVG paint tween suppressed. In the inspected 0.1.6 owner, making the description measurable and the otherwise hidden content dimensions available before expansion avoided that late step. Scope to reduced motion and this owner: override the relevant content-visibility only while keeping content with data-visible != true visibility:hidden and pointer-events:none; verify hidden text/action remain absent from actual accessibility/focus and no false click target. Do not make hidden content visually/keyboard available, or remove the actual owner's state. At the first explicit target frame, run geometry/opacity samples through the checker; normal movement must still work. Frozen Solar passed all reduced first-pass traces, including actual expansion and collapse, with zero post-grace deviation; two sparse normal captures were inconclusive and isolated repeats passed. Art Next without this implementation still showed actual reduced expansion spring. A CSS prescription or premeasurement alone is not the acceptance result.
