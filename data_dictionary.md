# TJSR Data Dictionary — Draft (2026-12-04)

> Based on the committed `integrate.py`, `acs_cdc.py`, EPA source notes, and ACS/CDC source notes. Verify against the final 3-source integrated output before release. A blank/NA value does **not** mean zero.

## Join key and coverage
| Final field | Source | Definition | Type / unit | Cleaning / missingness |
|---|---|---|---|---|
| `county_fips` | EPA lookup / CDC / Census | Five-character U.S. county/county-equivalent geographic identifier | **string**; 5 digits | Preserve leading zeros. EPA names mapped via `addfips` and override table; ACS parsed from `GEO_ID`; CDC from `locationid`. |
| `in_epa` | Integration | County appears in standardized EPA dataset | boolean | Outer-join flag, not an air-quality measurement. |
| `in_cdc` | Integration | County appears in selected CDC PLACES county data | boolean | Presence does not imply unsuppressed asthma/COPD. |
| `in_acs` | Integration | County appears in ACS processed tables | boolean | **Only exists if ACS files are present when integration runs.** |

## EPA variables
| Final field | Source field | Description | Unit / type |
|---|---|---|---|
| `epa_state` | `State` | EPA source state name | string |
| `epa_county` | `County` | EPA source county name | string |
| `aqi_days` | `Days with AQI` | Number of reporting days with AQI | days / integer |
| `median_aqi` | `Median AQI` | Median daily AQI over reporting days, 2023 | AQI index / numeric |
| `max_aqi` | `Max AQI` | Maximum reported daily AQI, 2023 | AQI index / numeric |
| `p90_aqi` | `90th Percentile AQI` | 90th-percentile daily AQI, 2023 | AQI index / numeric |

## CDC PLACES variables
| Final field | Source field | Description | Unit / type |
|---|---|---|---|
| `cdc_state` | `stateabbr` | CDC state abbreviation | string |
| `cdc_county` | `locationname` | CDC county name | string |
| `asthma_pct` | `data_value` where `measureid = CASTHMA` | Modeled **age-adjusted adult asthma prevalence**, 2023 BRFSS-based estimates, Dec 2025 release | percentage / numeric; suppressed may be blank |
| `copd_pct` | `data_value` where `measureid = COPD` | Modeled **age-adjusted adult COPD prevalence**, same release | percentage / numeric; suppressed may be blank |

Input CDC filter: `datavaluetypeid = AgeAdjPrv`. Two national aggregate rows (`locationid=59`, `stateabbr=US`) are excluded from county-level data.

## Census ACS variables (only if ACS source files supplied)
| Final field | Raw field | Description | Unit / type |
|---|---|---|---|
| `population` | `B01003_E001` | Estimated total population | persons / numeric |
| `median_household_income` | `B19013_E001` | Median household income in past 12 months | 2023 inflation-adjusted USD / numeric; may be missing |
| `poverty_universe` | `B17001_E001` | Population for whom poverty status is determined | persons / numeric |
| `below_poverty` | `B17001_E002` | Population below poverty threshold | persons / numeric |
| `poverty_rate_pct` | Derived from B17001 | `100 * below_poverty / poverty_universe` when denominator > 0 | percentage / numeric |

Census geographic filter: `GEO_ID` begins `0500000US`; final five characters are county FIPS. ACS sentinel missing codes recognized in `integrate.py` are `-111111111, -222222222, -333333333, -555555555, -666666666, -888888888, -999999999`. Missing income estimates in interim checks: Esmeralda County NV (`32009`) and Kenedy County TX (`48261`).

## Interpretation and quality constraints
- EPA observation window is calendar year **2023**; ACS estimates represent **2019–2023**; CDC release is **December 2025**, with **2023 BRFSS** underlying inputs.
- Data are descriptive, aggregate, and observational/model-derived; an AQI–respiratory-health association is **not causal**.
- Counties without EPA monitoring are not zero-exposure counties; suppressions and unavailable ACS/CDC rows are not zero prevalence or zero poverty.
- A county can appear in two sources but not all three. The analytic sample must be explicitly defined in the final README.
- The CDC modeled prevalence and ACS survey estimates include limitations/uncertainties that should not be erased by the join.

## Reproducibility and provenance
- [Raw EPA ZIP](data/raw/annual_aqi_by_county_2023.zip) and [provenance](data/raw/epa_source_notes.md)
- [ACS and CDC downloads + SHA-256 manifest](data/raw/acs_cdc/sources.json) and [notes](data/raw/acs_cdc/source_notes.md)
- [EPA FIPS overrides](data/lookup/epa_fips_overrides.csv), [mapping script](epa_fips.py), [integration script](integrate.py)
- [Existing 2-source coverage report](data/processed/coverage_summary.csv)

**[FINALIZE]** Update this dictionary with any new columns added by the final scripts, final filtering decisions, coding of geographic exclusions, missing-value policy, variable unit checks, file paths, and source-specific licenses. Commit this dictionary with README and metadata.
