"""Declared universe groups (decisions s. 59): the group a Universe statement names, as a condition on harmonized variables.

The Universe bullet of the codebook says, per survey, to whom a question was put.  Until v0.6.0 three checks held a part
of these statements against the data (the statements that open with 'All respondents', with 'Respondents with a migration
background' and with 'First-generation respondents').  This module reads every statement: build.py writes one row per
variable and survey to crosswalks/universe_groups.csv, universe_eval() in code/R/00_setup.R counts the persons inside and
outside the group who have an answer (docs/universe_check.csv), 05_codebook prints the outcome under the statement and
check 24 of 99_checks.R fails when a statement stops holding.

kind    exact    the statement names a standard group and nothing more: the persons with an answer should be that group
        within   the statement opens with a standard group and narrows it in words ('... who follow a course'): the
                 persons with an answer must lie inside the group; how many of the group they are is reported
        none     the statement names a condition that no harmonized variable carries: the number of persons with an
                 answer is reported
group   the condition: terms 'variable in {values}' joined by ' & '; a value is a code or a missing tag (.a to .e).
        Empty with kind exact = every person of the survey.
basis   statement (read from the wording), declared (G below or in a variables module), routing (the statement names a
        condition no variable carries, and the group is the persons the translated routing gates of the question admit)
routing the printed routing condition of the question, where every source of the variable carries the same translated
        gates (wording.csv routing_gates), in the same grammar.  Persons of the group outside it were routed past the
        question by a condition the questionnaire prints.

How a statement is read
  1. a declaration G(target, survey, group, kind) made below or in a variables module;
  2. a variable and code named in parentheses in the statement itself: '(edu_ft 0)', '(lab_lf 1)', '(svy_split = 1)';
  3. the opening words (PHRASES), e.g. 'Respondents with a partner' = dem_has_prtnr in {1}.  What follows the opening
     decides the kind: nothing, or an explanation in parentheses or after a colon = exact; other words = within.
"""
import re

DECLARED = {}          # (target, survey) -> (group, kind)


def G(target, survey, group, kind="exact"):
    """Declare the group of one statement by hand (the statement's wording is not one the phrase table reads)."""
    assert kind in ("exact", "within", "none"), kind
    assert kind == "none" or all(re.match(TERM, t) for t in group.split(" & ") if t), group
    DECLARED[(target, survey)] = (group, kind)


TERM = r"^[a-z][a-z0-9_]* (in \{[0-9.a-e,-]+\}|(>=|<=|>|<) -?[0-9.]+)$"
ETH = {"turkish": 1, "moroccan": 2, "surinamese": 3, "antillean/aruban": 4, "antillean": 4, "caribbean-dutch": 4, "afghan": 5, "iraqi": 6, "iranian": 7,
       "former yugoslav": 8, "somali": 9, "polish": 10, "chinese": 11, "native dutch": 90}
_ETHNAMES = r"(?:Turkish|Moroccan|Surinamese|Antillean/Aruban|Antillean|Caribbean-Dutch|Afghan|Iraqi|Iranian|Former Yugoslav|Somali|Polish|Chinese|native Dutch)"
_RE_ETH = re.compile(r"^((?:" + _ETHNAMES + r"(?:, | and )?)+) (respondents|women|men|Muslim respondents)")
MIG = "svy_routing_mig in {1}"
# whole statements (survey list stripped) that name two standard groups at once
COMPOUND = {
    "Employed respondents with a migration background": "lab_emp in {1} & " + MIG,
    "Respondents with a migration background living with a partner": MIG + " & dem_prtnr_cores in {1}",
    "Respondents with a migration background who have children": MIG + " & dem_has_chd in {1}",
    "Respondents with a partner, migration background": "dem_has_prtnr in {1} & " + MIG,
    "Respondents with children, migration background": "dem_has_chd in {1} & " + MIG,
    "Muslim women": "rel_den_cat in {2} & dem_sex in {2}",
    "Muslim and Christian respondents": "rel_den_cat in {2,3}",
    "Muslim and Christian respondents in group B": "rel_den_cat in {2,3} & svy_split in {2}",
    "Respondents without paid work who ever worked": "lab_emp in {0} & lab_everwork in {1}",
    "Group A respondents with a migration background": "svy_split in {1} & " + MIG,
    "Split-half group A (svy_split = 1), SIM 2020 (migration background only)": "svy_split in {1} & " + MIG,
    "Respondents in the labour force": "lab_lf3 in {1,2}",
    "Household members aged 15 or older": "dem_age_cat3 in {1,2,3}",
    "Interviewed persons with paid work": "svy_resptype in {1,2} & lab_emp in {1}",
    "Interviewed persons who are employees": "svy_resptype in {1,2} & lab_emptype in {1}",
    "Interviewed persons without paid work": "svy_resptype in {1,2} & lab_emp in {0}",
    "Heads of household with children": "svy_resptype in {1} & dem_has_chd in {1}",
    "Heads of household who are employees": "svy_resptype in {1} & lab_emptype in {1}",
}
# (family, opening, group).  Order matters: the first opening that matches is taken.
PHRASES = [
    ("household members", r"All household members(?: \(roster\))?", ""),
    ("interviewed persons", r"All interviewed persons(?: aged 12\+ \(main and mini questionnaire\))?", "svy_resptype in {1,2}"),
    ("interviewed persons", r"Interviewed persons(?: aged 12\+)?", "svy_resptype in {1,2}"),
    ("heads of household", r"Heads of household(?! and| \(own report)(?: \(main questionnaire\))?", "svy_resptype in {1}"),
    ("other interviewed members", r"Other interviewed household members aged 12\+", "svy_resptype in {2}"),
    ("all respondents", r"(?:All respondents(?! except)|Individually sampled respondents|All persons)", ""),
    ("migration background", r"Respondents with a migration background(?!, and native)", MIG),
    ("first generation", r"First-generation respondents", "dem_gen in {1}"),
    ("native Dutch", r"Native Dutch respondents", "svy_routing_mig in {0}"),
    ("religious", r"Religious respondents", "rel_any in {1}"),
    ("Muslim", r"Muslim respondents", "rel_den_cat in {2}"),
    ("employed", r"(?:Employed respondents|Respondents with paid work(?!, a benefit| or a benefit))", "lab_emp in {1}"),
    ("employees", r"Employees", "lab_emptype in {1}"),
    ("self-employed", r"Self-employed respondents", "lab_emptype in {2,3}"),
    ("without paid work", r"Respondents without paid work(?! or )", "lab_emp in {0}"),
    ("living with a partner", r"Respondents living with a partner", "dem_prtnr_cores in {1}"),
    ("with a partner", r"Respondents with a partner", "dem_has_prtnr in {1}"),
    ("with children", r"Respondents with children", "dem_has_chd in {1}"),
    ("split half A", r"(?:Split-half group A \(svy_split = 1\)|Group A respondents)", "svy_split in {1}"),
    ("split half B", r"(?:Split-half group B \(svy_split = 2\)|Group B respondents)", "svy_split in {2}"),
    ("women", r"Women", "dem_sex in {2}"),
]
# what may follow an opening without narrowing the group: an explanation in parentheses, after a colon or semicolon,
# persons named in addition (', and 12 respondents of the native Dutch reference sample'), a survey named in words
_EXPLAIN = re.compile(r"^(?:$| ?\(|: |; |, incl\.|, and \d|, \d[\d,]* (?:of|respondents?)|, (?:SPVA|SPVN|LAS|SIM|SING) \d{4}|, own group last)")
_VARCODE = re.compile(r" ?\(([a-z][a-z0-9_]*[a-z0-9]) (?:= )?([0-9]+)\)")


def classify(text, targets):
    """(kind, group, family) of one statement (survey list already stripped)."""
    t = text.strip()
    if t in COMPOUND:
        return "exact", COMPOUND[t], "two groups"
    named = [f"{m.group(1)} in {{{m.group(2)}}}" for m in _VARCODE.finditer(t) if m.group(1) in targets and m.group(1) != "svy_split"]
    t2 = _VARCODE.sub(lambda m: "" if m.group(1) in targets and m.group(1) != "svy_split" else m.group(0), t).strip()
    e = _RE_ETH.match(t2)
    if e:
        codes = sorted({ETH[a.lower()] for a in re.split(r", | and ", e.group(1))})
        gate = ["dem_eth in {%s}" % ",".join(map(str, codes))]
        gate += {"women": ["dem_sex in {2}"], "men": ["dem_sex in {1}"], "Muslim respondents": ["rel_den_cat in {2}"]}.get(e.group(2), [])
        fam, rem = "origin group", t2[e.end():]
    else:
        hit = next(((f, re.match(rx, t2), g) for f, rx, g in PHRASES if re.match(rx, t2)), None)
        if hit is None:
            return ("exact", " & ".join(named), "named variable") if named and not re.search(r"\b(except|who|whose)\b", t2) else ("none", "", "")
        fam, rem, gate = hit[0], t2[hit[1].end():], ([hit[2]] if hit[2] else [])
    if named and not re.search(r"\b(except|who|whose|and)\b", rem):       # the words after the opening are the named variable
        return "exact", " & ".join(gate + named), fam
    return ("exact" if _EXPLAIN.match(rem) else "within"), " & ".join(gate + named), fam


_GATE_SEP = re.compile(r";\s*(?=[a-z0-9_]+ (?:in \{|is \{|[<>]=? ))")
_GATE = re.compile(r"^([a-z0-9_]+) (?:(in|is) (\{[^}]*\})|((?:>=|<=|>|<) -?[0-9.]+))")
_NVT = re.compile(r"niet van toepassing|n\.v\.t|\bnvt\b|geen van toepassing", re.I)


def routing_group(wrows):
    """The translated routing gates of a variable in one survey, in the group grammar; '' unless all its sources agree."""
    gs = {w["routing_gates"].strip() for w in wrows}
    if len(gs) != 1 or "" in gs:
        return ""
    terms = []
    for g in _GATE_SEP.split(gs.pop()):
        m = _GATE.match(g.strip())
        if not m:
            return ""
        terms.append(f"{m.group(1)} in {m.group(3)}" if m.group(3) else f"{m.group(1)} {m.group(4)}")
    return " & ".join(terms)


def rows(vm_rows, statements, wording_rows, keys, flat):
    """One row per variable and survey that carries it."""
    targets = {r["target"] for r in vm_rows}
    by_ts = {}
    for w in wording_rows:
        by_ts.setdefault((w["target"], w["survey"]), []).append(w)
    out = []
    for r in vm_rows:
        if str(r.get("include_main", "1")) != "1":
            continue
        for k in keys:
            if r[f"avail_{k}"] == "not collected":
                continue
            st = statements.get((r["target"], k), r["universe_en"])
            kind, group, fam = classify(st, targets)
            basis = "statement"
            if (r["target"], k) in DECLARED:
                group, kind = DECLARED[(r["target"], k)]; fam, basis = "declared", "declared"
            if k in flat and re.search(r"svy_resptype in \{[12,]+\}", group):       # household wording in a person sample
                kind, group, fam = "none", "", ""
            ws = by_ts.get((r["target"], k), [])
            rg = routing_group(ws) if ws else ""
            if kind == "none" and rg and (r["target"], k) not in DECLARED:      # no group in the statement: the persons the printed routing admits
                kind, group, fam, basis = "within", rg, "printed routing", "routing"
            out.append(dict(target=r["target"], survey=k, statement=st, kind=kind, family=fam, basis=basis if kind != "none" else "", group=group,
                            routing=rg,
                            routing_printed=int(any((w["routing"] + w["routing_script"] + w["routing_note"]).strip() for w in ws)),
                            nvt_answer=int(any(_NVT.search(w["answer_options"] + " " + w["value_labels_nl"]) for w in ws))))
    for (t, k) in DECLARED:
        assert any(o["target"] == t and o["survey"] == k for o in out), f"universe group declared for {t}/{k}, which the survey does not carry"
    return out
