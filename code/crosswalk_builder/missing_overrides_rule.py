"""The rule that generates the rows of missing_overrides.csv: 'not applicable' (.c) needs a reason (decisions s. 42).

One function of plain inputs, called by build.py on the public variables and usable as it stands by the
registry-linked IMPD on targets that only the CBS files fill (handed over on 4 Dec 2026; in the builder since v0.5.10).
The declared rows (surveys/<key>.py, MISSING_OVERRIDES) are not generated here: they are written by hand where a code
of the file means something else for the persons a gate selects.

The rule, for a numeric variable of the main file in a person sample (not the household surveys, whose universes are
stated per questionnaire):
  1. Take the universe statement of the variable for that survey.  Only two openings count:
       'All respondents (' or 'All respondents,'                          -> no gate
       'Respondents with a migration background (' or '...,'               -> gate svy_routing_mig = 1
     (the second also with '(not asked to the native Dutch reference sample)' before the bracket or comma).
     Any other universe names a condition of its own and gets no row.
  2. If 'not applicable' is not an answer of the question, nobody in that group has a reason to be left out:
       from_tag .c -> to_tag .d      (applied after the survey's system-missing tag)
  3. If 'not applicable' is an answer (printed among the answer options, or a positive code so labelled), that answer
     has a code of its own.  In a file that leaves cells empty and tags them .c (sysmis_tag 'c') the empty cell is
     still an unanswered question:
       from_tag blank -> to_tag .d   (applied before the survey tag, and before any layer that copies values)
     In a file whose empty cells are tagged .d already, no row is needed.

The universe drives the tag.  A universe that says 'All respondents' for a question that was in fact routed turns real
'not applicable' into .d, so every universe is held against the data (R check 21: the share of .c in the stated
group), and a universe that names everybody wrongly is corrected where it is declared.
"""
import re

NVT = re.compile(r"niet van toepassing|n\.v\.t|\bnvt\b|geen van toepassing", re.I)
ALL = re.compile(r"All respondents ?[\(,]")
MIG = re.compile(r"Respondents with a migration background( \(not asked to the native Dutch reference sample\))? ?[\(,]")
FIELDS = ["target", "survey", "from_tag", "gate_var", "gate_values", "to_tag", "basis"]


def universe_segment(universe, survey_label):
    """The part of a universe statement that names the survey ('...; ... (SIM 2006); ...'), or the whole statement."""
    parts = [p.strip() for p in re.split(r";(?![^()]*\))", universe)]
    q = [p for p in parts if survey_label in p]
    return " / ".join(q) if q else universe


def nvt_is_answer(answer_options, value_labels):
    """'Not applicable' is an answer: printed among the answer options of a source question, or the label of a positive
    code of a source variable.  answer_options: list of str.  value_labels: list of {code: label}, codes as numbers
    (a code held as text is not read, as in the public builder)."""
    if any(NVT.search(a or "") for a in answer_options):
        return True
    return any(NVT.search(str(l)) and not isinstance(c, str) and c > 0 for vl in value_labels for c, l in vl.items())


def generate(questions, surveys, gate_var="svy_routing_mig", gate_value="1"):
    """questions: one dict per variable and survey, in the order the rows are wanted:
           target          harmonized variable name (numeric, in the main file, with a source in that survey)
           survey          survey key
           universe        the variable's universe statement (all surveys; the survey's segment is taken here)
           answer_options  list of str: the printed answer options of each source question in that survey
           value_labels    list of {code: label}: the value labels of each source variable in that survey
       surveys: {key: {"label": name used in the universe statements ('SIM 2006'), "sysmis_tag": 'c' or 'd',
                       "flat": True for a person sample}}
       Returns the rows as dicts with the columns of missing_overrides.csv (FIELDS)."""
    rows = []
    for q in questions:
        s = surveys[q["survey"]]
        if not s.get("flat", True):
            continue
        u = universe_segment(q["universe"], s["label"])
        if ALL.match(u):
            gate, basis = ("", ""), "universe: all respondents; 'not applicable' is not an answer of the question"
        elif MIG.match(u):
            gate, basis = (gate_var, gate_value), "universe: respondents with a migration background; 'not applicable' is not an answer of the question"
        else:
            continue
        if nvt_is_answer(q.get("answer_options", []), q.get("value_labels", [])):
            if s["sysmis_tag"] == "c":
                rows.append(dict(target=q["target"], survey=q["survey"], from_tag="blank", gate_var=gate[0], gate_values=gate[1], to_tag=".d",
                                 basis=basis.split(";")[0] + "; 'not applicable' is an answer with a code of its own, an empty cell is not that answer"))
            continue
        rows.append(dict(target=q["target"], survey=q["survey"], from_tag=".c", gate_var=gate[0], gate_values=gate[1], to_tag=".d", basis=basis))
    return rows


if __name__ == "__main__":
    demo = generate(
        [dict(target="x_all", survey="sim2006", universe="All respondents (SIM 2006)", answer_options=["1 ja 2 nee"], value_labels=[{1: "ja", 2: "nee", -5: "niet van toepassing"}]),
         dict(target="x_nvt", survey="sing2009", universe="Respondents with a migration background (SING 2009)", answer_options=["1 ja 2 nee 8 niet van toepassing"], value_labels=[]),
         dict(target="x_gate", survey="sim2006", universe="Respondents with a partner (SIM 2006)", answer_options=[], value_labels=[])],
        {"sim2006": dict(label="SIM 2006", sysmis_tag="d", flat=True), "sing2009": dict(label="SING 2009", sysmis_tag="c", flat=True)})
    for r in demo:
        print(r)
