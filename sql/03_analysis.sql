-- Core analysis views. Every number in the README and every CSV that feeds
-- Power BI comes from these views, so the whole analysis is reproducible
-- from two commands.

-- Median price, volume and price per district (local authority) per year.
CREATE OR REPLACE VIEW v_district_year AS
SELECT
    district,
    county,
    sale_year,
    COUNT(*)                                        AS n_sales,
    CAST(MEDIAN(price) AS INTEGER)                  AS median_price,
    CAST(QUANTILE_CONT(price, 0.25) AS INTEGER)     AS p25_price,
    CAST(QUANTILE_CONT(price, 0.75) AS INTEGER)     AS p75_price
FROM sales
GROUP BY district, county, sale_year;

-- Median price by district and property type over the latest complete year,
-- used for the rent join (rents are quoted per property size).
CREATE OR REPLACE VIEW v_district_type_latest AS
SELECT
    district,
    property_type,
    COUNT(*)                       AS n_sales,
    CAST(MEDIAN(price) AS INTEGER) AS median_price
FROM sales
WHERE sale_year = {{LATEST_FULL_YEAR}}
GROUP BY district, property_type;

-- Growth: latest complete year vs the base year, per district.
-- Districts below the volume floor are excluded later, not here, so the
-- exclusion threshold stays visible in one place (score.py).
CREATE OR REPLACE VIEW v_district_growth AS
SELECT
    cur.district,
    cur.county,
    base.median_price   AS median_price_{{BASE_YEAR}},
    cur.median_price    AS median_price_{{LATEST_FULL_YEAR}},
    cur.n_sales         AS n_sales_{{LATEST_FULL_YEAR}},
    ROUND((cur.median_price - base.median_price) * 100.0 / base.median_price, 2)
        AS growth_pct
FROM v_district_year cur
JOIN v_district_year base
  ON cur.district = base.district
 AND base.sale_year = {{BASE_YEAR}}
WHERE cur.sale_year = {{LATEST_FULL_YEAR}};

-- Monthly market trend per district for the dashboard time axis.
CREATE OR REPLACE VIEW v_district_month AS
SELECT
    district,
    county,
    sale_month,
    COUNT(*)                       AS n_sales,
    CAST(MEDIAN(price) AS INTEGER) AS median_price
FROM sales
GROUP BY district, county, sale_month;

-- Postcode-district (outward code) medians for drill-down under each LA.
CREATE OR REPLACE VIEW v_postcode_district AS
SELECT
    district,
    postcode_district,
    sale_year,
    COUNT(*)                       AS n_sales,
    CAST(MEDIAN(price) AS INTEGER) AS median_price
FROM sales
GROUP BY district, postcode_district, sale_year;

-- New build premium per district, latest complete year.
CREATE OR REPLACE VIEW v_new_build_premium AS
SELECT
    district,
    CAST(MEDIAN(price) FILTER (WHERE is_new_build)     AS INTEGER) AS median_new_build,
    CAST(MEDIAN(price) FILTER (WHERE NOT is_new_build) AS INTEGER) AS median_established,
    COUNT(*) FILTER (WHERE is_new_build)                           AS n_new_build
FROM sales
WHERE sale_year = {{LATEST_FULL_YEAR}}
GROUP BY district;
