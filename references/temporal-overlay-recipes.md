# Verified composition recipes: temporal controls and mobile navigation

Read only for applicable React/Next controls. These are integration probes, not a substitute for installed-version verification or the product's actual visual tokens. Tested with React 19.3.1, Tailwind 4.3.5, HeroUI 3.2.9 and official shadcn/Radix Dialog. Respect the existing project's compatible major; do not use v2 provider/props in v3.

## A. HeroUI v3 date range inside a shadcn modal

Use the installed library's compound interface (one composed range field, not two native date inputs). In v3 pass an accessible name to the root and use the compound components; do not import the removed v2 HeroUIProvider. A local controlled probe composed DateField.Group containing start/end DateField.Input, each using DateField.Segment, a DateRangePicker.Trigger, and DateRangePicker.Popover containing RangeCalendar with header/navigation and Grid/GridHeader/GridBody/Cell. Preserve a CalendarDate start/end pair from @internationalized/date. A parent can hold draft separately from committed data.

The key cross-library wiring is below; integrate with the actual shadcn source and a selected HeroUI picker, not custom substitutes:

```tsx
const [portal, setPortal] = useState<HTMLDivElement | null>(null)
const [calendarOpen, setCalendarOpen] = useState(false)
const trigger = useRef<HTMLButtonElement>(null)

<DialogContent
  ref={setPortal}
  onEscapeKeyDown={(event) => {
    if (calendarOpen) {
      event.preventDefault()
      setCalendarOpen(false)
      requestAnimationFrame(() =>
        requestAnimationFrame(() => trigger.current?.focus())
      )
    }
  }}
>
  <DialogTitle>Booking dates</DialogTitle>
  <DateRangePicker aria-label="Booking date range"
    isOpen={calendarOpen} onOpenChange={setCalendarOpen}
    value={draft} onChange={setDraft}>
    <DateField.Group>
      <DateField.Input slot="start">
        {segment => <DateField.Segment segment={segment} />}
      </DateField.Input>
      <span aria-hidden="true">–</span>
      <DateField.Input slot="end">
        {segment => <DateField.Segment segment={segment} />}
      </DateField.Input>
      <DateRangePicker.Trigger ref={trigger} aria-label="Open range calendar">
        <CalendarDays aria-hidden="true" />
      </DateRangePicker.Trigger>
    </DateField.Group>
    <DateRangePicker.Popover UNSTABLE_portalContainer={portal ?? undefined}>
      <RangeCalendar aria-label="Choose booking dates">
        <RangeCalendar.Header>
          <RangeCalendar.NavButton slot="previous" aria-label="Previous month">
            <ChevronLeft />
          </RangeCalendar.NavButton>
          <RangeCalendar.Heading />
          <RangeCalendar.NavButton slot="next" aria-label="Next month">
            <ChevronRight />
          </RangeCalendar.NavButton>
        </RangeCalendar.Header>
        <RangeCalendar.Grid>
          <RangeCalendar.GridHeader>
            {day => <RangeCalendar.HeaderCell>{day}</RangeCalendar.HeaderCell>}
          </RangeCalendar.GridHeader>
          <RangeCalendar.GridBody>
            {date => <RangeCalendar.Cell date={date} />}
          </RangeCalendar.GridBody>
        </RangeCalendar.Grid>
      </RangeCalendar>
    </DateRangePicker.Popover>
  </DateRangePicker>
</DialogContent>
```

The verified HeroUI 3.2.9 stylesheet export is `@heroui/react/styles`, not `@heroui/react/styles.css`; this must be compiled with the actual app theme and utility pipeline before replication. A generic application-level `.grid` selector can silently override the official shadcn Dialog utility and create unwanted columns. Prefer scoped or product-prefixed authored classes; check actual dialog content tracks, dialog scrollWidth/clientWidth, horizontal scroll offset, trigger and neighboring submit pointer hits in the real narrow overlay after focus and before opening its calendar. Then check popup bounds and actual day hits as separate gates. Production CSS integration matters even when the isolated API recipe compiled. The portal API is version-specific and marked unstable; compile against the actual package and prefer a supported equivalent if it changes. A selected day needs an actual accessible hit. Use a viewport-contained calendar, adequately sized cells (34×34px used in the probe), and shared design tokens. Do not globally change body pointer-events or strip outer modality. At 320 and 1280, exercise real calendar cell clicks twice on one day, verify exact applied date-only range, then separately verify first Escape leaves outer dialog and focuses calendar trigger, second Escape closes outer and returns to its opener. Test keyboard edits, dark/light and wider range in product QA; the probe does not establish those.

### A2. Installed HeroUI v3 stylesheet integration

When importing the actual v3 styles, the trigger defaults to a full-width utility. If used next to segmented inputs, do not let its hit box extend beyond the group while only its icon is visible. The installed popover may also shrink to a narrow outer box even while the calendar grid visibly overflows it. First inspect computed width, hit testing and the outer popup rectangle (not only its grid); use a scoped explicit size if needed. Example for a compact, compatible reservation dialog that already uses the compound API and portal ownership above:

```css
.reservation-dialog {
  grid-template-columns: minmax(0, 1fr);
}
.reservation-dialog .date-range-picker,
.reservation-dialog .rangegroup {
  inline-size: 100%;
  min-inline-size: 0;
  max-inline-size: 100%;
}
.reservation-dialog .rangegroup .date-input-group__input {
  padding-inline: 2px;
  font-size: 13px;
  flex: 0 1 auto;
}
.reservation-dialog .rangegroup .date-input-group__segment {
  font-size: 13px;
}
.reservation-dialog .rangegroup .date-range-picker__trigger {
  flex: 0 0 32px;
  inline-size: 32px;
  block-size: 32px;
  justify-content: center;
  margin-inline-start: auto;
}
.reservation-dialog .date-range-picker__popover {
  inline-size: min(280px, calc(100vw - 32px));
  max-inline-size: calc(100vw - 32px);
}
```

The 32px trigger is the tested compact minimum for this field, not a universal touch size; prefer 44px comfort where layout permits, reflow or use an appropriate maintained alternative if labels/segments collide. Keep both date values readable and editable. Adapt against actual library CSS and theme, avoid global selectors, and handle short viewport vertical scrolling separately. Visible viewport-contained popup, actual target hit and a successful date selection are three distinct observations. Check the full actionable popup: a clipping ancestor may conceal its heading and arrows although the bounding box and middle date cell pass. Physically click Previous and Next month and verify the month changes in each direction, then select a date in a different month; measure both arrow targets. Test short viewport and real scrollable dialog. Separate scrollable form body from the non-clipping portal host while keeping the host inside the modal focus scope. For example, use a single-column outer dialog grid with title/description/scroll body rows, `grid-template-rows: auto auto minmax(0,1fr); max-height:94dvh; overflow:visible` on the host; the inner form-body grid uses `min-height:0; min-width:0; overflow-y:auto; overscroll-behavior:contain`. Keep focusable controls accessible and test actual popup bounds and both arrows; do not globally disable clipping, modality, or scrolling. For HeroUI v3 themes, keep the document root .dark and data-theme in sync with the chosen product theme; a dark flag on the inner app wrapper alone is insufficient for portaled shadcn/HeroUI controls. Check actual portal text/surface color with the selected theme, not only screenshots of the page; use product tokens rather than hardcoded white/black dropdown content. A Tailwind v4 host using product variables can expose the official shadcn utility pairs without altering the vendor Select implementation:

```css
:root {
  --popover: var(--panel);
  --popover-foreground: var(--ink);
  --accent-foreground: var(--accent-ink);
}
@theme inline {
  --color-popover: var(--popover);
  --color-popover-foreground: var(--popover-foreground);
  --color-accent: var(--accent);
  --color-accent-foreground: var(--accent-foreground);
}
```

Use existing app token names rather than duplicating these aliases if already defined. Verify normal and highlighted text against its own actual opaque surface: the controlled Conference Next candidate measured highlight contrast 6.08:1 in light mode and 7.60:1 dark at 320/1280, after the previously transparent light dropdown became solid. These are selected contrast pairs, not a complete accessibility audit.

For a controlled outer dialog opened by a button outside DialogTrigger, keep the actual invoking button ref on activation; use DialogContent onCloseAutoFocus to prevent its default only when restoring that still-visible opener, and focus it after close. A body focus result is not success. On an action toast with durable row-level recovery, choose an appropriate finite duration, verify the specific toast was visible and then truly expired (not just left the route), then restore the exact newly canceled record. Use named persistent recovery for users unable to act before a transient notice disappears. When the action removes its own toast, the restored record’s actual surviving action or current destination landmark must receive focus after the confirmed mutation and render. Store the exact record identity, read latest committed state (not the toast creation closure), reject conflicting/stale restoration, and schedule focus after the committed update rather than when announcing the toast. The controlled keyboard test used real Tab into the action anchor and Enter, then asserted the exact surviving Cancel booking action was focused at 320 and 1280.

## B. Top-anchored mobile global navigation

For an installed shadcn Dialog using the verified Tailwind v4 centered source, pass a caller variant through its class merger instead of adding a competing transform:

```tsx
<DialogContent className="top-2 left-3 right-3 translate-x-0 translate-y-0 w-auto max-w-none sm:max-w-none">
  <DialogTitle>Navigation</DialogTitle>
  {/* actual grouped routes */}
</DialogContent>
```

Before building, for this literal caller pattern, run the component preflight with the actual caller source file and one marker class token. Example capability row: {"capability":"Top mobile navigation","owner":"shadcn","sources":["components/ui/dialog.tsx"],"top_sheet_binding":{"source":"src/App.tsx","marker":"mobile-navigation"}}. The source gate checks literal DialogContent caller translation overrides, width and explicit anchors, not runtime geometry or a dynamically composed variant. For a dynamic variant inspect the actual merge and verify rendered result. A generic CSS class with !important is not evidence: a production CSS optimizer may discard individual translate even when authored. Adapt height/scroll and safe area to the product. Distinguish close-only from route activation. A controlled single-page menu should set a pending destination only for an actual changed route; on close auto-focus, prevent the primitive’s default opener return only for that pending navigation, then focus the mounted destination heading after the modal layer closes. For Escape, dismiss, or selecting the same view, leave ordinary opener restoration intact. Desktop route changes focus the destination on committed render. In an asynchronous router wait for actual destination render rather than a fixed timer; test ordinary Escape, same view, two different destinations and desktop separately. At 320px open the actual menu, check computed translate and legacy transform, viewport bounds, then click the real first link and verify destination. If centered defaults survive, fix the merge or select a maintained top sheet variant. The controlled variant showed x12/y8, four mobile pointer hits and 28/28 route checks; fresh independent recurrence remains open.

Sources: [HeroUI v3 migration](https://heroui.com/en/docs/react/migration), [DateRangePicker](https://heroui.com/en/docs/react/components/date-range-picker), [Tailwind v4 upgrade](https://tailwindcss.com/docs/upgrade-guide). Original integration code and controlled local browser evidence; do not assume versions not tested share this API.

**Short-height scroll after selection:** A non-clipping outer portal host plus scrollable inner form can still leave the calendar header offscreen if the calendar's own constrained popup scrolls to a newly selected day. On the real compatible HeroUI v3 popup, check both month-arrow centers before and after a near-bottom date selection (e.g. Jan 31) at a short viewport. If needed, scope a sticky month header to that actual scrollable popup, keep its background opaque with product theme tokens, and verify it does not block actionable days. In a controlled Farm replay, the separated scroll body repaired outer-dialog clipping at 320/1280; at 320×520 the arrow moved from y36 to y−62 after selection due to inner popup scroll. A scoped sticky RangeCalendar header (top:0, stacking within popup) preserved the y36 pointer hit; real previous/next month navigation and Jan31–Feb2 conflict preserved the existing date at all three sizes. No global unclipping or modality override; independent transfer is pending.

**Sticky header paint order, not only position:** A header with `position:sticky; top:0` can retain the expected rect but be covered by scroll content. For the inspected HeroUI v3 RangeCalendar, ordinary cells have local z-index 1 and focused/selected variants may have 2. A header at 1 can lose physical hit when dates scroll behind it. Scope an opaque sticky header above the actual supported calendar cell layers (candidate 3 inside the popup, not a global z-index escalation). After a real wheel scroll and late-January selection, sample both nav-arrow centers and actual elementFromPoint; activate both arrows by raw pointer, verify the named heading and exact Feb date/save, and separately verify visible numerals and Escape. A rect or accessible label alone is not a hit. Controlled 320×520 and 1280×760 light/dark normal/reduced passed Jan30→Next→Previous→Next→Feb5, 8/8 exact saved range. Fresh transfer pending.

### A3. Required physical integration preflight for the inspected v3 compound range

Field Service froze a real HeroUI v3 RangeCalendar in a Radix form but omitted the in-dialog portal binding. Actual visible January2 center at320/1280 hit HTML (body pointer none; form dialog inert; inner calendar portal pointer none), dismissed it and never selected a date, even at900ms after opening. Do not remove modality or enable every body pointer. Use the above actual modal `ref={setPortal}` and nested `DateRangePicker.Popover UNSTABLE_portalContainer={portal ?? undefined}` for this inspected major, with controlled nested calendar open state and appropriate Escape focus. For a compatible static caller, put `family:"date-range-picker"` and `temporal_modal_binding:{"source":"src/RangeForm.tsx","portal_ref":"portal","portal_setter":"setPortal"}` on the actual HeroUI v3 owner row, run `--heroui-v3-range-modal --bindings`. This lexical check rejects the old frozen field owner manifest despite8/8 unrelated binding checks; it cannot prove rendered portal hit or accessibility. For a different maintained API or genuinely different approved composition, use supported ownership and explicit equivalent evidence rather than forcing an obsolete property.

Controlled isolated Field: actual date centers Jan30 / next month / Feb5 pass8/8 at320/1280×both themes/motions; nested portal within real modal, exact accepted date-only range, invalid blank and rejected save focus actual plan-name input with unchanged authority, first Escape leaves form/focuses calendar trigger, second Escape closes/returns to actual opener. No global pointer reset. Initial startup raced the build manifest; retained invalid setup and successful serial production replay. Independent transfer pending.

### Calendar internal column containment is independent of dialog and portal containment

A correctly mounted calendar can still fail if global register CSS leaks into its internal table. In frozen Infrastructure Grants, the real date save, nested Escape and invalid focus succeeded at six phone/desktop combinations, while at 320px only about three weekday columns painted: Wednesday center x385 and Saturday x662. Unscoped register `table{min-width:680px}` and `th,td` selectors affected the actual HeroUI RangeCalendar table. Scope register sizing/overflow/cell styling to its actual register owner, not every table; avoid global selectors that override library internals. On the real mounted popup, compare the grid's scrollWidth and clientWidth, complete first/last weekday bounds and actual hit points without horizontal rescue. At narrow width, exercise both edge weekdays across a date-range selection and month boundary, then validate persisted range and layered Escape/focus independently. A successful date save or root document width alone cannot qualify this check.

A distinct frozen Infrastructure Grants finding: actual date cells had valid accessible date labels but no painted day numerals because the caller supplied only HeroUI `CellIndicator`, a decorative empty span. Require visible, legible day text alongside semantic date names and selected/range indicators, including leading/trailing weekdays. Fresh Research Facilities independently repeated the same compound Cell failure: alias C.Cell rendered only C.CellIndicator, date names existed but 42/42 numerals were empty. Use the [component preflight](../scripts/check_component_preflight.py) with --heroui-range-cell-source path/to/actual-caller.tsx (repeat for each direct caller) to reject this specific direct named/aliased JSX pattern before freeze. A default self-closing Cell retains the library numeral; a custom child must explicitly retain formatted date content in the chosen locale and be rendered-tested. Namespace or custom wrappers require manual trace; the lexical pass is not visual proof. Inspect screenshot and actual rendered cell content; a keyboard or API date selection alone is insufficient.

Controlled Grants first scoped register table selectors and restored the official default date Cell ([HeroUI range-calendar](https://heroui.com/en/docs/react/components/range-calendar) identifies CellIndicator as an optional metadata dot). Actual 12/12 horizontal grid/weekday text, physical edge weekday range across month, and separate real scroll reached the last date. A remaining first-Escape focus problem returned to the outer Dialog; an immediate or double-animation-frame callback was too early. In a separate version, wait for the actual nested popover to retire with a bounded owner-specific check, then focus the exact still-connected trigger only while focus is stranded on the same Dialog, BODY/disconnected old owner, or retiring popup. Do not steal focus from a new deliberate foreground target; stop if the outer owner changes/closes. Actual 12/12 at 320/360/1280 both themes/motions: wheel reached last visible hit, first Escape retired nested popup and focused calendar trigger, second Escape returned original reporting opener. Prior failed candidates retained; independent transfer pending.

A temporal editor must also render the latest loaded confirmed date and associated name when reopened clean after reload, not only save correctly through the calendar. Research Ethics actual8/8 stale date/name after reload despite correct persisted summary; controlled clean opening from current loaded props, separate dirty preservation and second-save/reload8/8. See [clean editor authority](api-discovery.md). Do not reset a dirty range on every incoming prop change.

**Compatible official Sheet top-side binding.** [shadcn Radix Sheet](https://ui.shadcn.com/docs/components/radix/sheet) documents the maintained SheetContent side prop. Choose its actual top-side composition when available instead of manufacturing a centered Dialog override simply to satisfy a lexical preflight. For the documented static binding, record { "kind":"sheet-side-top", "source":"components/ui/sidebar.tsx", "marker":"mobile-sheet", "owner_source":"components/ui/sheet.tsx", "owner_import":"@/components/ui/sheet" } in the applicable mobile-navigation owner row's top_sheet_binding. Match the actual unaliased named SheetContent import, literal side="top" at the unique marker caller, and actual owner's top/lateral anchoring branch; dynamic aliases or different implementations need manual equivalent source trace. Do not force the centered Dialog adapter's classes onto a different owner. This lexical support does not verify the component version, actual opening geometry, scrolling, animation, focus or hit behavior; run real runtime gates. Clinical frozen exact owner plan originally7/8 because helper assumed DialogContent despite actual official Sheet top caller and retained manual actual equivalent proof. Correct explicit kind yields8/8 without changing application source, tests reject wrong side/import/branch/dynamic variants. Both variants remain supported.


**Test the calendar's own scrollport, not only the modal's.** In Civic Stage independent 320×520 and 1280×520, the actual in-dialog HeroUI popover was 230–240px high but its content 332px. Jan31's center y311 lay below the clipped popup (body remained appropriately modal-inert); the real click hit outer DialogContent and dismissed the popup. An actual wheel over the popup moved only its internal offset by 92/102px and exposed the correct Jan31 cell, but the next-month header then scrolled to y−69/−79. Merely using a dialog-scoped portal, increasing z-index, or checking the initially visible arrow misses both. Preserve the actual viewport-constrained popup: local intentional scrolling with the actual month header sticky top:0 above selected/focused cell layers (scoped z-index 3 and opaque product surface). Under reduced motion, remove only this compatible popup's entering/exiting animation/transition without deleting static positioning. Do not globally change body pointer events, remove modal ownership, or make the clipping popup overflow visible across the viewport.

Before classifying a late cell as intercepted, compare its actual rect and hit with the actual scrollport; use genuine local wheel/touch/keyboard scroll until reachable. Then physically select the late date, hit Next/Previous/Next on the now-scrolled same calendar, select an exact date in the other month, and explicitly apply the formatted date-only range. Assert the popup's positive local offset while outer dialog and document scroll stay stationary, actual arrow/date centers, exact result, and separate first/second Escape focus. Test same-day range separately where allowed. A controlled copy scoped only the month header and reduced popup animation; 12/12 true Jan31 wheel→both arrows→Feb5 exact range and 12/12 layered Escape at320/360/1280×themes/motions; 4/4 same-day Jan15 range; no authority change. This is controlled scope, not a blanket temporal picker or fresh independent pass. Original observed date/clip and offscreen-arrow failures retained.

### HeroUI 3.2.9 rendered range color pairs

Use [heroui-3.2-range-contrast.css](../assets/recipes/heroui-3.2-range-contrast.css) with compatible installed HeroUI 3.2.9. Attach the class premium-range-contrast to the actual RangeCalendar or actual calendar popover that contains the range slots; supply the scoped product token pairs documented in the asset for weekday, ordinary, hover, track interior, cap and today. Keep library disabled/adjacent-month, focus and motion. Do not force the entire global muted or accent tokens to change; the actual inner cell-button foreground may differ from the wrapper and actual range track. Measure rendered foreground and sampled actual pixel backing, not a theoretical class or just wrapper CSS. In two separate controlled fixtures, same CSS asset with each product's own theme tokens corrected the frozen pale-on-pale selected endpoint (museum light 1.16:1) and near-background weekdays (airport ~1.08/1.10). Across 12 cells per app (320/360/1280 × light/dark × normal/reduced), every visible sampled enabled weekday, ordinary, today, selected endpoint and range interior role passed at least 6.64:1 in museum and 6.67:1 in airport, including actual hover samples. Airport originally held a one-day range; actual day selection and reopen verified a new multi-day range with both caps and interior as separate observations. No claim for clipped or disabled targets or full focus/interaction conformance. Fresh transfer remains pending.

### Immediate release after accepted navigation or date Apply

The [committed overlay release CSS](../assets/recipes/committed-overlay-release.css) is an optional narrow maintained Radix/shadcn strategy for a confirmed route selection or successful Apply whose outgoing layers would otherwise capture the next physical action. Bind premium-overlay-motion-owner to **both actual separately rendered layers** at all times (reduced motion covers Content and Overlay). Add premium-committed-release to both actual layers only for the accepted occurrence; source-distributed shadcn Content may need an explicit overlayClassName prop forwarded to its real Overlay. This retires the committed closed layers immediately instead of preserving their exit animation, freeing the real owner lock; ordinary Escape/Cancel retains normal motion and exact opener, and normal entrance is unchanged. Do not set this class after an unaccepted selection or as a global body override. Coordinate the actual route-focus commit/release, exact occurrence and actual invoking element; old date dialog close-autofocus must not override focus from a newer keyed occurrence. If the same owner root is reopened, use occurrence identity rather than accepting visibility of the old exit. Record this as intentionally retired, never as mounted-overlap evidence.

Independent Fieldstock froze with immediate first destination input0/8 after actual mobile Sheet navigation: normal outgoing navigation item caught the click and routed to Returns, reduced overlay intercepted. Its late-first outer date Apply→same captured opener failed12/12 on the outgoing Radix overlay. In a separate controlled candidate the shared class is bound to actual Sheet/its separate Overlay during changed route, and the actual Dialog/its separate Overlay for Apply; current keyed opener restoration is fenced. Actual mobile first destination physical click/typing 8/8, retained exact Inventory search and focus after settling, exact same-view Escape opener8/8. Normal entrance and ordinary normal close retain measured motion; reduced binding covers both layers. Actual immediate outer Apply→captured old opener12/12, exactly one date write and unchanged authority through two-layer Escape; outgoing layers were already retired, not mounted-overlap. Earlier upstream link attempt before fully settled Sheet entrance missed the link and is preserved; the qualifying replay settles **only the upstream opener**, then does not wait for exit or manually scroll to rescue the next destination input. Fresh transfer remains pending; this is not an assertion that all overlay gestures pass.

### New month must reveal its initial day rows after an actual arrow

[use-range-month-reveal.ts](../assets/recipes/use-range-month-reveal.ts) is a scoped HeroUI 3.2.9 option for sticky calendar headers retaining the previous month's local scroll offset. Attach to the actual current Dialog portal and its live range popover. It arms only after a trusted pointer/Enter/Space activation of the actual enabled month-navigation control, checks the actual changed heading of that same popup, then resets **only that popup's** scrollTop to its initial top; ordinary date/grid keyboard navigation and global page/modal scroll are not reset. No fabricated timer or scripted test scroll. Test the late-date physical wheel, sticky arrows, actual early cell immediately in the new month, and rendered selection + persistence. Frozen Fieldstock produced correct Next/Previous/Next12/12 after an actual Jan31 wheel but Feb5 center was under the sticky header all12; a separate genuine reverse wheel selected the intended range, not automatic reveal. Separate controlled exact adapter: late date local scroll102–108px, Next/Previous/Next12/12 actual five-point hits, actual popup local offset0 after each month, early Feb5 visible five points12/12 without reverse test wheel, exact Jan31→Feb5 and one persisted Apply event12/12. This is one tested pointer-origin integration; keyboard-specific new month and other calendar architectures still need direct transfer evidence.

### Require visible calendar state differentiation, not only contrast

A copied range contrast stylesheet is inert unless the actual maintained RangeCalendar or its containing popup has its scope class and the installed HeroUI base stylesheet is loaded in the actual entry path. Inspect actual matched role selectors, theme token pairs, and base layout/composition. Measure ordinary versus today/selected start/end/interior backing **and** foreground/indicator/shape, not just text-to-background ratio. Theater frozen actual weekday/ordinary/today/caps/interior sampled identical painted RGB within each theme (white/light, charcoal/dark) despite readable numerals and declared high-contrast tokens; real root had neither the adapter class nor base HeroUI stylesheet. Calendar states must be discernible, not forced to one fixed palette. Use a meaningful range track, visible cap and current-day indication while keeping text legible. This is an actual owner-binding/selected-state failure, not failure of the selector when correctly applied. Fresh correction and transfer pending.

**Actual range stylesheet binding preflight.** For the bundled direct-root adapter convention, invoke the component preflight with --heroui-range-style-caller path/to/actual-range.tsx and --heroui-range-style-entry path/to/real-entry.tsx or CSS (repeat actual paths). It traces the declared entry's local CSS import graph, requires a literal premium-range-contrast class on each direct named or aliased RangeCalendar root, and actual supported base stylesheet plus local adapter import. Alternate parent/dynamic wrappers need explicit manual DOM and source trace; file presence or copied tokens alone are not proof. After real build, invoke --heroui-range-built-css path/to/actual-browser.css (repeat emitted styles). Browser CSS must have no unresolved @apply and contain the apparent scoped adapter and maintained slots. Static source pass is not compiler/render acceptance; verify actual rendered selected and current state distinction and legible text. In a separately controlled Theater candidate, base import + direct scope alone collapsed calendar cells to zero width and left 1421 unresolved @apply declarations in emitted browser CSS; an actual compatible Tailwind Vite plugin/root CSS compile, scoped nonclipping popup width, maintained compound field sizing and default Cell brought actual grid/numerals back. Actual final emitted CSS had zero unresolved @apply, both new checks passed, and the six visible roles at320/360/1280 in both themes/motions were actually hit and sampled; selected start/end, range track and today paints differed from ordinary in every cell (12/12, 72 text/backing samples minimum7.36:1). Initial failed candidates preserved; no claim that all date gestures or focus pass.

**Actual committed-release caller binding preflight.** A maintained Sidebar Sheet can explicitly override the primitive's default data-slot with data-slot="sidebar"; a closed-layer CSS selector aimed only at sheet-content then never matches the actual Content. Even correctly matched pointer-events:none alone is not evidence the modal's body lock or stale dismissal/focus callback has retired. Use the actual caller's independent class markers on Content and Overlay, forwarded to the two maintained primitives, not a global selector or a hardcoded default slot. For the compatible direct shadcn SheetContent/DialogContent wrapper, run `python3 scripts/check_committed_overlay_binding.py PROJECT BINDINGS.json --built-css ACTUAL.css`. The JSON list contains {kind:"Sheet" or "Dialog", caller:"src/ui/sidebar.tsx", owner:"src/ui/sheet.tsx", import:"./sheet"}; for an explicit tsconfig @/* mapping add alias_root (e.g. "src") and use the actual named @/ui/sheet import. Check actual bundler resolution through build as well. Literal or simple shared class variables are recognized; complex aliases/multiple callers require an equivalent manual trace. This lexical check verifies named caller class tokens and actual wrapper overlayClassName forwarding plus optional emitted selectors, not class activation timing, computed CSS declarations, ownership or real input behavior. It rejects both actual frozen callers that lacked committed markers and the forwarded Overlay prop. Use the existing scoped CSS strategy only after accepted navigation or Apply, retain normal ordinary dismissal and exact opener restoration; verify actual body release and no late focus stealing. A stable external date opener outside the keyed Dialog occurrence may be appropriate where an old dismissal would otherwise close the new occurrence. Never remount that exact opener along with the Dialog; independently verify old occurrence retired and new occurrence opens on the actual click.

Separate Solstice controlled caller integration bound both closed-layer classes through their actual wrapper, retained the actual Sidebar Content data-slot override, and used a stable date opener plus distinct keyed Dialog occurrence. First-pass failure 0/8 actual immediate phone editor and 0/12 immediate date opener became 8/8 actual physical Meters editor and typing; both old Sheet layers disconnected, body pointer auto and exact H1 before input. Actual date Apply then genuine same opener pointer12/12, preserved selected January 4–28 and both layered Escape focus12/12. No claim of backend persistence or independently transferred fix. The actual ordinary dismissal must also be checked separately; an external trigger outside the primitive's registered trigger needs an explicitly captured exact invoker, not an unrelated focus fallback.

**Ordinary close is a distinct intent.** The frozen external mobile trigger was not a registered SheetTrigger; ordinary Escape returned focus to BODY8/8, and selecting the already active view left the menu open8/8. Do not treat selecting the current view as a changed-route commit: close the mobile Sheet, preserve the same route and unsaved form, and restore the captured exact external opener after ordinary exit, only while focus is stranded and no newer owner is open. Keep normal-motion ordinary exit for both actual Content and Overlay; reduced motion may retire those layers without exit animation. Controlled replay observed actual normal Content and Overlay exit animation in all four normal phone cells and retired both reduced-motion layers in all four, with original opener focus after Escape and same-route menu dismissal8/8; this is not fresh independent transfer.

**Retain ordinary guard exit without intercepting the next route.** Keep editing is not a committed navigation. If the intended normal-motion visual exit remains mounted while the next legitimate route trigger must be available, bind the separate premium-guard-exit-owner marker from [committed overlay release CSS](../assets/recipes/committed-overlay-release.css) to the actual guard Content and its separate Overlay. The scoped closed selector disables pointer hit testing only; no animation reset and no global body pointer override. Check actual body lock release, old Content AND Overlay still mounted at the trusted next press, both computed pointer-none, and the new distinct guarded occurrence actually opens with exact saved/draft data. If the body lock remains, use an explicit retired-owner strategy instead. Never report retired reduced-motion layers as mounted overlap. Keep accepted Leave handling and actual H1 focus independent. In the compatible direct owner preflight set purpose:"guard-keep-exit" and caller_ref to the actual static JSX ref identifying the guard caller (e.g. "guardElement"); this verifies both forwarded marker tokens and the emitted pointer-only closed rule. Multiple ambiguous/aliased callers require manual trace. Static output does not prove release or active owner safety. Separate controlled Riverbend first pass failed normal rapid reentry12/12 with old closed layers computed auto and body auto. Exact portable guard marker on both actual layers passed12/12 normal same/alternate cases with old Content+Overlay actually mounted and pointer-none at trusted destination presses. Reduced12/12 intentionally retired, exact draft/authority/new occurrence and accepted H1 achieved all12 matrix cells. No new product deployment; fresh transfer remains mixed.

**Accepted departure focus waits for actual departing owner release.** Even with correct old guard hit routing and a distinct new occurrence, immediate layout-effect heading focus can be swallowed by the still-present modal or its close callback. Frozen Delta correctly reopened the requested guard and preserved dirty/confirmed state8/8, but accepted Leave focused BODY8/8. Separate controlled exact use-route-focus-handoff.ts integration: begin a generation with the actual departing guard Content before changing the route, commit the exact mounted destination H1, and use that old occurrence's actual close-auto-focus to release its registered owner and prevent default restoration. No fixed timeout and no body pointer override. Ordinary Keep does not begin route intent. Actual accepted passive H1 8/8 and a separate immediate genuine destination editor input/typing/focus retained8/8, exact saved authority unchanged. Keep this separate from the genuine mounted next-guard reentry gate. Fresh transfer remains mixed.

**Check actual local calendar layering and leaf containment.** In frozen Estuary both sticky month header and relative date cells computed z-index 1. Early arrows and date Apply passed12/12; late Next after genuine local wheel instead hit date 2 at all five points12/12, month unchanged. A month-scroll-reset hook cannot fix an activation that never reaches its arrow. Scope the sticky header above the actual grid stacking order and opaque backing; remeasure after local wheel. Separate controlled header z-index3 actual late Next12/12. In the same separate candidate, a nested grid form's intrinsic footer action row made the original intake input x26–324.36 at 320px, even while document width was correct and five interior points hit. Use minmax(0,1fr) grid tracks, min-inline-size:0 on form/container, bounded input width and genuine wrapping of related footer actions. Do not hide the overflow through global clipping or count sample-only success. Actual complete active receipt origin/next/destination/Undo/reload/no-op chain12/12 after scoped form containment, versus 8/12 frozen. No fresh transfer claim.
