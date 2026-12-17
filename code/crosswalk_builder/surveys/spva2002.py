# -*- coding: utf-8 -*-
"""SPVA 2002: survey setup - registry entry, missing-value conventions, questionnaire, routing and the
other survey-level declarations the crosswalk builder needs.  Collected by surveys/__init__.py; see
docs/harmonization.md, "Adding a survey".

The variable declarations of SPVA 2002 are in variables.py (written before the one-file-per-survey layout); a survey
added later keeps its declarations in this file, in declare() below."""

KW = "02"            # V(..., s02="SOURCEVAR", u02="universe text") in the declaration modules
LABEL = "SPVA 2002"

# registry entry (crosswalks/surveys.csv); svy_id is the chronological position
SURVEY = dict(svy_id=5, svy_name="SPVA2002", svy_year=2002, status="included", key="spva2002", structure="hh_pp_ro",
         title="Sociale positie en voorzieningengebruik van allochtonen 2002 (SPVA 2002)", dans_id="P1684", doi="10.17026/dans-xdt-cynn", access="open",
         groups="Turks; Moroccans; Surinamese; Antilleans/Arubans", fieldwork="Veldkamp Marktonderzoek (2002-2003); SEOR/ISEO & SCP", mode="Face-to-face (PAPI), household sample",
         zipfile="Surveys/SPVA 2002.zip", file_hh="dat/p1684a.por", file_pp="dat/p1684b.por", file_ro="dat/p1684c.por", file_main="", encoding="cp1252",
         # sysmis_tag: don't know / refusal / no information all carry labelled codes (missing_scheme below), so a
         # blank cell means the item was routed past or not applicable -> .c (v0.5.3; audited in docs/decisions.md s. 31)
         id_var="", weight_var="WEEG", sysmis_tag="c",
         missing_scheme="system-missing + labelled codes 9/99/999/9999 'geen informatie', 7/97 'weet niet'")

# sha256 of the DANS zip as downloaded (used when the zip is not present)
ZIP_SHA256 = "91166a194661265f0efafc97828639a8f41b1ef930639adecb00b99794a9d10e"

# eligible sample / target population and weight guidance (codebook section 1, surveys.csv)
ELIGIBLE = "Households of Turkish, Moroccan, Surinamese and Antillean/Aruban origin in 13 municipalities (ISEO; the native comparison sample is not in the DANS deposit). Rows: all roster members; interviewed persons = heads (main questionnaire) and members aged 12+ (mini); children and non-interviewed members are roster-only records with head-reported demography."
WEIGHTS = "svy_wgt: ISEO design/post-stratification weight of the household (merged onto every member). Not a population weight across surveys; observations are clustered within households (id_hh)."

# missing-value conventions of the source file (crosswalks/missing_rules.csv): rule_type 'code' (an explicit code),
# 'label' (a regex on the value label) or 'declared' (SPSS user-missing codes); target .a .b .c .d or '.' (plain missing)
MISSING_RULES = [
    dict(rule_type="label", match="^geen informatie$", target=".d", note="Codes 9/99/999/9999/99999 where so labelled"),
    dict(rule_type="label", match="^weet niet$", target=".a", note="Codes 7/97 where so labelled"),
    dict(rule_type="declared", match="^(7|97)$", target=".a", note="SPSS user-missing codes declared in the file (source_missing.csv): ISEO convention 7/97 = don't know"),
    dict(rule_type="declared", match=".*", target=".d", note="Other declared user-missing codes (9/99/999/9999/99999 = geen informatie)"),
]

# questionnaire PDF(s) parsed by questionnaires.py: (instrument, path relative to the project root, parser, (start, end) regexes or None)
# Persons with WIEGESPR 8 ('no mini questionnaire, cultural-integration module only', n = 218) received only the
# cultural-integration module.  These are the pp variables their instrument (or the roster) did collect - the
# module's items including its internally routed ones (half-sample attitude items, first-generation migration
# items) plus administration.  Every main target whose SPVA sources are pp-only variables OUTSIDE this set was
# never put to them: 03_derive sets those cells .e for svy_proxy == 8 (audit 25 Nov 2026, decisions s. 34).
CULTURAL_ONLY_ANSWERED = [
    # administration / roster copies
    "HHNUMMER", "GEZLIDNR", "ETNGROEP", "ETNGRP", "ETNGESL", "POSTCODE", "GEMEENTE", "GEMEENT1", "WIEGESPR",
    "GESLACHT", "LEEFTIJD", "LEEFTD1", "LEEFTD2", "LEEFTD3", "POSHH", "GEZINPOS", "GENERAT", "GEBLAND",
    "GEBLPA", "GEBLMA", "MIGRJAAR", "MIGRJR1", "VERBLIJF", "VERBL1", "LFTMIGR", "LFTMIGR1", "SUBGROEP",
    "MAXDIPPA", "MAXDIPP1", "MAXDIPMA", "MAXDIPM1", "PANEL", "WEEG",
    # cultural-integration module
    "IDLFTUIT", "IDLFTHUW", "IDLFTMOE", "IDNKIND", "WIETHUIS", "WIEKIND", "WIEBOODS", "WIEKOKEN", "WIEGELDV",
    "WIEADMIN", "MANAANK", "VRWHUISH", "MANGELD", "OPLJONGS", "VRWZKIND", "INKJONGS", "VRWSTOPW", "RESPOUD",
    "INVLOUDF", "MVTEVRIJ", "MINDSEKS", "ZELFEUTH", "RELIGIE0", "RELIGIE", "ZELFDREL", "RELIGOV0", "RELIGOPV",
    "KERKBEZ", "GEENONTK", "GEENRELD", "GEENRELZ", "RELIGSCH",
    # module items routed within the module (half-sample attitude items; naturalisation / integration-course
    # items of first-generation members; family-values items)
    "ZELFZOEK", "NATIONAL", "INBCURS", "DIPLINB", "MVSAMENW", "SCHJKIND", "STDGEZIN", "THUISHUW", "INWOUDER",
    "KINDINW", "BELKIND1", "BELKIND2", "ZELFWOND", "ZELFWONZ", "ZELFHUW", "INVLKEUS",
]

QUESTIONNAIRES = [
    # instrument, pdf path (relative to ROOT), parser, (start, end) regexes slicing the text to the questionnaire (or None)
    ("main", "data/raw/spva2002/dat/p1684.pdf", "spva", None),
]

# design features printed in codebook section 3.2 (crosswalks/questionnaire_design.csv)
DESIGN = [
    dict(aspect="mode", text="Face-to-face interviews at home (paper questionnaires); main questionnaire for the head of household, mini questionnaire for other members aged 12+, cultural-integration module for one child aged 15+. Turkish/Arabic translated questionnaires available for the Turkish and Moroccan groups."),
    dict(aspect="order", text="Fixed question order (paper). One split: where the partner is at home and takes part, the interviewer puts the mini questionnaire and blocks J to M of the main questionnaire to the partner in the head's place when the respondent number ends in an odd digit (instructions I4 to I5; 480 households, see svy_cult_resp). Question blocks: general/household/migration, education, labour, income, health, language, group, social contacts, cultural integration, religion, imaging, family relations."),
    dict(aspect="versions", text="One questionnaire version per group; differences limited to the answer categories for mother tongue and ethnic subgroup."),
]

# printed routing conditions -> harmonized gate variables (crosswalks/routing_rules.csv):
# (pattern on the routing text, gate variable, allowed codes, description, question numbers the rule consumes)
ROUTING_RULES = [
    (r"INDIEN (NU )?(LOONDIENST|WERKEND|BETAALD WERK)",                      "lab_emp",         "1",         "persons with paid work", "500"),
    (r"INDIEN (UITWONENDE |THUISWONENDE )?KINDEREN\b",                       "dem_has_chd",     "1",         "persons with children", ""),
    (r"INDIEN GEHUWD",                                                       "dem_mar",         "1",         "married persons", ""),
    (r"INDIEN GODSDIENST/KERK/RELIGIE|INDIEN GELOVIG(?! OPGEVOED)",          "rel_any",         "1",         "persons who belong to a religion", "920"),   # 'INDIEN GELOVIG OPGEVOED' (K1e) is about the religion one was raised in, not the present one (s. 55)
]

# municipality codes of the source -> CBS code and name, 2006 list (crosswalks/municipalities.csv)
MUNICIPALITIES = {
    1: ('0363', 'Amsterdam'),
    2: ('0599', 'Rotterdam'),
    3: ('0518', "'s-Gravenhage"),
    4: ('0344', 'Utrecht'),
    5: ('0772', 'Eindhoven'),
    6: ('0153', 'Enschede'),
    8: ('0034', 'Almere'),
    10: ('0484', 'Alphen aan den Rijn'),
    11: ('0748', 'Bergen op Zoom'),
    13: ('0018', 'Hoogezand-Sappemeer'),
    15: ('0503', 'Delft'),
    16: ('0505', 'Dordrecht'),
    17: ('0281', 'Tiel'),
}

# declared routing exceptions (crosswalks/routing_exceptions.csv): (source variable regex, gate variable, reason)
ROUTING_EXCEPTIONS = [
    (r"^AANTKIND$", "dem_has_chd", "printed 'INDIEN KINDEREN'; the deposit holds 0 for the 401 heads without children, and dem_has_chd is itself derived from this number in SPVA 2002 (fill), so the zero is the routed-past case in the file's own coding"),
    (r"^RELIGIE0$", "rel_any",     "printed 'INDIEN GODSDIENST/KERK/RELIGIE'; the answer list prints 'Geen (GELOOFT=2)' with code 0 for respondents who say no at K1a, and the deposit holds that 0 for 620 persons; rel_any is derived from the denomination in SPVA 2002 (fill)"),
]

# missing tags that a condition on another harmonized variable corrects (crosswalks/missing_overrides.csv; decisions s. 42):
# (target, tag given by the missing rules, gate variable ('' = every record), gate values, tag to give, basis)
MISSING_OVERRIDES = [
    ("dem_mar_yr",  ".c", "dem_mar", "1", ".d", "printed condition 'INDIEN GEHUWD': a married head of household was asked the year of marriage, so an empty cell is an unanswered question (76 heads; decisions s. 31 named them as the residual of the blank rule)"),
    ("dem_mar_age", ".c", "dem_mar", "1", ".d", "printed condition 'INDIEN GEHUWD': a married head of household has an age at marriage, so an empty cell is an unanswered question (68 heads; decisions s. 31)"),
    # ---- audit of the constructed variables, decisions s. 53
    ("hh_inc_cat",  ".c", "hh_inc",  "9995", ".d", "F2: the household amount is 9995, a value the deposit does not class and the questionnaire does not document; the class is unknown, not inapplicable (8 members of two households; audit of the constructed variables, decisions s. 53)"),
    ("inc_tot_cat", ".c", "inc_tot", "9995", ".d", "F2: the personal income is 9995, a value the deposit does not class and the questionnaire does not document; the class is unknown, not inapplicable (2 heads; audit of the constructed variables, decisions s. 53)"),
    ("inc_lab_cat", ".c", "inc_lab", "9995", ".d", "F2: the labour income is 9995, a value the deposit does not class and the questionnaire does not document; the class is unknown, not inapplicable (2 heads; audit of the constructed variables, decisions s. 53)"),
    ("edu_nl_dipl_hi_cat", "valid", "edu_nl_dipl_hi", "0", ".c", "F8: the deposit places a person whose only diploma was obtained abroad in the class 'at most primary' of the Dutch diplomas; the class does not apply to them, as SPVN 2003 and edu_nl_dipl_lvl3 have it (1,268 persons; audit of the constructed variables, decisions s. 53)"),
    ("edu_dropout", ".d", "edu_ft", "1", ".c", "F9: the unlabelled code 9 of the deposit for a person in a full-time day programme: the construct classes persons who have left education, and SPVN 2003 leaves the same persons empty (1,184 persons; audit of the constructed variables, decisions s. 53)"),
    ("geo_city4", ".c", "", "", ".d", "F11: every household lives in a municipality; an empty cell is missing information (12 persons of two households whose municipality is unknown; audit of the constructed variables, decisions s. 53)"),
    ("geo_pc4",   ".c", "", "", ".d", "F11: every household has a postcode; an empty cell is missing information (12 persons of two households; audit of the constructed variables, decisions s. 53)"),
]

# how a value was obtained, where the automatic rules cannot tell (crosswalks/acquisition_overrides.csv):
# (source variable regex, acquisition, respondent-facing, supplied by, note, instruction text)
ACQ_OVERRIDES = [
    (r"^SUBGROEP$", "derived/coded", 0, "data producer (ISEO), from the head of household's self-identification and then the language spoken; given to every household member",
     "codebook: 'Etnische subgroep (eerst o.b.v. zelfidentificatie en vervolgens o.b.v. taal)', data label '... obv zelfid. en taal hvh'; the roster file holds a value for all 13,504 members, "
     "so the variable is not the answer to question H1d that its name matches", ""),
]
