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
from declare import F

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
#      and SIM 2006 leave the partners of native Dutch respondents unclassed, SING 2009 and the registry-linked
#      component class them.  'Other country (unspecified)' is a country other than the Netherlands, so every known
#      country of birth is placed.
_GEN = [(6030, 2), ("*", 1)]
F("dem_prtnr_gen", [S11], "dem_prtnr_brthcntry", _GEN)
F("dem_prtnr_gen", [S04, S06], "dem_prtnr_brthcntry", _GEN, mode="gaps",
  note="LAS 2004/05, SIM 2006: the partners of native Dutch respondents, whom GENPART leaves unclassed, are classed by IMPD-CS from the partner's country of birth (dem_prtnr_brthcntry: the Netherlands = 2, any other country = 1; LAS 2004/05 469 partners, SIM 2006 735; .c up to v0.5.11). SIM 2011 has no GENPART: all 2,208 partners with a known country of birth are classed by the same rule. Fill rule, decisions s. 48.")
