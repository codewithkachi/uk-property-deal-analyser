# UK Property Deal Analyser

![CI](https://github.com/codewithkachi/uk-property-deal-analyser/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.12%2B-blue)
![SQL](https://img.shields.io/badge/SQL-DuckDB-yellow)
![License](https://img.shields.io/badge/license-MIT-green)

**Which UK areas actually stack up for a buy-to-let investor right now?**

This project answers that with public data instead of opinion: 2.9 million
HM Land Registry transactions (2023 to 2026) cleaned and aggregated in SQL,
joined to ONS private rent statistics, scored with a transparent weighted
model, and served as a Power BI deal-finder dashboard.

## Headline findings (2025 full year vs 2023)

* **The North beats the South on every investor metric.** Liverpool tops the
  deal score: 18.1% price growth since 2023, a £183k median entry price and a
  5.6% gross yield. Newcastle upon Tyne has the highest gross yield of any
  major district at **6.5%**.
* **Small northern flats are the yield play.** Sunderland flats return
  **9.9%** gross; Middlesbrough flats 8.8% and terraces 8.3%. At the other
  end, Kensington and Chelsea yields 4.0% on a £1.08m median price.
* **Prime London is repricing.** Westminster median prices fell **13.7%**
  and Hammersmith and Fulham 15.7% over the window, while Burnley (+16.4%)
  and Liverpool (+18.1%) led growth.
* **New builds carry a median 28% premium** over established stock in the
  same district, a spread investors should price in before buying off-plan.

![Top yields](reports/figures/top_yields.png)

![Yield vs growth](reports/figures/yield_vs_growth.png)

![Price trends](reports/figures/price_trends.png)

## Top 15 districts by deal score

| # | District | Median price | Growth 23-25 | Rent pm | Gross yield | Score |
|---|----------|-------------:|-------------:|--------:|------------:|------:|
| 1 | Liverpool | £183,000 | +18.1% | £856 | 5.6% | 100.0 |
| 2 | Newcastle upon Tyne | £205,000 | +2.5% | £1,102 | 6.5% | 90.0 |
| 3 | County Durham | £145,000 | +11.5% | £606 | 5.0% | 87.6 |
| 4 | Burnley | £135,000 | +16.4% | £606 | 5.4% | 86.9 |
| 5 | Bristol | £350,000 | +4.3% | £1,786 | 6.1% | 86.1 |
| 6 | Manchester | £251,250 | +0.6% | £1,316 | 6.3% | 85.7 |
| 7 | Rhondda Cynon Taf | £161,000 | +11.0% | £726 | 5.4% | 85.3 |
| 8 | Salford | £240,000 | +9.1% | £1,125 | 5.6% | 84.4 |
| 9 | Leeds | £248,000 | +6.4% | £1,103 | 5.3% | 84.2 |
| 10 | Kingston upon Hull | £142,000 | +9.2% | £646 | 5.5% | 84.2 |
| 11 | Nottingham | £200,000 | +5.3% | £981 | 5.9% | 83.6 |
| 12 | Birmingham | £238,000 | +5.8% | £1,062 | 5.4% | 83.5 |
| 13 | Stoke-on-Trent | £160,000 | +12.7% | £674 | 5.1% | 81.9 |
| 14 | Bradford | £187,000 | +13.3% | £718 | 4.6% | 81.0 |
| 15 | Portsmouth | £259,000 | +2.4% | £1,331 | 6.2% | 80.9 |

316 districts scored. Full table in
[`data/processed/district_scores.csv`](data/processed/district_scores.csv).

## How it works

```mermaid
flowchart LR
    A[Land Registry PPD<br>2.9M rows, 2023-2026] --> C[DuckDB<br>SQL clean + aggregate]
    B[ONS PIPR rents<br>by district and type] --> D[Join and yield calc]
    C --> D
    D --> E[Deal score<br>weighted z-scores]
    E --> F[Charts + README]
    E --> G[Star schema CSVs<br>Power BI dashboard]
```

1. **SQL first** ([sql/](sql/)): the raw CSVs are loaded, cleaned and
   aggregated entirely in DuckDB SQL. Cleaning removes non-market sales
   (PPD category B), non-residential stock, sub-£10k / £5m+ outliers and
   republished duplicates: 2,891,754 raw rows to 2,396,285 clean sales.
2. **Yields**: ONS average rents by district and property type, averaged
   over 2025, joined to sale medians. Gross yield = 12 x rent / price.
3. **Deal score** ([src/property_analyser/score.py](src/property_analyser/score.py)):
   a weighted sum of z-scores. Weights are explicit and tested for
   ranking stability under perturbation:

   | Component | Weight | Why |
   |---|---|---|
   | Gross yield | 0.40 | pays the mortgage every month |
   | Price growth | 0.25 | capital appreciation momentum |
   | Affordability | 0.20 | lower entry price, wider buyer pool |
   | Liquidity (log volume) | 0.15 | protects the exit |

   Districts with fewer than 300 sales/year are excluded; a thin market
   makes both the median and the exit unreliable.
4. **Outputs**: README figures plus a star schema for the
   [Power BI dashboard](powerbi/) (model, DAX measures and page spec).

## Run it

```bash
pip install -r requirements.txt
python run_pipeline.py            # downloads ~500 MB of public data on first run
python -m pytest tests -q         # 18 unit tests, no data download needed
```

## Repo tour

```
sql/                 the actual analysis SQL (load, clean, views)
src/property_analyser/
  rents.py           ONS workbook parsing + district name matching
  score.py           deal score model
  charts.py          README figures
powerbi/             star schema doc, DAX measures, dashboard spec
data/processed/      committed aggregates (Power BI inputs)
tests/               unit tests for SQL templating, scoring, name matching
```

## Honest limitations

* **Gross yield, not net.** No voids, management fees, maintenance or
  finance costs; treat the ranking as a shortlist generator, not advice.
* **Rents are advertised-stock averages** (ONS PIPR), so yield mixes the
  whole district's stock rather than the specific unit sold.
* **PPD lags reality** by up to a few months at registration, and 2026 is
  a partial year (used for trend context only, never for scoring).
* Two districts (City of London, Isles of Scilly) have no published rent
  data and are excluded.

## Licence and attribution

Code is MIT. Contains HM Land Registry data © Crown copyright and database
right 2026, and ONS data © Crown copyright and database right 2026, both
licensed under the
[Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

---

Built by [Onyeka Ogbonna](https://onyekaogbonna.com) · MSc Applied Data
Science · [LinkedIn](https://linkedin.com/in/onyekaogbonna)
