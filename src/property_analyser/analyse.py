"""Join sales medians with rents and compute the district-level stats table."""

from __future__ import annotations

import pandas as pd

from . import config
from .rents import load_district_rents, normalise_name


def district_stats(con) -> pd.DataFrame:
    """One row per district: prices, growth, volume, rent, gross yield.

    Gross yield uses the district's overall median price and the PIPR
    all-property rent for the same year:  yield = 12 * rent / price.
    """
    growth = con.execute(
        f"""
        SELECT district, county,
               median_price_{config.LATEST_FULL_YEAR} AS median_price,
               n_sales_{config.LATEST_FULL_YEAR}      AS n_sales,
               growth_pct
        FROM v_district_growth
        """
    ).df()
    growth["district_key"] = growth["district"].map(normalise_name)

    rents = load_district_rents()
    merged = growth.merge(
        rents[["district_key", "Area code", "rent_all"]], on="district_key", how="left"
    ).rename(columns={"Area code": "area_code", "rent_all": "monthly_rent"})

    unmatched = merged[merged["monthly_rent"].isna()]["district"].tolist()
    if unmatched:
        print(f"note: {len(unmatched)} districts without a rent match: {unmatched[:8]}...")

    merged["gross_yield_pct"] = (
        merged["monthly_rent"] * 12 / merged["median_price"] * 100
    ).round(2)
    return merged


def type_yields(con) -> pd.DataFrame:
    """Per district and property type: median price, rent, gross yield."""
    prices = con.execute(
        "SELECT district, property_type, n_sales, median_price FROM v_district_type_latest"
    ).df()
    prices["district_key"] = prices["district"].map(normalise_name)

    rents = load_district_rents()
    long_rents = rents.melt(
        id_vars=["district_key"],
        value_vars=["rent_D", "rent_S", "rent_T", "rent_F"],
        var_name="property_type",
        value_name="monthly_rent",
    )
    long_rents["property_type"] = long_rents["property_type"].str[-1]

    merged = prices.merge(long_rents, on=["district_key", "property_type"], how="left")
    merged["gross_yield_pct"] = (
        merged["monthly_rent"] * 12 / merged["median_price"] * 100
    ).round(2)
    return merged.drop(columns=["district_key"])
