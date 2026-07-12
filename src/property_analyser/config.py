"""Single place for every tunable in the pipeline."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "reports" / "figures"
SQL_DIR = ROOT / "sql"
DB_PATH = ROOT / "property.duckdb"

# Land Registry Price Paid Data yearly files to analyse.
PPD_YEARS = [2023, 2024, 2025, 2026]
PPD_BASE_URL = "https://price-paid-data.publicdata.landregistry.gov.uk"

# ONS Price Index of Private Rents (PIPR) monthly price statistics.
PIPR_URL = (
    "https://www.ons.gov.uk/file?uri=/economy/inflationandpriceindices/datasets/"
    "priceindexofprivaterentsukmonthlypricestatistics/17june2026/"
    "priceindexofprivaterentsukmonthlypricestatistics13.xlsx"
)
PIPR_FILE = DATA_RAW / "pipr_rents.xlsx"

# Analysis window: growth is measured base year -> latest complete year.
BASE_YEAR = 2023
LATEST_FULL_YEAR = 2025

# Cleaning bounds, applied in sql/02_clean.sql.
PRICE_MIN = 10_000
PRICE_MAX = 5_000_000

# Districts with fewer sales than this in the latest complete year are
# excluded from the deal score: an illiquid market makes both the median
# and the exit strategy unreliable.
MIN_ANNUAL_SALES = 300

# Deal score weights (must sum to 1). Rationale in README.md.
SCORE_WEIGHTS = {
    "gross_yield": 0.40,
    "price_growth": 0.25,
    "affordability": 0.20,
    "liquidity": 0.15,
}
