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
| 3 | Same trend in each borough | One ranked bar chart: change in median price, Q1 2023 to Q3 2026, one bar per borough, highest in accent. Each borough's latest deals and median price, and the committee sentence, sit under "How we measured it". Ignores the borough filter. | Changed in Make it yours |
| 4 | Top and bottom 10 neighborhoods by deal change | One diverging horizontal bar chart: top 10 above (accent, bars right), bottom 10 below (red, bars left), shared axis with a zero line, each bar labeled to one decimal, no x-axis, no gridlines. Two KPI tiles (largest rise, largest fall); the 191 eligible neighborhoods go in the caption. Needs a new "diverging bar" row in the chart table and probably a helper in `charts.py`. | Agreed |
| 5 | Top and bottom 10 neighborhoods by price change | Same diverging format as question 4. Two KPI tiles (largest price rise, largest fall); caption notes 191 eligible and single-property deals only. | Agreed |
| 6 | Gaining, Losing and Mixed neighborhoods | Three KPI tiles (Gaining 51, Losing 25, Mixed 115, each with its share of the 191). Below them a quadrant scatter: deal change on x, price change on y, zero lines on both axes; Gaining accent, Losing red, Mixed light gray; labels only on the 3–4 most extreme neighborhoods, hover for the rest. Then an expander "See all 191 neighborhoods" with the full table (neighborhood, borough, deal change, price change, group), filterable by group, Gaining first. Needs a new "scatter" row in the chart table; show Helen before building. | Agreed |
| 7 | Median price and premium by category | Ranked horizontal bars, 12 categories, highest premium at top. Premium labeled at the bar end to one decimal; median price in the category label ("Store Buildings · $2.4M" is only an example). Below-zero bars in muted blue-gray (red is reserved for declines). Top category accent, rest gray. Three KPI tiles: highest premium, lowest premium, all-market median. Year selector (Jan–Sep 2023–2026, default 2026) sits directly above this chart, not in the sidebar: an exception for this chart only. | Agreed |
| 8 | Premium shift, Jan–Sep 2023 to 2026 | Dumbbell chart, one row per category: gray dot 2023 premium, accent dot 2026 premium, joined by a line (accent if grew, red if shrank); vertical line at 0 for the all-market median. Sorted by size of change, change labeled at row end ("+29.4 pts"). No tiles. Ignores the year selector. Needs a new "dumbbell" row in the chart table and probably a helper in `charts.py`; show Helen before building. | Agreed |
| 9 | New-construction premium | Ranked horizontal bars, 8 qualifying categories, premium labeled to one decimal; below-zero in muted blue-gray; top accent, rest gray. Hover shows newer and older median prices (the data layer must return both medians). Caption: Elevator Co-ops left out (fewer than 100 newer-building deals); gap may partly reflect location, since newer buildings cluster in different neighborhoods (an assumption, not tested). No tiles. | Agreed |
| 10 | Bulk share by quarter | Line chart, 15 quarters, y-axis from 0: share of dollar volume (accent) and share of deals (gray), each labeled at its end. Three KPI tiles: Q3 2026 share of deals and of dollars (each with change vs Q1 2023) and total bulk dollars ($28.15B). The bundle-size toggle sits directly above this chart with a note that it applies to every chart on the screen: an exception to the sidebar rule. | Agreed |
| 11 | Bulk share of dollars, Jan–Sep by year | Follows the bundle-size toggle, as the spec says. On "All bulk deals": two lines on one chart (small bundles and large bundles), with the all-bulk total (7.2%, 8.0%, 10.0%, 8.8%) in the headline. On "Small bundles" or "Large bundles": only that line. Each point labeled to one decimal; y-axis from 0. Caption: the 2025 large-bundle figure is driven by three Manhattan deals totaling $686M (63% of that year's large-bundle dollars); without them it would be about 0.6%. | Agreed; no spec change |
| 12 | Bulk dollars by borough and by category | Two ranked horizontal bar charts, stacked: borough on top (Manhattan in accent, others gray), category below. Each bar labeled with dollars and share of bulk dollars ("$16.1B (57%)"). Both charts share one label column. The category chart runs largest first with "Mixed" in accent and "All other categories" last; the caption notes it is about 48% of bulk dollars (computed from the selected toggle). No KPI tiles. Follows the bundle-size toggle. | Agreed |

The diverging bar (questions 4–5), quadrant scatter (6) and dumbbell (8) are
now rows in the chart table under "Style rules", with helpers in
`dashboard/charts.py`. Helen should see them before the real build.

### Drawings

Numbers in the drawings are the spec's values for "All boroughs" and are
examples; the built app computes every headline and tile from the data.
Every screen ends with the committee sentence: "We counted each deal once at
its sale price, using sales of $50,000 or more and leaving out stand-alone
parking spaces and storage units."

#### Screen 1: Overview (no framed question; one headline per brief question)

```
| SIDEBAR: none | Takeaway: "The market is still strengthening: Jan–Sep 2026 dollar volume is up 8.4% on 2025."
|
| [Market direction]        [Neighborhood momentum]  [Top premium]          [Bulk share]
|  $70.7B  ▲ 8.4% vs 2025    51 Gaining               Store Buildings        8.8% of dollars
|  $900,000 median ▲ 4.7%    25 Losing                +192.2%                (2023: 7.2%)
|
| Each box: headline number, short bullets, "Open" pinned to the bottom. The whole box links to Screens 2, 3, 4 or 5.
| Momentum box: 51 Gaining, 25 Losing, Lean in and Pull back. Note: past trends, not a forecast.
| Committee sentence
```

#### Screen 2: Market pulse (questions 1–3)

```
| SIDEBAR: Borough [All boroughs v]  (redraws questions 1 and 2 only)
| Takeaway: "Deals and prices are both up since 2023: 17% more deals and an 18% higher median."
|
| [Deals, Q3 2026]       [Median price, Q3 2026]   [Jan–Sep dollar volume]
|  11,997  ▲ 16.7%        $915,000  ▲ 18.1%         $70.7B  ▲ 8.4% vs 2025
|  since Q1 2023          since Q1 2023
|
| Q1  Headline: "Deals are up 17% and prices 18% since Q1 2023"
|     caption: what is counted, Q1 2023–Q3 2026, borough filter
|     LINE CHART indexed to 100 (Q1 2023): end labels on two lines; higher line's label above, lower line's below
|
| Q2  Headline: "Jan–Sep dollar volume grew every year, +8.4% in 2026"
|     caption
|     COLUMNS, 2023..2026, labeled "$55.6B (+2.0%)"
|
| Q3  Headline: "Median prices rose in 5 of 5 boroughs ..."   (ignores the borough filter)
|     caption
|     RANKED BARS, change in median price by borough
| Committee sentence
```

#### Screen 3: Neighborhood momentum (questions 4–6)

```
| SIDEBAR: Borough [All boroughs v]  (re-ranks within the borough; fewer than 20 eligible = show all, ranked, no repeats)
| Takeaway: "Arden Heights leads on deals (+81.8%); Holliswood leads on price (+97.1%)."
|
| [Largest deal rise]    [Largest deal fall]    [Largest price rise]    [Largest price fall]
|  Arden Heights +81.8%   South Beach −38.2%     Holliswood +97.1%       Javits Center −41.8%
|
| Q4  Headline: "Arden Heights gained the most deals, South Beach lost the most"
|     caption: latest 12 months vs prior 12; 191 eligible neighborhoods (50+ deals in each period)
|     DIVERGING BARS: top 10 above (accent, right) / bottom 10 below (red, left), zero line, labels "+81.8%", no axis
|
| Q5  Headline: "Holliswood's median price rose the most, Javits Center's fell the most"
|     caption: single-property deals, same 191
|     DIVERGING BARS: same format
|
| Q6  Headline: "51 neighborhoods show clear momentum, 25 are losing it"
|     Three boxes: large count, then "neighborhoods, 26.7% of the 191 with enough sales to compare" (Gaining, Losing, Mixed)
|     QUADRANT SCATTER: x deal change, y price change, zero lines; accent / red / light gray; 3–4 labels, hover for rest
|     v See all 191 neighborhoods   (expander: table, filter by group, Gaining first)
| Committee sentence
```

#### Screen 4: Property premiums (questions 7–9)

```
| SIDEBAR: none (the year selector sits above the question 7 chart)
| Takeaway: "Store Buildings command the biggest premium (+192.2%); co-ops sell at the deepest discount."
|
| [Highest premium]        [Lowest premium]          [All-market median]
|  Store Buildings +192.2%  Walkup Co-ops −55.8%       $900,000
|
| Q7  Headline: "Store Buildings sell for 192% above the market median"
|     Year [Jan–Sep 2026 v]    caption
|     RANKED BARS, 12 categories, highest at top; labels "+192.2%"; category label "Store Buildings · $2.4M";
|     below-zero bars in muted blue-gray
|
| Q8  Headline: "Store Buildings' premium rose 29.4 points; Walkup Rentals' fell 28.2"   (ignores the year selector)
|     caption
|     DUMBBELL: per category, gray dot 2023 → accent dot 2026, line accent/red, zero line = market median, label "+29.4 pts"
|
| Q9  Headline: "Buyers pay 50.8% more for newer Walkup Condos, but 19.4% less for newer 2–10 Unit Condos"
|     caption: Elevator Co-ops left out (under 100 newer deals); gap may partly reflect location
|     RANKED BARS, 8 categories; hover = newer and older median prices
| Committee sentence
```

#### Screen 5: Bulk deals (questions 10–12)

```
| SIDEBAR: none (the bundle-size toggle sits above the question 10 chart)
| Takeaway: "Bulk deals are a small share of deals (2.2%) but a larger share of dollars (6.9%)."
|
| [Bulk share of deals, Q3 2026]  [Bulk share of dollars, Q3 2026]  [Bulk dollars, all quarters]
|  2.2%  ▼ from 2.5% (Q1 2023)     6.9%  ▼ from 9.1% (Q1 2023)       $28.15B
|
| Bundle size  (• All bulk deals  ○ Small 2–5  ○ Large 6+)   applies to every chart on this screen
|
| Q10 Headline: "Bulk deals' share of dollars fell from 9.1% to 6.9% since Q1 2023"
|     caption
|     LINE CHART, y from 0: share of dollars (accent), share of deals (gray), each labeled at its end
|
| Q11 Headline: "Bulk share of dollars: 8.8% in Jan–Sep 2026 vs 7.2% in 2023"  (all-bulk total)
|     caption: 2025 large-bundle spike = three Manhattan deals, $686M, 63% of that year's large-bundle dollars
|     LINE CHART, y from 0, labeled to one decimal: All bulk deals = small + large lines; Small or Large = that line only
|
| Q12 Headline: "Manhattan accounts for 57% of bulk dollars"
|     RANKED BARS by borough, labels "$16.1B (57%)"
|     RANKED BARS by category, same labels; "Mixed" first in accent, "All other categories" last; caption: Mixed is about 48% of bulk dollars
| Committee sentence
```

Coverage: every framed question (1–12) appears in a section above, and every
screen in `spec.md` has a drawing.

---

## Make it yours

Our audience is a class that does not know the data, so we chose plain and
clear over detailed: a navy, warm stone and brass look with large black text
and white cards; a cover page with the brief; a menu across the top; and an
Overview of four clickable boxes that give the answer first. Each chart makes
one point, technical notes sit under "How we measured it", and boxes and
charts are lined up and centered.

Changed after reviewer feedback (these override the drawings above): every
"is it growing?" claim compares January-September with January-September;
only neighborhoods with 100 or more sales in each period are recommended;
the Overview adds recommendation panels for neighborhoods and property types
(the same both-rose / both-fell rule); the cover carries a
Cornerstone header.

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
- The page menu runs across the top and filters sit under the headline (no sidebar). Their defaults
  show the most recent complete period. Exception: a filter that applies to
  one chart, or to a block of charts lower on the screen (the year selector
  on Property premiums, the bundle-size toggle on Bulk deals), sits directly
  above the first chart it changes.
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
| Change over time, two lines or a few labeled points | Line chart, ends or points labeled | `charts.line_chart` |
| Biggest risers and fallers on one scale | Diverging horizontal bars around a zero line | `charts.diverging_bar` |
| Two measures against each other | Quadrant scatter, zero lines, a few labels | `charts.quadrant_scatter` |
| Before and after for each item | Dumbbell: two dots joined by a line | `charts.dumbbell` |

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
- Large money in billions or millions to one decimal ($16.1B, $2.4M);
  changes are signed (+12.3%); a difference between two percentages is in
  points (+29.4 pts).

### Color

- Momentum scatter: Gaining in accent, Losing in red, Mixed in light gray,
  with a legend naming each.

- One accent color for what the headline is about; neutral gray for
  everything else; red only for a loss or a miss.
- A muted blue-gray marks values below zero where red would wrongly say
  "decline" (premiums); light gray marks a group shown but not the story
  ("Mixed").
- A category keeps the same color on every chart.
- Color never carries a meaning alone: the headline or a label says it too.
- Nothing decorative: no 3-D, no background images, gridlines only where
  reading a value needs them.

### When there is nothing to show

- A filter that leaves no rows shows a short note (`charts.nothing_to_show`)
  in place of an error or an empty chart.
