# Improvement report: You're (Not) Hired

| | |
|---|---|
| Study | You're (Not) Hired: Artificial Intelligence and Early Career Hiring in the Quarterly Workforce Indicators |
| Author | Lee C. Tucker, 2026 |
| Version used | Center for Economic Studies Working Paper 26-27, April 2026 |
| Census score before | 2 of 6: method described in detail, no code or data published |
| Census score after | 5 of 6 since 31 December 2026: the exposure scores come finished from another study and enter as an input, which counts as processed data; level 6 needs raw data. Before that date: 6 of 6: re-run from public raw data and matched; marks "our code", "a later QWI release than the author's", "49 states instead of 45", "Table 1 exposure mean about 0.01 high" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 11.70 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The paper asks whether hiring of young workers fell in the industries most exposed to AI after ChatGPT. Its preferred
estimate (Figure 6) is that log employment of workers aged 22 to 24 in the most exposed industry-state cells fell
0.124 against the four quarters to 2022q4. The author published no code; the inputs are public. This repository builds
the whole chain from the raw files and gets -0.127 (exp 0.880 against 0.883): a match. The study moves from 2 to 5 of 6 (6 until 31 December 2026, see the note of that date).

## 2. What the author published
The paper only; the inputs are public. See `original/README.md`.

## 3. What was improved
Six scripts: the QWI download with checks, the extract of young workers by industry, state and quarter, exposure by
occupation from the Eloundou measure, the ACS extract, exposure by industry and state, and the quintiles and event
study of Figure 6.

## 4. How it was checked

| Check | Ours | Paper |
|---|---|---|
| **Main output, Figure 6** | **-0.1274** | **-0.124** |
| Same, on all 51 states | -0.1274 | |
| Same, on the later release R2026Q4 | -0.1272 | |
| ACS exposure, variance | 0.0450 | 0.0447 |
| ACS exposure, mean | 0.3514 | 0.3419 |
| QWI exposure, variance | 0.0155 | 0.0150 |
| States with data to 2025q2 | 49 | 45 |
| Workers aged 22 to 24, 2022q4 | 7.35 million | 6.55 million |
| Top quintile, change 2022q4 to 2025q2 | -15.6 percent | -15.2 percent |
| Top-quintile share of sector 54 | 42.3 percent | 40.0 percent |

The match rule is the census project's: the main output in levels within 4 percent. Ours is 0.880 against 0.883. The
census project's lead ruled that the match counts with two differences recorded: the state count (no release still
posted gives the author's 45 states, and all 51 give the same estimate) and the Table 1 mean (about 0.01 high; the
variances match). The census project ran the chain again from this repository's copy: every output identical.

## 5. What it does not do
It uses a later QWI release than the author's, which is no longer posted. It does not reproduce the standard errors of
Figure 6. A regression weighted by 2022 employment gives -0.165, just outside the band; the paper does not say it
weights.

## 6. Choices the paper does not state
All 14 in `improved/out/choices.tsv`. The main ones: a 2017 industry code that maps to several 2022 codes splits its
employment equally; states are those whose data reach 2025q2 in the release used; the sample starts in 2007q4, the
first point of Figure 6; no regression weights; suppressed or zero cells are dropped.

## 7. How to get the data
All public; see the README and `improved/inputs/SOURCES.tsv`. The repository holds no input data.

## 8. How to run it
Python 3; the run order is in `improved/README.md`.

## 9. Files
`original/README.md`: what the author published. `improved/code/`: the scripts. `improved/out/`: our outputs for the
releases R2026Q2 and R2026Q4, the checks and the choices. `improved/test/`: the exposure variants tried on the Table 1
mean. `improved/inputs/SOURCES.tsv`: every input with its address and hash.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 6 of 6, does not change.

## Note of 31 December 2026: the level of the study

Some levels of the census changed on this date, after a second assessment of its studies. Nothing in the code or the results of this repository changed. The level with this improvement went from 6 to 5: the exposure scores come finished from another study and enter only as an input, which counts as processed data, and level 6 needs raw data. Our code still starts from the raw hiring and survey files. The exposure of each occupation is the finished measure of Eloundou and others.

31 December 2026: as published 2 of 6, unchanged; with this improvement 6 to 5 of 6.
