import re
import unicodedata
from pathlib import Path

import pandas as pd

PROCESSED = Path("data/processed")
STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "DC": "District Of Columbia", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
    "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
    "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
    "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
RANGES = {
    "median_aqi": (0, 500),
    "p90_aqi": (0, 500),
    "asthma_pct": (0, 100),
    "copd_pct": (0, 100),
    "poverty_rate_pct": (0, 100),
    "median_household_income": (1, None),
    "population": (1, None),
}


def simplify(name):
    name = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    name = name.replace("saint ", "st ").replace("st. ", "st ")
    name = re.sub(r"\b(county|parish|borough|census area|municipality|city and borough|city)\b", "", name)
    return re.sub(r"[^a-z]", "", name)


def main():
    df = pd.read_csv(PROCESSED / "county_integrated.csv", dtype={"county_fips": str})
    has_acs = "in_acs" in df
    rows = []

    def add(dimension, check, result):
        rows.append({"dimension": dimension, "check": check, "result": result})
        print(f"[{dimension}] {check}: {result}")

    for column, (low, high) in RANGES.items():
        if column not in df:
            continue
        values = df[column].dropna()
        bad = (values < low) | (values > high) if high is not None else values < low
        add("accuracy", f"{column} outside expected range", int(bad.sum()))
    add("accuracy", "max_aqi above 500 (kept, flagged)", int((df["max_aqi"] > 500).sum()))
    if has_acs:
        bad = df["below_poverty"] > df["poverty_universe"]
        add("accuracy", "below_poverty greater than poverty_universe", int(bad.sum()))

    both = df[df["in_epa"] & df["in_cdc"]]
    state_mismatch = (both["cdc_state"].map(STATES) != both["epa_state"]).sum()
    add("consistency", "EPA and CDC state disagree for matched counties", int(state_mismatch))
    name_mismatch = both[both["epa_county"].map(simplify) != both["cdc_county"].map(simplify)]
    add("consistency", "EPA and CDC county names disagree for matched counties", len(name_mismatch))
    if not name_mismatch.empty:
        print(name_mismatch[["county_fips", "epa_state", "epa_county", "cdc_county"]].to_string(index=False))
    add("consistency", "duplicate county_fips", int(df["county_fips"].duplicated().sum()))
    add("consistency", "county_fips not five digits", int((~df["county_fips"].str.fullmatch(r"[0-9]{5}")).sum()))

    add("completeness", "rows in integrated file", len(df))
    add("completeness", "counties in EPA and CDC", len(both))
    if has_acs:
        all_three = df[df["in_epa"] & df["in_cdc"] & df["in_acs"]]
        add("completeness", "counties in all three sources", len(all_three))
        add("completeness", "EPA and CDC counties missing from ACS", int((df["in_epa"] & df["in_cdc"] & ~df["in_acs"]).sum()))
        for column in ["median_aqi", "asthma_pct", "copd_pct", "median_household_income", "poverty_rate_pct"]:
            add("completeness", f"{column} missing in all-three counties", int(all_three[column].isna().sum()))
        base = all_three
    else:
        base = both
    add("completeness", "counties with AQI on fewer than 274 days", int((base["aqi_days"] < 274).sum()))

    add("timeliness", "EPA AQI reference period", "2023 calendar year")
    add("timeliness", "ACS reference period", "2019-2023 five-year estimates")
    add("timeliness", "CDC PLACES reference period", "2023 BRFSS, December 2025 release")

    pd.DataFrame(rows).to_csv(PROCESSED / "integrated_quality.csv", index=False)


if __name__ == "__main__":
    main()
