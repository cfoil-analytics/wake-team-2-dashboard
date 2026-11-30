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
"Major category" means a building class category with at least 1,500 market
deals.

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

## Data sources

## Screens and interactions

## Acceptance criteria

## Out of scope
