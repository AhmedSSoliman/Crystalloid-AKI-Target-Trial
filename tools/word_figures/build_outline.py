"""Append the combined paper's figures and tables to the editorial outline form.

Every figure is a native Word object (chart with embedded data, shape group or
table), built by the same code as manuscript_combined.docx. The filled form
without the appendix is kept in reference/ as the template, so reruns do not
duplicate the appendix.

    python3 tools/word_figures/build_outline.py
"""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import ROOT, builders, panel_label  # noqa: E402
from ooxml import DocxPackage, para, run, table  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "03_combined", "manuscript", "Manuscript_Outline_CausalAI.docx")
TPL = os.path.join(HERE, "reference", "Manuscript_Outline_CausalAI.docx")
MD = os.path.join(ROOT, "03_combined", "manuscript", "manuscript_combined.md")
PT = 9

# (caption, [(panel letter or None, panel title, builder key)])
FIGURES = [
    ("Figure 1. Cohort flow diagrams.",
     [("A", "MIMIC-IV (critical care)", "mimic_flow"), ("B", "IDEALIST (perioperative surgery)", "idl_flow")]),
    ("Figure 2. Covariate balance before and after IPTW. All |SMD| < 0.1 after weighting in both cohorts.",
     [("A", "MIMIC-IV (critical care)", "mimic_love"), ("B", "IDEALIST (perioperative surgery)", "idl_love")]),
    ("Figure 3. Propensity-score overlap. Dashed lines mark the trimming bounds (0.05, 0.95).",
     [("A", "MIMIC-IV (critical care)", "mimic_ps"), ("B", "IDEALIST (perioperative surgery)", "idl_ps")]),
    ("Figure 4. Primary AIPW risk differences, MIMIC-IV vs IDEALIST, with 95% bootstrap CIs and E-values.",
     [(None, "", "comb_primary")]),
    ("Figure 5. Cross-cohort forest plot of the shared sensitivity analyses. Rows alternate MIMIC-IV and "
     "IDEALIST; red marks statistically significant estimates.",
     [(None, "", "comb_forest")]),
    ("Figure 6. Subgroup forest plots.",
     [("A", "MIMIC-IV by ICU type and sex", "mimic_sub"), ("B", "IDEALIST by surgical service and sex", "idl_sub")]),
    ("Figure 7. Competing-risks cumulative incidence of AKI and death by fluid group.",
     [("A", "MIMIC-IV (critical care)", "mimic_cif"), ("B", "IDEALIST (perioperative surgery)", "idl_cif")]),
    ("Figure 8. eICU multicenter replication (90 hospitals): AIPW risk differences with 95% hospital-cluster "
     "bootstrap CIs.", [(None, "", "eicu_forest")]),
]
SUPPLEMENT = [
    ("Figure S1. Prespecified causal DAG.", [(None, "", "mimic_dag")]),
    ("Figure S2. E-value sensitivity to unmeasured confounding.",
     [("A", "MIMIC-IV", "mimic_evalue"), ("B", "IDEALIST", "idl_evalue")]),
    ("Figure S3. 1:1 propensity-score matching in MIMIC-IV.",
     [("A", "Propensity-score overlap before and after matching", "mimic_match_ps"),
      ("B", "Covariate balance before and after matching", "mimic_match_bal")]),
]


def caption(text):
    return para(run(text, PT + 1, italic=True), keep_next=False, before=60, after=240)


def heading(text, page_break=False):
    br = '<w:r><w:br w:type="page"/></w:r>' if page_break else ""
    return para(br + run(text, 14, bold=True, color="2F5496"), keep_next=True, after=120)


def table2():
    md = open(MD, encoding="utf8").read()
    block = re.search(r"\*\*Table 2\.\*\*.*?\n\n((?:\|[^\n]*\|\n)+)", md, re.S).group(1)
    lines = [ln for ln in block.strip().splitlines() if not re.match(r"^\|[-| ]+\|$", ln)]
    rows = []
    for k, ln in enumerate(lines):
        cells = [c.strip() for c in ln.strip("|").split("|")]
        row = []
        for j, c in enumerate(cells):
            bold = c.startswith("**")
            row.append({"text": c.strip("*"), "bold": bold or k == 0, "color": "B71C1C" if bold else "1A1A1A",
                        "align": "left" if j == 0 else "center"})
        rows.append(row)
    return table(rows, [2700, 1400, 1900, 1500, 1900], pt=PT)


def build_appendix(blds):
    out = [heading("Figures and Tables (current draft)", page_break=True),
           para(run("All figures and tables below are native Word objects: charts open their data with "
                    "right-click, Edit Data; diagrams and forest plots are editable shape groups.", PT + 1,
                    italic=True, color="595959"), after=200)]
    keys = []

    def figs(items):
        for cap, panels in items:
            for letter, title, key in panels:
                if letter:
                    out.append(panel_label(letter, title, PT))
                out.append(f"<w:p><w:r><w:t>NATIVEFIG_{key}</w:t></w:r></w:p>")
                keys.append(key)
            out.append(caption(cap))

    figs(FIGURES)
    out.append(heading("Tables"))
    out.append(para(run("Table 1. Unified baseline characteristics, balance and primary results for both cohorts.",
                        PT + 1, bold=True), keep_next=True, after=80))
    out.append("<w:p><w:r><w:t>NATIVEFIG_comb_table1</w:t></w:r></w:p>")
    out.append(para(run("Table 2. Sensitivity analyses in both cohorts (risk differences in percentage points; "
                        "Fine-Gray row shows sHR). Red bold marks statistically significant estimates.",
                        PT + 1, bold=True), keep_next=True, before=240, after=80))
    out.append(table2())
    out.append(para(run("Note: several IDEALIST intervals do not contain their point estimates and are being "
                        "rechecked (see Overall Timeline).", PT, italic=True, color="595959"), before=60, after=200))
    out.append(heading("Supplementary figures", page_break=True))
    figs(SUPPLEMENT)
    return "".join(out)


def main():
    if not os.path.exists(TPL):
        shutil.copy(OUT, TPL)
    pkg = DocxPackage(TPL)
    blds = builders(PT)
    appendix = build_appendix(blds)
    sect = pkg.doc.rfind("<w:sectPr")
    pkg.doc = pkg.doc[:sect] + appendix + pkg.doc[sect:]
    pkg.replace_placeholders(blds)
    pkg.save(OUT)
    print(f"  {os.path.relpath(OUT, ROOT)}  ({pkg.n_charts} native charts)")


if __name__ == "__main__":
    main()
