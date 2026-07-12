-- Load HM Land Registry Price Paid Data (PPD) yearly CSVs into DuckDB.
-- The PPD files ship without a header row; the column order is documented at
-- https://www.gov.uk/guidance/about-the-price-paid-data
-- {{RAW_GLOB}} is substituted by the pipeline with the path to data/raw/pp-*.csv

CREATE OR REPLACE TABLE sales_raw AS
SELECT *
FROM read_csv(
    '{{RAW_GLOB}}',
    header = false,
    columns = {
        'transaction_id':   'VARCHAR',
        'price':            'BIGINT',
        'date_of_transfer': 'TIMESTAMP',
        'postcode':         'VARCHAR',
        'property_type':    'VARCHAR',   -- D detached, S semi, T terraced, F flat, O other
        'new_build':        'VARCHAR',   -- Y newly built, N established
        'duration':         'VARCHAR',   -- F freehold, L leasehold
        'paon':             'VARCHAR',
        'saon':             'VARCHAR',
        'street':           'VARCHAR',
        'locality':         'VARCHAR',
        'town_city':        'VARCHAR',
        'district':         'VARCHAR',   -- local authority district
        'county':           'VARCHAR',
        'ppd_category':     'VARCHAR',   -- A standard price paid, B additional
        'record_status':    'VARCHAR'    -- A added, C changed, D deleted (monthly files only)
    }
);
