# -*- coding: utf-8 -*-
"""Fill rule (decisions.md section 48): where a survey delivers a finer measure of a construct and not the coarser
harmonized variable, the finer one gives the coarser one.

Conditions: the same construct; an exact mapping (a value that cannot be placed stays without a value: .d); one
direction, finer to coarser; the derived cells are documented as derived (availability 'derived' in the codebook, the
rule in the variable's note).  The rows are data (crosswalks/fills.csv) and are applied by both engines after every
other step of 03_derive, on final values and missing tags.

Where the finer measure is a source variable of the same survey, the coarser variable is declared as a second feed of
that source with a value map (A(..., pairs=) / MM()) and needs no row here: lab_occ_lvl and lab_prev_lvl (SIM 2011,
first digit of the SBC 2010 code), hlth_spec12m (SIM 2015, from the question on the last contact).
"""
from declare import F, U, UNIVERSES, find, SURVEY_KEYS

S02, S03, S04, S06, S09, S11, S15, S20 = "spva2002", "spvn2003", "las2004", "sim2006", "sing2009", "sim2011", "sim2015", "sim2020"

# ---- labour-force position in three classes.  ISEO delivers it in two variables (BB: in the labour force, CCS-91
#      definition, 12 hours a week or more; NWP: not working, within the labour force), the SCP in one (BB_NED).
F("lab_lf3", [S02, S03], "lab_lf", [(1, 0, 1), (1, 1, 2), (0, "", 3)], cond="lab_notwork",
  note="SPVA 2002, SPVN 2003: derived by IMPD-CS from the two variables in which ISEO delivers the same position under the same national definition (CCS-91, 12 hours a week or more): in the labour force (lab_lf 1) and working (lab_notwork 0) = 1; in the labour force and not working (lab_notwork 1) = 2; not in the labour force (lab_lf 0) = 3 (fill rule, decisions s. 48).")
F("lab_notwork", [S04, S06, S09, S11], "lab_lf3", [(1, 0), (2, 1), (3, ".c")],
  note="LAS 2004/05, SIM 2006, SING 2009, SIM 2011: derived by IMPD-CS from lab_lf3 (employed = 0, unemployed = 1; not in the labour force = .c, as in the ISEO variable, which is defined within the labour force; fill rule, decisions s. 48).")

# ---- position in the household in three classes (SING 2009 question).  SIM 2006 asks four classes, the household
#      surveys record the relation to the head for every member; in SING 2009 persons living alone are not asked.
F("dem_hhpos3", [S06], "dem_hhpos4", [("1-2", 1), (3, 2), (4, 3)])
F("dem_hhpos3", [S02, S03], "dem_poshh", [("0-1", 1), (2, 2), ("3-8", 3)])
F("dem_hhpos3", [S09], "hh_size", [(1, 1)], mode="gaps",
  note="Persons living alone are not asked the SING 2009 question and are head by definition: derived by IMPD-CS from hh_size (899 respondents, .c up to v0.5.11). SIM 2006: derived from dem_hhpos4 (head, partner of the head = 1; lives with parents = 2; other = 3). SPVA 2002, SPVN 2003: derived from dem_poshh, for every member of the household (male or female head or partner = 1; child = 2; sibling, parent or parent-in-law, grandparent, other relative, friend, other = 3). Fill rule, decisions s. 48.")

# ---- partner born abroad (1) or in the Netherlands (2), the rule of GENPART.  SIM 2011 has no GENPART; LAS 2004/05
#      and SIM 2006 leave the partners of native Dutch respondents unclassed, SING 2009 classes
#      them.  'Other country (unspecified)' is a country other than the Netherlands, so every known
#      country of birth is placed.
_GEN = [(6030, 2), ("*", 1)]
F("dem_prtnr_gen", [S11], "dem_prtnr_brthcntry", _GEN)
F("dem_prtnr_gen", [S04, S06], "dem_prtnr_brthcntry", _GEN, mode="gaps",
  note="LAS 2004/05, SIM 2006: the partners of native Dutch respondents, whom GENPART leaves unclassed, are classed by IMPD-CS from the partner's country of birth (dem_prtnr_brthcntry: the Netherlands = 2, any other country = 1; LAS 2004/05 469 partners, SIM 2006 735; .c up to v0.5.11). SIM 2011 has no GENPART: all 2,208 partners with a known country of birth are classed by the same rule. Fill rule, decisions s. 48.")


# ================================================================== computed variables (decisions s. 49)
# Three quantities are computed by the engines from harmonized variables (named derive rules, 03_derive): mig_dur_nl
# (rule dur_yr: year of interview minus year of arrival), mig_age_arr (rule age_arr: age minus mig_dur_nl) and hlth_bmi
# (rule bmi: weight / height squared).  Their universes are those of the inputs.
def _universe_like(target, source, also=None):
    for k in SURVEY_KEYS:
        if find(source)[f"src_{k}"] and (also is None or find(also)[f"src_{k}"]):
            U(target, k, UNIVERSES.get((source, k)) or find(source)["universe_en"])
_universe_like("mig_dur_nl", "mig_yr_arr")
_universe_like("hlth_bmi", "hlth_height_cm")
_universe_like("mig_age_arr", "mig_yr_arr", also="dem_age")      # rule age_arr (s. 50): age minus years of residence; LAS 2004/05 keeps the delivered MIGROUD

# ---- body-mass classes for adults (SING 2009 delivers them) from the computed index, WHO cut points: below 18.5,
#      18.5 to below 25, 25 to below 30, 30 or more.  The rows are tried in order, so each limit belongs to the higher
#      class.  The classes need 'aged 18 or older': SIM 2020 separates the under-18s (dem_age_u18); in SIM 2011 the
#      class 15-19 (dem_age_cat5y 1) and in SIM 2015 the class 15-24 (dem_age_cat 1) cannot be divided at 18 and get no
#      class (.d).  The age class is the row's first variable so that an under-18 is .c whatever the height and weight.
_BMI = [("30-100", 4), ("25-30", 3), ("18.5-25", 2), ("10-18.5", 1)]
F("hlth_bmi_cat", [S11], "dem_age_cat5y", [("2-12", b, c) for b, c in _BMI], cond="hlth_bmi", u="Respondents aged 20 or older (SIM 2011): the class 15-19 cannot be divided at 18")
F("hlth_bmi_cat", [S15], "dem_age_cat", [("2-7", b, c) for b, c in _BMI], cond="hlth_bmi", u="Respondents aged 25 or older (SIM 2015): the class 15-24 cannot be divided at 18")
F("hlth_bmi_cat", [S20], "dem_age_u18", [(1, "", ".c")] + [(0, b, c) for b, c in _BMI], cond="hlth_bmi", u="Respondents aged 18 or older (SIM 2020)",
  note="SIM 2011, SIM 2015, SIM 2020: derived by IMPD-CS from hlth_bmi with the WHO cut points for adults (below 18.5 underweight; 18.5 to below 25 healthy weight; 25 to below 30 overweight; 30 or more obese). The classes are for adults and the deposits give age in classes: SIM 2020 separates the respondents younger than 18 (dem_age_u18; .c, as in SING 2009); in SIM 2011 the class 15-19 and in SIM 2015 the class 15-24 cannot be divided at 18, so those respondents have no class (SIM 2011 498, SIM 2015 1,411: .d, or the missing status of hlth_bmi where the index itself is missing) and hlth_bmi is the variable to use for them. Fill rule, decisions s. 48 and 49.")

# ---- SIM 2006 transfers: the band card was shown only to respondents who named no amount.  The band of the others
#      follows from the amount.  The card prints the limits 500, 750, 1000, 5000, 10,000 and 20,000 on two bands each;
#      its first band, 'less than 250 euro', puts 250 in the second band, so every band is read as including its lower
#      limit (rows tried from the top band down); the last band is 'more than 50,000 euro', so 50,000 is in band 8.
_BAND = [("50000.01-999999999", 9), ("20000-50000", 8), ("10000-20000", 7), ("5000-10000", 6), ("1000-5000", 5), ("750-1000", 4), ("500-750", 3), ("250-500", 2), ("0-250", 1)]
for _band, _amt, _n, _nlim, _nself in [("trn_remit_band", "trn_remit_amt", "720", "134", "57"), ("trn_dowry_paid_band", "trn_dowry_paid_amt", "36", "7", "2"),
                                       ("trn_recv_band", "trn_recv_amt", "145", "31", "17"), ("trn_inherit_band", "trn_inherit_amt", "5", "none", "none")]:
    F(_band, [S06], _amt, _BAND, mode="gaps",
      note=f"The band card was shown only to respondents who named no amount ({_nself} chose a band themselves). For the {_n} who named an amount ({_amt}) the band is derived by IMPD-CS from the amount. The card prints the limits 500, 750, 1000, 5000, 10,000 and 20,000 on two bands each; an amount equal to such a limit is placed in the higher band, as the card's first band ('less than 250 euro') does with 250 ({_nlim} of the {_n} amounts are on such a limit). Fill rule, decisions s. 48 and 49.")


# ================================================================== generation by one rule (decisions s. 51 and 52)
# The six person samples deliver a generation with first generation = born abroad.  ISEO puts persons who arrived before
# age 6 in the second generation (SPVA 2002, SPVN 2003), by a limit that falls two years apart in the two surveys; that
# classification is kept as dem_gen_src.  dem_gen applies the rule of the six to the two household surveys from the
# country of birth, which they record for every household member: born abroad = 1, born in the Netherlands = 2, and 0
# for the household members whom ISEO classes as a native Dutch partner or third generation (dem_eth 90), so that 0
# names the same kind of person as in the six.
F("dem_gen", [S02, S03], "dem_brthcntry", [(6030, 90, 0), (6030, "", 2), ("*", "", 1)], cond="dem_eth",
  note="SPVA 2002, SPVN 2003: derived by IMPD-CS from the country of birth, which these surveys record for every household member (dem_brthcntry): born abroad = 1, born in the Netherlands = 2; the 243 SPVA 2002 household members whom ISEO classes as a native Dutch partner or third generation (dem_eth 90) = 0. Up to v0.5.11 the variable held the ISEO generation for these two surveys (now dem_gen_src), which puts persons who arrived before age 6 in the second generation: 717 persons in SPVA 2002 and 417 in SPVN 2003 are first generation here and second generation there. SPVN 2003: the 1,567 persons born abroad who have no ISEO generation are first generation here.")
# The partner's generation follows the same rule in every survey: born abroad = 1, born in the Netherlands = 2 (native
# Dutch partners included, as GENPART has it).  Up to v0.5.11 the two household surveys copied the partner's ISEO
# generation through the roster link.
F("dem_prtnr_gen", [S02, S03], "dem_prtnr_brthcntry", _GEN,
  note="SPVA 2002, SPVN 2003: derived by IMPD-CS from the partner's country of birth (dem_prtnr_brthcntry) by the same rule. Up to v0.5.11 these two surveys held the linked partner's ISEO generation, in which a partner born abroad who arrived before age 6 is second generation: 195 values in SPVA 2002 and 13 in SPVN 2003 change from 2 to 1, and the 140 and 20 respondents who report the country of birth of a partner without a linked record now have a value.")


# ---- audit corrections (decisions s. 53)
# F1: SPVA 2002 household income class.  The deposit's top class (code 8) holds 2,000 to 8,850 euro and gets no value in
#     the value map (variables_audit.py); the class comes from the amount.  The rows are tried in order, so 2,250 belongs
#     to class 9.  The upper bound leaves out the amount 9995, whose meaning is not decided (see the note of hh_inc).
F("hh_inc_cat", [S02], "hh_inc", [("2250-9994", 9), ("2000-2250", 8)], mode="gaps")
# svy_proxy, SPVN 2003: the deposit records who answered for the other household members only; heads of household answer the
#     main questionnaire themselves and are coded 1, as the SPVA 2002 deposit codes its heads.
F("svy_proxy", [S03], "svy_resptype", [(1, 1)], mode="gaps",
  u="All interviewed persons (SPVN 2003: recorded in the deposit for the other household members, heads of household coded 1)")


# ================================================================ the 27 fills of the survey of cases (decisions s. 55)
# Every mapping is exact: the class limits are those of the value set, a category mapping is the one observed in the
# surveys that deliver both variables (or follows from the labels where no survey has both).  The rows are tried in
# order, so a limit belongs to the class listed first.  A value no row places is .d.
def _label(t):
    r = find(t); r["label_en"] = r["label_en"].replace(" (SING 2009 public file)", "").replace(" (SING 2009)", "")

# ---- number to class
_AGE5 = [("70-130", 12), ("65-69", 11), ("60-64", 10), ("55-59", 9), ("50-54", 8), ("45-49", 7), ("40-44", 6), ("35-39", 5), ("30-34", 4), ("25-29", 3), ("20-24", 2), ("15-19", 1)]
F("dem_age_cat5y", [S02, S03], "dem_age", _AGE5 + [("0-14", ".c")], u="Household members aged 15 or older")
F("dem_age_cat5y", [S06], "dem_age", _AGE5, note="SPVA 2002, SPVN 2003, SIM 2006: classed from the age in years (dem_age); household members under 15 are 'not applicable'.")
F("dem_prtnr_age_cat5y", [S02, S03, S06], "dem_prtnr_age", _AGE5, note="SPVA 2002, SPVN 2003, SIM 2006: classed from the partner's age in years (dem_prtnr_age).")
_AGE7 = [("75-130", 7), ("65-74", 6), ("55-64", 5), ("45-54", 4), ("35-44", 3), ("25-34", 2), ("15-24", 1)]
F("dem_prtnr_age_cat", [S06], "dem_prtnr_age", _AGE7)
F("dem_prtnr_age_cat", [S11], "dem_prtnr_age_cat5y", [(12, 8), (11, 6), ("9-10", 5), ("7-8", 4), ("5-6", 3), ("3-4", 2), ("1-2", 1)])
find("dem_prtnr_age_cat")["notes"] += " SIM 2006: classed from the partner's age in years. SIM 2011: from the five-year classes (70 or older undivided, code 8)."
_AGE3 = [("45-130", 3), ("25-44", 2), ("15-24", 1)]
F("dem_prtnr_age_cat3", [S06], "dem_prtnr_age", _AGE3)
F("dem_prtnr_age_cat3", [S04, S11], "dem_prtnr_age_cat5y", [("7-12", 3), ("3-6", 2), ("1-2", 1)])
F("dem_prtnr_age_cat3", [S15], "dem_prtnr_age_cat", [("4-7", 3), ("2-3", 2), (1, 1)])
find("dem_prtnr_age_cat3")["notes"] += " SIM 2006: classed from the partner's age in years. LAS 2004/05, SIM 2011, SIM 2015: from the finer classes the deposit delivers."
# SPVA 2002 is not filled for the 137 heads who report the age of a partner without a record of his or her own: in the two
# household surveys these variables are the partner's own record (relationship layer), and the head's report stays in dem_prtnr_age.
F("lab_hrs_cat5", [S02, S03, S04, S15, S20], "lab_hrs", [("35-200", 4), ("20-35", 3), ("12-20", 2), ("0.01-12", 1), (0, 0)],
  note="SPVA 2002, SPVN 2003, LAS 2004/05, SIM 2015, SIM 2020: classed from the weekly hours in lab_hrs, with the limits SING 2009 uses: 35 belongs to '35 hours or more', 20 to '20-34', 12 to '12-19'. Zero hours are class 0, which the SCP construct defines and leaves empty (26, 12, 29, 122 and 68 persons). What the hours are differs by survey: contractual hours of employees in SING 2009 and SIM 2015; the hours of everyone with paid work, the self-employed included, in SIM 2006 and SIM 2011; in SPVA 2002, SPVN 2003 and LAS 2004/05 contractual hours with values for the self-employed and freelancers as well (see lab_hrs); SIM 2020 contractual hours of respondents with paid work.")
_YR5 = [("2001-2100", 5), ("1991-2000", 4), ("1971-1990", 3), ("1951-1970", 2), ("1930-1950", 1)]
F("mig_yr_arr_cat5", [S02, S03, S04, S06, S11, S15, S20], "mig_yr_arr", _YR5, note="SING 2009 puts the question only to first-generation respondents who lived in another country before coming to the Netherlands (1,405 values); the years of residence of all 5,539 first-generation respondents of SING 2009 are in mig_dur_nl_cat4. All other surveys: classed from the year of arrival (mig_yr_arr) of every person who has one; a year before 1930 is 'no information'.")
F("dem_mar_yr_cat", [S02, S03, S04, S06, S11], "dem_mar_yr", [("2001-2100", 7), ("1991-2000", 6), ("1981-1990", 5), ("1971-1980", 4), ("1961-1970", 3), ("1951-1960", 2), ("1930-1950", 1)],
  note="SING 2009: the question is that of SIM 2006 (the script fills in marrying or starting to live together); 458 of the 3,903 values belong to respondents who live together unmarried. SPVA 2002, SPVN 2003, LAS 2004/05, SIM 2006, SIM 2011: classed from dem_mar_yr, which is the year of marriage in SPVA 2002 and the year of marriage or of starting to live together in the others (see its note). The classes are those of SING 2009, whose last class the deposit labels 2001-2009; it is open here, so that the 93 years 2010 and 2011 of SIM 2011 are in it.")
F("mig_yr_arr_prtnr_cat", [S02, S03, S06, S11], "mig_yr_arr_prtnr", _YR5,
  note="SPVA 2002, SPVN 2003, SIM 2006, SIM 2011: classed from the year the partner arrived (mig_yr_arr_prtnr). Class 6, 'at the same time as the respondent', is an answer of SING 2009 only.")
F("mig_yr_dep_cat", [S03], "mig_yr_dep", _YR5, note="SPVN 2003: classed from the year of departure (mig_yr_dep).")
F("nat_perm_yr_cat", [S03], "nat_perm_yr", [("2004-2009", 5), ("1998-2003", 4), ("1992-1997", 3), ("1986-1991", 2), ("1980-1985", 1)],
  note="SPVN 2003: classed from the year (nat_perm_yr). The classes are those of SING 2009 and start in 1980: an earlier year is 'no information' here.")
F("mig_dur_nl_cat4", [S02, S03, S04, S06, S11, S15, S20], "mig_dur_nl", [("15-200", 4), ("10-14", 3), ("5-9", 2), ("0-4", 1)],
  note="All surveys but SING 2009: classed from the years of residence (mig_dur_nl), which follow the definition SING 2009 gives for its classes.")
F("inc_lab_band", [S02, S03], "inc_lab", [("3500.01-9994", 14), ("3250-3500", 13), ("3000-3250", 12), ("2750-3000", 11), ("2500-2750", 10), ("2250-2500", 9), ("2000-2250", 8), ("1750-2000", 7),
                                          ("1500-1750", 6), ("1250-1500", 5), ("1000-1250", 4), ("750-1000", 3), ("500-750", 2), ("0-500", 1)])
find("inc_lab_band")["notes"] = ("SPVA 2002, SPVN 2003: classed from the amount (inc_lab). The bands print each limit twice: an amount on a limit goes to the higher band, and 3,500 itself to '3250-3500' "
                                 "('more than 3500' starts above it). The amount 9995 of SPVA 2002 is not classed (see inc_lab). The bands hold nominal euro of 2002, 2003 and 2009.")
for _t in ("dem_prtnr_age_cat3", "mig_yr_arr_cat5", "dem_mar_yr_cat", "mig_yr_arr_prtnr_cat", "mig_yr_dep_cat", "nat_perm_yr_cat", "mig_dur_nl_cat4", "inc_lab_band"):
    _label(_t)

# ---- category to the coarser category
F("edu_abr", [S02, S04, S11], "edu_cntry", [(0, 0), (1, 1), (2, 1), (3, 0)], note="SPVA 2002, LAS 2004/05, SIM 2011: from the country where education was followed (edu_cntry): origin country, alone or with the Netherlands, is yes.")
F("edu_nl", [S04, S11], "edu_cntry", [(0, 0), (1, 0), (2, 1), (3, 1)], note="LAS 2004/05, SIM 2011: from the country where education was followed (edu_cntry): the Netherlands, alone or with the origin country, is yes.")
_NOTFT = "SIM 2011: from the highest diploma so far (edu_dipl_all_det) of respondents who are not in education (edu_part 0); respondents in education are 'not applicable'."
F("edu_dipl_hi_lvl3", [S11], "edu_dipl_all_det", [(0, 0, 0), ("1-3", 0, 1), ("4-5", 0, 2), ("6-7", 0, 3), ("*", 1, ".c")], cond="edu_part", u="Respondents not enrolled in education (SIM 2011)", note=_NOTFT)
F("edu_dipl_hi_cat5", [S11], "edu_dipl_all_det", [(0, 0, 0), (1, 0, 1), ("2-3", 0, 2), ("4-5", 0, 3), ("6-7", 0, 4), ("*", 1, ".c")], cond="edu_part", u="Respondents not enrolled in education (SIM 2011)", note=_NOTFT)
F("nat_nl", [S02, S03], "nat_cit", [(1, 1), (2, 1), (3, 0)], note="SPVA 2002, SPVN 2003: from the nationality (nat_cit): Dutch only and dual are yes, non-Dutch only is no; 'other / unspecified' is 'no information'.")
# (the universes are given here: the one statement of rel_den_cat names every survey, and a text that names a person
#  sample must not enter the universe of rel_any, which the rule for generated missing overrides reads per survey)
F("rel_any", [S02, S03], "rel_den_cat", [(0, 0), ("1-4", 1)], u={S02: UNIVERSES[("rel_den_cat", S02)], S03: "Heads of household (main questionnaire)"}, note="SPVA 2002, SPVN 2003: from the denomination (rel_den_cat): 'none' is no.")
F("edu_cur_lvl_cat", [S04], "edu_cur_lvl", [(1, 1), ("2-3", 2), ("4-5", 3), ("6-7", 4)], note="LAS 2004/05: from the level of the current education (edu_cur_lvl), by the mapping of SPVA 2002 and SPVN 2003.")
_PST = "LAS 2004/05, SIM 2006, SING 2009: from the partner status (dem_prtnr_st)"
F("dem_prtnr_cores", [S04, S06, S09], "dem_prtnr_st", [(0, ".c"), (1, 1), (3, 1), (2, 0), (4, 0)], note=_PST + ": married with the partner in the household and cohabiting are yes, a partner outside the household is no, no partner is 'not applicable'.")
F("dem_has_prtnr", [S04, S06, S09], "dem_prtnr_st", [(0, 0), ("1-4", 1)], note=_PST + ": every status but 'single' is yes.")
F("dem_prtnr_mar", [S02, S04, S06, S09], "dem_prtnr_st", [(0, ".c"), ("1-2", 1), ("3-4", 0)],
  note="SPVA 2002, LAS 2004/05, SIM 2006, SING 2009: from the partner status (dem_prtnr_st): married, with the partner in or outside the household, is yes; cohabiting or a partner living elsewhere is no; no partner is 'not applicable'.")

# ---- a count gives the yes/no
F("hh_oth_pers", [S02, S03, S06, S09], "hh_noth", [(0, 0), ("1-99", 1)], note="SPVA 2002, SPVN 2003, SIM 2006, SING 2009: yes where the number of other persons in the household (hh_noth) is above zero.")
F("lab_unemp_ever", [S02, S03], "lab_nunemp", [(0, 0), ("1-99", 1)], note="SPVA 2002, SPVN 2003: yes where the number of times unemployed (lab_nunemp) is above zero. These two surveys ask about unemployment in the Netherlands; the question of SIM 2006, SING 2009 and SIM 2011 names no place.")
F("lab_sup", [S02, S03], "lab_nsup", [(0, 0), ("1-99999", 1)], note="SPVA 2002, SPVN 2003: yes where the number of persons supervised (lab_nsup) is above zero.")
F("dem_has_chd", [S02, S03], "dem_nchd", [(0, 0), ("1-99", 1)])
find("dem_has_chd")["notes"] = ("SPVA 2002, SPVN 2003: yes where the number of children (dem_nchd) is above zero. SIM 2006, SING 2009: the deposit has no yes/no question and records the number of children "
                                "only for respondents with children, so yes follows from a recorded number and no from 'not applicable' (rule chd_from_n).")
find("dem_has_chd")["derive"] = "chd_from_n"
for _k in (S06, S09):
    U("dem_has_chd", _k, "All respondents")
F("ret_wishposs", [S06, S09, S11], "ret_wish", [(1, 1, 1), (1, "", 2), (2, "", 3), (3, "", 4)], cond="ret_poss",
  note="SIM 2006, SING 2009, SIM 2011: from the two questions (ret_wish, ret_poss), by the rule the construct follows in SPVA 2002 and SPVN 2003 without exception.")

# ---- F29 (decisions s. 58): the classes carry the year of arrival of everybody who gave one
for _t, _what in (("mig_yr_arr_cat5", "classed years"), ("mig_dur_nl_cat4", "classed durations")):
    find(_t)["notes"] += (f" SIM 2015: 70 of the {_what} belong to respondents whom the population register classes as second generation (dem_gen 2) and who answered the "
                          "question on the year of arrival; the 50 first-generation respondents who were not asked have no class (.c).")

# ---- edu_nl filled from edu_cntry (decisions s. 60): what the DANS file shows about the fill.
find("edu_nl")["notes"] += (" LAS 2004/05: edu_cntry counts a course that is being followed now. 172 respondents whom it places in Dutch education (125 at code 2, "
                            "47 at code 3) have no highest education attended in the Netherlands in the file (edu_nl_att_hi is .d), and 168 of them follow a course: "
                            "for them edu_nl 1 means the current course.")
