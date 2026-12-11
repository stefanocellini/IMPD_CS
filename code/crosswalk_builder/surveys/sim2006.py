# -*- coding: utf-8 -*-
"""SIM 2006: survey setup - registry entry, missing-value conventions, questionnaire, routing and the
other survey-level declarations the crosswalk builder needs.  Collected by surveys/__init__.py; see
docs/harmonization.md, "Adding a survey".

The variable declarations of SIM 2006 are in variables_2004_2011.py (written before the one-file-per-survey layout); a survey
added later keeps its declarations in this file, in declare() below."""
from ._shared import GEN, GENP, ETN, BB, OND

KW = "06"            # V(..., s06="SOURCEVAR", u06="universe text") in the declaration modules
LABEL = "SIM 2006"

# registry entry (crosswalks/surveys.csv); svy_id is the chronological position
SURVEY = dict(svy_id=8, svy_name="SIM2006", svy_year=2006, status="included", key="sim2006", structure="flat",
         title="Survey Integratie Minderheden 2006 (SIM 2006)", dans_id="easy-dataset:40304", doi="10.17026/dans-2z9-6eqc", access="request_permission",
         groups="Turks; Moroccans; Surinamese; Antilleans/Arubans; native Dutch reference sample",
         fieldwork="Veldkamp / TNS NIPO, ERC for Turkish and Moroccan interviews (Mar 2006 - Jan 2007); SCP", mode="Face-to-face (CAPI); nationwide person sample 15+ from the GBA (CBS, at least 10 addresses per municipality)",
         zipfile="Surveys/SIM 2006.zip", file_hh="", file_pp="", file_ro="", file_main="SIM Survey Immigration Minorities 2006/SIM2006_c1_dans230909 edit_1_beveiligd.sav", encoding="utf-8",
         id_var="impd_rownum", weight_var="WEEGTOT", sysmis_tag="d",
         # The deposit holds the file in three formats.  The .sav has every declared missing code turned into system-missing
         # (574,628 cells in 292 variables: -5 354,278; -7 201,874; -3 11,503; -2 4,838; -9 2,066; -4 69); the .por and the
         # .dat keep the codes, and the .por has no empty cell at all.  Until v0.5.7 the pipeline read the .sav alone and
         # tagged its blanks .c, so don't-know, refusal and 'missing' answers read as 'not applicable' (decisions s. 42).
         # file_codes: the import step reads the values from file_main (the .sav holds the numbers as stored; a portable
         # file comes back from the reader with the last binary digit of non-integers off in 7,196 cells of eight variables)
         # and fills every empty cell of file_main with the code the .por holds there.
         # sysmis_tag is d: no cell is empty after that, so a system-missing value could only be an unexplained one.
         file_codes="SIM Survey Immigration Minorities 2006/SIM2006_c1_dans230909 edit_1_beveiligd.por",
         missing_scheme="explicit codes -5 not applicable, -3 don't know, -2 refusal/no answer, -7 not in questionnaire, -8 wrongly unanswered, -4 missing, -9 'nvt: autochtoon'; the codes are read from the portable file of the deposit (the .sav holds them as system-missing)")

# sha256 of the DANS zip as downloaded (used when the zip is not present)
ZIP_SHA256 = "5c666899708dcc2900dbfa1861bfaedcb9faa9ae2aac05974664491e61001d31"

# eligible sample / target population and weight guidance (codebook section 1, surveys.csv)
ELIGIBLE = "Persons aged 15+ of Turkish, Moroccan, Surinamese, Antillean/Aruban and native Dutch origin, nationwide GBA sample (CBS)."
WEIGHTS = "svy_wgt (weegtot): CBS weight to the national population of the five groups; svy_wgt_grp (weegherk): within origin group; svy_wgt_raise (ophtot): raising factor."

# missing-value conventions of the source file (crosswalks/missing_rules.csv): rule_type 'code' (an explicit code),
# 'label' (a regex on the value label) or 'declared' (SPSS user-missing codes); target .a .b .c .d or '.' (plain missing)
MISSING_RULES = [
    # SIM 2006 (Veldkamp): every missing value carries an explicit code (read from the portable file of the deposit: file_codes)
    dict(rule_type="code", match="-5", target=".c", note="'niet van toepassing'"),
    dict(rule_type="code", match="-3", target=".a", note="'weet niet'"),
    dict(rule_type="code", match="-2", target=".b", note="'wil niet zeggen/geen opgave'"),
    dict(rule_type="code", match="-7", target=".c", note="'niet in vragenlijst': item not in the questionnaire version of this group"),
    dict(rule_type="code", match="-8", target=".d", note="'ten onrechte niet beantwoord' (interview program error)"),
    dict(rule_type="code", match="-4", target=".d", note="'missing'"),
    dict(rule_type="code", match="-9", target=".c", note="'nvt: autochtoon' (native Dutch sample)"),
    dict(rule_type="label", match="^niet van toepassing|^nvt", target=".c", note="Positive codes labelled not applicable (unless mapped)"),
    dict(rule_type="label", match="^weet niet", target=".a", note=""),
]

# questionnaire PDF(s) parsed by questionnaires.py: (instrument, path relative to the project root, parser, (start, end) regexes or None)
QUESTIONNAIRES = [
    ("main", "data/raw/sim2006/SIM Survey Immigration Minorities 2006/V3996 klvr 9 aug.pdf", "vk_script", None),
]
LINK_BY_QNUM = True      # questionnaire without variable names: link by the question number in the data label

# constructed variables of the deposit without a questionnaire item (crosswalks/questionnaire_constructed.csv)
CONSTRUCTED = {
        "ETNGRP": ETN, "GENERAT": GEN, "ETNPART": "partner's " + ETN, "GENPART": GENP,
        "GRPLS": "size class of the municipality of residence (CBS, from the sample address)", "ONDPART": OND,
        "MAXDIP1": "highest diploma obtained, 4 classes, respondents not in education (recode of the education questions)",
        "MAXDIPN1": "highest education level, 4 classes, including the current education of those still in education",
        "BB_NED": BB, "UITKEER": "receives a benefit (any of the benefit questions)", "URENCAT": "weekly working hours in categories (recode of the hours question)",
        "INKCAT": "monthly income in categories (recode of the income questions): the net income of respondent and partner for respondents who live with a partner (household-income question), the respondent's own income from work or a benefit for the others",
    }

# design features printed in codebook section 3.2 (crosswalks/questionnaire_design.csv)
DESIGN = [
    dict(aspect="mode", text="Face-to-face CAPI interviews (Veldkamp/TNS NIPO, with ERC interviewers for Turkish and Moroccan respondents) with persons aged 15+ sampled by CBS from the GBA nationwide (at least 10 addresses per municipality); a paper version existed for interviewers without a laptop. Fieldwork March 2006 - January 2007; corrected response 53% (Moroccans 50%, Turks 60%, Antilleans 54%, Surinamese 46%, natives 55%); 5,250 interviews. Part of the sample received a booklet of five postage stamps (worth two euro) with the invitation letter as an incentive experiment."),
    dict(aspect="order", text="Fixed block order A-P; no rotation or randomisation reported."),
    dict(aspect="routing", text="Only the sampled person answered (the partner could be present). Items on Islam were routed to Muslims by the script; a respondent counted as native Dutch when both parents were born in the Netherlands. Answer cards were collected in a card booklet and read out literally. The deposited questionnaire is the CAPI script printout, which carries no variable names: items are linked to the data through the question number in the data labels and the option order of multiple-response questions."),
    dict(aspect="languages", text="Turkish and Moroccan-Arabic written translations (one translator, independent check); first-generation Turks and Moroccans who arrived at 15 or older were assigned to co-ethnic interviewers where possible, with gender matching."),
    dict(aspect="release", text="The deposit holds the data file in three formats (SPSS .sav, SPSS portable .por, and fixed-width .dat with an SPSS syntax file). They agree in every value, but the .sav has lost the missing-value codes: 574,628 cells that the .por and the .dat code -5 'niet van toepassing', -7 'niet in vragenlijst', -3 'weet niet', -2 'wil niet zeggen/geen opgave', -9 'nvt: autochtoon' or -4 'missing' are empty in the .sav. IMPD-CS reads the values from the .sav and the codes of its empty cells from the .por; no cell is empty after that. Two strings of the deposited data file carry a character that its encoding does not render: the variable label of URENCAT and value label 16 of RELIGIE. The codebook prints them repaired ('categoriën', 'Jehova´s getuige'; crosswalks/label_repairs.csv); the crosswalks of source labels and the companion source file keep the deposited strings."),
]

# missing tags that a condition on another harmonized variable corrects (crosswalks/missing_overrides.csv; decisions s. 42):
# (target, tag given by the missing rules, gate variable, gate values, tag to give, basis)
MISSING_OVERRIDES = [
    ("dem_prtnr_gen", ".a", "dem_prtnr_st", "0", ".c",
     "GENPART is a construct of the data producer and holds -3 'weet niet' for every respondent with a migration background whose partner's generation it could not derive: "
     "1,656 of these 1,658 have no partner (LATPART 'Nee'; GEBLPART -5 'niet van toepassing'), which is not applicable and not a don't know; the two with a partner whose country of birth is 'weet niet' keep .a"),
    # decisions s. 47: INKCAT is the income of the respondent and the resident partner.  Its 99 has a reason for the 367
    # respondents to whom no income question was put: no paid work (lab_emptype .c = ZELFST 'niet van toepassing'), no
    # benefit (inc_ben 0 = UITKEER 0) and no partner in the household (dem_prtnr_st 0, 2, 4 = SAMPART 3, 4 or not asked).
    ("inc_joint_band", ".d", "lab_emptype&inc_ben&dem_prtnr_st", ".c&0&0,2,4", ".c",
     "INKCAT 99 of the 367 respondents without paid work, without a benefit and without a partner in the household: the questionnaire puts the labour-income question (Q620) to "
     "respondents with paid work, the benefit question (Q645) to respondents with a benefit and the household-income question (Q660) to respondents who live with a partner, so "
     "no income question was put to them (CBS file, read by the registry-linked IMPD on 9 Dec 2026: every income item is -5 for all 367). The 450 others with 99 were asked and keep .d"),
    # hh_inc_band is the same construct for respondents who do not live with their parents (as the question of SIM 2011)
    ("hh_inc_band", "valid", "dem_hhpos4", "3", ".c",
     "INKCAT of the 592 respondents with a band who live with their parents or carers (GEZINPOS 3): 577 of them have no partner in the household and the band is their own income, "
     "not that of a household; SIM 2011 puts its household-income question to respondents who are not a resident child"),
    ("hh_inc_band", ".d", "dem_hhpos4", "3", ".c",
     "INKCAT 99 of the 374 respondents who live with their parents or carers (GEZINPOS 3): the variable is not given for resident children (331 of them were asked no income question)"),
    ("hh_inc_band", ".d", "lab_emptype&inc_ben&dem_prtnr_st", ".c&0&0,2,4", ".c",
     "INKCAT 99 of the 36 respondents who do not live with their parents and have no paid work, no benefit and no partner in the household: no income question was put to them (see inc_joint_band)"),
]

# characters that a file conversion damaged or dropped in the labels of the deposited data file (crosswalks/label_repairs.csv):
# (string as deposited, string as printed in the codebook, what happened).  Applied to the label columns of wording.csv only;
# source_variables.csv, source_labels.csv and the companion source files keep the deposited strings.  Not for spelling: a
# label the depositor typed with an error ('Gehwud paar', 'Shiieten') is quoted as it stands.
LABEL_REPAIRS = [
    ("categori\u0089n", "categoriën", "URENCAT variable label: the ë is stored as byte 0x89 (a DOS code page) and reads as a control character"),
    ("Jehova\u017ds",   "Jehova´s",   "RELIGIE value label 16: the accent of 'Jehova´s' (byte 0xB4) reads as 'Ž' under the file's declared encoding"),
]

# printed routing conditions -> harmonized gate variables (crosswalks/routing_rules.csv):
# (pattern on the routing text, gate variable, allowed codes, description, question numbers the rule consumes)
ROUTING_RULES = [
    (r"IF \[ (?!#)\s*Q9001 , 1 TO 4(?! ?,)",                                "svy_routing_mig", "1",         "persons with a migration background (migrant routing of the script)", "9001"),
    (r"IF \[ # ?Q9001 , 5(?! ?,)",                                          "svy_routing_mig", "1",         "persons with a migration background (migrant routing of the script)", "9001"),
    (r"IF \[ (?!#)\s*Q9001 , 5(?! ?,)",                                    "svy_routing_mig", "0",         "native reference sample (native routing)", "9001"),
    (r"IF \[ (?!#)\s*Q9001 , 1 , 2(?! ?,)",                                "dem_eth",         "1,2",       "Turkish and Moroccan respondents", "9001"),
    (r"IF \[ (?!#)\s*Q9001 , 3 , 4 , 5(?! ?,)",                            "dem_eth",         "3,4,90",    "Surinamese, Antillean and native Dutch respondents", "9001"),
    (r"IF \[ (?!#)\s*Q35 , 2(?! ?,)",                                      "dem_sex",         "2",         "women", "35"),
    (r"IF \[ (?!#)\s*Q43 , 1(?! ?,)",                                      "dem_prtnr_st",    "1,2,3,4",   "persons with a partner", "43"),
    (r"IF \[ (?!#)\s*Q500 , 1(?! ?,)",                                     "lab_emp",         "1",         "persons with paid work", "500"),
    (r"IF \[ (?!#)\s*Q920 , 1(?! ?,)",                                     "rel_any",         "1",         "persons who belong to a religion", "920"),
    (r"IF \[ (?!#)\s*Q930 , 1 TO 6(?! ?,)",                                "rel_den_cat",     "2",         "Muslims", "930"),
]
