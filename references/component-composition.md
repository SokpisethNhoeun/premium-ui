# Component and product-block composition catalog

This is Premium UI's own decision guide, not a second UI library or a copied component registry. Before designing a new web product or substantial module, map actual user jobs, data and interactions to the relevant rows here. For each normalized capability, record route, component owner, chosen variant, success/edge/failure states and rendered acceptance check. Use the most appropriate existing component, not an assortment of unrelated widgets. Apply the primary [library ownership](libraries.md), [design](design-review.md), [interaction](interaction-quality.md) and [API](api-discovery.md) rules. Avoid reopening components that already pass during narrow maintenance.

**Default architecture:** shadcn/ui-compatible primary primitives (one chosen supported family), selected reference-native control styling (Ahboy fallback only without a specified variant) and neutral semantic tokens; HeroUI for temporal input, Sileo for animated toast/Undo, Recharts for charts, TanStack Table for advanced grids and one icon family. Check actual version and framework fit. A catalog name does not authorize installing more libraries, adding features beyond the task, making permanent changes, using paid assets, replacing existing compatible controls or inventing backend data. The selected patterns are standard components or independently authored compositions; consult upstream official API only for a material unresolved implementation detail. All features in the product brief must have working UI and defined state, but **not every component family belongs in every product**.

## Strict reference fidelity gate

When the user explicitly requires a component to match an official shadcn or shadcn/studio public reference, this is a hard acceptance constraint, not a license to restyle it. Identify the exact component family, public preview/variant, primitive family and installed compatible version before implementation. Use the official compatible shadcn/ui component code where available and permitted; prefer supported variant props and standard composition to hand-rolled clones. When a specific studio block source is restricted, do not obtain or redistribute restricted code, assets or prompts: independently reproduce the publicly observable generic anatomy for authorized review, and document that the original source was not used.

- Preserve the reference's padding, control height, radius, stroke, typography roles, icon scale/placement, semantic hierarchy, DOM/keyboard behavior and interaction geometry. Do not add arbitrary outlines, oversized decorative cards, new shapes, unrelated type styles, gradients, extra labels or brand-new visual treatments merely because an agent can customize them. Use a single compatible underlying family. Apply only explicitly approved shared tokens/theme mappings or a documented accessibility/business requirement; when a change alters the requested match, state the deviation rather than silently reinterpreting the reference.
- Compare the actual public preview and implementation at the same viewport/theme and state: default, hover, pressed, focus-visible, selected/disabled/error if applicable, open/closed overlay, normal and reduced motion, phone and desktop. Compare computed dimensions, spacing, text styles, radius, borders and geometry, then exercise the interaction and exact scoped data effects. Use documented tolerance only if the user agrees; a 100% match claim needs evidence for the specific variant and states, not merely a library import, good-looking screenshot or similar idea.
- Keep a dedicated interactive component lab or test fixture for reusable high-risk variants. Inventory the exact reviewed examples and distinguish verified match, observable deviation, not tested and unavailable/restricted source. A family-level catalog is not evidence that every advertised variant is copied or matched. Never promise unavailable premium variants, and preserve the existing business workflow and accessibility rather than reproducing a defect in a reference.
- For a specific block (KPI goals, capacity, breakdown, data table, sidebar, dropdown), implement the selected reference structure first; only adapt actual user data and authorized scope. Keep it consistent across the product. Before reusing it in another screen, compare the rendered same component against the reference and confirm all applicable controls work.

### Variant-level acceptance and primitive anatomy
- Inventory each requested public example by exact variant ID and original URL; show one separately addressable rendered local example per requested ID (not a representative family sample). Distinguish **implemented**, **rendered/interactive checked**, and **matched against source at the same viewport/theme/state**. Do not infer visual parity from a build or overflow check. For restricted examples use only authorized source or an independently authored compatible pattern and record observable deviations.
- Keep control size and variant dimensions orthogonal: inspect default, outline, ghost and destructive combinations in both themes for text/surface contrast and visible focus. Use the library's actual required primitive nesting for labels/groups/options; verify all example routes render without exceptions, then open, navigate and select the options.
- For multiple examples of the same control, align the comparable field rows/labels to a common start edge and baseline, not the center of different-height demo cards. Measure corresponding trigger positions and heights; recheck long labels and narrow widths without clipping.

- For a full-bleed plot or media region within a padded card, derive any negative inset from the same responsive padding token, or place it in an explicit unpadded grid slot. Check actual inner card `scrollWidth`/`clientWidth` as well as page width at each relevant breakpoint. Intentional local scrolling is different from a chart spilling outside its card; do not just clip it to make the test pass.

## Choose components by user's intent

Start with these decisions before scaffolding the main screens:

1. A destination is a link/navigation item; one immediate mutation is a Button; an independent persistent binary setting is a Switch; a binary or multi-item form selection is a Checkbox; formatting state is a Toggle. Do not make a div or decorative Card pretend to be a button.
2. A short single choice is a Radio Group; a bounded longer single choice is Select (rich label/icon/description if useful); a large searchable choice is Combobox/Autocomplete with actual selection semantics; actions belong in Dropdown Menu/Command, not a value selector. Multiple selections require real listbox or checkbox/tag composition and explicit IDs.
3. Independent contextual views use Tabs or a segmented control; route changes use links/sidebar with URL/back semantics. A sequence that validates each stage uses Stepper. Accordion/Collapsible reveals secondary content; important work should not be hidden.
4. Small supplementary content uses Popover; short noninteractive explanation uses Tooltip; focused editing uses named Dialog; destructive confirmation uses Alert Dialog; long phone operations may use a Sheet/Drawer. Global mobile menu uses the existing top-anchored overlay rule, not an extra inline shell. Use one overlay owner.
5. Quick success uses Sileo concise feedback; an Undo/Retry uses its actionable variant plus stable durable recovery. Blocking validation belongs near the field; persistent issues need Alert; loading is scoped Skeleton/Spinner/Progress. Distinguish unknown, zero, empty, error and confirmed data.
6. Standard read-only rows use semantic Table/List; sortable/filterable/paginated registers use TanStack Table; use card list on narrow screens where comparing columns is not critical. Add advanced controls only for a real task, with stable record identity, permission and scope.
7. Meaningful information uses KPI metrics, charts, timelines or progress only when real source data provides units and semantics. A nice-looking empty dashboard is not usable. A price, balance, status, or urgent task must not be visually lost in decoration.

## Component family coverage (74 listed families)

Every family from the reviewed [shadcn/studio component index](https://shadcnstudio.com/components) is included below. The intent/acceptance decisions are original Premium UI guidance. Choose one variant for the job; test the observable outcomes, not merely imported names.

### Actions, forms and selection

| Family | Choose and compose when useful | Acceptance or pitfall |
| --- | --- | --- |
| Button | Primary, secondary, destructive, outline, subtle icon-only or link-style; leading/trailing icon or pending slot when meaningful. Capsule default for standalone text actions. | Label actual intent, stable dimensions during press/loading, disabled reason where appropriate, visible focus, never duplicate submitting or make decorative controls clickable. |
| Button Group | Related actions, history Undo/Redo, split command, or independent aligned row; joined shapes only for a true group. | Preserve each accessible name, gap/connected border, keyboard order and active state; overflow groups intentionally on phone. |
| Input | Labeled single-line text, number, search, password or URL. Prefer actual input mode/autocomplete and semantic value type. | Placeholder not label; blank vs zero, long input, paste, error association, browser zoom, password visibility and exact sent value. |
| Input Group | Search icon, prefix/suffix unit/currency, reveal password, copy or clear action inside a cohesive field. | Do not double focus ring; nested action has name and separate keyboard path; no prefix in submitted number; stable widths. |
| Textarea | Notes, descriptions and longer answer; optional limited count, autosize within safe bounds. | Preserve newline, draft, max-length feedback and mobile resize/scroll; don't re-render away typed input. |
| Field | Shared label, control, help, required and error slots; inline or stacked according to width. | All controls have contextual programmatic labels, no color-only error, focus first invalid. |
| Label | Visible label associated to its actual control/group, including rich choices and dynamic inputs. | Clicking label focuses/toggles the intended control; required message and unique IDs. |
| Form | Compose reusable fields and sections; validation, submission state, recovery and dirty guard; use RHF/Zod as compatible. | Validate server as well as client. Retain draft when rejected, prevent replay and focus correct field. |
| Checkbox | Optional binary form values, multi-row selections, consent or multi-choice lists. | Mixed/indeterminate only for real partial selection; count scoped selections, Space toggles, no accidental bulk effect after filtering. |
| Radio Group | Entirely visible short mutually exclusive choices as labeled cards/rows; gray/secondary selected tint plus checked mark. | Correct group name, arrow/Space keyboard, selected state and actual payload; no native phone popup replacement. |
| Select | Bounded choices; plain, grouped, name+icon, avatar/status/description, or selected trigger using same identity. | Use in-app primitive, selected mark, disabled/placeholder/clear where relevant, named exact IDs and collision/focus tests. See rich Select rule. |
| Combobox | Large directory/entity/filter chooser; search plus selected label, optional groups or multiselect with chips. | Distinguish typed search from confirmed selection. Exact IDs, debounce stale results, no result/error/loading, clear and keyboard. |
| Autocomplete | Suggestions for addresses, known phrases or search; free text only if domain explicitly permits. | Never silently commit suggested entity; Enter/Tab semantics consistent; stale requests cannot replace new results; no user data leak. |
| Switch | Immediately toggled persistent preference; describe current setting, not just an ambiguous On icon. | Show pending and confirmed state; if reversible use Sileo/Undo and durable alternative; rejected update reverts or reports honestly. |
| Toggle | One pressed/unpressed display or formatting state, such as bold/filter selection. | Expose pressed state and text/icon; not an ambiguous command button. |
| Toggle Group | Mutually exclusive view mode or independent multi-select toggles, clearly documented. | Single/multiple selection and deselection semantics explicit; keyboard focus, state and short labels remain visible at narrow widths. |
| Slider | Bounded coarse range, volume or adjustable setting; pair with numeric field when precision matters. | Label and min/max/step/current units, keyboard and endpoints; distinguish draft from committed value. |
| Counter | Quantity or bounded increment/decrement, or value display; choose role appropriate to actual behavior. | Exact integer/decimal constraints, zero/min/max, pending repeat input, accessible label and value; do not animate fake values. |
| Rating | Star or other ordered assessment when requested. | Label each level, keyboard/touch, real selected value and confirmation; show rating distribution honestly. |
| Input Mask | Visible formatted input for known ID/phone/date pattern if normal text is insufficient. | Paste/edit/clear, caret stability, raw vs formatted value, server validation, support expected locale. |
| Phone Input | Country/region-aware phone choices when actual contact data needed. | Display locale/country code correctly, parse E.164 or agreed contract; permit paste and valid local forms, no real contact dispatch without authorization. |
| Input OTP | Verification code field with one logical value and segmented appearance; real countdown/resend state where supported. | Paste/keyboard, error/retry, expiration, rate limit and accurate server auth; mask secrets and don't expose demo codes in production. |
| Color Picker | Theme builder/brand customization only; swatch plus exact input and preview. | Keyboard/numeric alternative, accessible name, actual contrast at chosen tokens; preserve safe defaults and semantic states. |
| Tags | Multiple labels or recipients with optional search; meaningful stable IDs not just visual pills. | Add/remove by keyboard, named remove, deduplicated, quota/validation, no accidental deletion at Backspace. |
| Emoji Picker | Only for requested user-authored reactions/messages or explicit domain content. | Not a replacement for UI icons; search/category grouping, chosen Unicode inserted once, keyboard/touch and recent storage privacy. |

### Navigation, disclosure and overlays

| Family | Choose and compose when useful | Acceptance or pitfall |
| --- | --- | --- |
| Breadcrumb | Real hierarchy and current destination, typically with truncation/overflow near mobile width. | Links navigate exact parent; current page identified and no duplicate decorative hierarchy. |
| Navigation Menu | Public product navigation or multi-level section links; support touch and keyboard. | Do not make hover sole access path; active route, close after destination and focus visible heading. |
| Menubar | Desktop-app command hierarchy (file/edit/view) only when that mental model exists. | Keyboard arrows/menu groups/shortcut discoverability; provide mobile equivalent, not a second redundant site navigation. |
| Dropdown Menu | Related commands, scoped row actions, account menu or filters when command semantics appropriate. | Trigger name/anchor, grouped items, danger priority, actual actions, selected/disabled and Escape/focus; no browser-native popup by default. |
| Context Menu | Secondary context-specific actions for expert desktop workflows. | Same actions available through explicit button and mobile/touch; confirm exact row action, keyboard and dismissal. |
| Command | Searchable command palette, global find and shortcut discoverability. | Group actions/results, permission filter, Escape, no-results, query/focus reset, commands really navigate/operate; no risky action without its required confirmation. |
| Tabs | Same-view sections with active indicator, persistent context, compact scrolling/reflow. | Arrow-key navigation according to primitive, correct active panel, URL/deep-link if route-based, visible transition and no draft loss. |
| Accordion | Related sections with expandable details/forms or FAQs; choose one/all expansion intentionally. | Named headings/buttons, expanded state, hidden content not focusable, no errors hidden without summary. |
| Collapsible | Optional detail, grouped sidebar links or advanced filter panel. | Expanded state and stable layout; opened group reveals real items, closed links absent; collapse cannot silently discard values. |
| Tooltip | Short supplementary explanation or icon-control clarification, not mandatory content. | Focus and hover access, touch alternative if essential, accessible button name exists independently, no interactive actions inside tooltip. |
| Hover Card | Optional record/profile preview when helpful. | Provide focus/touch alternative and a real named action for detail; never gate necessary content behind hover or leak private identity. |
| Popover | Anchored small editor, filter, contextual detail or composite calendar. | Explicit modality/ownership, edge collision, viewport containment, focus/Escape, draft behavior and theme. |
| Dialog | Focused short edit, preview or confirmation; use scrollable body/sticky action footer for long forms. | Real accessible name, trap/restore, Escape/Cancel, background inert, pointer hit in nested layers, preserve unsaved draft. |
| Alert Dialog | Meaningful irreversible or high-impact named confirmation. | Consequence and target explicit, least destructive focus, denied/cancel no mutation, confirm exact once; no blanket confirmation for every toggle. |
| Drawer | Short-to-medium mobile contextual task when bottom sheet or side panel improves reach. | Native gesture not mandatory, explicit close, safe area, controlled focus, no background scrolling or lost draft. |
| Sheet | Responsive navigation or long record editing anchored at appropriate edge. | Global mobile menu top-anchored over page; don't push content. Keep header/close or actions reachable, trap/focus restoration and scroll retention. |
| KBD | Show usable shortcut beside command/label in desktop experiences. | Actual keyboard shortcut works, platform-appropriate representation, controls still available without shortcut. |
| File Tree | Hierarchical folders, settings/schema, project assets. | Named levels/folders, expansion state & keyboard navigation appropriate to chosen role; access filter, no hidden focus, selection and drag alternative. |
| Stepper | Guided multistep form/checkout/onboarding, vertical when narrow. | Step number/status/current label, forward validates step, Back preserves exact draft, skipped/error progress truthful. |

### Feedback and progress

| Family | Choose and compose when useful | Acceptance or pitfall |
| --- | --- | --- |
| Alert | Persistent warning, access restriction, failure, or useful inline info. | Severity conveyed by text/icon, actionable recovery, not every success as a blocking banner. Announce important changes appropriately. |
| Badge | Compact independent state, count, category or status. | Text/contrast, own truthful dimension; short words stay intact, no decorative badges on every heading and no color-only meaning. |
| Progress | Determinate ratio, step completion, remaining capacity or real upload progress; indeterminate when unknown. | Real numerator/denominator/units and accessible current/max or busy state; zero total unavailable, no fake progress reaching 100 before confirmation. |
| Skeleton | Match layout of pending data, especially dashboard/register/form region. | Stable geometry, scoped aria-busy/status, original content after load, error & empty distinct, no perpetual shimmer and reduced-motion fallback. |
| Spinner | Brief local action/loading in a button or region. | Preserve label/dimensions and accessible busy status, avoid global spinners for local operations; timeout/retry outcome. |
| Sonner | Candidate only when an installed application already uses it or Sileo cannot satisfy the project. | One toast system. Prefer Sileo in fresh compatible React/Next; safe undo, durable status, mounted theme transition and reduced motion. |
| Separator | Visible section grouping where spacing alone is insufficient. | Don't clutter; decorative separators hidden from assistive technology, real structural grouping uses semantic headings. |

### Data, surfaces and visual hierarchy

| Family | Choose and compose when useful | Acceptance or pitfall |
| --- | --- | --- |
| Card | Shared summary, detail, KPI or form surface; choose meaningful structure rather than nesting cards. | Surface/border/spacing shared, alignment and real content. Only clickable when actual link/button role and named destination. |
| Avatar | Real person/team identity with initials or meaningful image fallback. | Nonduplicating alt/name adjacent; handle missing images, privacy, consistent sizes; no arbitrary faces as decorative status. |
| Item | Reusable single list row: identity, relevant metadata, status and action. | Aligned text/slots, unique named row action, no nested interactive hit target or truncated critical identity. |
| List | Simple content collection, actions or activity; use semantic headings/date/identity. | Empty/error/long list, keyboard/scroll and readable priority. Don't add grid semantics unnecessarily. |
| Table | Simple semantic comparable rows and aligned numeric columns. | Caption/headings/row identity, units, accessible action names, local scroll and mobile card alternative if useful. |
| Data Table | Own via compatible TanStack Table; sorting/filtering, row selection, pages, density, column visibility or advanced editing where real need. | Stable IDs scoped by role/filter/page; empty page zero not 1–0 of 0; clear filter; no inaccessible hidden columns; destructive bulk actions count/target; permission-aware export. |
| Pagination | Navigate an actual local or server-paginated set; current/total and rows per page as appropriate. | Correct first/last, zero results, filter resets page, no orphan focus or stale fetch, scoped export semantics. |
| Scroll Area | Bounded menu/table/modal/list overflow when natural page scroll isn't appropriate. | Keyboard reach and visible scroll affordance, nested scroll containment, far-side actions accessible, don't hide region overflow merely to pass page width. |
| Resizable | Split detail pane, editor/preview or columns when professional workspace genuinely benefits. | Keyboard accessible resize controls, minimum widths, persisted reasonable size, responsive collapse; no dragging-only or clipped content. |
| Sortable | User reorders priority, list rows or visible columns when business logic allows. | Pointer AND keyboard/move controls, actual order saved by IDs, cancel/reject restores original; no invisible drag handle. |
| Kanban | Real stage-based workflow or dashboard view with move actions. | Column/card semantics, allowed transitions and scope, keyboard move alternative, confirm gated actions, failure rollback, real counts and overflow. |
| Typography | Coherent type roles via one default family; headings and label/body/metadata/metric/identifier roles. | Readable contrast/line height, translated labels, visual hierarchy and actual semantic heading order; not arbitrary font mixes. |

### Media, specialized tools and presentation

| Family | Choose and compose when useful | Acceptance or pitfall |
| --- | --- | --- |
| Aspect Ratio | Reserve stable image/video dimensions, cover/contain chosen according to content. | No layout jump or meaningful cropping; alternate text/transcript when appropriate. |
| Carousel | Optional gallery/slides when user benefits from browsing comparable media. | Explicit previous/next and position, pause autoplay, keyboard/touch, reduced motion, no essential content inaccessible. Prefer simple grid if not needed. |
| Image Zoom | Inspect product/document visuals with explicit zoom/close. | Touch/keyboard, focus restore, no cropped accessible content or forced zoom. |
| Image Cropper | Real avatar/document/photo editing when user requested it. | Preserve original until commit, preview + reset/cancel, valid file types and actual output; accessible crop/position alternatives. |
| Video Player | Actual available video with play/pause, seek, volume, fullscreen where supported. | Captions/transcript, keyboard, paused autoplay, loading/error, reduced motion and media permission; no fake duration. |
| Calendar | Visual month/week/day availability or schedule context. For field dates use HeroUI owner, not competing Calendar kit. | Local calendar date/timezone, selected/today/unavailable cues, keyboard navigation, same-day and true empty state. |
| Date and Time Picker | HeroUI DatePicker, DateRangePicker, TimeField (compatible official API) rather than duplicate shadcn date implementation. | One composed range, exact date-only versus UTC instant, same-day/reverse/invalid boundaries, time keyboard and popup nesting. |
| Theme Switcher | Light/dark/system controls with persistent actual theme. | Tokens/provider and portals update, same mounted notification/overlay readable, system preference, no flicker or conflicting theme owner. |
| Code Block | Code/documentation display with language, optional copy and scroll; read-only unless actual editor exists. | Accessible copy confirmation, preserve whitespace, never execute rendered text, no accidental sensitive values, horizontal region containment. |
| Terminal | Only for a real dev/tool interface or clearly labeled simulated transcript. | Meaningful input/output boundaries, safe permissions, no arbitrary execution on click, handle long logs, keyboard/selection and privacy. |
| QR Code | Encode approved actual link/text/payment reference only; use maintained encoder when needed. | Validate exact payload and readable alternative, avoid invented codes/real payment claims, export if within scope and distinguish stale/expired. |

## Product block selection: compose complete screens, not standalone examples

The reviewed [block index](https://shadcnstudio.com/blocks) covers marketing, dashboard/app, commerce, data tables, bento, animated and free categories. Adapt product-specific layout and composition; the following is a practical decision map, not an instruction to install whole templates or duplicate source.

### Dashboard & application blocks: apply on full workflows

| Block family | Domain-specific composition and evidence |
| --- | --- |
| Dashboard Shell / Application Shell / Application Block | Establish information architecture, persistent role-scoped nav, useful page header, primary action, content gutter and actual destination. Application-specific mail/chat/settings/record spaces must have functional flows and state, not empty example pages. |
| Dashboard Sidebar / Header / Footer / Card Nav | Sidebar-07 groups + icons + nested routes + collapsible rail + actual account menu; mobile top overlay. Header owns current scope, search and relevant actions; footer only useful metadata, not repeated branding. Card navigation is real named task link. |
| Statistics Component / Widgets Component / Charts Component | Choose goal, capacity, trend, breakdown or compact metric pattern based on real data. Support meaningful actual tooltip/legend and text/table alternative, scope, comparison, zero/unknown. Widget earns space through next action, not visual filler. |
| Dashboard Dialog / Dropdown | Use task-specific forms, confirmation, record details, account or action menu, rich icon/name choices when appropriate. Actual modal priority, keyboard, selected state, no overflow. |
| Multi Step Form / Form Layout / Account Settings | Map form sections to data contract, accessible field labels/error; staged validation only when workflow genuinely requires steps. Settings update real values, supports authorization, session/security boundaries and explicit save/recovery. |
| File Upload | Click, drag-drop, clipboard or URL import only when supported; multi-file if valid use case. Show individual names/sizes, restrictions, actual upload progress, rejection per file, retry and removal; backend validates size/type/content/permissions. |
| Event Calendar / Gantt Chart | Real events/date ranges/tasks/dependencies; use calendar/time owner consistently, conflict/availability rules, named list alternative and local date/time. Gantt or drag interactions have accessible edit alternative; no fake schedule. |
| Kanban App / Multi View | Same records across table/board/calendar views, scoped state and permissions, filters and selection preserved when meaningful. Status changes have actual valid transitions, keyboard alternatives and failure recovery. |
| Onboarding Feed / Empty State | Next useful action for genuine initial or empty query, progressive checklist with real completed state; distinguish no data, no matches, permission denial, load and error. Don't present dummy content as real. |
| Inbox App | Real read/unread, selection, filters and threads; leading avatar/name/time and preview, keyboard/mobile reach, safe compose/draft, status feedback, no external send unless approved. |
| Workflow Builder | Only when user needs real automation graph; named nodes/edges, config and validation, reachable keyboard list editor, explicit run/simulation, truthful outcomes and permission; no decorative flows. |
| Map Blocks | Real geographic task only, accurate coordinates, permitted source, loading/error and textual address/list alternative, accessible controls and no unapproved tracking. |
| Text Editor | Use maintained rich-text/editor component only for actual editing; toolbar Toggle/Command semantics, sanitize content, draft and save status, keyboard, paste, undo, link validation. No unsanitized HTML. |

### Commerce and POS patterns

- **Product Overview, Product Quick View, Product Category, Product List, Category Filter:** prioritized image/name/price/availability with coherent identity. Quick view as correctly owned overlay; filters use rich choices and URL/query state where appropriate. Focus/scroll return, real favorite action and safe Undo.
- **Shopping Cart, Checkout Page, Order Summary:** line item changes, quantities and stock; totals and fee/tax/currency clarity with prominent value hierarchy; explicit validation/confirm, only simulate payments in a mock. Mobile checkout and next action remain visible; no duplicate purchase. POS add stock/product requires immediate target-specific feedback, even when cart offscreen.
- **Offer Modal, Gift Card, Announcement Banner:** no fabricated promotion, urgency, balance or code; announce and dismiss with correct state, avoid obstruction, use expiration/eligibility from actual contract.
- **Product Reviews, Mega Footer:** authentic ratings and moderation states, useful navigation/contact/help; no invented social proof or overly decorative footer.

### Advanced data-table blocks

Choose the actual requirement from Datatable Example, Advanced, Columns, Drag and Drop, Editing, Expansion, Filtering, Grouping, Export, Infinite Scroll. Use a shared table component with explicit capability configuration instead of incompatible table widgets. Basic register: real search, relevant filter/status, sort and pagination if needed, meaningful empty/error. For advanced features plan these acceptance criteria:

- Column visibility/density/resizing/pinning and order: preserve row identity, required meaningful columns, readable keyboard focus and local width; restore preferences only for intended user/scope.
- Drag/drop and row expansion: keyboard and pointer alternatives; correct parent record, accessible expanded state and no offscreen closed targets.
- Inline edits: validate exact field and permission, show draft and confirmed state, saving/rejected retry, no unintended row remount or focus loss. Bulk selection always shows scope/count; hidden rows do not unexpectedly participate.
- Grouping/filtering/sorting: typed domain operators and exact query semantics; stable ordering, clear all, no results, zero pages; test overlapping requests and page reset.
- Export: declare filtered/selected/all scope and columns, backend permission and actual file, numeric/date/currency format; protect CSV formula injection. Do not export extra personal data.
- Infinite scroll: stable identity, next-page pending/error/retry, total if known and accessible way to reach content/footer; prefer pagination where precise location/count matters.

### Marketing, authentication and bento blocks

- **Hero Section, Features, CTA, About Us, Portfolio, Gallery, Team, Blog, Timeline:** product-specific proof and useful navigation; hierarchy and selectively strong image/proportion, readable content, no generic gradients or invented milestones. A bento grid/cards is a semantic grouping technique, not a requirement; uneven sizes reflect information importance and reflow naturally.
- **Pricing, Compare, Testimonials, Social Proof, Logo Cloud, FAQ:** actual verified claims, units/period/conditions and comparison labels; no fabricated endorsements, logos or fake ratings. Accordion is useful for genuine FAQs.
- **Navbar, Footer, Contact Us, Download, App Integration, Waitlist:** accessible primary destination and honest contact/download/integration/submit workflow, actual endpoint state, clear errors and consent; never add fake links.
- **Login, Register, Forgot Password, Reset Password, Verify Email, Two Factor Authentication:** shared auth shell and visible field labels, Input OTP only with real server contract; password manager/paste, safe errors and loading, sessions/privacy, explicit mock boundary. Never present visual login as real security. 
- **Cookies Consent, Error Block, AI Chat Bubble, User Schedule, Video Call:** use only when the real feature needs it; truthful consent and recoverable error/next action, transparent assistant/tool effects, actual availability/call controls and privacy, no fabricated media/booking.
- **Animated and Free blocks:** optional motion reference only. Prefer feedback or spatial continuity over gimmicks such as magnetic displacement, decorative oscillation or fake counters; use reduced-motion equivalent and stable focus/geometry. A free label does not authorize re-distribution or paying for premium access.

## Test the component system, not just one showcase

For every substantial ecosystem, choose at least one real screen for each applicable high-risk capability (navigation, form/choice, data/table, overlay, deferred mutation/undo, layout/metric). Validate in both themes and at 320/360/390/430px plus desktop; actual keyboard, pointer, other user-approved touch/AT where available; normal/reduced motion; long content/localization; rejected and successful states, scope and identity, no horizontal page overflow. Supplement with capability-specific cases above. Good component composition is not importing all 74 families or passing a screenshot-only review. Record omitted/not applicable reason for relevant but unused capabilities, actual version and evidence. For current library-specific rendering examples (date-only Cambodia offset, Sileo persistent theme contrast, menu close focus), consult the regression catalog by symptom. Do not count untested patterns as verified.

## Research boundaries and provenance

Reviewed the [component index](https://shadcnstudio.com/components) (74 named families), [block index](https://shadcnstudio.com/blocks) and public [statistics gallery](https://shadcnstudio.com/blocks/dashboard-and-application/statistics-component). The text index exposes a subset (#13, #15, #19) with preview placeholders; a subsequent direct public-preview browser audit individually inspected the 28 variants and measured selected desktop card geometry. Use the [statistics reference atlas](statistics-reference-atlas.md) for direct links, observed anatomy and limited geometry when gallery rendering is unavailable. This is public observation, not licensed source, visual parity, or an authorization to redistribute proprietary assets. For deeper representative examples reviewed [button and animation variants](https://shadcnstudio.com/docs/components/button), [data tables](https://shadcnstudio.com/docs/components/data-table), [dialogs](https://shadcnstudio.com/docs/components/dialog), [Select](https://shadcnstudio.com/docs/components/select), [combobox](https://shadcnstudio.com/docs/components/combobox), [input](https://shadcnstudio.com/docs/components/input), [radio](https://shadcnstudio.com/docs/components/radio-group), [stepper](https://shadcnstudio.com/docs/components/stepper), [progress](https://shadcnstudio.com/docs/components/progress), [sortable](https://shadcnstudio.com/docs/components/sortable), [file tree](https://shadcnstudio.com/docs/components/file-tree), [OTP](https://shadcnstudio.com/docs/components/input-otp), [input mask](https://shadcnstudio.com/docs/components/input-mask), [drawer](https://shadcnstudio.com/docs/components/drawer), [command](https://shadcnstudio.com/docs/components/command), [skeleton](https://shadcnstudio.com/docs/components/skeleton), and [theme switcher](https://shadcnstudio.com/docs/components/theme-switcher). Not every one of the advertised thousand-plus variants was rendered or tested. The local matrix is an original application of generic visual/interaction concepts, not a reproduction of example code, images or prompts. The vendor's [license](https://shadcnstudio.com/license) has restrictions; do not bundle or republish its free/paid assets, templates or code in this public skill. Use supported open upstream shadcn/ui primitives and original implementation, or separately verify permission for application-level source. The named source links are provenance, not mandatory external reading.
