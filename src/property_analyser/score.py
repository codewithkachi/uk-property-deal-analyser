"""Deal scoring: turn the joined price/rent table into a ranked list.

The score is a transparent weighted sum of z-scores, not a black box:

    score = 0.40 * z(gross yield)
          + 0.25 * z(price growth, base year -> latest year)
          + 0.20 * z(affordability)          # cheaper entry = higher score
          + 0.15 * z(liquidity)              # log of annual sales volume

Why these weights: yield pays the bills every month, so it dominates.
Growth captures capital appreciation momentum. Affordability matters
because most first-time investors are capital constrained. Liquidity
protects the exit. Weights live in config.py and the sensitivity check
in tests/test_score.py asserts the ranking is stable under +/-10% weight
perturbation.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from . import config


def zscore(series: pd.Series) -> pd.Series:
    std = series.std(ddof=0)
    if std == 0 or np.isnan(std):
        return pd.Series(0.0, index=series.index)
    return (series - series.mean()) / std


def build_scores(district_stats: pd.DataFrame, weights: dict[str, float] | None = None) -> pd.DataFrame:
    """district_stats needs: district, county, median_price, growth_pct,
    n_sales, gross_yield_pct. Returns the frame with component z-scores,
    deal_score (0-100 scaled) and rank."""
    weights = weights or config.SCORE_WEIGHTS
    if abs(sum(weights.values()) - 1.0) > 1e-9:
        raise ValueError(f"score weights must sum to 1, got {sum(weights.values())}")

    df = district_stats.copy()
    df = df[df["n_sales"] >= config.MIN_ANNUAL_SALES]
    df = df.dropna(subset=["gross_yield_pct", "growth_pct", "median_price"])

    components = pd.DataFrame(
        {
            "gross_yield": zscore(df["gross_yield_pct"]),
            "price_growth": zscore(df["growth_pct"]),
            # negative z of price: cheaper districts score higher
            "affordability": -zscore(df["median_price"].astype(float)),
            # log dampens the London-size effect
            "liquidity": zscore(np.log(df["n_sales"].astype(float))),
        },
        index=df.index,
    )

    raw = sum(weights[name] * components[name] for name in weights)
    df[[f"z_{c}" for c in components.columns]] = components.round(3)
    # scale to 0-100 for the dashboard
    df["deal_score"] = ((raw - raw.min()) / (raw.max() - raw.min()) * 100).round(1)
    df = df.sort_values("deal_score", ascending=False).reset_index(drop=True)
    df["rank"] = df.index + 1
    return df
