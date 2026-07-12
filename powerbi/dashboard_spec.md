# Dashboard specification

Three pages, one question each. Slicers shared across pages: year,
region/county, property type, minimum sales volume.

## Page 1 - Market Overview ("what is the market doing?")

| Zone | Visual | Fields / measure |
|---|---|---|
| KPI row | 4 cards | Total Sales, Median Price Latest Year, Price YoY %, Gross Yield % |
| Left, wide | Line chart | Rolling 3M Median Price by month, legend: selected districts |
| Right | Filled map | Gross Yield % by district (sequential blue) |
| Bottom | Column chart | Total Sales by month with Sales MoM % tooltip |

## Page 2 - Deal Finder ("where should an investor look?")

| Zone | Visual | Fields / measure |
|---|---|---|
| Left, tall | Table | Deal Rank, district, Median Price, Price YoY %, Monthly Rent, Gross Yield %, Deal Score; data bars on Deal Score, background flag on Deal Flag |
| Top right | Scatter | x: Price YoY %, y: Gross Yield %, size: Total Sales, highlight top 10 by Deal Score |
| Bottom right | Stacked bar | z_gross_yield / z_price_growth / z_affordability / z_liquidity per top-10 district (score decomposition) |

## Page 3 - District Deep Dive (drill-through from any district)

| Zone | Visual | Fields / measure |
|---|---|---|
| Header | Cards | Deal Rank, Deal Score, Median Price, Gross Yield % |
| Left | Line chart | Rolling 3M Median Price for the district vs its county |
| Right | Matrix | postcode district x year: median price, n_sales |
| Bottom left | Bar | Gross Yield % by property type (from district_type_yields) |
| Bottom right | KPI | New Build Premium % |

## Formatting rules

* One accent colour (blue) for primary series; muted grey for context.
* Yield and score are the only conditionally formatted columns.
* Every visual answers its page's question; anything else goes.
