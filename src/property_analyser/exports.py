"""Write the processed outputs: the scored district table plus a small
star schema (fact + dimension CSVs) that Power BI imports directly."""

from __future__ import annotations

import pandas as pd

from . import config


def export_all(con, scores: pd.DataFrame, type_yield_df: pd.DataFrame) -> None:
    out = config.DATA_PROCESSED
    out.mkdir(parents=True, exist_ok=True)

    scores.to_csv(out / "district_scores.csv", index=False)
    type_yield_df.to_csv(out / "district_type_yields.csv", index=False)

    con.execute("SELECT * FROM v_district_year ORDER BY district, sale_year").df().to_csv(
        out / "fact_district_year.csv", index=False
    )
    con.execute("SELECT * FROM v_district_month ORDER BY district, sale_month").df().to_csv(
        out / "fact_district_month.csv", index=False
    )
    con.execute(
        "SELECT * FROM v_postcode_district ORDER BY district, postcode_district, sale_year"
    ).df().to_csv(out / "fact_postcode_district_year.csv", index=False)
    con.execute("SELECT * FROM v_new_build_premium ORDER BY district").df().to_csv(
        out / "fact_new_build_premium.csv", index=False
    )

    dim = scores[["district", "county", "area_code"]].copy()
    dim.to_csv(out / "dim_district.csv", index=False)

    for name in out.glob("*.csv"):
        print(f"wrote data/processed/{name.name} ({name.stat().st_size / 1024:.0f} KB)")
