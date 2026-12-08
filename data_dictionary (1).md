# TJSR — Data Dictionary

**Project:** Air Quality, Socioeconomic Conditions, and Respiratory Health Across U.S. Counties  
**Source of truth:** Final scripts in the `TJSR` repository (`integrate.py`, `build_sample.py`, `analyze.py`) and `data/processed` files.  
**Join grain:** One record per five-character U.S. county or county-equivalent FIPS code; FIPS is stored as a **string** to retain leading zeros. Missing/null is never interpreted as zero.

## County-level integrated dataset (`data/processed/county_integrated.csv`)

| Field | Source / mapping | Meaning | Unit / type | Missingness / transformation |
|---|---|---|---|---|
| `county_fips` | EPA crosswalk; CDC `locationid`; ACS `GEO_ID` final 5 digits | Stable county-level join identifier | 5-character string | Must be unique, five digits; preserve zeros |
| `epa_state` | EPA `State` | EPA state name | string | Null if no EPA row |
| `epa_county` | EPA `County` | EPA county name | string | Whitespace normalized in preprocessing |
| `aqi_days` | EPA `Days with AQI` | 2023 days with reported AQI | integer days | Null outside EPA coverage |
| `median_aqi` | EPA `Median AQI` | 2023 county median daily AQI | AQI index | Null outside EPA coverage |
| `max_aqi` | EPA `Max AQI` | 2023 maximum observed AQI | AQI index | Values above 500 flagged, not automatically removed |
| `p90_aqi` | EPA `90th Percentile AQI` | 2023 90th-percentile daily AQI | AQI index | Null outside EPA coverage |
| `asthma_pct` | CDC `data_value` where `measureid=CASTHMA` | Modeled age-adjusted adult asthma prevalence | percent | Suppression represented as null |
| `copd_pct` | CDC `data_value` where `measureid=COPD` | Modeled age-adjusted adult COPD prevalence | percent | Suppression represented as null |
| `cdc_state` | CDC `stateabbr` | CDC state abbreviation | string | Null if absent from CDC |
| `cdc_county` | CDC `locationname` | CDC county name | string | One original encoding anomaly corrected in sample |
| `population` | ACS `B01003_E001` | Estimated total population | persons | From 2019–2023 five-year ACS |
| `median_household_income` | ACS `B19013_E001` | Median household income | USD, adjusted to 2023 | Sentinel missing values converted to null |
| `poverty_universe` | ACS `B17001_E001` | Population whose poverty status was determined | persons | Must not be zero for percent calculation |
| `below_poverty` | ACS `B17001_E002` | People below poverty threshold | persons | Must not exceed poverty universe |
| `poverty_rate_pct` | Derived ACS B17001 | `100 * below_poverty / poverty_universe` | percent | Null if source missing or invalid denominator |
| `in_epa` | Integration | County has EPA record | boolean | False means unavailable EPA source, not zero AQI |
| `in_cdc` | Integration | County has CDC record | boolean | True does not guarantee unsuppressed values |
| `in_acs` | Integration | County has ACS record | boolean | True does not guarantee all fields observed |

CDC original data are in **long format** (separate `CASTHMA` / `COPD` rows); `integrate.py` pivots them to county columns and removes two U.S. national summary rows. ACS source records are extracted by county GEO_ID prefix `0500000US`. The merge is one-to-one by FIPS and preserves all source records through an outer join.

## Analysis dataset (`data/processed/analysis_sample.csv`)

[build_sample.py](build_sample.py) selects counties with `in_epa`, `in_cdc`, and `in_acs` all true, then excludes any row missing `median_aqi`, `asthma_pct`, `copd_pct`, `median_household_income`, or `poverty_rate_pct`. In this submitted dataset, the analysis has **912 counties**. The file contains the following fields in this order:

| Field | Meaning |
|---|---|
| `county_fips` | Five-digit county key (string) |
| `state` | EPA `epa_state` renamed for presentation |
| `county` | CDC `cdc_county` renamed; fixes encoding issue `DoÃ±a Ana` → `Doña Ana` |
| `population` | ACS estimated total population, persons |
| `aqi_days` | Reporting days with AQI during 2023 |
| `full_year_aqi` | Boolean: `aqi_days >= 274`, indicating at least 75% of 2023 |
| `median_aqi` | EPA median daily AQI for 2023 |
| `p90_aqi` | EPA 90th-percentile AQI |
| `asthma_pct` | CDC age-adjusted modeled adult asthma prevalence (%) |
| `copd_pct` | CDC age-adjusted modeled adult COPD prevalence (%) |
| `median_household_income` | ACS median household income, 2023 USD |
| `poverty_rate_pct` | Derived ACS poverty rate (%) |

There are **750** sample counties where `full_year_aqi` is true; the flag is for a sensitivity analysis and does not imply 365 observation days.

## Source files, time periods and provenance

| Agency/source | Input | Reference period | Data provenance / controls |
|---|---|---|---|
| EPA AirData | [annual AQI ZIP](data/raw/annual_aqi_by_county_2023.zip) | Calendar 2023 | [EPA notes](data/raw/epa_source_notes.md), [FIPS overrides](data/lookup/epa_fips_overrides.csv) |
| U.S. Census ACS | [B01003](data/raw/acs_cdc/acsdt5y2023-b01003.dat), [B19013](data/raw/acs_cdc/acsdt5y2023-b19013.dat), [B17001 via Box](https://uofi.box.com/s/y2y474fxb6998k56hre7330mb0crco6o) | 2019–2023 ACS 5-Year | [manifest with SHA-256](data/raw/acs_cdc/sources.json), [download_acs.py](download_acs.py) |
| CDC PLACES | [CDC extract](data/raw/acs_cdc/places_2025_age_adjusted_respiratory.csv) | Modeled 2023 BRFSS prevalence, Dec 2025 release | [source notes](data/raw/acs_cdc/source_notes.md) and SHA-256 manifest |

ACS missing estimate sentinels handled by integration: `-111111111`, `-222222222`, `-333333333`, `-555555555`, `-666666666`, `-888888888`, `-999999999`.

## Derived artifacts

- [coverage_summary.csv](data/processed/coverage_summary.csv): 991 EPA counties; 2,957 CDC; 3,222 ACS; 912 in all three; 3,230 unique geographies in the full outer join.
- [integrated_quality.csv](data/processed/integrated_quality.csv): quality findings categorized as accuracy, completeness, consistency and timeliness.
- [results/summary_stats.csv](results/summary_stats.csv): distributions for analysis predictors and outcomes.
- [results/correlations.csv](results/correlations.csv): Pearson and Spearman correlations for full sample and the 274+-day subset.
- [results/scatter_aqi_income_poverty.png](results/scatter_aqi_income_poverty.png): visualization of three predictors versus two outcomes.

## Interpretive caveats

EPA monitors do not cover all counties; counties without an AQI value must not be interpreted as having clean air. CDC prevalence is modeled and age-adjusted; ACS measures are survey estimates with uncertainty. Geographic exclusions include Connecticut's incompatible county definitions and missing CDC data for Kentucky, Pennsylvania and Puerto Rico. Different source reference windows and county-level aggregation preclude causal inference. For detailed decisions and reproducibility, see [README.md](README.md), [integrate.py](integrate.py), and [build_sample.py](build_sample.py).
