# Premium UI production snapshot — 2027-01-02

**Post-release validated maintenance snapshot:** 709 automated tests (635 Python + 74 Node), all 3,107 exact canonical install IDs, now 3,106 mapped public preview routes. SharedSelect is intentionally CLI-only. The original production baseline `fe8ff625ac9786d595eba0af88286127c76809c4` remains immutable and was the exact source used for the two independent fresh final evaluations below. The current stable snapshot incorporates their verified reusable QA findings; both exact final app ledgers also pass the latest main checker.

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

## Completed post-release verification

The two additional sites were independently built **from scratch from original stable production commit `fe8ff625ac9786d595eba0af88286127c76809c4`** (not the main-stage top two), then independently exercised, repaired, frozen, and publicly verified. Preserve that commit and the original pre-scaffold plan chronology for reproducibility; later main guidance and metadata improvements were developed from actual observed defects.

| Fresh production evaluation | Final site source commit | QA and ownership evidence |
| --- | --- | --- |
| [Treadline — Retail Commerce](https://treadline-retail-commerce.team-0951.chatgpt.site/) | `48b04e9322cf3351a194c762cc51029d1967413b` | 11/11 fresh public route entries; exact deployed JS match; 26 decisions, 157 child records, 12 genuine source owners and three actual retained media fragment consumers. Independent 77/77 route-width mounts, 36/36 workflows, 3/3 compound authoritative order/stock chains, 60/60 adjacent raw-center transfers, 72/72 intrinsic choice cases, 80/80 physical/frame observations, 20/20 keyboard register actions, 12/12 modal focus, 26/26 same-state original/product comparisons. |
| [Servicepoint — Support Workspace](https://servicepoint-support-workspace.team-0951.chatgpt.site/) | `bbe5c2eb21d1b9cd343a70334f90242af61320ba` | 10/10 direct public routes plus home; exact deployed JS/CSS match. 26 decisions, 230 QA cases, 227 child observations, 13 actual independently verified adapted source owners. Independent 77 route-width mounts, 45 functional workflow cells, 42 focus plus 42 adjacency cases, 16 rapid pointer handoffs, final 78/78 retirement and 30/30 scoped-action full visible-focus tests. |

No confirmed exercised release-blocking issues remained. Each is a browser-local fictional demonstration, not real ecommerce/CRM/auth/payment/shipping/email service. Static occurrence censuses, actual tested state samples and silent browser captures do not imply every repeated control instance or every possible state combination was separately exercised. Some public gallery preview resources were unavailable in the build executor; actual pinned original sources were rendered locally and exercised before planning with evidence. Public app live routes and exact shipped assets were independently verified.

Post-release feedback recorded in main includes seven browser-verified recovered catalog preview descriptors, explicit canonical data/media adaptation across selected owners, scoped artwork CSS to prevent inherited Select label disappearance, and predeclared material next-action/focus/scroll geometry and actual immediate/settled QA. The updated main tests and exact final app release ledgers pass. Continue verifying any later reusable issue on main; only promote a verified stable production snapshot, never overwrite historical test provenance.
