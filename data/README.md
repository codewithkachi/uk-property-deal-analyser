# Data

Nothing in `data/raw/` is committed. Run `python run_pipeline.py` (or
`python -m property_analyser.download`) and both sources land here
automatically (~500 MB).

## Sources

| Dataset | Publisher | What it provides | Licence |
|---|---|---|---|
| [Price Paid Data](https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads) (pp-2023..2026) | HM Land Registry | Every residential sale in England and Wales: price, date, postcode, property type, tenure, local authority | OGL v3 |
| [Price Index of Private Rents](https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics) (monthly price statistics) | ONS | Average advertised-stock monthly rent by local authority, split by bedrooms and property type | OGL v3 |

Contains HM Land Registry data © Crown copyright and database right 2026.
Contains ONS data © Crown copyright and database right 2026.
Licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

## `data/processed/` (committed)

Small aggregate CSVs produced by the pipeline. These are the star-schema
inputs for the Power BI report and the source of every number in the README:

| File | Grain |
|---|---|
| `district_scores.csv` | one row per local authority: price, growth, rent, yield, deal score |
| `district_type_yields.csv` | local authority x property type: price, rent, yield |
| `fact_district_year.csv` | local authority x year: volume, median, quartiles |
| `fact_district_month.csv` | local authority x month: volume, median |
| `fact_postcode_district_year.csv` | postcode district (outward code) x year |
| `fact_new_build_premium.csv` | local authority: new build vs established medians |
| `dim_district.csv` | local authority dimension (county, ONS area code) |
