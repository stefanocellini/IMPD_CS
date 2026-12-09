# IMPD-CS v0.5.10 - Stata run log (build f301698bfcd2)

Built  9 Dec 2026 13:52:34 with Stata 19.5 MP on Windows; full output in docs/run_log_stata.txt. Each line is the verdict of one check of code/Stata/99_checks.do; the last compares the Stata build with the R build cell by cell when the R build is present.

- PASS SPVA2002: heads = 4199, interviewed = 8321
- PASS SPVN2003: heads = 3547, interviewed = 5594
- PASS LAS2004: 4096 individually sampled respondents, svy_resptype = 4, id_hh = .e
- PASS SIM2006: 5250 individually sampled respondents, svy_resptype = 4, id_hh = .e
- PASS SING2009: 6911 individually sampled respondents, svy_resptype = 4, id_hh = .e
- PASS SIM2011: 4125 individually sampled respondents, svy_resptype = 4, id_hh = .e
- PASS SIM2015: 6829 individually sampled respondents, svy_resptype = 4, id_hh = .e
- PASS SIM2020: 5323 individually sampled respondents, svy_resptype = 4, id_hh = .e
- PASS household-scope variables constant within households
- PASS every numeric variable carries its value labels (codes + missing tags)
- PASS every missing value of every numeric variable carries a tag (.a-.e); no plain system-missing
- PASS value-map range grammar recognises negative bounds on either side (-9--1, -3-9, 1-5, 0.5-7)
- PASS household-survey merge exceptions applied in the Stata source companions (1 cell(s))
- PASS Stata build identical to R build in every cell of every variable
- PASS all 8 Stata source companions identical to the R companions in every cell
