# "You're (Not) Hired": code written from the paper, run on public data

Paper: Lee C. Tucker, "You're (Not) Hired: Artificial Intelligence and Early Career Hiring in the Quarterly Workforce
Indicators", CES Working Paper 26-27, U.S. Census Bureau, April 2026. The author published no code and no data.
Everything here was written by the census project's improvement agent from the paper (2026-12-10). Main output: the
author's preferred estimate in Figure 6, the change in log employment of ages 22 to 24 in the most AI-exposed
quintile of industry-state cells, last four quarters (2024q3 to 2025q2) against the four quarters to 2022q4: -0.124.

## Inputs (all public, no key)

| input | where | how to get it |
|---|---|---|
| QWI, sex by age, all firms, state, 6-digit NAICS, private, not seasonally adjusted (`qwi_<st>_sa_f_gs_n6_op_u.csv.gz`, 51 states) | U.S. Census Bureau LEHD, https://lehd.ces.census.gov/data/qwi/<release>/<st>/ | `python3 code/00_fetch_qwi_parallel.py <dest> R2026Q2` (about 4.9 GB per release; md5 checked) |
| ACS 2015-2019 5-year PUMS person file (`csv_pus.zip`, 2.2 GB) | https://www2.census.gov/programs-surveys/acs/data/pums/2019/5-Year/csv_pus.zip | curl |
| Eloundou et al. occupation scores (`occ_level.csv`, column `dv_rating_beta`, "GPT-4 beta") | https://github.com/openai/GPTs-are-GPTs, `data/occ_level.csv` | copy in `inputs/` |
| 2018 Census occupation code list with SOC crosswalk; 2022 Census industry code list with crosswalk | https://www2.census.gov/programs-surveys/demo/guidance/industry-occupation/ | copies in `inputs/` |

`inputs/SOURCES.tsv` gives the address, date and sha256 of each file. The two large inputs (QWI, ACS) sit on the census
project's external disk, not in this folder.

The QWI release the author used (posted before 17 April 2026) is no longer on the LEHD server. R2026Q2 (May 2026) is
the closest that survives and is the release of the match; R2026Q4 (November 2026) is a diagnostic.

## Scripts, in order

1. `code/00_fetch_qwi_parallel.py <dest> <release>`: fetch the 51 QWI state files of a release, md5 checked.
2. `code/01_qwi_extract.py <qwi folder> <out.csv.gz>`: keep both sexes, private, all firm ages and sizes, ages all
   (A00) and 22-24 (A03); columns state, industry, year, quarter, age group, Emp, its status flag.
3. `code/02_occ_exposure.py <inputs> <out.csv> [column] [fill]`: GPT-4 beta by 2018 Census occupation code.
4. `code/03_acs_extract.py <csv_pus.zip> <out.csv.gz>`: the ACS person columns used.
5. `code/04_industry_exposure.py <acs> <occ exposure> <inputs> <qwi extract> <out folder> [ESR set]`: exposure by
   ACS industry and state, carried to 2022 Census industries and to QWI 6-digit NAICS by state (footnote 1); prints
   the Table 1 checks; writes `naics_state_exposure.csv`.
6. `code/05_quintiles_event_study.py <qwi extract> <naics_state_exposure.csv> <out folder> [switches]`: quintiles,
   the Figure 3 and Table 2 checks, equation 1, the preferred estimate. Switches: `states=through|all|<file>`,
   `start=2007q4`, `end=2025q2`, `weights=none|emp22`, `tag=<suffix>`.

Run (paths of the large files are the external disk's in the census project; any folder works):

    python3 code/00_fetch_qwi_parallel.py QWI_R2026Q2 R2026Q2
    python3 code/01_qwi_extract.py QWI_R2026Q2 qwi_R2026Q2_A00_A03.csv.gz
    python3 code/02_occ_exposure.py inputs out/occ_exposure.csv
    python3 code/03_acs_extract.py csv_pus.zip acs1519_persons.csv.gz
    python3 code/04_industry_exposure.py acs1519_persons.csv.gz out/occ_exposure.csv inputs qwi_R2026Q2_A00_A03.csv.gz out/R2026Q2 > out/R2026Q2/04.log
    python3 code/05_quintiles_event_study.py qwi_R2026Q2_A00_A03.csv.gz out/R2026Q2/naics_state_exposure.csv out/R2026Q2 tag=_states_through states=through > out/R2026Q2/05_states_through.log
    (the same for states=all, weights=emp22, start=2000q1; and for R2026Q4 into out/R2026Q4/)

Python 3 with pandas and numpy (openpyxl to read the Census workbooks). Run time: about 10 minutes for the two
extracts, seconds for the rest. Equation 1 is estimated as two two-way fixed-effect fits (top quintile and the rest),
which gives the same period coefficients as the pooled regression with period by top-quintile terms; standard
errors are not computed (they are not on the main output).

## Outputs

One folder per QWI release: `out/R2026Q2/` (the match) and `out/R2026Q4/` (diagnostic). In each:
- `04.log` and `table1_acs.tsv`: the exposure build and the Table 1 ACS checks.
- `naics_state_exposure.csv`: exposure by 6-digit NAICS and state.
- `05_<switches>.log`, `results_<switches>.tsv` (each check: ours, paper) and `event_study_<switches>.csv`
  (quarterly coefficients), one set per run of script 05.

Also: `out/checks.txt` (every check with both numbers and a verdict, read from the files above), `out/choices.tsv`
(choices C1 to C14), `test/exposure_variants.tsv` (exposure and sample variants tried against Table 1, diagnostic).
