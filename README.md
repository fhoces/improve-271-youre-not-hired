# Improvement of "You're (Not) Hired" (Tucker)

Center for Economic Studies Working Paper 26-27, U.S. Census Bureau, April 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 31 December 2026.** The study as published: 2 of 6. With this improvement: 5 of 6. The level with this improvement went from 6 to 5: the exposure scores come finished from another study and enter only as an input, which counts as processed data, and level 6 needs raw data. See the note of that date at the end of the report.

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our outputs, and no input data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the author published no code; the inputs are public | (nothing of the author's to copy) |
| `improved/` | Python code for the whole chain from the raw QWI and ACS files and the Eloundou exposure measure to the author's preferred estimate (Figure 6); our outputs for two QWI releases; the checks and the choices | the census project |

## How to get the data

All inputs are public. Their addresses, dates and hashes are in `improved/inputs/SOURCES.tsv`:

- the QWI by state, sex and age, 6-digit industry, from the LEHD data pages of the Census Bureau (release R2026Q2 for
  the match; about 7 GB for 51 states; `code/00_fetch_qwi_parallel.py` downloads and checks them);
- the ACS 2015 to 2019 five-year person files (PUMS), from the Census Bureau;
- `occ_level.csv`, the exposure measure of Eloundou and others, from their GitHub repository;
- the Census Bureau occupation and industry code lists and crosswalks.

## Running

Python 3 with pandas, numpy and statsmodels. The run order and the commands are in `improved/README.md`. The census
project ran the exposure, industry and event-study steps again from this repository's copy: every output file came out
byte-identical.
