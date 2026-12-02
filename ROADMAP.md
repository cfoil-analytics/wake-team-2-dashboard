# Roadmap

Phases in critical-path order: each one needs the one before it. Every task
is a GitHub Issue small enough to finish in one fresh session, with its
acceptance criteria and the tests that prove it.

| Phase | Goal | Issues |
|---|---|---|
| 1. Data connection | The app reads the team's database, locally and on Community Cloud | #4, #5 |
| 2. Data layer | Every metric in the spec has a tested function in `dashboard/metrics.py` | #6, #7, #8, #9, #10, #11, #12, #13, #14, #15, #16 |
| 3. Views | Each stakeholder question has a screen section that answers it, built as `design.md` draws it | #17, #18, #19, #20, #21, #22 |
| 4. Filters | The interactions the spec lists work, and the numbers still reconcile | #23, #24, #25, #26 |
| 5. Polish and deploy | The app follows every rule in `design.md`; `mockup.py` is gone; the live app link is in the README | #27, #28, #29, #30 |
| 6. Make it yours | The team makes the dashboard its own, starting from a cover page; every test still passes. | #31 |

## Critical path

The longest chain is #4 (connect) → #6 (deal rules) → #9 (neighborhood
changes) → #10 (momentum groups) → #19 (momentum view) → #24 (momentum
borough filter) → #27 and #28 (style and color) → #29 (delete mockup) →
#30 (final deploy) → #31 (Make it yours).

What blocks what:

- #4 blocks #5 (deploy) and #6 (deal rules).
- #6 blocks every other data-layer Issue (#7 to #16), because they all use
  the "market sale" and "deal counted once" rules.
- #5 blocks #17 (app shell), which blocks all five views (#18 to #22).
- Each view waits on its data-layer Issues: #18 on #7 and #8; #19 on #9 and
  #10; #20 on #11, #12 and #13; #21 on #14, #15 and #16; #22 (Overview) on
  #18 to #21 plus #8, #10, #11 and #15.
- Each filter waits on its view: #23 on #18, #24 on #19, #25 on #20, #26 on
  #21.
- #27 and #28 wait on #22 to #26; #29 on #27 and #28; #30 on #29; #31 on
  #30.

---

## Dashboard review

When the dashboard is finished, a Pitch Lead (or the Pitch Lead side-quest holder) runs the final review. Each fix
becomes a GitHub Issue labeled `phase-1` through `phase-6`, for the phase it
belongs to, and each review adds one line below.

<Filled in by /dashkit:review-dashboard: one line per review, "- YYYY-MM-DD: fixes in #n, #n".>
