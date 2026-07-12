# Power BI model

Import everything in `data/processed/` (Get Data -> Text/CSV). The pipeline
regenerates those files, so refresh is just re-running `run_pipeline.py`
and hitting Refresh in Power BI.

## Star schema

```
                       dim_date (from fact_district_month[sale_month])
                          |
                          | 1:*
                          v
dim_district 1 ---* fact_district_month
     |        1 ---* fact_district_year
     |        1 ---* fact_postcode_district_year
     |        1 ---* fact_new_build_premium
     |        1 ---1 district_scores
     +--- key: [district]
```

* `dim_district[district]` -> each fact's `[district]`, single direction.
* `dim_date[Date]` -> `fact_district_month[sale_month]` (parse as first
  of month in Power Query, mark as date table).
* `district_scores` also carries the score components (`z_*` columns) for
  the decomposition visual on the Deal Finder page.

## Report pages (see dashboard_spec.md for layout)

1. **Market Overview** - KPI row (sales, median price, YoY, yield),
   monthly trend, regional map.
2. **Deal Finder** - deal-score ranking table with conditional formatting,
   yield vs growth scatter, weight-component breakdown.
3. **District Deep Dive** - drill-through target: price trend, postcode
   district table, property-type yields, new-build premium.
