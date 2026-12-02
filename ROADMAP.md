# Roadmap

Phases in critical-path order: each one needs the one before it. Every task
is a GitHub Issue small enough to finish in one fresh session, with its
acceptance criteria and the tests that prove it.

| Phase | Goal | Issues |
|---|---|---|
| 1. Data connection | The app reads the team's database, locally and on Community Cloud | |
| 2. Data layer | Every metric in the spec has a tested function in `dashboard/metrics.py` | |
| 3. Views | Each stakeholder question has a screen section that answers it, built as `design.md` draws it | |
| 4. Filters | The interactions the spec lists work, and the numbers still reconcile | |
| 5. Polish and deploy | The app follows every rule in `design.md`; `mockup.py` is gone; the live app link is in the README | |
| 6. Make it yours | The team makes the dashboard its own, starting from a cover page; every test still passes. | |

## Critical path

<Which Issues block which; filled in from the spec.>

---

## Dashboard review

When the dashboard is finished, a Pitch Lead (or the Pitch Lead side-quest holder) runs the final review. Each fix
becomes a GitHub Issue labeled `phase-1` through `phase-6`, for the phase it
belongs to, and each review adds one line below.

<Filled in by /dashkit:review-dashboard: one line per review, "- YYYY-MM-DD: fixes in #n, #n".>

---

## Task draft

Data-layer functions (tasks 3-13) take the borough or bundle-size value as an
input from the start; Phase 4 only wires the controls to them.

| # | Phase | Task | ACs | Tests that prove it | Depends on | Assignee |
|---|---|---|---|---|---|---|
| 1 | 1 | Connect to `cornerstone` locally | task criteria | none new; suite stays green | none | cfoil-analytics |
| 2 | 1 | Deploy a hello-world to Community Cloud | task criteria | none new; suite stays green | 1 | cfoil-analytics |
| 3 | 2 | Deal base: market-sale and "deal counted once" rules, grand totals | AC-6 | reconciles to $313.33B, 177,904 deals, 186,829 rows | 1 | cfoil-analytics |
| 4 | 2 | Quarterly deals and median price (borough optional) | AC-1, 2, 8, 9 | 15 quarters, Q1 2023 and Q3 2026 values, five boroughs sum to citywide | 3 | cfoil-analytics |
| 5 | 2 | Jan-Sep dollar volume, % change, median (borough optional) | AC-3, 4, 5 | four yearly volumes, three changes, Brooklyn $17.48B, $900,000 median | 3 | cfoil-analytics |
| 6 | 2 | Neighborhood deal and price change, 50-deal eligibility (borough optional) | AC-10, 11, 12, 13 | 191 eligible, top and bottom names, Staten Island's 28 | 3 | cfoil-analytics |
| 7 | 2 | Momentum group (Gaining, Losing, Mixed) | AC-14, 15 | 51 / 25 / 115 = 191 | 6 | cfoil-analytics |
| 8 | 2 | Category median, premium, top premium (year input) | AC-16, 17, 18 | 12 categories, Store Buildings +192.22% (2026) and +162.83% (2023) | 3 | cfoil-analytics |
| 9 | 2 | Premium shift, 2023 to 2026 | AC-19 | Store Buildings +29.39 pts, Walkup Rentals -28.19 pts | 8 | cfoil-analytics |
| 10 | 2 | New-construction premium (8 categories, both medians returned) | AC-20 | 8 rows, three named values, no Elevator Co-ops | 3 | cfoil-analytics |
| 11 | 2 | Bulk share by quarter (bundle input) | AC-21 | Q1 2023 and Q3 2026 shares | 3 | cfoil-analytics |
| 12 | 2 | Bulk share of dollars by Jan-Sep year (bundle input) | AC-22, 23 | all bulk 7.2 / 8.0 / 10.0 / 8.8%, large 0.6 / 0.5 / 1.7 / 0.3% | 3 | cfoil-analytics |
| 13 | 2 | Bulk dollars by borough and category (bundle input) | AC-24 | Manhattan $16.13B, Mixed $13.56B, categories sum to $28.15B | 3 | cfoil-analytics |
| 14 | 3 | App shell: navigation across the five screens, committee sentence on every screen | AC-7 | sentence on each screen | 2 | cfoil-analytics |
| 15 | 3 | Market pulse view (Q1-3) | AC-1, 2, 4 | on-screen figures equal the data layer | 14, 4, 5 | cfoil-analytics |
| 16 | 3 | Neighborhood momentum view (Q4-6) | AC-10, 13, 14 | on-screen figures equal the data layer | 14, 6, 7 | cfoil-analytics |
| 17 | 3 | Property premiums view (Q7-9) | AC-16, 19, 20 | on-screen figures equal the data layer | 14, 8, 9, 10 | cfoil-analytics |
| 18 | 3 | Bulk deals view (Q10-12) | AC-21, 22, 24 | on-screen figures equal the data layer | 14, 11, 12, 13 | cfoil-analytics |
| 19 | 3 | Overview view (four tiles linking to screens 2-5) | AC-3, 15, 18, 23 | tile values equal the data layer | 15-18, 5, 7, 8, 12 | cfoil-analytics |
| 20 | 4 | Borough dropdown on Market pulse (Q3 chart ignores it) | AC-5, 8 | Brooklyn $17.48B, five boroughs still shown | 15 | cfoil-analytics |
| 21 | 4 | Borough dropdown on Neighborhood momentum, including the fewer-than-20 rule | AC-11, 12 | Staten Island ranking, no repeats | 16 | cfoil-analytics |
| 22 | 4 | Year selector on Property premiums (Q7 only) | AC-17 | 2023 shows +162.83%, Q8 unchanged | 17 | cfoil-analytics |
| 23 | 4 | Bundle-size toggle on Bulk deals | AC-22 | "Large" shows 0.6 / 0.5 / 1.7 / 0.3% | 18 | cfoil-analytics |
| 24 | 5 | Words and numbers rules on all screens | task criteria | none new; suite stays green | 19-23 | cfoil-analytics |
| 25 | 5 | Color rules, empty-filter notes, Helen reviews the three new chart types | task criteria | none new; suite stays green | 19-23 | cfoil-analytics |
| 26 | 5 | Delete `mockup.py`, replace the template README, add the live link | task criteria | none new; suite stays green | 24, 25 | cfoil-analytics |
| 27 | 5 | Final deploy and check of the live app | task criteria | none new; suite stays green | 26 | cfoil-analytics |
| 28 | 6 | Make it yours | task criteria | any new number gets a reconciliation test | 27 | cfoil-analytics |
