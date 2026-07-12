"""End-to-end pipeline: download -> SQL clean/aggregate -> yields -> score -> exports -> charts.

Usage:
    python run_pipeline.py                # full run (downloads ~500 MB on first use)
    python run_pipeline.py --no-download  # reuse data already in data/raw/
"""

from __future__ import annotations

import argparse
import sys

sys.path.insert(0, "src")

from property_analyser import analyse, charts, config, db, exports, score  # noqa: E402
from property_analyser.download import download_all  # noqa: E402

TREND_DISTRICTS = [
    "Newcastle upon Tyne",
    "Manchester",
    "Birmingham",
    "Leeds",
    "County Durham",
]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-download", action="store_true", help="skip dataset download")
    args = parser.parse_args()

    if not args.no_download:
        download_all()

    con = db.connect()
    params = db.default_params()
    print("loading raw transactions into DuckDB...")
    db.run_sql_file(con, "01_load.sql", params)
    print("cleaning...")
    db.run_sql_file(con, "02_clean.sql", params)
    print("building analysis views...")
    db.run_sql_file(con, "03_analysis.sql", params)

    n_raw = con.execute("SELECT COUNT(*) FROM sales_raw").fetchone()[0]
    n_clean = con.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
    print(f"{n_raw:,} raw rows -> {n_clean:,} clean sales")

    print("joining ONS rents and scoring districts...")
    stats = analyse.district_stats(con)
    scores = score.build_scores(stats)
    type_yields = analyse.type_yields(con)

    exports.export_all(con, scores, type_yields)

    charts.top_yield_bar(scores)
    monthly = con.execute("SELECT * FROM v_district_month").df()
    charts.price_trend_lines(monthly, TREND_DISTRICTS)
    charts.yield_growth_scatter(scores)

    cols = ["rank", "district", "median_price", "growth_pct", "monthly_rent",
            "gross_yield_pct", "deal_score"]
    print("\nTop 15 districts by deal score")
    print(scores[cols].head(15).to_string(index=False))
    con.close()


if __name__ == "__main__":
    main()
