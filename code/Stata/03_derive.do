* 03_derive.do : derived variables (mirrors code/R/03_derive.R; every rule is named in variable_map.csv, column derive)
*   create rules:   id_hh, id_person | geo_mun_cbs / _name | *_15 CPI-deflated amounts
*   post-processing: fill0_interviewed | age_cat | brthcntry_group | cit_nl_orig | mode_video | split_random | plus_months | las_vol_union | cultural_only_e | spvn_applicable_gaps |
*                    kl9_route | rel_merge20 | rel_none | rel_cat20 | final pass: system-missing -> .d/.c per survey (sysmis_tag), with crosswalks/missing_overrides.csv
use "$INT/harmonized_all_stata.dta", clear
impd_define_labels
impd_flag_flat

* ---- identifiers
* svy_key (surveys.csv): immutable per-survey key (fieldwork year), so identifiers are stable across releases
gen double _svykey = .
foreach s in $SURVEYS {
    quietly replace _svykey = ${SVYKEY_`s'} if svy_id == ${SVYID_`s'}
}
gen double id_hh     = cond(_flat, .e, _svykey * 1e9 + HHNUMMER)
gen double id_person = cond(_flat, _svykey * 1e11 + PERSNR, id_hh * 100 + GEZLIDNR)
drop _svykey
label values id_hh vs_missing
label values id_person vs_missing
isid id_person

* ---- municipality: survey code -> CBS gemeentecode (crosswalks/municipalities.csv); hh_pp_ro surveys only
gen str8 survey = lower(svy_name)
frlink m:1 survey _GEMEENTE, frame(cw_muni survey source_code) gen(_mlink)
frget cbs_code cbs_name, from(_mlink)
quietly count if _GEMEENTE < . & _GEMEENTE >= 0 & _mlink == .
if r(N) > 0 {
    display as error "municipality codes without CBS match"
    list survey _GEMEENTE if _GEMEENTE < . & _GEMEENTE >= 0 & _mlink == ., sepby(survey)
    exit 459
}
gen double geo_mun_cbs = real(cbs_code)
quietly replace geo_mun_cbs = .d if _GEMEENTE == . | _GEMEENTE < 0
quietly replace geo_mun_cbs = .e if _flat
gen str30 geo_mun_name = cbs_name
label values geo_mun_cbs vs_missing
label variable geo_mun_cbs  "Municipality of residence (CBS gemeentecode, 2006 list)"
label variable geo_mun_name "Municipality of residence (name)"
drop _mlink cbs_code cbs_name survey _GEMEENTE

* ---- CPI deflation to constant 2015 euro (crosswalks/cpi.csv, 2015 = 100)
frlink m:1 svy_year, frame(cw_cpi year) gen(_cpil)
frget cpi_2015, from(_cpil)
gen double _f = 100 / cpi_2015
frame cw_vm: quietly levelsof rowid if regexm(derive, "^cpi2015:"), local(rows)
foreach r of local rows {
    frame cw_vm: local t = target[`r']
    frame cw_vm: local spec = subinstr(derive[`r'], "cpi2015:", "", 1)
    frame cw_vm: local vlabel = label_en[`r']
    local base `spec'
    local yr
    if strpos("`spec'", "@") {                                   // cpi2015:<base>@<year>: fixed reference year (SIM 2006 amounts refer to 2005)
        local base = substr("`spec'", 1, strpos("`spec'", "@") - 1)
        local yr = substr("`spec'", strpos("`spec'", "@") + 1, .)
    }
    if "`yr'" != "" {
        frame cw_cpi {
            quietly summarize cpi_2015 if year == `yr', meanonly
            local fy = 100 / r(mean)
        }
        gen double `t' = `base' * `fy'
    }
    else gen double `t' = `base' * _f
    quietly replace `t' = `base' if missing(`base')          // keep tagged missings
    label values `t' vs_missing
    local vlabel = usubstr(`"`vlabel'"', 1, 80)                                   // Unicode-aware: never cut inside a multi-byte character
    while strlen(`"`vlabel'"') > 80 {                                          // and within the 80-byte limit
        local vlabel = usubstr(`"`vlabel'"', 1, ustrlen(`"`vlabel'"') - 1)
    }
    label variable `t' `"`vlabel'"'
}
drop _cpil cpi_2015 _f

* ---- fill0_interviewed: system-missing -> 0 for interviewed persons
frame cw_vm: quietly levelsof target if derive == "fill0_interviewed", local(fills) clean
foreach t of local fills {
    quietly replace `t' = 0 if `t' == . & inlist(svy_resptype, 1, 2)
}

* ---- plus_months:<mo> : durations in fractional years (audit 25 Nov 2026, decisions s. 34).  years + months/12
* where both are valid; months/12 where the year is .c and the months are valid; a year with unknown months keeps
* the year; any other missing year keeps its tag.  Months above 11 (3 SIM 2011 cells) add more than one year.
frame cw_vm: quietly levelsof rowid if regexm(derive, "^plus_months:"), local(pmrows)
foreach r of local pmrows {
    frame cw_vm: local t = target[`r']
    frame cw_vm: local mo = subinstr(derive[`r'], "plus_months:", "", 1)
    capture confirm variable `t'
    if _rc continue
    capture confirm variable `mo'
    if _rc continue
    quietly replace `t' = `t' + `mo' / 12 if `t' < . & `mo' < .
    quietly replace `t' = `mo' / 12 if `t' == .c & `mo' < .
}

* ---- las_vol_union : soc_volunteer, LAS 2004/05 (audit 25 Nov 2026, decisions s. 34).  VRAAG 231 (VRWWAND) asks
* about volunteering for ANOTHER organisation after VRAAG 229 collected nine types (soc_vol01-09): any volunteering
* = a yes in any component; definite no = no yes, no unknown component, VRWWAND no; otherwise .a.
tempvar anyy anyu
quietly egen `anyy' = anymatch(soc_vol01 soc_vol02 soc_vol03 soc_vol04 soc_vol05 soc_vol06 soc_vol07 soc_vol08 soc_vol09) if svy_id == ${SVYID_las2004}, values(1)
quietly gen byte `anyu' = 0 if svy_id == ${SVYID_las2004}
forvalues k = 1/9 {
    quietly replace `anyu' = 1 if svy_id == ${SVYID_las2004} & soc_vol0`k' == .a
}
quietly replace soc_volunteer = 1  if svy_id == ${SVYID_las2004} & soc_volunteer == 0 & `anyy' == 1
quietly replace soc_volunteer = .a if svy_id == ${SVYID_las2004} & soc_volunteer == 0 & `anyu' == 1

* ---- age_cat: classes 15-24 ... 75+ (0 = under 15) from dem_age where dem_age_cat is .e
quietly replace dem_age_cat = cond(dem_age < 15, 0, min(floor((dem_age - 15) / 10) + 1, 7)) if dem_age_cat == .e & dem_age < .
quietly replace dem_age_cat = dem_age if dem_age_cat == .e & dem_age >= . & dem_age != .e    // carry the missing status of dem_age wherever age in years is delivered
                                                                                            // (its tag, or a blank that is tagged per survey below; s. 41)

* ---- age_cat3: common 3-class age (15-24, 25-44, 45+) from dem_age_cat where dem_age_cat3 is .e (SING delivers it)
quietly replace dem_age_cat3 = cond(dem_age_cat == 0, .c, cond(dem_age_cat == 1, 1, cond(inlist(dem_age_cat, 2, 3), 2, 3))) if dem_age_cat3 == .e & dem_age_cat < .
quietly replace dem_age_cat3 = dem_age_cat if dem_age_cat3 == .e & dem_age_cat >= . & dem_age_cat != .e    // carries .a/.b/.d and a still-untagged blank (tagged per survey below)

* ---- brthcntry_group: SIM (CBS definition) first generation -> country of the origin group, otherwise Netherlands
quietly replace dem_brthcntry = 6030 if dem_brthcntry == .e & _flat & inlist(dem_gen, 0, 2)
foreach pair in "1 6043" "2 5022" "3 5007" "4 7011" "5 6023" "6 5043" "7 5012" "8 6045" "9 6013" "10 7028" "11 6022" "90 6030" {
    gettoken g c : pair
    quietly replace dem_brthcntry = `c' if dem_brthcntry == .e & _flat & dem_gen == 1 & dem_eth == `g'
}
quietly replace dem_brthcntry = .d if dem_brthcntry == .e & _flat & dem_gen == 1 & dem_eth < .    // 'other' / unknown origin group: country unknown
quietly replace dem_brthcntry = dem_gen if dem_brthcntry == .e & _flat & dem_gen >= . & dem_gen != .e   // generation unknown / not applicable: carry its tag
* brthcntry_src: provenance flag (1 observed in the household surveys, 2 inferred in the person samples)
quietly replace dem_brthcntry_src = cond(_flat, 2, cond(dem_brthcntry == .e, .e, 1))

* ---- routing_mig: did the CAPI script give this person the migrant-background routing?  (person samples)
quietly replace svy_routing_mig = 0 if _flat
foreach g in lang_prob_spk lang_prob_read iden_scale iden_orig5 int_crs int_nlcrs trn_house med_krant_orig_cat {
    capture confirm variable `g'
    if _rc continue
    quietly replace svy_routing_mig = 1 if _flat & (`g' < . | inlist(`g', .a, .b, .d))
}

* ---- cit_nl_orig: 1 Dutch only, 2 dual, 3 origin only, 4 neither; otherwise the missing status of the two questions
quietly replace nat_cit = 2  if nat_cit == .e & _flat & nat_nl == 1 & nat_orig == 1
quietly replace nat_cit = 1  if nat_cit == .e & _flat & nat_nl == 1 & nat_orig == 0
quietly replace nat_cit = 3  if nat_cit == .e & _flat & nat_nl == 0 & nat_orig == 1
quietly replace nat_cit = 4  if nat_cit == .e & _flat & nat_nl == 0 & nat_orig == 0
* no pair of answers: carry the missing status of the two questions (.c for the groups routed past them, .d unknown); a survey
* that does not ask them stays .e for every record (s. 41)
quietly replace nat_cit = nat_nl   if nat_cit == .e & _flat & nat_nl >= .   & nat_nl != .e
quietly replace nat_cit = nat_orig if nat_cit == .e & _flat & nat_orig >= . & nat_orig != .e

* ---- mode_video
quietly replace svy_mode = 3 if svy_video == 1

* ---- split_random: non-zero value of the eight random_* variables (SIM 2020 source file)
capture confirm file "$INT/sim2020_main.dta"
local has20 = (_rc == 0)
if `has20' {
    preserve
        use Volgnummer random_* using "$INT/sim2020_main.dta", clear
        gen double PERSNR = Volgnummer
        egen double _split = rowmax(random_*)
        quietly replace _split = .d if _split == 0 | _split == .
        gen byte svy_id = ${SVYID_sim2020}
        keep svy_id PERSNR _split
        tempfile split
        quietly save "`split'"
    restore
    quietly merge m:1 svy_id PERSNR using "`split'", nogen keep(master match)
    quietly replace svy_split = _split if svy_id == ${SVYID_sim2020}
    drop _split
}

* ---- kl9_route: SIM constructed/coarsened variables carry no routing code -> .c where the routing question says so
foreach rule in "dem_prtnr_bc_cbs dem_has_prtnr 0" "dem_prtnr_fa_bc_cbs dem_has_prtnr 0" "dem_prtnr_ma_bc_cbs dem_has_prtnr 0" ///
                "dem_prtnr_age_cat dem_has_prtnr 0" "edu_abr_att_lvl3 edu_abr 0" "edu_cur_lvl3 edu_enr 0" "edu_nl_att_lvl3 edu_nl 0" ///
                "lab_ind_sbi08 lab_emp 0" "svy_ncontact svy_mode 1" "mig_reg_days dem_gen 0" "mig_reg_days dem_gen 2" ///
                "mig_motive_ind_reg dem_gen 0" "mig_motive_ind_reg dem_gen 2" "edu_nl_att_lvl3 edu_nl c" "edu_abr_att_lvl3 edu_abr c" ///
                "edu_cur_lvl3 edu_enr c" "dem_prtnr_age_cat dem_prtnr_cores 0" "lab_ind_sbi08 lab_emptype 2" "lab_ind_sbi08 lab_emp c" {
    gettoken t rest : rule
    gettoken cv val : rest
    local val = strtrim("`val'")
    if "`val'" == "c" local hit "`cv' == .c"
    else local hit "`cv' == `val'"
    quietly replace `t' = .c if _flat & (`t' == . | `t' == .d) & `hit'
}
* CBS-derived motive ranks: system-missing = motive not among the presumed motives -> .c
foreach t in mig_mot_arb_reg mig_mot_asi_reg mig_mot_gez_reg mig_mot_stu_reg {
    quietly replace `t' = .c if _flat & `t' == .
}

* ---- rel_merge20: SIM 2020 second religion list (religie2_kl -> value map of target rel_den_det20b)
if `has20' {
    preserve
        use Volgnummer religie2_kl using "$INT/sim2020_main.dta", clear
        gen double PERSNR = Volgnummer
        impd_harmonize_var _rel2 religie2_kl rel_den_det20b sim2020
        gen byte svy_id = ${SVYID_sim2020}
        keep svy_id PERSNR _rel2
        tempfile rel2
        quietly save "`rel2'"
    restore
    quietly merge m:1 svy_id PERSNR using "`rel2'", nogen keep(master match)
    quietly replace rel_den_det = _rel2 if svy_id == ${SVYID_sim2020} & rel_den_det >= . & _rel2 < .
    drop _rel2
}
* ---- rel_none: SIM respondents without a religion -> 0 in rel_den_det / rel_den_cat
quietly replace rel_den_det = 0 if _flat & rel_any == 0
quietly replace rel_den_cat = 0 if _flat & rel_any == 0
* ---- rel_cat20: SIM 2020 categories from the detailed denomination
quietly replace rel_den_cat = 0 if svy_id == ${SVYID_sim2020} & rel_den_det == 0
quietly replace rel_den_cat = 1 if svy_id == ${SVYID_sim2020} & inrange(rel_den_det, 11, 19)
quietly replace rel_den_cat = 2 if svy_id == ${SVYID_sim2020} & inrange(rel_den_det, 21, 29)
quietly replace rel_den_cat = 3 if svy_id == ${SVYID_sim2020} & inrange(rel_den_det, 31, 39)
quietly replace rel_den_cat = 4 if svy_id == ${SVYID_sim2020} & (inrange(rel_den_det, 41, 98) | rel_den_det == 99)
quietly replace rel_den_cat = rel_den_det if svy_id == ${SVYID_sim2020} & rel_den_det >= .

* ---- cultural_only_e : SPVA persons with svy_proxy 8 received only the cultural-integration module, no mini
* questionnaire.  The mini-questionnaire targets (crosswalks/cultural_only_e.csv) were never put to them: their
* blanks are .e, not routing (decisions s. 34).  Runs before the relationship layer, so partner copies
* of cultural-only partners propagate .e, and before the final pass, which would otherwise tag them .c.
frame cw_culte: quietly count
if r(N) {
    frame cw_culte: quietly levelsof survey, local(cesvys) clean
    foreach s of local cesvys {
        frame cw_culte: quietly levelsof target if survey == "`s'", local(cets) clean
        local nval 0
        foreach t of local cets {
            capture confirm variable `t'
            if _rc continue
            quietly count if svy_id == ${SVYID_`s'} & svy_proxy == 8 & `t' < .
            local nval = `nval' + r(N)
            quietly replace `t' = .e if svy_id == ${SVYID_`s'} & svy_proxy == 8 & `t' == .
        }
        if `nval' {
            display as error "cultural_only_e `s': `nval' valid values in targets declared absent from the cultural-only instrument"
            error 9
        }
    }
}

* crosswalks/missing_overrides.csv (decisions s. 42) corrects a tag where a condition shows that it says the wrong thing.
* Generated rows: in a question put to every respondent (or to every respondent in the migrant routing) nobody has a reason
* to be left out, so a .c there becomes .d - and where 'not applicable' is an answer of such a question, the empty cell of
* LAS 2004/05 and SING 2009 becomes .d before the survey tag makes it .c (from_tag blank).  Declared rows: a code of the
* file that means something else for the persons the gate selects; from_tag valid: a value the file holds for persons to
* whom the variable does not apply (hh_inc_band SIM 2006, decisions s. 47).
capture program drop impd_miss_override
program define impd_miss_override
    args which
    frame cw_missovr: local nmo = _N
    local ncell = 0
    forvalues r = 1/`nmo' {
        frame cw_missovr: local frm = from_tag[`r']
        if ("`which'" == "blank") != ("`frm'" == "blank") continue
        frame cw_missovr: local t  = target[`r']
        frame cw_missovr: local s  = survey[`r']
        frame cw_missovr: local gv = gate_var[`r']
        frame cw_missovr: local gl = gate_values[`r']
        frame cw_missovr: local to = to_tag[`r']
        capture confirm variable `t'
        if _rc continue
        local cond "svy_id == ${SVYID_`s'}"
        if "`frm'" == "blank" local cond "`cond' & `t' == ."
        else if "`frm'" == "valid" local cond "`cond' & `t' < ."
        else local cond "`cond' & `t' == `frm'"
        * the gate: one variable with its values, or several parts joined by & on both sides ("lab_emptype&inc_ben" with
        * ".c&0": every part must hold); a value written as a tag (.c) selects the cells of the gate variable that carry it
        local gvr "`gv'"
        local glr "`gl'"
        while "`gvr'" != "" {
            gettoken g1 gvr : gvr, parse("&")
            if "`g1'" == "&" continue
            gettoken l1 glr : glr, parse("&")
            if "`l1'" == "&" gettoken l1 glr : glr, parse("&")
            local cond "`cond' & inlist(`g1', `l1')"
        }
        quietly count if `cond'
        local ncell = `ncell' + r(N)
        quietly replace `t' = `to' if `cond'
    }
    display as text "missing overrides (`which'): `ncell' cells"
end
* The rows for empty cells run here, before the relationship layer, so that a partner copy carries the corrected tag of
* the partner's own value (SPVN 2003: an unknown ethnic group is unknown in dem_prtnr_eth too), and once more in the
* final pass for cells that a later step leaves empty.
impd_miss_override blank

* ---- relationship layer (household surveys): id_prtnr link, partner_copy:<target>, has_prtnr_roster, prtnr_cores_roster
*      (definitions: code/crosswalk_builder/variables_links.py)
gen byte _hp = !_flat & inlist(dem_poshh, 0, 1)                           // head of household or partner of the head
bysort svy_id HHNUMMER: egen double _nhp = total(_hp)
bysort svy_id HHNUMMER: egen double _sumid = total(cond(_hp, id_person, 0))
quietly replace id_prtnr = cond(_flat, .e, .d)                            // (created as .e in 02) other members / ambiguous rosters: not identifiable
quietly replace id_prtnr = .c if _hp & _nhp == 1                          // head/partner without a second head/partner record
quietly replace id_prtnr = _sumid - id_person if _hp & _nhp == 2          // the other head/partner member's id (exact in double)
gen byte _haslink = id_prtnr < .
gen byte _amb = _hp & _nhp > 2
label values id_prtnr vs_missing
* partner's own values via a frame keyed by id_person
frame cw_vm: quietly levelsof rowid if regexm(derive, "partner_copy:"), local(prows)
local psrcs ""
foreach r of local prows {
    frame cw_vm: local dv = derive[`r']
    if regexm("`dv'", "partner_copy:([a-z0-9_]+)") local src = regexs(1)
    local psrcs "`psrcs' `src'"
}
local psrcs : list uniq psrcs
tempname pf
frame put id_person `psrcs', into(`pf')
frame `pf' {
    foreach v of local psrcs {
        rename `v' _p_`v'
    }
}
quietly frlink m:1 id_prtnr, frame(`pf' id_person) gen(_pfl)
foreach v of local psrcs {
    quietly frget _p_`v' = _p_`v', from(_pfl)
    quietly replace _p_`v' = .d if _p_`v' == .e & _haslink              // partner not interviewed: no information
}
foreach r of local prows {
    frame cw_vm: local t = target[`r']
    frame cw_vm: local dv = derive[`r']
    if regexm("`dv'", "partner_copy:([a-z0-9_]+)") local src = regexs(1)
    quietly replace `t' = _p_`src' if !_flat & `t' == .e & _haslink
    quietly replace `t' = .c if !_flat & inlist(`t', .e, .) & !_haslink & _hp & !_amb    // incl. untagged sysmis of a head-reported source
    quietly replace `t' = .d if !_flat & `t' == .e & !_haslink & !(_hp & !_amb)
}
* dem_has_prtnr / dem_prtnr_cores from the link and the LAT question
quietly replace dem_has_prtnr = cond(_haslink, 1, cond(dem_prtnr_lat == 1, 1, cond(_hp & !_amb, 0, .d))) if !_flat & dem_has_prtnr == .e
quietly replace dem_prtnr_cores = cond(_haslink, 1, cond(dem_prtnr_lat == 1, 0, cond(_hp & !_amb, .c, .d))) if !_flat & dem_prtnr_cores == .e
frame drop `pf'
drop _hp _nhp _sumid _haslink _amb _pfl _p_*

* ---- final pass: remaining system-missing values, tagged per survey (surveys.csv sysmis_tag): .d where the file codes
* routing explicitly (SIM 2006 - codes read from the portable file since v0.5.8, decisions s. 42 -, SIM 2011/2015/2020),
* .c where a blank means 'routed past the question or not applicable' (LAS, SING, and - since v0.5.3, decisions s. 31 -
* SPVA/SPVN, whose files code every informative kind of missing explicitly).  Runs last because the relationship layer above reads untagged system-missing in the household surveys.
impd_miss_override blank
frame cw_vm: quietly levelsof target if include_main == 1 & type != "str", local(numt) clean
foreach s in $SURVEYS {
    if "${SYSMIS_`s'}" == "" continue
    foreach t of local numt {
        capture confirm variable `t'
        if _rc continue
        quietly replace `t' = .${SYSMIS_`s'} if svy_id == ${SVYID_`s'} & `t' == .
    }
}
impd_miss_override tag

* ---- spvn_applicable_gaps (audit 25 Nov 2026, decisions s. 34).  Runs after the final pass, which tagged the
* cells .c.  (a) hh_size / hh_comp apply to every household, so a blank cannot be routing: known gaps are .d.
* (b) A benefit recipient or association member whose type item is system-missing keeps 'unknown', not 'no':
* the type variable and the 0-dummies of the wildcard become .d (the explicit -3/-4 codes are in the value map).
foreach t in hh_size hh_comp {
    quietly replace `t' = .d if svy_id == ${SVYID_spvn2003} & `t' == .c
}
quietly replace inc_ben_type = .d if svy_id == ${SVYID_spvn2003} & inc_ben == 1 & inc_ben_type == .c
foreach t in inc_ben01 inc_ben02 inc_ben03 inc_ben04 inc_ben05 inc_ben06 {
    quietly replace `t' = .d if svy_id == ${SVYID_spvn2003} & inc_ben == 1 & inc_ben_type >= . & `t' == 0
}
quietly replace soc_mem_type = .d if svy_id == ${SVYID_spvn2003} & soc_mem == 1 & soc_mem_type == .c
foreach t in soc_mem01 soc_mem02 soc_mem04 soc_mem06 soc_mem08 soc_mem09 soc_mem10 {
    quietly replace `t' = .d if svy_id == ${SVYID_spvn2003} & soc_mem == 1 & soc_mem_type >= . & `t' == 0
}
* (c) Unknown receipt/membership (parent .a) cannot establish non-receipt of any type: the wildcard's zeros in the
* type dummies become .a; the type variable stays .c (the type question was never reached). Decisions s. 35.
foreach t in inc_ben01 inc_ben02 inc_ben03 inc_ben04 inc_ben05 inc_ben06 {
    quietly replace `t' = .a if svy_id == ${SVYID_spvn2003} & inc_ben == .a & `t' == 0
}
foreach t in soc_mem01 soc_mem02 soc_mem04 soc_mem06 soc_mem08 soc_mem09 soc_mem10 {
    quietly replace `t' = .a if svy_id == ${SVYID_spvn2003} & soc_mem == .a & `t' == 0
}

* ---- emp_from_job (decisions s. 48): lab_emp where the deposit has no paid-work question.  LAS 2004/05, SIM 2006,
* SING 2009 and SIM 2011 do not deliver the question; who has paid work follows from who was asked the job questions:
* a valid position in the job (lab_emptype; LAS 2004/05: hours worked, lab_hrs_tot) -> 1; not applicable -> 0; any
* other missing status is carried.  Runs after the final pass, so the tags of the two inputs are final.
foreach s in las2004 sim2006 sing2009 sim2011 {
    if "${SVYID_`s'}" != "" {
        local j = cond("`s'" == "las2004", "lab_hrs_tot", "lab_emptype")
        tempvar todo
        quietly gen byte `todo' = svy_id == ${SVYID_`s'} & lab_emp >= .
        quietly replace lab_emp = cond(`j' < ., 1, cond(`j' == .c, 0, `j')) if `todo'
        drop `todo'
    }
}

* ---- dur_yr (decisions s. 49): mig_dur_nl = year of the interview minus the year of arrival, in every survey that
* delivers the year of arrival.  The year of the interview is svy_fw_yr where the deposit gives it (SIM 2011, SIM 2015),
* the survey year elsewhere.  Every missing status of mig_yr_arr is carried; a negative result (SPVA 2002: 3 persons
* who arrived in 2003) is .d.
quietly replace mig_dur_nl = cond(mig_yr_arr < ., cond(svy_fw_yr < ., svy_fw_yr, svy_year) - mig_yr_arr, mig_yr_arr)
quietly replace mig_dur_nl = .d if mig_dur_nl < 0

* ---- age_arr (decisions s. 50): mig_age_arr = age minus years of residence (dem_age - mig_dur_nl) where the deposit
* holds age in years and the year of arrival; a survey that delivers an age at migration keeps it (LAS 2004/05).  Runs
* after dur_yr.  -1 can only come from an arrival in the year of birth: 0.  Below -1 the reported age and the year of
* arrival contradict each other: .d.  The missing status of mig_dur_nl is carried, otherwise that of dem_age.
quietly gen byte _t = mig_age_arr == .e & dem_age != .e & mig_dur_nl != .e
quietly replace mig_age_arr = cond(mig_dur_nl >= ., mig_dur_nl, cond(dem_age >= ., dem_age, dem_age - mig_dur_nl)) if _t
quietly replace mig_age_arr = 0 if _t & mig_age_arr == -1
quietly replace mig_age_arr = .d if _t & mig_age_arr < -1
drop _t

* ---- bmi (decisions s. 49): hlth_bmi = weight in kg / (height in m)^2, not rounded; the square is written as a product
* so that R and Stata perform the same three operations.  Missing height: its status; otherwise missing weight: its
* status.  A result below 10 or above 100 (or a division by zero) comes from a recorded value that cannot be right: .d.
quietly replace hlth_bmi = cond(hlth_height_cm >= ., hlth_height_cm, cond(hlth_weight_kg >= ., hlth_weight_kg, hlth_weight_kg / ((hlth_height_cm / 100) * (hlth_height_cm / 100))))
quietly replace hlth_bmi = .d if hlth_bmi < 10 | (hlth_bmi > 100 & hlth_bmi < .) | hlth_bmi == .

* ---- roster_flag (decisions s. 53): svy_roster_flag marks the roster rows of the household surveys that may not be
* persons of the household.  1: the row has no age, no sex and no country of birth.  2: the row is one of nine child rows
* (position in the household 2) without an age in one household.  0: any other roster row.  .e in the person samples.
* No row is removed.  Runs after the final pass.
capture confirm variable svy_roster_flag
if _rc quietly gen double svy_roster_flag = .e
quietly gen byte _kid = !_flat & dem_age >= . & dem_poshh == 2
bysort svy_id HHNUMMER: egen double _nkid = total(_kid)
quietly replace svy_roster_flag = 0 if !_flat
quietly replace svy_roster_flag = 2 if _kid & _nkid == 9
quietly replace svy_roster_flag = 1 if !_flat & dem_age >= . & dem_sex >= . & dem_brthcntry >= .
drop _kid _nkid

* ---- cult_resp (decisions s. 54): svy_cult_resp, SPVA 2002.  The questionnaire hands blocks J to M of the main
* questionnaire to the partner in part of the households; the item that records who answered is not in the deposit.
* 2: the head (svy_resptype 1) has no answer to the first question of block J (att_ideal01 is .c); 1: the head has.
* One value per household, on every row of it; .e in the other surveys.
capture confirm variable svy_cult_resp
if _rc quietly gen double svy_cult_resp = .e
if "${SVYID_spva2002}" != "" {
    quietly gen byte _hc = svy_id == ${SVYID_spva2002} & svy_resptype == 1 & att_ideal01 == .c
    bysort svy_id HHNUMMER: egen double _pc = max(_hc)
    quietly replace svy_cult_resp = 1 + _pc if svy_id == ${SVYID_spva2002}
    drop _hc _pc
}

* ---- chd_from_n (decisions s. 55): dem_has_chd where the deposit has no yes/no question on children (SIM 2006, SING 2009).
* The number of children (dem_nchd) is recorded only for respondents with children: a number above zero -> 1; zero or
* 'not applicable' -> 0; any other missing status is carried.
foreach s in sim2006 sing2009 {
    if "${SVYID_`s'}" != "" {
        tempvar todo
        quietly gen byte `todo' = svy_id == ${SVYID_`s'} & dem_has_chd >= .
        quietly replace dem_has_chd = cond(dem_nchd < ., dem_nchd > 0, cond(dem_nchd == .c, 0, dem_nchd)) if `todo'
        drop `todo'
    }
}

* ---- fills (decisions s. 48, crosswalks/fills.csv): a finer harmonized measure gives the coarser one.  Per target and
* survey the rows are tried in order on the cells that have no value: the value of the source (and, where a second
* variable is named, its value) selects the target value.  mode absent (the survey does not deliver the target): a cell
* no row reaches takes the missing status of the source, then of the second variable, and .d when both hold a value the
* rows do not place.  mode gaps (the survey delivers the target): only the cells a row reaches change.  Runs last.
capture program drop impd_spec_cond
program define impd_spec_cond, rclass
    args v sp
    if "`sp'" == "*" {
        return local cond "`v' < ."
        exit
    }
    * regexs() must be read in a separate statement (macro expansion precedes execution)
    if regexm("`sp'", "^(-?[0-9.]+)-(-?[0-9.]+)$") {
        local lo = regexs(1)
        local hi = regexs(2)
        return local cond "inrange(`v', `lo', `hi')"
        exit
    }
    return local cond "`v' == `sp'"
end
frame cw_fills: local nfl = _N
local fprev ""
local fsrcs ""
forvalues r = 1/`nfl' {
    frame cw_fills: local t  = target[`r']
    frame cw_fills: local s  = survey[`r']
    frame cw_fills: local sv = source[`r']
    frame cw_fills: local sp = source_value[`r']
    frame cw_fills: local cv = cond_var[`r']
    frame cw_fills: local cp = cond_value[`r']
    frame cw_fills: local tv = target_value[`r']
    frame cw_fills: local md = mode[`r']
    frame cw_fills: local tn = target[`r' + 1]
    frame cw_fills: local sn = survey[`r' + 1]
    if "${SVYID_`s'}" == "" continue
    if "`t' `s'" != "`fprev'" {
        capture drop _fc
        capture drop _fd
        quietly gen byte _fc = svy_id == ${SVYID_`s'} & `t' >= .
        quietly gen byte _fd = 0
        local fprev "`t' `s'"
        local fsrcs ""
    }
    impd_spec_cond `sv' "`sp'"
    local cond "`r(cond)'"
    if "`cv'" != "" {
        impd_spec_cond `cv' "`cp'"
        local cond "`cond' & `r(cond)'"
    }
    capture drop _fh
    quietly gen byte _fh = _fc & !_fd & `cond'
    quietly replace `t' = `tv' if _fh
    quietly replace _fd = 1 if _fh
    drop _fh
    local fsrcs : list fsrcs | sv
    if "`cv'" != "" local fsrcs : list fsrcs | cv
    if "`t' `s'" != "`tn' `sn'" {
        if "`md'" == "absent" {
            foreach v of local fsrcs {
                quietly gen byte _fh = _fc & !_fd & `v' >= .
                quietly replace `t' = `v' if _fh
                quietly replace _fd = 1 if _fh
                drop _fh
            }
            quietly replace `t' = .d if _fc & !_fd
        }
        drop _fc _fd
    }
}

* ---- svy_* labels
label variable id_hh       "Unique household identifier (svy_key*1e9 + source household number)"
label variable id_prtnr    "id_person of the co-resident partner (household samples; relationship layer)"
label variable id_person   "Unique person identifier (svy_key*1e11 + person number; hh samples: id_hh*100 + member no.)"
label variable svy_id      "Survey (wave) identifier"
label variable svy_name    "Survey (wave) name"
label variable svy_year    "Fieldwork year"
label variable svy_resptype "Respondent type"
label values svy_id vs_survey
label values svy_resptype vs_resptype
label values svy_year vs_missing
drop _flat

quietly save "$INT/derived_all_stata.dta", replace
display as text "Derived variables added: `=_N' rows x `=c(k)' columns"
