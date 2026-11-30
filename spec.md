# Spec: Where should we buy in 2027?

Source brief: `brief.md` (Dana Whitfield, VP of Acquisitions, Cornerstone Property Group).

## Stakeholder and decision

- **Reader:** Dana Whitfield, VP of Acquisitions, Cornerstone Property Group.
- **Decision:** how to split Cornerstone's 2027 acquisition budget: which
  New York City neighborhoods to lean into, which to pull back from, and which
  property types to pursue. Dana presents it at the annual capital allocation
  review on January 15, 2027.
- **Secondary audience:** the investment committee, which sees Dana's figures
  and checks them. Every figure must reconcile to the underlying sales
  records, a bulk sale must never be counted more than once, and each figure
  must come with a one-sentence statement of what was counted and what was
  left out.
- **Data:** every property sale in the five boroughs since January 2023
  (the `cornerstone` database).
- **Timing:** Dana wants a first cut before the holiday break.

## Framed questions

The sales record runs from January 1, 2023 to September 30, 2026, so 2026 is
a partial year: every year-over-year comparison uses equal periods. "Market
sale" and "deal counted once" are defined under `## Metric definitions`.

**Brief question 1: Is the market getting stronger, holding steady, or
cooling off since 2023?**

1. Quarter by quarter, from Q1 2023 through Q3 2026, how have the number of
   market sales (each deal counted once) and the median sale price changed?
2. Comparing January–September of 2023, 2024, 2025 and 2026, is total dollar
   volume (each deal counted once) up or down, and by what percent each year?
3. Does that trend hold in every borough, or is one borough driving the
   citywide picture?

**Brief question 2: Which neighborhoods are gaining momentum, and which are
losing it?**

Each comparison sets the latest 12 months (October 2025–September 2026)
against the 12 months before (October 2024–September 2025). A neighborhood is
ranked only if it has at least 50 market deals in each period (191 of 256
neighborhoods qualify).

4. Which 10 neighborhoods had the largest percent increase in market deals,
   and which 10 had the largest decrease?
5. Which 10 neighborhoods had the largest percent rise in median sale price,
   and which 10 had the largest fall?
6. Which neighborhoods rose on both deal count and median price (clear
   momentum), and which fell on both (clear loss of momentum)?

**Brief question 3: What kinds of property are buyers paying a premium for,
and has that shifted over the past few years?**

A premium is measured on sale price, not price per square foot: condo and
co-op sales never record square footage, and they are about half the market.
"Major category" means a building class category with at least 1,500
single-property market deals (12 categories).

7. For each major property category, what is the median sale price in
   January–September of each year, and how far above or below the all-market
   median is it (premium or discount, in %)?
8. Which categories' premium grew or shrank the most between
   January–September 2023 and January–September 2026?
9. Within each major category, do buyers pay more for newer buildings (built
   2015 or later) than for older ones, and how large is that gap?

**Brief question 4: How much of the market's activity comes from large deals
that bundle many properties together, and is that share growing?**

A bulk deal is one sale that covers two or more properties; it is counted once
at its deal price (the exact rule for grouping rows into a deal is under
`## Metric definitions`). Small bundles cover 2–5 properties; large bundles
cover 6 or more.

10. Each quarter from Q1 2023 to Q3 2026, what share of market deals and of
    dollar volume comes from bulk deals?
11. Comparing January–September of 2023, 2024, 2025 and 2026, is the bulk
    share of dollar volume growing, for small bundles and for large bundles?
12. Which boroughs and which property categories account for the most
    bulk-deal dollar volume?

## Metric definitions

Two base rules apply to every figure.

- **Market sale:** a row of `sale` with `sale_price` of $50,000 or more,
  excluding stand-alone parking and storage (building class categories
  `44 CONDO PARKING` and `47 CONDO NON-BUSINESS STORAGE`). This drops $0 and
  token-price transfers and the parking or storage rows that repeat an
  apartment's price.
- **Deal:** market-sale rows that share `sale_date`, `sale_price`,
  `borough_id` and `block` are one deal, counted once at its `sale_price`
  (each row of a bulk sale carries the whole deal price). A deal with one row
  is a single-property deal; with two or more, a bulk deal (small bundle:
  2–5 properties; large bundle: 6 or more). A deal never spans two
  neighborhoods, so it takes its rows' `neighborhood_id`. Its category is
  the rows' category when they all share one, otherwise "Mixed".

In one sentence, for the committee: *"We counted each deal once at its sale
price, using sales of $50,000 or more and leaving out stand-alone parking
spaces and storage units."*

Periods: quarter = calendar quarter of `sale_date`; Jan–Sep year = January 1
to September 30 of that year; latest 12 months = 2025-10-01 to 2026-09-30;
prior 12 months = 2024-10-01 to 2025-09-30.

| Metric | Formula | Granularity | Filters | Source |
|---|---|---|---|---|
| Market deals | Count of deals | One row per period (quarter or Jan–Sep year), optionally per borough or neighborhood | Market sales; Q1 2023–Q3 2026 | `sale.sale_date`, `sale_price`, `borough_id`, `block`, `neighborhood_id`, `category_id` |
| Median sale price | Median of deal `sale_price` | One row per period, optionally per borough, neighborhood or category | Market sales; single-property deals only | `sale.sale_price`, `sale_date`, grouping columns above |
| Dollar volume | Sum of deal `sale_price` (each deal once) | One row per period, optionally per borough | Market sales; all deals | `sale.sale_price`, `sale_date`, `borough_id`, `block` |
| Dollar volume change | Jan–Sep dollar volume of year ÷ same of prior year − 1 | One row per year 2024–2026 | Jan–Sep only | Dollar volume |
| Neighborhood deal change | Market deals in latest 12 months ÷ prior 12 months − 1 | One row per neighborhood | At least 50 market deals in each period (191 neighborhoods) | `sale.neighborhood_id` → `neighborhood.neighborhood_name`, `borough_id` → `borough.borough_name` |
| Neighborhood price change | Median sale price in latest 12 months ÷ prior 12 months − 1 | One row per neighborhood | Same eligibility; single-property deals | As above |
| Momentum group | "Gaining" if deal change > 0 and price change > 0; "Losing" if both < 0; otherwise "Mixed" | One row per eligible neighborhood | As above | Neighborhood deal change, neighborhood price change |
| Category median price | Median sale price for the category | One row per major category per Jan–Sep year | Single-property deals; major category = 1,500 or more single-property market deals in Q1 2023–Q3 2026 (12 categories) | `sale.category_id` → `building_class_category.category_name` |
| Category premium | Category median price ÷ all-market median price (same Jan–Sep year) − 1 | One row per major category per Jan–Sep year | As above | Category median price, median sale price |
| Premium shift | Category premium Jan–Sep 2026 − category premium Jan–Sep 2023, in percentage points | One row per major category | As above | Category premium |
| New-construction premium | Median price, built 2015 or later ÷ median price, built before 2015 − 1 | One row per major category | Single-property deals, Q1 2023–Q3 2026; `year_built` between 1800 and the sale year (otherwise excluded); shown only where both groups have at least 100 deals (8 categories) | `sale.year_built`, `category_id`, `sale_price` |
| Bulk share of deals | Bulk deals ÷ market deals | One row per quarter, or per Jan–Sep year | Market sales | Deal grouping |
| Bulk share of dollars | Bulk-deal dollar volume ÷ dollar volume, total and split small bundle / large bundle | One row per quarter, or per Jan–Sep year (with bundle size) | Market sales | Deal grouping |
| Bulk dollars by borough | Sum of bulk-deal `sale_price` | One row per borough | Market sales; bulk deals; Q1 2023–Q3 2026 | `sale.borough_id` → `borough.borough_name` |
| Bulk dollars by category | Sum of bulk-deal `sale_price`; mixed-category deals in their own "Mixed" row | One row per category (plus "Mixed") | Market sales; bulk deals; Q1 2023–Q3 2026 | `sale.category_id` → `building_class_category.category_name` |

## Data sources

All tables are in the `public` schema of the `cornerstone` database on the
course server (one row of `sale` = one recorded sale of one property).

| Table | Columns used |
|---|---|
| `sale` | `sale_id`, `sale_date`, `sale_price`, `borough_id`, `block`, `neighborhood_id`, `category_id`, `year_built` |
| `borough` | `borough_id`, `borough_name` |
| `neighborhood` | `neighborhood_id`, `borough_id`, `neighborhood_name` |
| `building_class_category` | `category_id`, `category_name` |

## Screens and interactions

Five screens: an overview, then one screen per brief question. Every screen
states what was counted and what was left out (the one-sentence rule under
`## Metric definitions`).

### 1. Overview

Answers no framed question on its own; it shows one headline per brief
question, each taken from a metric defined above.

- **Market direction:** Jan–Sep 2026 dollar volume and median sale price,
  each with its % change against Jan–Sep 2025 (questions 1–2).
- **Neighborhood momentum:** the number of neighborhoods Gaining and the
  number Losing (question 6).
- **Top premium:** the major category with the highest premium in
  Jan–Sep 2026 (question 7).
- **Bulk share:** bulk-deal share of dollar volume, Jan–Sep 2026 against
  Jan–Sep 2023 (question 11).

Filters: none.

### 2. Market pulse (questions 1–3)

- Question 1: market deals and median sale price by quarter, Q1 2023–Q3 2026.
- Question 2: dollar volume for Jan–Sep of each year, with the % change on
  the prior year.
- Question 3: the same quarterly deal and median-price trend for each of the
  five boroughs side by side; this chart ignores the borough filter.

Filters: borough dropdown ("All boroughs" by default, or one of the five);
it redraws the question 1 and question 2 figures for that borough.

### 3. Neighborhood momentum (questions 4–6)

- Question 4: top 10 and bottom 10 eligible neighborhoods by deal change.
- Question 5: top 10 and bottom 10 eligible neighborhoods by price change.
- Question 6: every eligible neighborhood with its momentum group (Gaining,
  Losing, Mixed) and the count in each group.

Filters: borough dropdown ("All boroughs" by default); picking a borough
re-ranks within that borough's eligible neighborhoods. When fewer than 20
qualify, each list shows all of them ranked, without repeating any.

### 4. Property premiums (questions 7–9)

- Question 7: median sale price and premium for each major category in the
  selected Jan–Sep year.
- Question 8: premium shift, Jan–Sep 2023 to Jan–Sep 2026, for each major
  category; ignores the year filter.
- Question 9: new-construction premium for each qualifying category; ignores
  the year filter.

Filters: year dropdown (Jan–Sep 2023, 2024, 2025, 2026; default 2026),
applied to question 7 only.

### 5. Bulk deals (questions 10–12)

- Question 10: bulk share of market deals and of dollar volume by quarter.
- Question 11: bulk share of dollar volume for Jan–Sep of each year.
- Question 12: bulk-deal dollar volume by borough and by category (with the
  "Mixed" row).

Filters: bundle-size toggle (All bulk deals by default, Small bundles 2–5,
Large bundles 6+), applied to every figure on the screen; each share then
counts only bulk deals of that size in the numerator.

## Acceptance criteria

## Out of scope
