# Premium UI production snapshot — 2027-01-02

This release is the validated agent skill, not the independently published React component library. It is based on the reviewed main-stage skill commit `6bd6a90d9508066420e6637de07f5aaab5d465db`, the pinned public Premium UI 0.1.27 catalog, and real frontend evaluation. The `production` branch is the stable release reference; pin its exact commit for reproducible installs. Keep the complete skill directory, including assets, references and scripts, together.

## Verified before finalization

- 3,107/3,107 canonical install IDs in the complete capability map; 3,099 recorded public preview routes, with unresolved identifier-only entries explicitly labeled. Authentic first-party visual capture manifest checked.
- 707 automated cases (633 Python and 74 Node), both suites passed.
- Two independent **new from-main** builds, with pre-scaffold planning, separate source and actual browser QA. Reusable defects fed back into main during evaluation; original plan chronology remains distinct from later gate amendments.

| Main-stage public evaluation | Final site source commit | QA and ownership evidence |
| --- | --- | --- |
| [Monograph — Venue Operations](https://monograph-venue-operations.team-0951.chatgpt.site/) | `66e7df27103b85d55eec6ed6fe51d9c76415ef9e` | 9 live routes, 4 roles, 51 decisions, 111 planned/observed QA cases, 100 material child observations; independent 45 route/width mounts, 8 role/mode collapsed-sidebar tests, 20 functional workflow groups, 116 physical-state samples and 40 frame scenarios on unchanged underlying app logic. 10 genuine adapted pinned owners and one specifically justified calendar fragment. |
| [Dockline — Warehouse Operations](https://dockline-warehouse-operations.team-0951.chatgpt.site/) | `38b3c96f7b054df1491bfbd7a4f8232c93c2f1dc` | 12 live routes, 4 job roles, 68 decisions, 110 planned/observed QA cases, 86 material child rows, 15 genuine adapted pinned source owners; independent 84 route/viewport mounts, 39 domain/navigation suites on unchanged other-owner source, repaired ledger and exact final 24 rapid/ordinary focus cases, 3 outside-pointer and 3 complete stock scope cases. |

Both demos are fictional browser-local systems—not authenticated, production backend, real booking, purchasing, shipping or payment systems. The QA proves the observed workflows, source census, and tested states; it does not certify universal accessibility, every possible repeated occurrence or real backend behavior. Internal silent actual browser recordings and defect screenshots were retained. The skill remains subject to continued improvement from actual regressions.

## Operating rules

- Create the [required product and catalog plan](references/pre-implementation-plan.md) before implementation; use actual complete Premium UI block owners first, inventory every applicable distinct child/variant, and preserve original visual treatment and size by default. No custom styling unless the user explicitly requests a change or a measured actual responsive/accessibility need requires a narrowly scoped adaptation. Default monochrome uses supported catalog themes/tokens.
- Require [catalog provenance, actual source owner, source/style fidelity and browser QA evidence](references/catalog-reuse-gate.md). Do not call rewritten source a complete block or claim a capability gap without real comparison.
- Check an actual first-party preview and the pinned editable source. Catalog-wide metadata coverage does not establish each individual item's behavior or compatibility.
- Test actual role, routes, state transitions, controls, hover, held active, pointer/keyboard, validation, error/recovery, responsive widths and normal/reduced motion. Repair analogous patterns and retain evidence.
- Run source/plan/release checks on every substantial project; never substitute automated checks for independent browser QA.

## Reproduce release checks

```sh
python scripts/check_catalog_coverage.py
python scripts/check_visual_references.py
python -m unittest discover -s scripts -p 'test_*.py'
node --test scripts/test*.mjs
```

For project implementation, run `scripts/check_catalog_reuse.py PROJECT UI-plan-ledger.json --phase plan` before writing the app and `--phase release` after actual source/browser evidence. The checker validates declared records and static bindings, not the truth or completeness of browser observations; independent review is mandatory. Continue to run the appropriate acceptance tools for the specific user requirements.

## Post-release verification

Two further independent new sites must be built from the exact stable production commit and independently audited. Do not count the two main-stage examples above as their post-release validation. Report any discovered reusable defects and verify improvements on main before promoting a newer production snapshot.
