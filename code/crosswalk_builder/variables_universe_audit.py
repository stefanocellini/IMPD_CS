"""Universe statements corrected in the audit of every statement against the data (decisions s. 59).

Every Universe statement of the main file was held against the data of v0.6.1: the persons who have an answer (any status
but 'not applicable' and 'not in this person's questionnaire') against the group the statement names
(universe_groups.py).  The statements below named a group the data do not show.  Nothing here changes a cell: the
texts, and the declared groups of statements whose wording the phrase table cannot read.
"""
from declare import U, find
from universe_groups import G

_S = dict(spva2002="SPVA 2002", spvn2003="SPVN 2003", las2004="LAS 2004/05", sim2006="SIM 2006", sing2009="SING 2009", sim2011="SIM 2011",
          sim2015="SIM 2015", sim2020="SIM 2020")


def _u(survey, text, targets):
    for t in targets.split():
        find(t)                                       # the target exists
        U(t, survey, f"{text} ({_S[survey]})")


# ---- household surveys ------------------------------------------------------------------------------------------------
# SPVA 2002 and SPVN 2003 print their routing as jumps at the answers of earlier questions ('ga door met vraag 109'), not
# as a condition at the question, and the source files leave the cell of a person who was routed past empty.  The
# statements named everybody who received the questionnaire; for the questions below more than a tenth of them have an
# empty cell (.c).  Three wordings replace them:
#   routed    'whom the questionnaire routes to this question': the persons with an answer lie inside the group named,
#             how many of the group they are is in the codebook line under the statement;
#   heads     the question is in the main questionnaire only (the other interviewed members are .e);
#   a group   where the persons with an answer are exactly, or all but a handful, a standard group.
_ROUTED = ": an empty cell of the source file is read as routed past"
_ROUTED_I = "Interviewed persons aged 12+ whom the questionnaire routes to this question (main and mini questionnaire)" + _ROUTED
_ROUTED_H = "Heads of household whom the questionnaire routes to this question (main questionnaire)" + _ROUTED
_HEADS = "Heads of household (main questionnaire)"
_u("spva2002", _HEADS, "mig_reason edu_nl hlth_gp2m att_chd_frnd_orig att_chd_prtnr_orig hlth_self")
_u("spvn2003", _HEADS, "soc_mem soc_mem01 soc_mem02 soc_mem04 soc_mem06 soc_mem08 soc_mem09 soc_mem10 att_nl01 att_nl03 att_nl04 att_nl08 iden_sub")
_u("spva2002", _ROUTED_H, """svy_prtnr_avail dem_nchd_home nat_perm_cat nat_perm_det lang_nl_prtnr lang_nl_chd lang_nl_rated_prtnr edu_nl_att_dipl lab_frst_yr lab_frst_occ
    lab_frst_lvl lab_frst_ind lab_frst_ind_cat lab_tenure lab_prev_st lab_lvl_vs_prev lab_chg_reason lab_nsup lab_prev_occ lab_prev_lvl lab_prev_ind lab_prev_ind_cat
    lab_noseek_reason fam_chd_sex fam_chd_byr fam_chd_res fam_chd_seen fam_chd_cont fam_chd_help_fr fam_chd_adv_fr fam_chd_help_to fam_chd_adv_to fam_par_which fam_par_byr
    fam_par_res fam_par_seen fam_par_cont fam_par_help_fr fam_par_adv_fr fam_par_help_to fam_par_adv_to ret_noreason dem_has_chd dem_prtnr_mar lab_sup dem_mar_yr_cat""")
_u("spva2002", _ROUTED_I, """int_crs edu_abr_yrs edu_cur_lvl_cat edu_cur_fld_cat edu_cur_fld_det edu_cur_yr edu_nl_att_hi edu_nl_att_fld_cat edu_nl_att_fld_det lab_exp
    lab_ind_cat lab_found lab_train lab_prom_want lab_prom_chance lab_oth_consider lab_oth_applied lab_perm lab_se_ind lab_se_yr lab_se_nemp lab_nowork_yrs lab_left_how
    lab_reg lab_reg_visit lab_want lab_srch01 lab_srch02 lab_srch03 lab_srch04 lab_srch05 lab_srch06 lab_srch08 lab_avail2w lab_avail3m lab_cmb_study lab_cmb_care
    lab_red_chd lab_red_sick lab_red_edu lab_plan_edu lab_plan_care inc_lab inc_ben_amt inc_ben_yrs soc_mem_ethsh
    soc_assoc_focus lab_unemp_ever inc_lab_band""")
_u("spvn2003", _ROUTED_H, """svy_lang_q dem_prtnr_lat dem_mar_yr dem_prtnr_res dem_prtnr_reun dem_nchd_home dem_chd_reun mig_tr_cntry1 mig_tr_cntry2 mig_tr_cntry3
    mig_tr_cntry4 int_crs_best int_crs_worst int_roc int_labchance edu_cur_yr lab_found lab_dism_reason lab_srch01 lab_srch02 lab_srch03 lab_srch04 lab_srch05 lab_srch06
    lab_srch08 lab_srch07 trn_sup_prtnr trn_sup_chd trn_sup_par trn_sup_fam trn_sup_oth trn_n_tot hous_mv_reason hous_mv01 hous_mv02 hous_mv03 hous_mv04
    hous_mv05 hous_mv06 hous_mv07 hous_mv08 hous_mv09 hous_mv10 soc_mem_type rel_attend ret_poss ret_noreason dem_mar_yr_cat""")
_u("spvn2003", _ROUTED_I, """nat_perm_cat nat_perm_det nat_perm_yr nat_perm_mo int_crs int_crs_dipl int_crs_sat int_nt2 edu_abr_yrs edu_abr_dipl edu_abr_hi_det
    edu_abr_hi_cat edu_abr_fld edu_fdipl_eval edu_fdipl_res edu_cur_lvl_cat edu_cur_fld_cat edu_cur_fld_det edu_nl_att_hi edu_nl_att_fld_cat edu_nl_att_fld_det
    edu_nl_att_dipl edu_nl_dipl_enr edu_nl_dipl_enr_lvl edu_nl_dipl_fld_det lab_frst_yr lab_frst_occ lab_frst_lvl lab_frst_ind lab_frst_ind_cat lab_exp lab_nunemp lab_occ
    lab_occ_lvl lab_ind lab_ind_cat lab_nsup lab_contr lab_hrs lab_hrs_act lab_nowork_yrs lab_prev_occ lab_prev_lvl lab_prev_ind lab_prev_ind_cat lab_left_how lab_reg
    lab_reg_yrs lab_want lab_seek lab_seek_yrs lab_avail2w lab_navail_reason lab_avail3m lab_noseek_reason lab_orig_occ lab_orig_lvl inc_ben_type inc_ben_amt inc_ben_yrs inc_tot_cat hlth_gp2m soc_frnd_nl_want att_task02 att_task04 att_task05 att_gr02 att_gr03 att_gr04 att_gr07 att_fam03 att_fam04
    att_chd05 att_mor02 att_chd_val1 att_chd_val2 att_chd_frnd_orig att_chd_prtnr_orig lab_sup lab_unemp_ever lab_hrs_cat5 nat_perm_yr_cat hlth_self""")
_u("spva2002", "Interviewed persons with paid work", "lab_emptype lab_ind lab_hrs lab_hrs_cat5")
_u("spvn2003", "Interviewed persons with paid work", "lab_emptype inc_lab inc_lab_band")
_u("spvn2003", "Interviewed persons who are employees", "lab_match lab_tenure lab_perm")
_u("spva2002", "Interviewed persons without paid work", "lab_everwork")
_u("spvn2003", "Interviewed persons without paid work", "lab_everwork")
_u("spvn2003", "Heads of household with children", "dem_chd_abroad")
_u("spva2002", "Heads of household who are employees", "lab_sector")
# single statements
_u("spva2002", "Household members for whom the file carries a weight: all interviewed persons and 3,120 of the 5,183 members who were not interviewed", "svy_wgt")
_u("spvn2003", "All interviewed persons", "svy_wgt")
_u("spvn2003", "All household members (roster): the position in the family is not recorded for roster-only members, who are .d", "dem_posfam")
for _t in "mig_yr_arr mig_dur_nl mig_dur_nl_src mig_age_arr mig_age_arr_src mig_dur_nl_cat4 mig_yr_arr_cat5".split():
    U(_t, "spvn2003", "Household members born abroad (SPVN 2003: not recorded for roster-only members, who are .d)")
_u("spvn2003", "Household members for whom the source file holds the item: an empty cell is read as not applicable", "dem_brthcntry_fa")
_u("spvn2003", "All household members (roster) of households with an income in the source file: an empty cell is read as not applicable", "hh_inc hh_inc_cat")
_u("spvn2003", "Household members of households of two or more persons", "hh_noth hh_oth_pers")
for _t in ("hh_noth", "hh_oth_pers"):
    G(_t, "spvn2003", "hh_size > 1")

# ---- person samples ---------------------------------------------------------------------------------------------------
# the questions on the main activity and on wanting work go to respondents who do not work 12 hours or more a week: the
# statements said 'without paid work' and left out the respondents with a small job
_LT12 = "Respondents without paid work or with paid work of fewer than 12 hours a week"
for _k in ("las2004", "sim2006", "sim2011", "sim2015"):
    _u(_k, _LT12, "lab_act")
G("lab_act", "las2004", "lab_lf3 in {2,3}"); G("lab_act", "sim2011", "lab_lf3 in {2,3}")
G("lab_act", "sim2006", "lab_lf3 in {2,3,.c}")                       # the labour-force construct of SIM 2006 is 'not applicable' from age 65
_u("las2004", _LT12, "lab_want lab_want5")
G("lab_want", "las2004", "lab_lf3 in {2,3}"); G("lab_want5", "las2004", "lab_lf3 in {2,3}")
_u("las2004", _LT12 + " who want work", "lab_seek lab_avail4")
G("lab_seek", "las2004", "lab_want in {1}", "within"); G("lab_avail4", "las2004", "lab_want in {1}", "within")
_u("sim2011", "All respondents", "lab_want")                         # WIL12UUR holds a value for every respondent
_AOW = ", except those whose main activity is 'gepensioneerd, heeft AOW'"
U("lab_want", "sim2015", _LT12 + _AOW + " (SIM 2015: codes 4 'already found work' -> 1 and 5 'would like to but cannot' -> 3, detail in lab_want5)")
_u("sim2015", _LT12 + _AOW, "lab_want5")
G("lab_want", "sim2015", "lab_act in {1,2,3,4,5,6}", "within"); G("lab_want5", "sim2015", "lab_act in {1,2,3,4,5,6}", "within")
_u("sim2015", "Respondents who want paid work of 12 hours or more a week (lab_want 1)", "lab_srch2m")
G("lab_srch2m", "sim2015", "lab_want in {1}")
# 'not working within the labour force' is defined for the labour force only
for _k in ("las2004", "sing2009", "sim2011"):
    _u(_k, "Respondents in the labour force", "lab_notwork")
# partner
_u("sim2006", "Respondents with a partner", "dem_prtnr_cores dem_prtnr_mar")
_CO = "Respondents living with a partner"                            # the deposit describes the partner in the household only
_u("sim2011", _CO, "dem_prtnr_brthcntry dem_prtnr_gen dem_prtnr_sex dem_prtnr_age_cat dem_prtnr_age_cat5y dem_prtnr_age_cat3")
_u("sim2015", _CO, "dem_prtnr_age_cat dem_prtnr_age_cat3")
_u("las2004", _CO, "edu_prtnr_lvl3 edu_prtnr_det")
_u("sim2006", _CO, "edu_prtnr_lvl3 edu_prtnr_det10")
# work
_u("sim2015", "Employees", "lab_ind_sbi08 lab_match")
_u("sim2006", "Employed respondents with a migration background", "lab_coll_bal")
_u("sim2020", "Employed respondents whom the questionnaire routes to the question on contractual hours", "lab_hrs lab_hrs_cat5")
# other
_u("sim2015", "Respondents with children, migration background, whom the questionnaire routes to this question", "lang_nl_chd")
_u("sim2020", "Muslim and Christian respondents in group B", "rel_interp")
# SIM 2011 carried the wording of the household surveys
_u("sim2011", "All respondents", """att_chd06 att_fam10 att_fam17 att_fam19 att_gr01 att_gr06 att_mor03 att_rel02 att_rel04 att_soc01 att_soc03 att_soc04 att_soc05
    att_soc08 edu_dipl_all_det""")
# the denomination: the question goes to religious respondents and the harmonized variable gives code 0 to the others, so
# every respondent has a value.  The statements named the religious respondents
_REL = "All respondents: the question on the denomination goes to religious respondents, respondents without a religion are code 0"
for _k in ("sim2006", "sing2009", "sim2011"):
    _u(_k, _REL, "rel_den_cat rel_den_det")
U("rel_den_cat", "sim2015", _REL + " (SIM 2015)")
U("rel_den_det", "sim2015", _REL + " (SIM 2015: categories as delivered)")
U("rel_den_cat", "sim2020", _REL + " (SIM 2020: derived from rel_den_det20 by derive rel_cat20)")
U("rel_den_det", "sim2020", _REL + " (SIM 2020: religie_kl for the Turkish/Moroccan/Somali/Iranian groups, merged with religie2_kl for the other groups, derive rel_merge20)")
_OLD, _NEW = ("SIM 2006, SING 2009, SIM 2011, SIM 2015 and SIM 2020: religious respondents",
              "SIM 2006, SING 2009, SIM 2011, SIM 2015 and SIM 2020: all respondents (the question on the denomination goes to religious respondents, "
              "respondents without a religion are code 0)")
for _t in ("rel_den_cat", "rel_den_det"):
    assert _OLD in find(_t)["universe_en"], _t
    find(_t)["universe_en"] = find(_t)["universe_en"].replace(_OLD, _NEW)

# ---- statements where the questionnaire prints a condition at the question ------------------------------------------------
# For these the routing was visible in the codebook, and the statement still named the wider group while more than a
# tenth of it was routed past.  Household surveys: the same wording as above.
_u("spva2002", _ROUTED_H, "dem_prtnr_lat dem_nchd lang_prob_read lab_se_prior ret_poss")
_u("spva2002", _ROUTED_I, """int_crs_dipl edu_abr_hi_det edu_abr_hi_cat lab_nunemp lab_occ lab_occ_lvl lab_oth_reason lab_contr lab_hrs_act lab_se_ethn lab_dism_reason
    lab_reg_yrs lab_seek lab_seek_yrs inc_lab_cat inc_ben01 inc_ben02 inc_ben03 inc_ben04 inc_ben05 inc_ben06 inc_ben_amt_cat inc_tot_cat soc_assoc_eth soc_frnd_nl_want
    soc_cont_bal""")
_u("spvn2003", _ROUTED_H, """svy_lang_prtnr mig_tr_mo1 mig_tr_mo2 mig_tr_mo3 mig_tr_mo4 asy_mo_ac asy_mo_oc asy_mo_azc asy_mo_coa asy_mo_self asy_mo_fam asy_pl_ac asy_pl_oc
    asy_pl_azc asy_pl_coa asy_pl_self asy_pl_fam lang_nl_prtnr lang_nl_chd lang_nl_rated_prtnr""")
_u("spvn2003", _ROUTED_I, "nat_yr nat_mo int_nlcrs inc_lab_cat inc_ben_amt_cat")
_u("spvn2003", "Other interviewed household members aged 12+ who did not report their working hours (mini questionnaire)", "lab_12h")
# person samples: the condition the questionnaire prints
_u("las2004", "Turkish and Moroccan respondents who sometimes watch channels of the country of origin", "med_ch01 med_ch02 med_ch03 med_ch04 med_ch05 med_ch06")
_u("las2004", "Women whom the questionnaire routes to this question", "lab_dom_help_work")
_u("sim2015", "Employed respondents who filled in the months field of the question", "lab_exp_mo")
_u("sim2015", "A random half of the Turkish, Moroccan, Somali and Polish respondents (SIM 2015: split run of the two statements, no split indicator delivered)",
   "trn_gov01 trn_gov02")
G("trn_gov01", "sim2015", "dem_eth in {1,2,9,10}", "within"); G("trn_gov02", "sim2015", "dem_eth in {1,2,9,10}", "within")
_u("sing2009", "Self-employed respondents who did not report hours", "lab_12h_se")
# and where the routing is translated into a gate (the codebook's Routing line shows it): the statement still named
# everybody who received the questionnaire
_u("spva2002", _ROUTED_H, "dem_mar_yr dem_mar_age")
_u("spva2002", _ROUTED_I, "lab_prom_bar lab_navail_reason soc_mem01 soc_mem02 soc_mem03 soc_mem04 soc_mem05 soc_mem06 soc_mem07 soc_mem08 soc_mem09 soc_mem10 soc_mem11")
