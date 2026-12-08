# Air Quality, Socioeconomic Conditions, and Respiratory Health Across U.S. Counties

> **DRAFT - NOT READY FOR FINAL RELEASE.** This draft uses the TJSR `main` repository as inspected on December 4, 2026. All marked **[FINALIZE]** items require updated committed outputs and team validation. Do not replace outstanding final results with interim numbers.

## Title
Air Quality, Socioeconomic Conditions, and Respiratory Health Across U.S. Counties

## Contributors
- Rex Li (GitHub: [@YalinLisys](https://github.com/YalinLisys)) - EPA source acquisition and source quality assessment; **[FINALIZE]** final tasks and links to contributions.
- Tergel Myagmarsaikhan (GitHub: [@tergelm2](https://github.com/tergelm2)) - Acquired and assessed the Census ACS and CDC PLACES data, automated the Box download for the ACS poverty table, and verified all four source files using SHA-256 checksums.
- Jashan Takhar (GitHub: [@jashtakhar](https://github.com/jashtakhar)) - Built the EPA county FIPS mapping ([epa_fips.py](epa_fips.py)), the three-source integration ([integrate.py](integrate.py)), the post-integration quality check ([post_quality.py](post_quality.py)), the analysis sample ([build_sample.py](build_sample.py)), the analysis and figure ([analyze.py](analyze.py)), and the workflow runner ([run_all.py](run_all.py)).
- Samuel Kang (GitHub: [@smukng](https://github.com/smukng)) - reporting, data documentation, metadata, and reproducibility review; **[FINALIZE]** specific final contributions and commit links.

## Summary
This project investigates descriptive county-level associations among outdoor air quality, socioeconomic conditions, and modeled prevalence of adult respiratory conditions in the United States. The research asks how county-level 2023 air-quality indicators relate to the modeled prevalence of asthma and chronic obstructive pulmonary disease (COPD), and whether household income and poverty provide additional context for the observed patterns. The project also asks where missing monitor coverage and incompatible geographic definitions limit valid comparisons. These questions are observational and descriptive; the analysis cannot establish a causal effect of air quality or income on disease prevalence.

The three complementary datasets are the U.S. Environmental Protection Agency's (EPA) 2023 annual Air Quality Index (AQI) county summaries, the U.S. Census Bureau's 2019-2023 American Community Survey (ACS) five-year detailed tables, and CDC PLACES county estimates released in December 2025 and based on 2023 Behavioral Risk Factor Surveillance System data. They contain distinct measures and reference periods. County identifiers are standardized to five-character Federal Information Processing Standard (FIPS) codes so that counties can be linked without relying on free-text place names. An outer-join approach preserves indicators of source coverage rather than treating unavailable air monitoring or suppressed prevalence estimates as zeros.

The EPA file has 991 counties with a FIPS code after cleaning, CDC PLACES has 2,957 counties, and the ACS tables have 3,222 counties and county equivalents. All 912 counties that appear in both EPA and CDC also appear in ACS, and none of them is missing a value we use, so the final analysis sample is 912 counties in 47 states plus D.C. These counties hold about 249 million people, roughly three quarters of the U.S. population, but they are only about 29% of all counties because EPA monitors are concentrated in larger and more urban counties. Connecticut, Kentucky, Pennsylvania, and Puerto Rico have EPA data but drop out of the sample for the reasons explained in the Challenges section.

The main finding is that income and poverty line up with respiratory health much more closely than air quality does. Counties with higher median household income have lower adult COPD prevalence (Spearman rho = -0.82) and lower adult asthma prevalence (rho = -0.44). Poverty rate shows the same pattern in the other direction (rho = 0.66 for COPD and 0.30 for asthma). Median AQI has almost no relationship with COPD (rho = -0.05) and a weak negative relationship with asthma (rho = -0.13), so counties with worse median air quality did not have higher modeled asthma or COPD rates in this data. These results barely change when we keep only the 750 counties with AQI data on at least 274 days of 2023.

These are county-level associations, not causal effects. A county's median AQI summarizes a few monitors and does not describe what any one person breathed. CDC PLACES values are model-based estimates that already use demographic information, which may strengthen their link to income and poverty. The three sources also cover slightly different time periods. The results describe where these measures move together in monitored U.S. counties, and the project's curation steps (checksums, a documented FIPS mapping, coverage flags, and quality checks after the join) make it clear which counties those results apply to.

## Data Profile
### EPA annual AQI by county (2023)
The source is the original ZIP/CSV archive at [data/raw/annual_aqi_by_county_2023.zip](data/raw/annual_aqi_by_county_2023.zip), with [provenance notes](data/raw/epa_source_notes.md). Interim profiling reports 993 rows and 18 columns, covering annual county air-quality summary statistics, including median AQI, maximum AQI, 90th-percentile AQI, and days with AQI. [epa_fips.py](epa_fips.py) assigns standardized FIPS codes using a county lookup and documented overrides in [data/lookup/epa_fips_overrides.csv](data/lookup/epa_fips_overrides.csv); its resulting file is [data/processed/epa_aqi_2023_fips.csv](data/processed/epa_aqi_2023_fips.csv). EPA monitoring coverage varies across counties, so these values are not a complete census of every county's air pollution. **[FINALIZE: Verify EPA redistribution terms and cite exact official dataset/version.]**

### U.S. Census American Community Survey (2019-2023 five-year)
We use three Census Detailed Tables. B01003 provides population (`B01003_E001`), B19013 provides median household income (`B19013_E001`, in 2023 inflation-adjusted dollars), and B17001 provides the population for whom poverty status is determined and the number below poverty (`B17001_E001` and `B17001_E002`). For positive denominators, we calculate the poverty rate as `100 * below_poverty / poverty_universe`. We use the last five digits of county `GEO_ID` values as the FIPS join key. The repository includes [B01003](data/raw/acs_cdc/acsdt5y2023-b01003.dat) and [B19013](data/raw/acs_cdc/acsdt5y2023-b19013.dat). The 118 MB B17001 file is available in the [shared Box folder](https://uofi.box.com/s/y2y474fxb6998k56hre7330mb0crco6o). The [source manifest](data/raw/acs_cdc/sources.json) records the URLs, SHA-256 checksums, and file sizes. The interim assessment found 3,222 county or county-equivalent identifiers and two missing median-income estimates. ACS estimates are survey-derived and have margins of error. [ACS and CDC source notes](data/raw/acs_cdc/source_notes.md)

### CDC PLACES (December 2025 release; 2023 underlying survey data)
The committed [county respiratory extract](data/raw/acs_cdc/places_2025_age_adjusted_respiratory.csv) includes adult asthma (`CASTHMA`) and COPD (`COPD`) modeled age-adjusted prevalence percentages (`AgeAdjPrv`), originally reported as separate measure rows. The script [integrate.py](integrate.py) pivots these into `asthma_pct` and `copd_pct` columns and excludes national summary rows. The interim quality analysis identifies 2,957 counties and suppressed values for Loving County, Texas. The measurements are modeled prevalence estimates rather than county-level counts or individual patient records. See [source notes](data/raw/acs_cdc/source_notes.md) for reference dates, suppression and coverage limitations.

### Integration and population of interest
A five-character county FIPS code (`county_fips`) is the primary linkage key. The team distinguishes geographic coverage (all available source counties) from the analytic population (counties with required measurements in all selected sources). EPA provides only monitored areas; CDC/ACS coverage differs. Geographic changes affecting Connecticut, plus source-specific absence of Kentucky and Pennsylvania CDC estimates, must be documented rather than silently assumed to match. The [integration script](integrate.py) validates unique keys and performs outer joins, preserving source-availability flags. The full outer join in [county_integrated.csv](data/processed/county_integrated.csv) has 3,230 rows, one per county FIPS code found in any source. Counts for each source and each overlap are in [coverage_summary.csv](data/processed/coverage_summary.csv). The analysis uses the 912 counties found in all three sources, saved as [analysis_sample.csv](data/processed/analysis_sample.csv). EPA counties excluded before the join are listed with a reason in [epa_unmatched.csv](data/processed/epa_unmatched.csv). **[FINALIZE: data-use terms.]**

## Data Quality
The project evaluates four quality dimensions: **accuracy, completeness, timeliness, and consistency**. For EPA, the [quality script](quality.py) and [EPA quality report](epa_quality.md) inspect column structure, invalid negative AQI values, missing cells, duplicate county rows, unusually high maximum-AQI values, year fields, and reporting days. The interim assessment found 993 original EPA rows, no missing cells or duplicate county pairs, median AQI values from 3 to 77, eight maximum-AQI values above 500, and reporting-day counts between 55 and 365. Outliers are flagged for scrutiny rather than automatically deleted.

For Census and CDC, [acs_cdc.py](acs_cdc.py) checks the provided file hashes, valid five-character FIPS identifiers, duplicate county-measure rows, expected survey years and units, valid ranges, and missing/suppressed estimates. There were two missing ACS median-income estimates and suppressed asthma/COPD estimates in Loving County, Texas in the interim notes. Neither missing source observations nor suppressed estimates are imputed as zero. The `integrate.py` script validates uniqueness of each source's FIPS key before merging, guarding against accidental many-to-many joins. Source reference periods differ: EPA 2023 annual monitoring, 2019-2023 ACS five-year survey estimates, and CDC PLACES modeled outcomes based on 2023 BRFSS and published in 2025. This mismatch constrains interpretation.

After the three-source join, [post_quality.py](post_quality.py) checks the integrated file again on all four dimensions and saves the results to [integrated_quality.csv](data/processed/integrated_quality.csv). This shows whether the join itself introduced problems and whether the merged data is fit for the analysis.

**Accuracy.** Every median AQI and 90th-percentile AQI value is between 0 and 500, every asthma, COPD, and poverty rate is between 0% and 100%, and every income and population value is positive. No county reports more people below poverty than its poverty universe. The eight maximum-AQI values above 500 found before integration are still there. We keep them because they are real extreme-event readings (Mono County, California reached 1,829), and the analysis uses median AQI, which these values do not affect.

**Completeness.** The integrated file has 3,230 county FIPS codes. 912 counties are in EPA and CDC, and every one of them is also in ACS, so the ACS join loses no counties. None of the 912 is missing median AQI, asthma, COPD, median household income, or poverty rate. The two counties with missing ACS income (Esmeralda, Nevada and Kenedy, Texas) and Loving County, Texas with suppressed CDC estimates have no EPA monitor, so they do not reach the analysis. The main completeness limit is monitoring coverage: 2,045 CDC counties have no EPA AQI at all, and 162 of the 912 sample counties have AQI data on fewer than 274 days (75% of 2023). We flag those counties with `full_year_aqi` and repeat the analysis without them.

**Consistency.** Each county FIPS code appears once and has five digits. Because the EPA codes come from a name lookup, we checked them against CDC: for all 912 matched counties the EPA state name agrees with the CDC state, and the county names agree after basic normalization (for example "Saint" and "St.") in all but two cases. "Sainte Genevieve" versus "Ste. Genevieve" is only a spelling difference. "DoÃ±a Ana" is a character-encoding error in the CDC download for Doña Ana County, New Mexico. It does not affect the join, which uses FIPS codes, and the cleaning step fixes the name. These checks show that the FIPS mapping put each EPA county on the right row.

**Timeliness.** The integrated data combines 2023 EPA AQI, 2019-2023 ACS five-year estimates, and CDC PLACES estimates from 2023 BRFSS data released in December 2025. All three are the most recent versions available when we downloaded them and all include 2023, but ACS is a five-year average. This is a reasonable match for a cross-sectional comparison, but it does not support statements about change over time.

Together these checks show that the integration is reasonable for the question: the join added no duplicates or impossible values, the key mapping agrees with an independent source, and every county in the analysis has complete data. The main caveat for interpreting results is that the sample only includes counties with an EPA monitor.

## Data Cleaning
The EPA preprocessing script [epa_fips.py](epa_fips.py) strips whitespace from state/county names, excludes out-of-scope jurisdiction records, standardizes each county to a five-digit FIPS code using the 2020 Census county lookup via `addfips`, and applies [documented overrides](data/lookup/epa_fips_overrides.csv) for ambiguous/incorrect names. It checks for duplicate mapped FIPS identifiers and writes [EPA standardized data](data/processed/epa_aqi_2023_fips.csv) plus an [unmatched/exclusion log](data/processed/epa_unmatched.csv). This directly addresses geographic identifier errors that would otherwise create incorrect joins.

The [integration script](integrate.py) excludes CDC national aggregate rows and pivots separate asthma/COPD measure records to one county-level record; it preserves leading zeroes by treating FIPS codes as text, checks county-key uniqueness, retains source flags from outer joins, converts Census sentinel missing values to missing data, and derives a poverty percentage from its correct denominator. Missingness is retained as missing, not converted to zero. The cross-source join and subsequent filtering distinguish unavailable EPA monitoring from zero AQI.

The ACS join reads the county rows (`GEO_ID` starting with `0500000US`) from each of the three tables, takes the last five characters as the FIPS code, turns Census missing-value codes into blanks, and joins the tables on that code. The poverty rate is calculated only when its denominator is present.

[build_sample.py](build_sample.py) then makes the analysis file [analysis_sample.csv](data/processed/analysis_sample.csv) from the integrated data, with one step for each issue found in the quality checks:
- **Coverage gaps:** it keeps only counties found in all three sources. This removes counties without EPA monitors and the Connecticut, Kentucky, Pennsylvania, and Puerto Rico rows described under Challenges, instead of filling them with estimates.
- **Missing values:** it drops any county missing one of the five analysis variables. No county in the current data is dropped this way, but the step keeps a later rerun from silently using incomplete rows.
- **Uneven monitoring:** it adds a `full_year_aqi` flag for counties with AQI on at least 274 days, so the analysis can be repeated on the 750 counties with near-complete monitoring.
- **Encoding error:** it repairs the double-encoded CDC county name "DoÃ±a Ana" to "Doña Ana".

The maximum-AQI values above 500 are kept, since they are real readings and the analysis does not use maximum AQI.

## Findings
[analyze.py](analyze.py) uses the 912-county [analysis sample](data/processed/analysis_sample.csv) to produce [summary statistics](results/summary_stats.csv), a [correlation table](results/correlations.csv), and the figure below. No county in the sample is missing a value. Median AQI is for 2023, income is in 2023 inflation-adjusted dollars, and asthma and COPD are age-adjusted adult prevalence percentages.

![Scatter plots of median AQI, median household income, and poverty rate against adult asthma and COPD for 912 counties](results/scatter_aqi_income_poverty.png)

**What the sample looks like.** Median AQI ranges from 3 (Rosebud County, Montana) to 77 (Riverside County, California), with a median of 43, which is in the "Good" AQI range. Median household income ranges from $26,686 to $178,707 (median $70,575), and poverty rates range from 2.9% to 37.5% (median 12.4%). Adult asthma prevalence is fairly narrow, from 7.8% to 14.6% (median 10.7%), while COPD varies more, from 3.2% to 11.3% (median 6.2%).

**Correlations.** We report Spearman rank correlations because several variables are skewed. Pearson values are similar and are in the [correlation table](results/correlations.csv).

| Predictor | Asthma (rho) | COPD (rho) |
|---|---|---|
| Median AQI | -0.13 | -0.05 |
| Median household income | -0.44 | -0.82 |
| Poverty rate | 0.30 | 0.66 |

Income and poverty have the strongest relationships, especially with COPD. Counties with lower income and higher poverty have clearly higher COPD prevalence, and the middle bottom panel shows an almost continuous curve. The counties with the highest COPD rates, such as Jackson County, South Dakota (11.3%), also have some of the lowest incomes in the sample. The asthma relationships point the same way but are weaker.

Median AQI shows almost no relationship with either outcome. The asthma correlation is slightly negative, meaning counties with worse median air quality had slightly lower modeled asthma prevalence. Median AQI is also nearly unrelated to income (rho = 0.05) and poverty (rho = 0.10) in this sample, so the weak AQI result is not just a side effect of income differences. One reason may be that the highest-AQI counties are large metro areas in California and Arizona (Riverside, Maricopa, San Bernardino) where other factors, like smoking rates and age structure, differ from rural counties.

**Sensitivity check.** Repeating the analysis on the 750 counties with AQI data on at least 274 days barely changes the results (AQI and asthma rho = -0.14, income and COPD rho = -0.83, poverty and COPD rho = 0.65). The partial-year counties are not driving the pattern.

**Limits.** These are associations between county averages and cannot show that income or air quality causes asthma or COPD. The sample only includes counties with an EPA monitor, so it leans toward larger and more urban counties. CDC PLACES estimates are modeled partly from demographic data, which may make their link to income and poverty stronger than it would be with measured prevalence. Median AQI is a summary of daily index values and can hide short pollution spikes or differences between pollutants.

## Future Work
The project can be strengthened by evaluating sensitivity to monitoring coverage, including comparisons of all valid monitored counties with those having at least 274 monitoring days. Future work could incorporate uncertainty intervals for ACS survey estimates, alternative pollutant indicators in addition to aggregated AQI, and geographically consistent definitions for changing county boundaries. Any relationships identified are cross-sectional associations rather than causal effects; unmeasured confounding, uneven monitor placement and temporal misalignment must remain explicit limitations.

**Lessons learned.** The most useful lesson was to check join keys against a second source instead of trusting a lookup. A plain name-to-FIPS lookup matched almost every EPA county, but seven of those matches were wrong in ways that would have silently put AQI values on the wrong rows, such as St. Louis County getting St. Louis city's code. Comparing EPA state and county names with CDC's after the join confirmed the mapping and also found an encoding error in the CDC file. We also learned that coverage gaps need to be counted, not assumed. Before integrating we expected EPA to be the limiting source, but we did not expect whole states (Kentucky and Pennsylvania) to be missing from CDC or Connecticut's county codes to have changed. Keeping source flags in an outer join made those gaps easy to see. Finally, large files need a plan early. The 118 MB ACS poverty table could not go on GitHub, and moving it to Box with a checksum-verified download took more coordination than any of the analysis.

**Better exposure measures.** Median AQI is a coarse measure. A next step would be to use pollutant-specific measures, such as annual mean PM2.5 or the number of days above an ozone standard, which EPA also publishes. Satellite-based or modeled PM2.5 estimates are available for every county, which would remove the monitoring gap and let the analysis cover all 3,000+ counties instead of 912.

**Models that adjust for other factors.** Our analysis looks at one variable at a time. A regression with income, poverty, and AQI together, plus factors like smoking prevalence (also in CDC PLACES), age structure, and urban or rural status, would show whether AQI has any relationship with respiratory health once those are accounted for. ACS margins of error and CDC confidence intervals could be used as weights so that small, uncertain counties do not count as much as large ones.

**Geography.** Connecticut could be added back by assigning EPA monitor sites to the new planning regions using site coordinates from EPA's monitor-level files. Kentucky and Pennsylvania could be added once CDC publishes estimates for them, or by using a different health data source for those states.

**More years.** Repeating the workflow for several years would make it possible to look at change over time, for example whether counties whose air quality improved saw any change in asthma rates. Because the workflow is already split into separate scripts with recorded checksums, adding a year mostly means adding new source files to the manifest.

## Challenges
Key challenges documented in the [interim report](StatusReport.md) include unequal EPA/CDC geographic coverage; zero-versus-missing ambiguity for counties without monitoring; seven hand-reviewed EPA FIPS overrides; Connecticut county/planning-region incompatibilities; differences in dataset reference periods; CDC gaps for Kentucky/Pennsylvania; and the Census B17001 file's size (118,402,375 bytes). The interim solution retained source-coverage flags, documented overrides and unmatched rows, and planned external retrieval with SHA-256 validation for large inputs.

**Name collisions in the EPA file (solved).** EPA only gives state and county names. Some counties share a name with an independent city (St. Louis, Baltimore, Roanoke, Fairfax), EPA shortened "Charles City" to "Charles", and it misspelled "Mayagüez" as "Mayagnez". A plain lookup gave wrong or duplicate codes for these. We fixed them with the [override table](data/lookup/epa_fips_overrides.csv), and [epa_fips.py](epa_fips.py) stops if two EPA counties get the same code. The consistency check after integration confirmed the mapping.

**Connecticut (handled by exclusion).** EPA still reports Connecticut under its eight old counties, but ACS 2023 and CDC use the nine planning regions that replaced them in 2022. There is no one-to-one mapping, so Connecticut's eight EPA counties drop out at the join. This means the findings do not cover Connecticut.

**Kentucky, Pennsylvania, and Puerto Rico (handled by exclusion).** CDC PLACES has no 2023 estimates for Kentucky or Pennsylvania, which removes 63 EPA counties, and it does not cover Puerto Rico (8 more). These counties are in the integrated file with their flags but not in the analysis, so the findings also do not cover these states.

**Uneven monitoring (handled with a sensitivity check).** Only 991 counties have EPA AQI, and 162 of the 912 sample counties have data for less than 75% of 2023. We flagged them and showed that leaving them out barely changes the results. The bigger limit, that the sample leans toward monitored and more urban counties, cannot be fixed with this data and is stated with the findings.

**Large input file (solved).** The ACS poverty table is 118 MB, over GitHub's 100 MB limit. It is stored on Box, and [download_acs.py](download_acs.py) downloads it and checks its size and SHA-256 before the workflow uses it. A `.gitignore` entry keeps it out of the repository.

**Different time periods (documented).** EPA covers 2023, ACS covers 2019-2023, and CDC models 2023 survey data. All three include 2023, which is close enough for a cross-sectional comparison, and the findings avoid claims about change over time.

## Reproducing
1. Clone the repository at the **final release tag**, not the evolving `main`: `git clone https://github.com/tergelm2/TJSR.git && cd TJSR && git checkout final-project`.
2. Create a clean Python 3.11+ virtual environment: `python3 -m venv .venv && source .venv/bin/activate` (Windows commands will differ).
3. Install dependencies: `python -m pip install -r requirements.txt`. The file pins `pandas==3.0.5`, `addfips==0.4.2`, and `matplotlib==3.11.2`.
4. From the repository root, run the whole workflow with one command: `python run_all.py`. It needs an internet connection for the Box download and takes about a minute.

[run_all.py](run_all.py) runs these scripts in order and stops if any of them fails:

| Step | Script | What it does | Output |
|---|---|---|---|
| 1 | [download_acs.py](download_acs.py) | Downloads ACS B17001 from [Box](https://uofi.box.com/s/y2y474fxb6998k56hre7330mb0crco6o) and checks its size and SHA-256 | `data/raw/acs_cdc/acsdt5y2023-b17001.dat` |
| 2 | [acs_cdc.py](acs_cdc.py) | Verifies all four ACS and CDC files against [sources.json](data/raw/acs_cdc/sources.json) and checks their quality | printed report |
| 3 | [hash.py](hash.py) | Prints the EPA ZIP's SHA-256, to compare with [EPA source notes](data/raw/epa_source_notes.md) | printed hash |
| 4 | [quality.py](quality.py) | EPA quality checks | printed report |
| 5 | [epa_fips.py](epa_fips.py) | Cleans EPA names and adds FIPS codes | [epa_aqi_2023_fips.csv](data/processed/epa_aqi_2023_fips.csv), [epa_unmatched.csv](data/processed/epa_unmatched.csv) |
| 6 | [integrate.py](integrate.py) | Joins EPA, CDC, and ACS on FIPS | [county_integrated.csv](data/processed/county_integrated.csv), [coverage_summary.csv](data/processed/coverage_summary.csv) |
| 7 | [post_quality.py](post_quality.py) | Quality checks on the joined data | [integrated_quality.csv](data/processed/integrated_quality.csv) |
| 8 | [build_sample.py](build_sample.py) | Cleans and filters to the analysis sample | [analysis_sample.csv](data/processed/analysis_sample.csv) |
| 9 | [analyze.py](analyze.py) | Statistics, correlations, and figure | [summary_stats.csv](results/summary_stats.csv), [correlations.csv](results/correlations.csv), [scatter_aqi_income_poverty.png](results/scatter_aqi_income_poverty.png) |

5. Check the results. The run should end with "All steps finished." `hash.py` should print `63507c051ebdb62907129eeaccc8a3e9fbcba60c336a7598cf164ae916b4c221`. [coverage_summary.csv](data/processed/coverage_summary.csv) should report 912 counties in all three sources, `analysis_sample.csv` should have 912 rows, and `results/correlations.csv` should match the values in the Findings section. Each script can also be run on its own in the same order.

## References
- U.S. Environmental Protection Agency. *AirData - Annual AQI by County (2023).* [EPA AirData downloads](https://aqs.epa.gov/aqsweb/airdata/download_files.html). Source ZIP and provenance: [EPA notes](data/raw/epa_source_notes.md).
- U.S. Census Bureau. *2019-2023 American Community Survey 5-Year Detailed Tables* (B01003, B19013, B17001). [Source documentation](data/raw/acs_cdc/source_notes.md), [download manifest](data/raw/acs_cdc/sources.json).
- Centers for Disease Control and Prevention. *CDC PLACES: County Data, December 2025 release* (`swc5-untb`). [Dataset](https://data.cdc.gov/d/swc5-untb), [CDC notes](data/raw/acs_cdc/source_notes.md).
- Python Software Foundation. *Python*. [https://www.python.org](https://www.python.org).
- Freeman, N. *addfips* (version 0.4.2). Python package for adding county FIPS codes. [https://github.com/fitnr/addfips](https://github.com/fitnr/addfips).
- Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. *Computing in Science & Engineering, 9*(3), 90-95. [https://matplotlib.org](https://matplotlib.org).
- The pandas development team. *pandas* (version 3.0.5). [https://doi.org/10.5281/zenodo.3509134](https://doi.org/10.5281/zenodo.3509134).

## Data, software licensing, and FAIR metadata
- Source data access, legal/ethical constraints and redistributability: [EPA provenance](data/raw/epa_source_notes.md) and [ACS/CDC source notes](data/raw/acs_cdc/source_notes.md). **[FINALIZE: confirm and describe EPA/ACS/CDC terms for distribution, attribution, and source disclaimers; include dataset-specific license links].**
- **[FINALIZE: The team must select and add an actual software license file (e.g. `LICENSE`) and explicitly describe the project code license. Do not assert a license that has not been adopted by the team.]**
- Planned machine-readable metadata: [metadata.json](metadata.json); planned variable guide: [data_dictionary.md](data_dictionary.md). **Both are drafts until the final files are committed and validated.**

## Contribution evidence
Every team member should review and update their contributions and provide commit evidence before release. Interim evidence appears in [StatusReport.md](StatusReport.md).

- Jashan Takhar: [epa_fips.py](epa_fips.py), [integrate.py](integrate.py), [post_quality.py](post_quality.py), [build_sample.py](build_sample.py), [analyze.py](analyze.py), [run_all.py](run_all.py), the [processed data](data/processed/) and [results](results/). [Commit history](https://github.com/tergelm2/TJSR/commits?author=jashtakhar) **[FINALIZE: list final commits and the precise tasks finished by each member].**
