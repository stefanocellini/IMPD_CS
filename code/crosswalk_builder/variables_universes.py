# -*- coding: utf-8 -*-
"""Universe texts established against the built file and the questionnaire routing (decisions.md section 41).

The universe of a variable is declared with the variable (V(universe=), A(u=), U()).  Where no universe was declared the
person samples received the default 'All respondents', and several declared universes named a wider group than the
questionnaire routes to the question.  The claim-by-claim pass of 1 Dec 2026 compared every universe that names
'All respondents', 'Respondents with a migration background', Muslim, religious or native Dutch respondents, women or men
with the records that carry 'not applicable' (.c) in the built file; the texts below replace the ones that did not hold.
Each line states what the questionnaire or the file shows.  R check 21 keeps the comparison running, with the accepted
exceptions in crosswalks/universe_exceptions.csv.
"""
from declare import U, M, find

S04, S06, S09, S11, S15, S20 = "las2004", "sim2006", "sing2009", "sim2011", "sim2015", "sim2020"

# ---- LAS 2004/05
for _t, _what in [("cul_theatre_n", "a play or dance performance"), ("cul_classical_n", "classical music or opera"), ("cul_cabaret_n", "cabaret"),
                  ("cul_pop_n", "pop, rock, blues, rai or jazz"), ("cul_dance_n", "a dance or house party"), ("cul_musical_n", "a musical"), ("cul_film_n", "a film")]:
    U(_t, S04, f"Respondents who attended {_what} in the past 12 months (LAS 2004/05)")
U("lab_hrs_tot", S04, "Respondents with paid work (LAS 2004/05)")
U("edu_nl_att_lvl3", S04, "Respondents who ever followed education in the Netherlands (LAS 2004/05)")
U("dem_prtnr_st", S04, "Respondents who are not a single person living alone (LAS 2004/05); the 413 single men and women (dem_posfam 0, 1) are .c")
for _t in ["soc_frnd_nl_freq", "soc_frnd_nl_help", "soc_frnd_nl_advice"]:
    U(_t, S04, "Respondents who have a (white) Dutch friend or acquaintance with whom they are in regular contact, natives included (LAS 2004/05)")
U("rel_veil", S04, "Muslim women (LAS 2004/05; noted by the interviewer)")
for _t in ["att_isl02", "rel_rule", "rel_veil_should", "att_isl10", "att_isl11"]:
    U(_t, S04, "Turkish and Moroccan Muslim respondents (LAS 2004/05)")
U("soc_sport_comp", S04, "Respondents who practised sport 12 times or more in the past 12 months (LAS 2004/05)")
# decisions s. 42
U("soc_frnd_org_freq", S04, "Respondents with a migration background, and native Dutch respondents who have contact with people with a migration background (LAS 2004/05; printed condition "
                            "'INDIEN ALLOCHTOON OF AUTOCHTOON MET CONTACT MET ALLOCHTONEN'): 301 of the 666 native Dutch respondents are not asked")
# a code that the data producer labels 'sysmis' in a construct says that the construct has no value, not that it does not apply
M("edu_nl_att_lvl3", S04, "MAXOPLNL", -7, ".d", "labelled 'sysmis' in the construct (172): no value, for an unstated reason")
M("edu_dipl_hi_cat", S06, "MAXDIP1", -7, ".d", "labelled 'sysmis' in the construct (29; 13 of them not enrolled in education): no value, for an unstated reason")

# ---- SIM 2006
U("lab_hrs_cat5", S06, "Respondents with paid work (SIM 2006)")
U("lab_eq_chance", S06, "Respondents with a migration background in the job-search part of the questionnaire: 1,752 of the 1,982 answers come from respondents without paid work (SIM 2006)")
U("att_viol", S06, "Respondents whose version of the questionnaire held the item (SIM 2006): the file codes 2,256 records 'niet in vragenlijst' (.c), about four in ten in every origin group - "
                    "all 1,417 respondents who were asked the older of the two neighbourhood-reason questions (BURT_OUD) and 839 others")
U("soc_sport_vol", S06, "Respondents who practise a sport (SIM 2006); the file codes 'niet van toepassing' (.c) for 1,601 respondents, 1,595 of them in the lowest class of soc_sport5")
# decisions s. 42: universes that named every respondent where the questionnaire or the file leaves a group out
for _t in ["lab_lf", "lab_lf3"]:
    U(_t, S06, "Respondents aged 15-64 (SIM 2006): the labour-force construct of the file (BB_NED) is 'niet van toepassing' for all 399 respondents aged 65 or over")
for _t in [f"lab_accept{i:02d}" for i in range(1, 8)]:
    U(_t, S06, "Respondents whose main activity is not retirement (SIM 2006): the 315 respondents who name 'gepensioneerd, heeft AOW' as their main activity (HFDACT) are not asked")

# ---- SING 2009
for _t in ["int_crs", "int_crs_st", "int_nlcrs", "int_nlcrs_det"]:
    U(_t, S09, "First-generation respondents, and 14 of the 381 second-generation respondents (SING 2009)")
U("hous_indep_yr", S09, "Respondents who have lived independently (SING 2009); the answer 'niet van toepassing' (1,170) is .c")

# ---- SIM 2011
U("lab_hrs_cat5", S11, "Respondents with paid work (SIM 2011)")
for _t in ["int_crs", "int_crs_st"]:
    U(_t, S11, "First-generation respondents (SIM 2011)")
for _t in ["nat_nl", "nat_orig"]:
    U(_t, S11, "Turkish, Moroccan and Surinamese respondents (SIM 2011; not asked to Antilleans/Arubans and natives)")
U("nat_nl_always", S11, "Turkish, Moroccan and Surinamese respondents with Dutch nationality (SIM 2011)")
U("trn_remit", S11, "Respondents with a migration background who are not a co-resident child (SIM 2011)")

# ---- SIM 2015
for _t in ["int_nlcrs", "int_nlcrs_det"]:
    U(_t, S15, "First-generation respondents, and 74 of the 1,555 second-generation respondents (SIM 2015)")
for _t in ["nat_nl", "nat_orig"]:
    U(_t, S15, "Respondents with a migration background except the Antillean/Aruban group (SIM 2015)")
    U(_t, S20, "Respondents with a migration background except the Antillean/Aruban group (SIM 2020)")
U("rel_pray", S15, "Muslim respondents (SIM 2015)")
for _t in ["trn_gov01", "trn_gov02"]:
    U(_t, S15, "Turkish, Moroccan, Somali and Polish respondents (SIM 2015)")
U("trn_doctor", S15, "Respondents with a migration background who visited the country of origin in the past twelve months (SIM 2015)")
for _t in ["att_viol01", "att_viol02"]:
    U(_t, S15, "All respondents according to the questionnaire (SIM 2015); the source codes 3,392 records 'blanc' (question not presented; .c), about half in each interview mode and "
               "origin group, which reads as a split of the sample that the documentation does not mention - the file Statistics Netherlands holds for remote access shows the same "
               "empty cells and no variable for a split, a version or a mode that explains them (checked 2 Dec 2026)")
U("edu_abr_dipl_lvl3", S15, "Respondents who studied abroad (SIM 2015)")
U("edu_nl", S15, "All respondents except those who followed education outside the Netherlands only (SIM 2015)")
U("dem_livsit", S15, "Respondents not living alone (SIM 2015)")
U("hous_sat", S15, "Respondents who are not a co-resident child (SIM 2015)")
U("trn_remit", S15, "Respondents with a migration background who are not a co-resident child (SIM 2015)")
U("lang_prob_eng", S15, "Respondents with a migration background except those who named English as their language of origin (SIM 2015); 616 respondents with a migration background are .c")
for _k, _nm in [(S15, "SIM 2015"), (S20, "SIM 2020")]:
    U("soc_cont_bal", _k, f"Respondents with a migration background who spend leisure time with native Dutch often or sometimes ({_nm})")

# ---- SIM 2020
U("pol_vote_orig", S20, "Respondents with a migration background except the Antillean/Aruban group, who are asked about the Antillean islands instead (pol_vote_carib) (SIM 2020)")
U("att_isl02", S20, "Muslim respondents (SIM 2020)")
U("rel_pray", S20, "Muslim and Christian respondents (SIM 2020)")
for _t in ["soc_sh_col01", "soc_sh_col02", "soc_sh_col03"]:
    U(_t, S20, "Respondents with paid work who meet the script condition 'Q500,1 & Q510,1 \\ (Q500,1 & Q525,2,3)': 2,988 of the 3,261 employed respondents (SIM 2020)")
for _t in ["soc_sh_edu01", "soc_sh_edu02", "soc_sh_edu03"]:
    U(_t, S20, "Respondents in education (SIM 2020)")

# ---- nat_cit: the derive rule keeps the generic text, so the whole sentence is given here
find("nat_cit")["universe_en"] = ("All interviewed persons aged 12+ (main and mini questionnaire) (SPVA 2002, SPVN 2003); Turkish, Moroccan and Surinamese respondents "
                                  "(SIM 2006, SIM 2011); Respondents with a migration background except the Antillean/Aruban group (SIM 2015, SIM 2020)")

# ---- decisions s. 42: SIM 2015
for _t in [f"soc_grp{i:02d}" for i in range(1, 7)]:
    U(_t, S15, "All respondents except native Dutch respondents who never have contact with friends, acquaintances or neighbours with a migration background (SIM 2015; "
               "printed condition 'Niet stellen indien: (Q9001=7 AND Q766=5 AND Q765=5)'): 176 of the 1,046 native Dutch respondents are not asked")

# ---- decisions s. 42: notes on cells that the file holds as not asked in a question put to everyone (.d)
find("iden_scale")["notes"] += (" SIM 2006: 127 respondents with a migration background are .d - the question was not put to them. All of them say that they do not speak "
                                "a language of the country of origin (ETNIGESP 'Nee') and were asked the older of the two neighbourhood-reason questions (BURT_OUD); the 345 "
                                "respondents with the same answer who were asked the newer one (BURT_NEW) all have a value or a don't know, so an early version of the interview "
                                "script skipped the question for this group.")
find("hous_nbhd_reason")["notes"] += (" SIM 2006: the file holds the question in two versions (BURT_OUD with nine answers, 1,417 respondents; BURT_NEW with ten, 3,793 "
                                      "respondents); the 40 respondents with neither are .d.")
find("dem_prtnr_gen")["notes"] += (" SIM 2006: GENPART holds 'weet niet' (-3) for 1,658 respondents with a migration background; 1,656 of them have no partner and are .c, "
                                   "the two with a partner whose country of birth is not known are .a (crosswalks/missing_overrides.csv).")
