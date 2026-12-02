# Design

How the dashboard looks: each screen as drawn, and the style rules every
chart follows. `/dashkit:design` draws the screens from `spec.md` and builds
`mockup.py`; `/dashkit:review-dashboard` checks the finished app against this
file. The rules live in code in `dashboard/charts.py` and
`.streamlit/config.toml`; change a rule here and there together. Once the
dashboard is finished, the team makes the look its own in Make it yours
(`/dashkit:make-it-yours`).

---

## Screens

**Chart choices (step 1, agreed).** One row per framed question; the drawings
for each screen follow below once step 2 is done.

| # | Question | Chart | Status |
|---|---|---|---|
| 1 | Deals and median price by quarter | One line chart, both measures indexed to 100 at Q1 2023, each line labeled at its end. Two KPI tiles above (latest deals and latest median price, each with change since 2023). Headline states the answer. | Agreed |
| 2 | Jan–Sep dollar volume by year | One line across 2023–2026, each point labeled with its value and % change on the prior year. One KPI tile: Jan–Sep 2026 volume with change vs 2025. | Agreed |
| 3 | Same trend in each borough | Five small side-by-side line charts, one per borough, same indexed format and same scale as question 1. Ignores the borough filter. No KPI tiles. | Agreed |
| 4 | Top and bottom 10 neighborhoods by deal change | One diverging horizontal bar chart: top 10 above (accent, bars right), bottom 10 below (red, bars left), shared axis with a zero line, each bar labeled to one decimal, no x-axis, no gridlines. Two KPI tiles (largest rise, largest fall); the 191 eligible neighborhoods go in the caption. Needs a new "diverging bar" row in the chart table and probably a helper in `charts.py`. | Agreed |
| 5 | Top and bottom 10 neighborhoods by price change | Same diverging format as question 4. Two KPI tiles (largest price rise, largest fall); caption notes 191 eligible and single-property deals only. | Agreed |
| 6 | Gaining, Losing and Mixed neighborhoods | Three KPI tiles (Gaining 51, Losing 25, Mixed 115, each with its share of the 191). Below them a quadrant scatter: deal change on x, price change on y, zero lines on both axes; Gaining accent, Losing red, Mixed light gray; labels only on the 3–4 most extreme neighborhoods, hover for the rest. Then an expander "See all 191 neighborhoods" with the full table (neighborhood, borough, deal change, price change, group), filterable by group, Gaining first. Needs a new "scatter" row in the chart table; show Helen before building. | Agreed |
| 7 | Median price and premium by category | Ranked horizontal bars, 12 categories, highest premium at top. Premium labeled at the bar end to one decimal; median price in the category label ("Store Buildings · $2.4M" is only an example). Below-zero bars in muted blue-gray (red is reserved for declines). Top category accent, rest gray. Three KPI tiles: highest premium, lowest premium, all-market median. Year selector (Jan–Sep 2023–2026, default 2026) sits directly above this chart, not in the sidebar: an exception for this chart only. | Agreed |
| 8 | Premium shift, Jan–Sep 2023 to 2026 | Dumbbell chart, one row per category: gray dot 2023 premium, accent dot 2026 premium, joined by a line (accent if grew, red if shrank); vertical line at 0 for the all-market median. Sorted by size of change, change labeled at row end ("+29.4 pts"). No tiles. Ignores the year selector. Needs a new "dumbbell" row in the chart table and probably a helper in `charts.py`; show Helen before building. | Agreed |
| 9 | New-construction premium | Ranked horizontal bars, 8 qualifying categories, premium labeled to one decimal; below-zero in muted blue-gray; top accent, rest gray. Hover shows newer and older median prices (the data layer must return both medians). Caption: Elevator Co-ops left out (fewer than 100 newer-building deals); gap may partly reflect location, since newer buildings cluster in different neighborhoods (an assumption, not tested). No tiles. | Agreed |
| 10 | Bulk share by quarter | Line chart, 15 quarters, y-axis from 0: share of dollar volume (accent) and share of deals (gray), each labeled at its end. Three KPI tiles: Q3 2026 share of deals and of dollars (each with change vs Q1 2023) and total bulk dollars ($28.15B). The bundle-size toggle sits directly above this chart with a note that it applies to every chart on the screen: an exception to the sidebar rule. | Agreed |
| 11 | Bulk share of dollars, Jan–Sep by year | Follows the bundle-size toggle, as the spec says. On "All bulk deals": two lines on one chart (small bundles and large bundles), with the all-bulk total (7.2%, 8.0%, 10.0%, 8.8%) in the headline. On "Small bundles" or "Large bundles": only that line. Each point labeled to one decimal; y-axis from 0. Caption: the 2025 large-bundle figure is driven by three Manhattan deals totaling $686M (63% of that year's large-bundle dollars); without them it would be about 0.6%. | Agreed; no spec change |
| 12 | Bulk dollars by borough and by category | Two ranked horizontal bar charts, stacked: borough on top (Manhattan in accent, others gray), category below. Each bar labeled with dollars and share of bulk dollars ("$16.1B (57%)"). On the category chart, "Mixed" is pinned to the bottom in light gray, apart from the ranking; the caption notes it is about 48% of bulk dollars (computed from the selected toggle). No KPI tiles. Follows the bundle-size toggle. | Agreed |

To do before building: add rows to the chart table in "Style rules" for the
diverging bar (question 4), scatter (6) and dumbbell (8), and show them to
Helen.

Overview tiles (from the spec): Jan–Sep 2026 dollar volume and median price
vs 2025 · neighborhoods Gaining / Losing · top premium category · bulk share
of dollars, 2026 vs 2023.

<One text wireframe per screen, with the framed question each section
answers and the chart chosen for it. Drawn with `/dashkit:design`.>

---

## Make it yours

<What your team made its own, and why, in a few sentences, in your own words. Written at the end of /dashkit:make-it-yours.>

---

## Style rules

These are the house style. Until Make it yours, change a rule only for a
reason the stakeholder gives; in Make it yours the look is the team's to
change, with this file updated in the same commit.

### Page

- Each screen opens with one sentence stating the main takeaway, then a row
  of three or four headline numbers (`charts.kpi_row`), each shown against a
  comparison: last year, a target, or the average.
- Then one section per framed question, in the order the stakeholder's
  decision needs them.
- Filters sit in the sidebar and apply to the whole screen. Their defaults
  show the most recent complete period.
- The cover page, where the app opens, is the exception to the rules above:
  it shows the database's name and the stakeholder brief, word for word, and
  needs no takeaway, headline numbers, or filters. How it looks is the
  team's, from Make it yours.

### Choosing a chart

| The question compares | Chart | Helper |
|---|---|---|
| Items ranked by size | Horizontal bars, largest at the top | `charts.ranked_bar` |
| Change over time | A line | `charts.trend_line` |
| Shares of a whole (up to five parts) | Horizontal bars of percentages, not a pie | `charts.ranked_bar(kind="percent")` |
| Exact values someone will look up | A table | `st.dataframe` |

Anything else (a distribution, two measures against each other): agree on
the chart with the team before building it, and add a row here.

### Words

- Every section's headline states its takeaway with the number, computed
  from the data: "The South earns 35% of sales", not "Sales by region"
  (`charts.headline`).
- Under the headline, one caption: the metric, its period, and its filters,
  as `spec.md` defines them.
- Labels in plain words, never column names: "Revenue", not
  `total_revenue`. Sentence case.

### Numbers

- Money in whole dollars ($1,234), with cents under $10 ($5.65); counts
  with separators (1,234); percentages to one decimal (12.3%).
- Bars start at zero.

### Color

- One accent color for what the headline is about; neutral gray for
  everything else; red only for a loss or a miss.
- A category keeps the same color on every chart.
- Color never carries a meaning alone: the headline or a label says it too.
- Nothing decorative: no 3-D, no background images, gridlines only where
  reading a value needs them.

### When there is nothing to show

- A filter that leaves no rows shows a short note (`charts.nothing_to_show`)
  in place of an error or an empty chart.
