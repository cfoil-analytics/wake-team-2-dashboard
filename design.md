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

**Work in progress (step 1, Charts).** Decisions so far; the finished table
replaces this block.

| # | Question | Chart | Status |
|---|---|---|---|
| 1 | Deals and median price by quarter | One line chart, both measures indexed to 100 at Q1 2023, each line labeled at its end. Two KPI tiles above (latest deals and latest median price, each with change since 2023). Headline states the answer. | Agreed |
| 2 | Jan–Sep dollar volume by year | One line across 2023–2026, each point labeled with its value and % change on the prior year. One KPI tile: Jan–Sep 2026 volume with change vs 2025. | Agreed |
| 3 | Same trend in each borough | Five small side-by-side line charts, one per borough, same indexed format and same scale as question 1. Ignores the borough filter. No KPI tiles. | Agreed |
| 4 | Top and bottom 10 neighborhoods by deal change | One diverging horizontal bar chart: top 10 above (accent, bars right), bottom 10 below (red, bars left), shared axis with a zero line, each bar labeled to one decimal, no x-axis, no gridlines. Two KPI tiles (largest rise, largest fall); the 191 eligible neighborhoods go in the caption. Needs a new "diverging bar" row in the chart table and probably a helper in `charts.py`. | Agreed |
| 5 | Top and bottom 10 neighborhoods by price change | Proposed: same diverging format as question 4; two KPI tiles (largest price rise, largest fall); caption notes 191 eligible and single-property deals only. | Proposed, not yet answered |
| 6–12 | | | Not yet discussed |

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
