from pathlib import Path

import pandas as pd

PROCESSED = Path("data/processed")
FULL_YEAR_DAYS = 274
REQUIRED = ["median_aqi", "asthma_pct", "copd_pct", "median_household_income", "poverty_rate_pct"]
COLUMNS = [
    "county_fips", "epa_state", "cdc_county", "population", "aqi_days", "full_year_aqi",
    "median_aqi", "p90_aqi", "asthma_pct", "copd_pct", "median_household_income", "poverty_rate_pct",
]


def fix_text(value):
    try:
        return value.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError, AttributeError):
        return value


def main():
    df = pd.read_csv(PROCESSED / "county_integrated.csv", dtype={"county_fips": str})
    if "in_acs" not in df:
        raise SystemExit("ACS columns missing: run download_acs.py and integrate.py first")

    linked = df[df["in_epa"] & df["in_cdc"] & df["in_acs"]].copy()
    sample = linked.dropna(subset=REQUIRED).copy()
    sample["cdc_county"] = sample["cdc_county"].map(fix_text)
    sample["full_year_aqi"] = sample["aqi_days"] >= FULL_YEAR_DAYS
    sample = sample[COLUMNS].rename(columns={"epa_state": "state", "cdc_county": "county"})
    sample.to_csv(PROCESSED / "analysis_sample.csv", index=False)

    print(f"Counties in all three sources: {len(linked)}")
    print(f"Dropped for a missing analysis value: {len(linked) - len(sample)}")
    print(f"Analysis sample: {len(sample)}")
    print(f"With AQI on at least {FULL_YEAR_DAYS} days: {int(sample['full_year_aqi'].sum())}")


if __name__ == "__main__":
    main()
