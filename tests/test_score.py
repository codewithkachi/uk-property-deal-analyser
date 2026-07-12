import numpy as np
import pandas as pd
import pytest

from property_analyser import config
from property_analyser.score import build_scores, zscore


def make_stats(n=40, seed=7):
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "district": [f"D{i}" for i in range(n)],
            "county": "X",
            "area_code": [f"E{i:08d}" for i in range(n)],
            "median_price": rng.integers(100_000, 600_000, n),
            "growth_pct": rng.normal(3, 5, n).round(2),
            "n_sales": rng.integers(config.MIN_ANNUAL_SALES, 5_000, n),
            "monthly_rent": rng.integers(500, 2_000, n),
            "gross_yield_pct": rng.uniform(2.5, 7.0, n).round(2),
        }
    )


def test_zscore_constant_series_is_zero():
    z = zscore(pd.Series([5.0, 5.0, 5.0]))
    assert (z == 0).all()


def test_weights_must_sum_to_one():
    with pytest.raises(ValueError, match="sum to 1"):
        build_scores(make_stats(), weights={"gross_yield": 0.5, "price_growth": 0.6,
                                            "affordability": 0.0, "liquidity": 0.0})


def test_low_volume_districts_are_excluded():
    stats = make_stats()
    stats.loc[0, "n_sales"] = config.MIN_ANNUAL_SALES - 1
    scored = build_scores(stats)
    assert "D0" not in scored["district"].values


def test_dominant_district_ranks_first():
    stats = make_stats()
    stats.loc[1, ["gross_yield_pct", "growth_pct", "n_sales", "median_price"]] = [
        9.0, 25.0, 6_000, 90_000,
    ]
    scored = build_scores(stats)
    assert scored.iloc[0]["district"] == "D1"
    assert scored.iloc[0]["deal_score"] == 100.0


def test_score_bounds_and_rank():
    scored = build_scores(make_stats())
    assert scored["deal_score"].between(0, 100).all()
    assert list(scored["rank"]) == list(range(1, len(scored) + 1))


def test_ranking_stable_under_weight_perturbation():
    """Top-5 set should not depend on tiny weight changes."""
    stats = make_stats()
    base = set(build_scores(stats).head(5)["district"])
    perturbed_weights = {
        "gross_yield": 0.44, "price_growth": 0.23, "affordability": 0.18, "liquidity": 0.15,
    }
    perturbed = set(build_scores(stats, weights=perturbed_weights).head(5)["district"])
    assert len(base & perturbed) >= 4
