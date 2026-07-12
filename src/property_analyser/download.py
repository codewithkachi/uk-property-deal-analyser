"""Fetch the two public datasets the analysis needs.

Sources:
  * HM Land Registry Price Paid Data (Crown copyright, OGL v3)
    https://www.gov.uk/government/statistical-data-sets/price-paid-data-downloads
  * ONS Price Index of Private Rents, monthly price statistics
    https://www.ons.gov.uk/economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics

Roughly 500 MB in total; nothing here is committed to the repo.
"""

from __future__ import annotations

import sys

import requests

from . import config

CHUNK = 1 << 20  # 1 MiB


def _fetch(url: str, dest) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        print(f"already present: {dest.name}")
        return
    print(f"downloading {url} -> {dest.name}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, timeout=120) as resp:
        resp.raise_for_status()
        with open(dest, "wb") as fh:
            for chunk in resp.iter_content(CHUNK):
                fh.write(chunk)
    print(f"  done ({dest.stat().st_size / 1e6:.1f} MB)")


def download_all() -> None:
    for year in config.PPD_YEARS:
        _fetch(f"{config.PPD_BASE_URL}/pp-{year}.csv", config.DATA_RAW / f"pp-{year}.csv")
    _fetch(config.PIPR_URL, config.PIPR_FILE)


if __name__ == "__main__":
    sys.exit(download_all())
