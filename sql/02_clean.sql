-- Clean the raw transactions into an analysis-ready table.
--
-- Decisions (documented, not hidden):
--   * ppd_category = 'A' only: category B rows (repossessions, buy-to-lets bought
--     through companies, transfers under power of sale) are not arm's-length
--     standard market sales and would distort medians.
--   * property_type <> 'O': "Other" mixes commercial units, parking and land.
--   * price bounds 10k..5m: trims data-entry noise and the ultra-prime tail that
--     swamps district medians. Bounds are configurable in config.py.
--   * dedupe on transaction_id keeping the latest transfer date, because yearly
--     files can overlap when corrections are republished.

CREATE OR REPLACE TABLE sales AS
WITH deduped AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY transaction_id
               ORDER BY date_of_transfer DESC
           ) AS rn
    FROM sales_raw
    WHERE ppd_category = 'A'
      AND property_type <> 'O'
      AND postcode IS NOT NULL AND postcode <> ''
      AND price BETWEEN {{PRICE_MIN}} AND {{PRICE_MAX}}
)
SELECT
    transaction_id,
    price,
    CAST(date_of_transfer AS DATE)              AS sale_date,
    YEAR(date_of_transfer)                      AS sale_year,
    STRFTIME(date_of_transfer, '%Y-%m')         AS sale_month,
    UPPER(TRIM(postcode))                       AS postcode,
    SPLIT_PART(UPPER(TRIM(postcode)), ' ', 1)   AS postcode_district,
    property_type,
    (new_build = 'Y')                           AS is_new_build,
    duration,
    UPPER(TRIM(town_city))                      AS town_city,
    UPPER(TRIM(district))                       AS district,
    UPPER(TRIM(county))                         AS county
FROM deduped
WHERE rn = 1;
