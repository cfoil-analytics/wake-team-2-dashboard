# Where should we buy in 2027?

A Streamlit dashboard for Dana Whitfield, VP of Acquisitions at Cornerstone Property Group. It answers the brief behind the January investment committee: where the New York City property market is strengthening, which kinds of property earn a premium, and how much of the market is bulk deals. Every number comes from the team's `cornerstone` database on the course server, for market sales from January 2023 to September 2026.

**Live app:** https://wake-team-2-dashboard-r3rw8rcrxbtw494mjzsr65.streamlit.app/

---

## The five screens

| Screen | What it answers |
|---|---|
| Overview | One headline per brief question, each linking to its screen |
| Market pulse | Deals and median price by quarter, Jan to Sep dollar volume by year, and the same trend in each borough. Borough dropdown in the sidebar |
| Neighborhood momentum | The neighborhoods with the biggest rise and fall in deals and in price, and which are Gaining, Losing or Mixed. Borough dropdown in the sidebar |
| Property premiums | Median price and premium by property category for a chosen Jan to Sep year, how each premium moved from 2023 to 2026, and the new-construction premium |
| Bulk deals | The share of deals and dollars that are bulk deals, by quarter and by year, and the bulk dollars by borough and category. Bundle size toggle |

Every screen ends with the same sentence: we counted each deal once at its sale price, using sales of $50,000 or more and leaving out stand-alone parking spaces and storage units.

## Run it on your laptop

```bash
conda create -n dashboard python=3.12 -y
conda activate dashboard
pip install -r requirements.txt
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # then fill in the password
streamlit run streamlit_app.py
```

## Test it

```bash
pytest
```

The connection tests run anywhere. The tests that read the database skip until `.streamlit/secrets.toml` exists.

## Deploy it on Streamlit Community Cloud

Pick this repository, branch `main`, main file `streamlit_app.py`, Python 3.12, and paste the contents of your `secrets.toml` into **Secrets**. After that, every merge to `main` redeploys the app.

## What is where

| Path | What it is |
|---|---|
| `streamlit_app.py` | The navigation across the five screens |
| `screens/` | One file per screen |
| `dashboard/db.py` | Every connection setting, and why |
| `dashboard/metrics.py` | One function per figure on screen |
| `dashboard/loaders.py` | Those functions cached for ten minutes, plus plain-words labels |
| `dashboard/charts.py` | Headlines, number tiles, and charts in the house style |
| `.streamlit/config.toml` | The app's colors and font |
| `tests/` | The tests: one reconciliation or acceptance test per figure in the spec |
| `brief.md` | The stakeholder brief |
| `spec.md` | What was built |
| `design.md` | Each screen as drawn, and the style rules |
| `ROADMAP.md` | Phases and critical path |
| `ROLES.md` | Who owns what |
| `CLAUDE.md` | What Claude Code reads at the start of every session |
