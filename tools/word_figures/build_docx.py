"""Build the manuscript .docx files with native, editable figures.

Each PNG reference in the Markdown source is replaced by a native Word object
(chart with embedded data, shape group, or table) built from figure_data.json
and the results CSVs. Styles, margins and fonts come from reference/*.docx.

    python3 tools/word_figures/compute_figure_data.py   # when data/results change
    python3 tools/word_figures/build_docx.py
"""
import os
import re
import subprocess
import sys
import tempfile
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from figures import IMAGE_KEYS, ROOT, builders, panel_label  # noqa: E402
from ooxml import DocxPackage  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REF_DIR = os.path.join(HERE, "reference")

# (markdown source, figure font size in pt)
DOCS = [
    ("01_mimic/manuscript/manuscript.md", 9),
    ("01_mimic/reports/final_report.md", 10),
    ("02_idealist/manuscript/manuscript_idealist.md", 9),
    ("03_combined/manuscript/manuscript_combined.md", 9),
    ("03_combined/reports/final_report_combined.md", 10),
    ("03_combined/reports/progress_report_combined.md", 10),
]

# Word files with no Markdown source: (docx, figure font size in pt). On the first
# build each picture is swapped for a placeholder and the result is kept in
# reference/ as the template; later builds start from that template.
DOCX_DOCS = [
    ("01_mimic/proposal/formal_proposal_updated.docx", 9),
]

IMG = re.compile(r"!\[([^\]]*)\]\(([^)\s]+)\)(\{[^}]*\})?")
PANEL = re.compile(r"^(?:Figure|Table) \d+([A-Z]) — (.+)$")


W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
STYLE_ORDER = ["name", "aliases", "basedOn", "next", "link", "autoRedefine", "hidden", "uiPriority",
               "semiHidden", "unhideWhenUsed", "qFormat", "locked", "personal", "personalCompose",
               "personalReply", "rsid", "pPr", "rPr", "tblPr", "trPr", "tcPr", "tblStylePr"]


def fix_style_order(xml):
    """Put each w:style's children in schema order (an earlier spacing patch
    inserted w:pPr ahead of w:name)."""
    from lxml import etree
    root = etree.fromstring(xml)
    rank = {f"{W}{n}": i for i, n in enumerate(STYLE_ORDER)}
    for st in root.iter(f"{W}style"):
        kids = list(st)
        for k in kids:
            st.remove(k)
        for k in sorted(kids, key=lambda e: rank.get(e.tag, len(rank))):
            st.append(k)
    return etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)


def make_reference(docx_path, ref_path):
    """Strip a previously built docx down to its styles and page setup."""
    with zipfile.ZipFile(docx_path) as z:
        files = {n: z.read(n) for n in z.namelist() if not n.startswith("word/media/")}
    doc = files["word/document.xml"].decode("utf8")
    sect = re.findall(r"<w:sectPr\b.*?</w:sectPr>", doc, re.S)
    root = re.search(r"^.*?<w:body>", doc, re.S).group(0)
    files["word/document.xml"] = (root + "<w:p/>" + (sect[-1] if sect else "") + "</w:body></w:document>").encode()
    rels = files["word/_rels/document.xml.rels"].decode("utf8")
    files["word/_rels/document.xml.rels"] = re.sub(r'<Relationship\b[^>]*Target="media/[^"]*"[^>]*/>', "",
                                                   rels).encode()
    files["word/styles.xml"] = fix_style_order(files["word/styles.xml"])
    os.makedirs(os.path.dirname(ref_path), exist_ok=True)
    with zipfile.ZipFile(ref_path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            z.writestr(n, b)


def preprocess(md):
    """Swap each image for a placeholder; return (markdown, panel labels)."""
    labels = []

    def repl(m):
        alt, key = m.group(1).strip(), IMAGE_KEYS[os.path.basename(m.group(2))]
        out = "\n\n"
        pm = PANEL.match(alt)
        if pm:
            labels.append((pm.group(1), pm.group(2)))
            out += f"NATIVEFIG_label{len(labels) - 1}\n\n"
        out += f"NATIVEFIG_{key}\n\n"
        if not pm and len(alt) > 40:
            out += f'::: {{custom-style="Image Caption"}}\n{alt}\n:::\n\n'
        return out

    return IMG.sub(repl, md), labels


def build(md_rel, pt):
    md_path = os.path.join(ROOT, md_rel)
    out_path = md_path[:-3] + ".docx"
    ref = os.path.join(REF_DIR, os.path.basename(out_path))
    if not os.path.exists(ref):
        make_reference(out_path, ref)
    with open(md_path) as f:
        md, labels = preprocess(f.read())
    blds = builders(pt)
    for i, (letter, title) in enumerate(labels):
        blds[f"label{i}"] = lambda pkg, lt=letter, t=title: panel_label(lt, t, pt)
    with tempfile.TemporaryDirectory() as tmp:
        src, mid = os.path.join(tmp, "src.md"), os.path.join(tmp, "mid.docx")
        with open(src, "w") as f:
            f.write(md)
        subprocess.run(["pandoc", src, "-f", "markdown", "-t", "docx", "--reference-doc", ref, "-o", mid],
                       check=True, cwd=os.path.dirname(md_path))
        pkg = DocxPackage(mid)
        pkg.replace_placeholders(blds)
        pkg.save(out_path)
    print(f"  {md_rel[:-3]}.docx  ({pkg.n_charts} native charts)")


PIC_PARA = re.compile(r"<w:p\b(?:(?!</w:p>).)*?<pic:cNvPr\b[^>]*\bname=\"([^\"]+)\"(?:(?!</w:p>).)*?</w:p>", re.S)


def make_docx_template(docx_path, tpl_path):
    """Replace every picture paragraph with a NATIVEFIG placeholder and drop the image parts."""
    with zipfile.ZipFile(docx_path) as z:
        files = {n: z.read(n) for n in z.namelist()}
    doc = files["word/document.xml"].decode("utf8")
    keys = []

    def repl(m):
        base = re.sub(r"^\d+-", "", os.path.basename(m.group(1)))
        keys.append(IMAGE_KEYS[base])
        return f"<w:p><w:r><w:t>NATIVEFIG_{keys[-1]}</w:t></w:r></w:p>"

    doc = PIC_PARA.sub(repl, doc)
    if "<w:drawing>" in doc and "<pic:pic" in doc:
        raise RuntimeError(f"{docx_path}: picture left that the template pattern did not match")
    files["word/document.xml"] = doc.encode("utf8")
    rels = files["word/_rels/document.xml.rels"].decode("utf8")
    files["word/_rels/document.xml.rels"] = re.sub(r'<Relationship\b[^>]*Target="media/[^"]*"[^>]*/>', "",
                                                   rels).encode()
    os.makedirs(os.path.dirname(tpl_path), exist_ok=True)
    with zipfile.ZipFile(tpl_path, "w", zipfile.ZIP_DEFLATED) as z:
        for n, b in files.items():
            if not n.startswith("word/media/"):
                z.writestr(n, b)
    return keys


def build_from_docx(docx_rel, pt):
    out_path = os.path.join(ROOT, docx_rel)
    tpl = os.path.join(REF_DIR, os.path.basename(out_path))
    if not os.path.exists(tpl):
        make_docx_template(out_path, tpl)
    pkg = DocxPackage(tpl)
    pkg.replace_placeholders(builders(pt))
    pkg.save(out_path)
    print(f"  {docx_rel}  ({pkg.n_charts} native charts)")


def main():
    targets = sys.argv[1:] or [d for d, _ in DOCS] + [d for d, _ in DOCX_DOCS]
    for md_rel, pt in DOCS:
        if md_rel in targets:
            build(md_rel, pt)
    for docx_rel, pt in DOCX_DOCS:
        if docx_rel in targets:
            build_from_docx(docx_rel, pt)


if __name__ == "__main__":
    main()
