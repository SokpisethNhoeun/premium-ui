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
const toastId = sileo.action({
  title: id + ' canceled',
  duration: 6500,
  autopilot: { expand: 100, collapse: 6500 },
  description: <span data-recovery-record={id}>Restore this record any time from the register.</span>,
  button: { title: 'Undo cancellation', onClick: () => restoreLatest(id, toastId) }
})
```

This duration was used only in the controlled fixture; select adequate timing for the product and preserve durable keyboard recovery. The library renders the action as a link; use its actual visible name/role and test genuine Tab/Enter. Do not infer accessibility from an eventual pointer hover.

## Passive removal and focus ownership

The Sileo viewport may not exist until a toast is rendered. Observe a stable, app-owned wrapper around the one Toaster, not an initially missing lazy viewport. Track a focused recovery action and exact record identity through the explicit description marker; clear ownership when focus enters a different genuine control. On the action's removal/hidden state, transfer focus only if it was the last owned action and current focus has fallen to the document, not if the user moved to a different control. Use the current record Restore button if still on its register, or a visible named current-destination heading. Never restore data merely because a passive timer expired.

The controlled fixture used a scoped MutationObserver on the stable wrapper, tracking focusin and watching child removal plus expanded/exiting/visible attributes. On an owned action disconnect or disappearance with BODY/document focus, a requestAnimationFrame verifies that focus is still on the document before focusing the stable target. Remove listeners and observer on unmount. If the owner supports a reliable pause-on-keyboard-focus behavior, preserving the action is also valid. Do not use a global query to forcibly take focus on any toast disappearance.

Actual 320/1280 results: auto-expanded Undo reached by three real Tabs with no pointer reveal; Enter restored exact booking and focused its surviving Cancel action. Passive expiry while action focused restored keyboard focus to the canceled record's Restore action without restoring data. Moving focus elsewhere first preserved the user's chosen control after actual expiry. New active toast and navigation hits were reachable in both tested widths. 14/14 selected controlled observations. These are not proof every Sileo animation, keyboard flow or accessibility criterion passes.
