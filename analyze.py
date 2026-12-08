from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

SAMPLE = Path("data/processed/analysis_sample.csv")
RESULTS = Path("results")
PREDICTORS = {
    "median_aqi": "Median AQI (2023)",
    "median_household_income": "Median household income (USD)",
    "poverty_rate_pct": "Poverty rate (%)",
}
OUTCOMES = {
    "asthma_pct": "Adult asthma (%)",
    "copd_pct": "Adult COPD (%)",
}
VARIABLES = list(PREDICTORS) + list(OUTCOMES)
COLOR = "#257de0"
TEXT = "#191919"
MUTED = "#666666"


def correlations(df, label):
    rows = []
    for x in PREDICTORS:
        for y in OUTCOMES:
            rows.append({
                "sample": label,
                "n": len(df),
                "predictor": x,
                "outcome": y,
                "pearson_r": round(df[x].corr(df[y]), 3),
                "spearman_rho": round(df[x].corr(df[y], method="spearman"), 3),
            })
    return rows


def plot(df, path):
    fig, axes = plt.subplots(2, 3, figsize=(12, 7.5), sharey="row")
    for row, (y, y_label) in enumerate(OUTCOMES.items()):
        for col, (x, x_label) in enumerate(PREDICTORS.items()):
            ax = axes[row][col]
            ax.scatter(df[x], df[y], s=10, color=COLOR, alpha=0.45, linewidths=0)
            rho = df[x].corr(df[y], method="spearman")
            ax.set_title(f"Spearman ρ = {rho:.2f}", fontsize=10, color=MUTED, loc="left")
            ax.grid(color="#e6e6e6", linewidth=0.6)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
            for side in ("left", "bottom"):
                ax.spines[side].set_color("#bbbbbb")
            ax.tick_params(colors=MUTED, labelsize=9)
            if row == 1:
                ax.set_xlabel(x_label, color=TEXT, fontsize=10)
            if col == 0:
                ax.set_ylabel(y_label, color=TEXT, fontsize=10)
            if x == "median_household_income":
                ax.xaxis.set_major_formatter(lambda value, _: f"${value / 1000:.0f}k")
    fig.suptitle(
        f"County air quality, income, and poverty vs. adult asthma and COPD (n = {len(df)} counties)",
        color=TEXT, fontsize=12, x=0.01, ha="left",
    )
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def main():
    df = pd.read_csv(SAMPLE, dtype={"county_fips": str})
    RESULTS.mkdir(exist_ok=True)

    summary = df[VARIABLES + ["aqi_days"]].describe().T.round(2)
    summary.to_csv(RESULTS / "summary_stats.csv")

    rows = correlations(df, "all counties")
    rows += correlations(df[df["full_year_aqi"]], "AQI on 274+ days")
    table = pd.DataFrame(rows)
    table.to_csv(RESULTS / "correlations.csv", index=False)

    plot(df, RESULTS / "scatter_aqi_income_poverty.png")

    print(summary.to_string())
    print()
    print(table.to_string(index=False))


if __name__ == "__main__":
    main()
