"""Parse ONS Price Index of Private Rents (PIPR) into per-district rents.

Table 1 of the PIPR monthly price statistics workbook is long format:
one row per (time period, area), with rent levels overall and split by
bedroom count and by property type. We keep local-authority rows and
average the monthly rent levels across the latest complete year, which
smooths single-month noise and matches the sales window used for prices.

Property type mapping to Land Registry codes:
    D -> Rental price detached
    S -> Rental price semidetached
    T -> Rental price terraced
    F -> Rental price flat maisonette
"""

from __future__ import annotations

import re

import pandas as pd

from . import config

# England local authorities are E06 (unitary), E07 (district), E08 (met district),
# E09 (London borough); Welsh unitaries are W06. PPD covers England and Wales only.
LA_CODE_PATTERN = r"^(E0[6-9]|W06)"

RENT_COLUMNS = {
    "Rental price": "rent_all",
    "Rental price detached": "rent_D",
    "Rental price semidetached": "rent_S",
    "Rental price terraced": "rent_T",
    "Rental price flat maisonette": "rent_F",
}


# PPD names that differ from ONS names by more than affixes.
ALIASES = {
    "WREKIN": "TELFORD AND WREKIN",
    "RHONDDA CYNON TAFF": "RHONDDA CYNON TAF",
}


def normalise_name(name: str) -> str:
    """Make ONS area names and PPD district names comparable.

    'BRISTOL, CITY OF' / 'CITY OF BRISTOL' / 'Bristol, City of' all
    normalise to 'BRISTOL'.
    """
    s = str(name).upper().replace("&", " AND ")
    s = re.sub(r"['’]", "", s)
    s = re.sub(r"[.,-]", " ", s)
    s = re.sub(r"\b(CITY OF|COUNTY OF|THE)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return ALIASES.get(s, s)


def load_district_rents(path=None, year: int | None = None) -> pd.DataFrame:
    """Return one row per local authority with mean monthly rent levels
    for `year` (default: the latest complete analysis year)."""
    path = path or config.PIPR_FILE
    year = year or config.LATEST_FULL_YEAR

    df = pd.read_excel(path, sheet_name="Table 1", header=2)
    df["Time period"] = pd.to_datetime(df["Time period"])

    la = df[
        df["Area code"].astype(str).str.match(LA_CODE_PATTERN)
        & (df["Time period"].dt.year == year)
    ].copy()
    if la.empty:
        raise ValueError(f"no local-authority rows found for {year} in {path}")

    for col in RENT_COLUMNS:
        # ONS uses markers like [x], [z], [c] for unavailable values
        la[col] = pd.to_numeric(la[col], errors="coerce")

    rents = (
        la.groupby(["Area code", "Area name"], as_index=False)[list(RENT_COLUMNS)]
        .mean()
        .rename(columns=RENT_COLUMNS)
    )
    rents["district_key"] = rents["Area name"].map(normalise_name)
    rents["rent_all"] = rents["rent_all"].round(0)
    return rents
