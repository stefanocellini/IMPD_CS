# -*- coding: utf-8 -*-
"""Corrections from the audit of the constructed source variables (11 Dec 2026; decisions s. 53).

A statement about what a constructed variable measures is tested on the whole variable (decisions s. 47.4).  The audit
did that for every source variable the producer built (two passes; findings F1 to F26) and this module holds what it
changed in the declarations: labels, universe statements, notes, two value-level recodes and one new variable.
The corrections that are data live where the other rows of their kind live:
  tags that say the wrong thing      surveys/<key>.py, MISSING_OVERRIDES (crosswalks/missing_overrides.csv)
  a class taken from the number      variables_fills.py (crosswalks/fills.csv)
  value labels                       valuesets.py
Every number in a note below was computed on the built file.  Imported after variables_universes and before
variables_fills, so that a fill takes the corrected universe of its source."""
from declare import V, M, U, W, find

S02, S03, S04, S09, S15 = "spva2002", "spvn2003", "las2004", "sing2009", "sim2015"


def _note(target, text, replace=False):
    r = find(target)
    r["notes"] = text if replace else (r["notes"] + " " + text).strip()


def _uni(target, text, surveys=(S02, S03)):
    for k in surveys:
        if find(target)[f"src_{k}"]:
            U(target, k, text)


# ---------------------------------------------------------------- income (F1, F2, F3, F4)
# F1: the highest class of the SPVA 2002 deposit (GEZINK2 code 8, labelled '2.000-2.250,-') holds 2,000 to 8,850 euro and the
# deposit has no code 9.  The code is not a class of the harmonized list, so it gets no value here and the class is taken
# from the amount (variables_fills.py): 8 below 2,250 euro, 9 from 2,250 euro.
M("hh_inc_cat", S02, "GEZINK2", 8, ".d", "the deposit's top class holds 2,000 to 8,850 euro, two classes of the harmonized list: the class is taken from the amount (fills.csv)")
_note("hh_inc_cat", "SPVA 2002: the highest class of the deposit (code 8, labelled 2.000-2.250) holds amounts from 2,000 to 8,850 euro and the deposit has no code 9. "
      "Its households are classed from the amount (hh_inc): 8 below 2,250 euro (701 persons), 9 from 2,250 euro (2,375 persons). "
      "The two households with the amount 9995 have no class (see hh_inc).")
_9995 = ("SPVA 2002: two heads of household have 9995 as labour income, as personal income and as household income. The deposit gives them no income class, "
         "and the questionnaire documents the codes 9997 and 9999 but not 9995 (the next highest amounts are 8,000 and 8,850). The value is kept as delivered: "
         "whether it is an amount, a ceiling or a code is not decided.")
_note("hh_inc", "Constructed by the producer (ISEO): the sum of the personal incomes (inc_tot) of all interviewed household members, children and other members included "
      "(equal to that sum in 3,452 of 3,550 households in SPVA 2002 and in 2,956 of 3,015 in SPVN 2003). It is not an amount the head reports. A member whose income is unknown adds nothing, "
      "and where a member gave an income class the mean of that class is in the sum (see inc_tot). Both surveys in euro. " + _9995, replace=True)
_note("inc_tot", "Constructed by the producer (ISEO): labour income plus benefit amount. Where a respondent gave an income class and no amount, the value is the mean of that class: "
      "1,083 of 5,017 values in SPVA 2002 and 223 of 4,030 in SPVN 2003. A person with neither paid work nor a benefit has no value ('not applicable'), not a zero. " + _9995)
_note("inc_lab", _9995)
_note("inc_hrwage", "Constructed by the producer (ISEO): labour income over the contract hours (exact for all 2,322 values in SPVA 2002, where two values rest on a labour income of 9995: see inc_lab).")
_uni("inc_tot", "Interviewed persons with paid work or a benefit")
U("inc_hrwage", S02, "Interviewed persons in the working labour force (12 hours or more a week) with a known labour income (SPVA 2002)")
U("inc_hrwage", S03, "Heads of household in the working labour force (SPVN 2003: computed for heads only)")

# ---------------------------------------------------------------- labour (F5, F23)
for _t in ("lab_lf", "lab_rel"):
    _uni(_t, "Interviewed persons aged 15 to 64")
for _t in ("lab_regunemp", "lab_notwork"):
    _uni(_t, "Interviewed persons in the labour force (lab_lf 1)")
_uni("lab_unemp_yrs", "Registered unemployed persons (lab_regunemp 1)")
_note("lab_unemp_yrs", "In years, to the month (0.083 is one month).")
# F23: code 0 is no industry (the producer's sector variable is empty for it)
M("lab_ind", S02, "BEDRIJF", 0, ".d", "code 0 is no division of the classification and the producer gives it no sector (21 persons)")
M("lab_prev_ind", S02, "BEDRIJFV", 0, ".d", "code 0 is no division of the classification and the producer gives it no sector (2 persons)")
_sbi = ("SPVA 2002 and SPVN 2003: the codes 3, 6, 7, 8 and 96 are not divisions of the SBI-93; the producer's sector variable places 3, 6, 7 and 8 in agriculture, fishing and mining, "
        "and what they stand for cannot be read from the deposit ({n}). ")
_note("lab_ind", _sbi.format(n="144 of 3,666 current jobs in SPVA 2002, 54 of 1,779 in SPVN 2003") + "Code 0 of SPVA 2002 (21 persons), for which the producer gives no sector, is 'no information'.")
_note("lab_prev_ind", _sbi.format(n="192 of 2,512 previous jobs in SPVA 2002") + "Code 0 of SPVA 2002 (2 persons) is 'no information'.")
_note("lab_frst_ind", _sbi.format(n="291 of 3,538 first jobs in SPVA 2002, 114 of 2,026 in SPVN 2003"))
_note("lab_earner_type", "123 of the 2,359 respondents who live with a partner have no value ('not applicable') for a reason the deposit does not state.")

# ---------------------------------------------------------------- education (F5, F7, F8, F9, F12, F15, F22, F25)
_NFT = "Interviewed persons not in a full-time day programme (edu_ft 0)"
for _t in ("edu_dipl_hi_det", "edu_dipl_hi_cat5", "edu_dipl_hi_cat", "edu_dipl_hi_lvl3", "edu_nl_dipl_hi"):
    _uni(_t, _NFT)
for _t in ("edu_nl_dipl_hi_cat", "edu_nl_dipl_lvl3"):
    _uni(_t, "Interviewed persons not in a full-time day programme (edu_ft 0), except those whose only diploma was obtained abroad")
_note("edu_nl_dipl_hi_cat", "A person whose only diploma was obtained abroad (edu_nl_dipl_hi 0) has no class ('not applicable'), as in edu_nl_dipl_lvl3. "
      "The SPVA 2002 deposit places these 1,268 persons in its class 'at most primary'; SPVN 2003 leaves its 1,935 empty.")
_uni("edu_dropout", "Interviewed persons aged 15 to 34 who attended education in the Netherlands")
_note("edu_dropout", "Constructed by the producer (ISEO): dropouts from Dutch secondary education among persons aged 15 to 34. It has no value for persons without education in the Netherlands. "
      "A person in a full-time day programme who cannot yet be classed is 'not applicable' (SPVA 2002: the unlabelled code 9 of the deposit, 1,184 persons; SPVN 2003: an empty cell).")
for _t in ("edu_fld_cat", "edu_fld_det"):
    _uni(_t, "Interviewed persons who hold a diploma (constructed by the producer: no field for a person without a diploma, and not every holder of a diploma has one)")
_uni("edu_cur_lvl", "Interviewed persons enrolled in education (edu_enr 1)")
_note("edu_cur_lvl", "The producer describes the SPVA 2002 variable as the current full-time day programme; it has a value for every enrolled person, also for those who are not in a full-time day programme "
      "(305 of 1,883 in SPVA 2002, 295 of 1,350 in SPVN 2003).")
find("edu_nl_dipl_hi")["valueset"] = "edu_nl_dipl"      # F12: codes -1 and 0 are 'no diploma at all' and 'only a diploma from abroad'
find("edu_abr_hi_det")["label_en"] = "Highest level of education attained abroad, detailed (survey-specific levels)"
find("edu_abr_hi_cat")["label_en"] = "Highest level of education attained abroad, 4 classes"
_att = ("The level attained, not a diploma (producer: 'hoogst gerealiseerde opleidingsniveau in het buitenland'): in SPVN 2003, 1,013 of the 1,147 persons at 'primary, 5 years or more' "
        "say they obtained no diploma abroad (edu_abr_dipl).")
_note("edu_abr_hi_det", _att); _note("edu_abr_hi_cat", _att)
find("edu_abr_dipl_lvl3")["notes"] = (find("edu_abr_dipl_lvl3")["notes"] + " 0 means schooled abroad without a diploma (62 respondents). Respondents without any diploma who did not study abroad (877), "
                                      "respondents without a diploma who now study in the Netherlands (144) and respondents with a diploma who are still studying (610), none of whom studied abroad, are 'not applicable'.").strip()
_note("edu_abr_yrs", "A zero is 'no information' where the respondent holds a diploma from abroad or attended a level above the lowest there, since it cannot be a number of years: "
      "50 of the 71 zeros in LAS 2004/05, 24 of 37 in SIM 2015, 2 of 27 in SPVN 2003. The other zeros are kept (less than a year of school).")

# ---------------------------------------------------------------- household and persons (F11, F13, F16, F17, F21, F24, F26)
U("dem_posfam", S03, "Interviewed persons (SPVN 2003: the position in the family is not recorded for roster-only members)")
_YR02 = "Household members born abroad (SPVA 2002: for members who were not interviewed as far as the head reported it)"
_YR03 = "Interviewed persons born abroad (SPVN 2003: not recorded for roster-only members)"
for _t in ("mig_yr_arr", "mig_dur_nl_src", "mig_age_arr_src"):
    U(_t, S02, _YR02); U(_t, S03, _YR03)
find("dem_mar_age")["label_en"] = "Age at marriage (SPVN 2003: or at the start of living together)"
U("dem_mar_age", S03, "Married and cohabiting heads of household (SPVN 2003)")
_note("dem_mar_age", "SPVN 2003: constructed by the producer as the year of marriage or of starting to live together minus the year of birth; 257 of the 1,966 values belong to heads who cohabit unmarried.")
find("lang_nl_rated_cmb")["label_en"] = "Spoken Dutch rated by the interviewer: the head, and the partner as rated in the head's interview"
U("lang_nl_rated_cmb", S03, "Heads of household and their interviewed partners (SPVN 2003)")
_note("lang_nl_rated_cmb", "Each person's own rating in one variable, not a rating of the couple: heads from their own interview (3,545), interviewed partners from the rating of the partner "
      "that the interviewer recorded in the head's interview (650). 577 interviewed partners have no rating, and the 820 other interviewed members are not rated ('not applicable').")
_note("hh_comp_cbs", "Code 1 carries the deposit's label 'Eenpersoonshuishouden' and holds 1,111 respondents, 698 of whom live in households of 2 to 5 persons (522 children living with parents or relatives, "
      "176 'other'). The data contradict the label: do not read code 1 as living alone (hh_size gives the number of persons).")
_note("trn_sup_who", "Constructed by the producer (ISEO) from the questions on whom the head supports, by a ranking and not as 'only' (the deposit's labels say 'only'). "
      "SPVA 2002: children first (class 3, 131 heads, 49 of whom also support parents or others), then a partner (class 2, 15 heads, 6 of whom also support parents or others), "
      "then parents alone (class 4, 504, exact), then other family or other persons (class 5, 864 heads, 206 of whom also support parents). "
      "SPVN 2003: a partner alone or with anyone else (class 2, 69 heads, 36 with others), children alone or with a partner (class 3), parents only, other persons only, other family only (classes 4 to 6, exact); "
      "271 heads who support more than one kind of person without a partner among them have no class and are 'no information'.")
_REL = ("Household members who answered the questions on cultural integration and religion: heads of household and other members (the questions marked +G in the questionnaire, blocks J and K)")
for _t in ("rel_den_cat", "rel_den_det"):
    U(_t, S02, _REL + ": 480 heads and 2,977 other interviewed members have no answer to any of them and are 'not applicable' (SPVA 2002)")
for _t in ("rel_raised_cat", "rel_raised_det"):
    U(_t, S02, _REL + " (SPVA 2002)")
# the two denomination variables carry a derive rule, so their entry prints one statement for all surveys: it named the
# interviewed persons of the household surveys.  No ';' and no opening 'All respondents': the statement is not read by the
# rule that generates missing overrides for the person samples.
for _t in ("rel_den_cat", "rel_den_det"):
    find(_t)["universe_en"] = ("SPVA 2002: heads of household and other household members who answered the questions on cultural integration and religion. SPVN 2003: heads of household. "
                               "LAS 2004/05: all respondents. SIM 2006, SING 2009, SIM 2011, SIM 2015 and SIM 2020: religious respondents")
find("svy_ncontact")["label_en"] = "Number of contact attempts"
find("svy_ncontact")["universe_en"] = "SIM 2015 respondents interviewed face to face (both fieldwork agencies, 3,266) and 391 web respondents with a recorded number"
_note("svy_proxy", "SPVN 2003: the deposit records it for the other household members only (mini questionnaire). The 3,547 heads of household, who answer the main questionnaire themselves, "
      "are coded 1, as the SPVA 2002 deposit codes its heads.")
_note("hh_size", "SPVA 2002: the producer lists the household size among its constructed variables. It equals the number of roster rows in 4,141 of 4,199 households; the roster has more rows in 30 households "
      "(106 rows) and fewer in 27 (53 rows): see svy_roster_flag.")

# F24: roster rows of the household surveys that may not be persons of the household.  Rule roster_flag (03_derive, R and Stata).
V("svy_roster_flag", "svy", "Roster row that may not be a person of the household", valueset="roster_flag",
  universe="All household members (roster) of SPVA 2002 and SPVN 2003", derive="roster_flag",
  notes="Derived. The rows of the two household surveys are those of the deposit's roster file and none is left out. 1: the row has no age, no sex and no country of birth (SPVA 2002: 39 rows in 12 households). "
        "2: the row is one of nine child rows without an age in one household, all nine with the same country of birth (SPVA 2002: 72 rows in 8 households, which hold 110 rows where the household sizes (hh_size) add up to 35 persons; "
        "the real children among the nine cannot be told from the others). 0: any other row. SPVN 2003 has no row of either kind. "
        "In the households with a flagged row the number of rows is not the number of persons: use hh_size.")
