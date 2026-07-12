"""README figures. Every chart is generated from the pipeline output, so the
images in reports/figures/ always match the committed numbers."""

from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd

from . import config, plotstyle


def _save(fig, name: str) -> None:
    config.FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(config.FIGURES / name, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote reports/figures/{name}")


def top_yield_bar(scores: pd.DataFrame, n: int = 15) -> None:
    plotstyle.apply()
    top = scores.nlargest(n, "gross_yield_pct").iloc[::-1]
    labels = [d.title() for d in top["district"]]

    fig, ax = plt.subplots(figsize=(8, 6))
    bars = ax.barh(labels, top["gross_yield_pct"], height=0.62, color=plotstyle.BLUE)
    for bar, val in zip(bars, top["gross_yield_pct"]):
        ax.text(
            bar.get_width() + 0.06,
            bar.get_y() + bar.get_height() / 2,
            f"{val:.1f}%",
            va="center",
            fontsize=9,
            color=plotstyle.INK_2,
        )
    ax.set_title(
        f"Highest gross rental yields, {config.LATEST_FULL_YEAR}\n",
        loc="left",
    )
    ax.set_xlabel("Gross yield (median rent x 12 / median price)")
    ax.grid(axis="y", visible=False)
    ax.set_axisbelow(True)
    ax.margins(x=0.10)
    _save(fig, "top_yields.png")


def price_trend_lines(monthly: pd.DataFrame, districts: list[str]) -> None:
    """Monthly median price, 3-month rolling, for a handful of districts."""
    plotstyle.apply()
    fig, ax = plt.subplots(figsize=(9, 5))

    for i, district in enumerate(districts):
        sub = monthly[monthly["district"] == district.upper()].sort_values("sale_month")
        if sub.empty:
            continue
        x = pd.to_datetime(sub["sale_month"])
        y = sub["median_price"].rolling(3, min_periods=1).median() / 1000
        color = plotstyle.SERIES[i % len(plotstyle.SERIES)]
        ax.plot(x, y, color=color, linewidth=2, label=district.title())
        ax.annotate(
            district.title(),
            (x.iloc[-1], y.iloc[-1]),
            xytext=(6, 0),
            textcoords="offset points",
            va="center",
            fontsize=9,
            color=plotstyle.INK_2,
        )

    ax.set_title("Median sale price by month (3-month rolling median)\n")
    ax.set_ylabel("Median price (thousands)")
    ax.yaxis.set_major_formatter(lambda v, _: f"£{v:.0f}k")
    ax.legend(loc="upper left", fontsize=9)
    ax.margins(x=0.12)
    _save(fig, "price_trends.png")


def yield_growth_scatter(scores: pd.DataFrame, highlight_n: int = 10) -> None:
    plotstyle.apply()
    fig, ax = plt.subplots(figsize=(9, 6))

    top = scores.head(highlight_n)
    rest = scores.iloc[highlight_n:]

    ax.scatter(
        rest["growth_pct"], rest["gross_yield_pct"],
        s=26, color=plotstyle.BASELINE, alpha=0.7, linewidths=0,
        label="Other districts",
    )
    ax.scatter(
        top["growth_pct"], top["gross_yield_pct"],
        s=64, color=plotstyle.BLUE, linewidths=1.5, edgecolors=plotstyle.SURFACE,
        label=f"Top {highlight_n} by deal score",
    )
    # cycle label placement around the point (right-up, right-down, left-up,
    # left-down) along the x-order so labels in tight clusters don't collide
    placements = [((6, 6), "left"), ((6, -14), "left"), ((-6, 6), "right"), ((-6, -14), "right")]
    for j, (_, row) in enumerate(top.sort_values("growth_pct").iterrows()):
        (dx, dy), ha = placements[j % len(placements)]
        ax.annotate(
            row["district"].title(),
            (row["growth_pct"], row["gross_yield_pct"]),
            xytext=(dx, dy),
            textcoords="offset points",
            fontsize=8.5,
            ha=ha,
            color=plotstyle.INK_2,
        )
    ax.margins(x=0.08)

    ax.axvline(scores["growth_pct"].median(), color=plotstyle.GRID, linewidth=1)
    ax.axhline(scores["gross_yield_pct"].median(), color=plotstyle.GRID, linewidth=1)
    ax.set_title(
        f"Yield vs price growth by district, {config.BASE_YEAR}-{config.LATEST_FULL_YEAR}\n"
    )
    ax.set_xlabel(f"Median price growth {config.BASE_YEAR} to {config.LATEST_FULL_YEAR} (%)")
    ax.set_ylabel("Gross rental yield (%)")
    ax.legend(loc="upper right", fontsize=9)
    _save(fig, "yield_vs_growth.png")
