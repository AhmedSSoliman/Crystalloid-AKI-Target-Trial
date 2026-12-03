"""Minimal OOXML writers for native, editable Word content.

- Group: a DrawingML shape group (boxes, lines, arrows, markers, text boxes)
  placed inline in a paragraph; every element stays selectable and editable.
- scatter_chart / bar_chart: native Word charts with an embedded workbook, so the data
  can be edited in Word via "Edit Data".
- table: a native Word table.
- DocxPackage: adds chart parts to a .docx and swaps placeholder paragraphs.
"""
import io
import re
import zipfile
from xml.sax.saxutils import escape

import openpyxl

EMU = 914400
FONT = "Arial"
NSMAP = {
    "wp": "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
    "wpg": "http://schemas.microsoft.com/office/word/2010/wordprocessingGroup",
    "pic": "http://schemas.openxmlformats.org/drawingml/2006/picture",
}
URI_GROUP = "http://schemas.microsoft.com/office/word/2010/wordprocessingGroup"
URI_CHART = "http://schemas.openxmlformats.org/drawingml/2006/chart"
REL_CHART = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/chart"
REL_PACKAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/package"
CT_CHART = "application/vnd.openxmlformats-officedocument.drawingml.chart+xml"
CT_XLSX = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def emu(inches):
    return int(round(inches * EMU))


def attr(s):
    return escape(s, {'"': "&quot;"})


def hexc(c):
    return c.lstrip("#").upper()


def text_width(s, pt):
    """Rough Arial width estimate in inches."""
    return len(s) * 0.53 * pt / 72


# ── Paragraph / run helpers ────────────────────────────────────────────────
def run(text, pt, bold=False, italic=False, color="1A1A1A", sup=False):
    rpr = (f'<w:rFonts w:ascii="{FONT}" w:hAnsi="{FONT}" w:cs="{FONT}"/>'
           + ("<w:b/><w:bCs/>" if bold else "") + ("<w:i/><w:iCs/>" if italic else "")
           + f'<w:color w:val="{hexc(color)}"/><w:sz w:val="{int(pt * 2)}"/><w:szCs w:val="{int(pt * 2)}"/>'
           + ('<w:vertAlign w:val="superscript"/>' if sup else ""))
    return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(runs, align="left", keep_next=False, before=0, after=0, style=None):
    ppr = ((f'<w:pStyle w:val="{style}"/>' if style else "") + ("<w:keepNext/>" if keep_next else "")
           + f'<w:spacing w:before="{before}" w:after="{after}" w:line="240" w:lineRule="auto"/>'
           + '<w:ind w:left="0" w:right="0" w:firstLine="0"/>' + f'<w:jc w:val="{align}"/>')
    return f"<w:p><w:pPr>{ppr}</w:pPr>{runs}</w:p>"


def _lines_to_paras(lines, pt, align, bold, italic, color):
    out = []
    for ln in lines:
        if isinstance(ln, dict):
            out.append(para(run(ln["text"], ln.get("pt", pt), ln.get("bold", bold), ln.get("italic", italic),
                                ln.get("color", color)), align))
        else:
            out.append(para(run(ln, pt, bold, italic, color), align))
    return "".join(out)


# ── Shape group ────────────────────────────────────────────────────────────
class Group:
    def __init__(self, width, height):
        self.w, self.h = width, height
        self.items = []

    def _ln(self, color, lw, dash, head, tail):
        if color is None:
            return "<a:ln><a:noFill/></a:ln>"
        ends = ""
        if head:
            ends += f'<a:headEnd type="{head}" w="med" len="med"/>'
        if tail:
            ends += f'<a:tailEnd type="{tail}" w="med" len="med"/>'
        d = f'<a:prstDash val="{dash}"/>' if dash else ""
        return (f'<a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="{hexc(color)}"/></a:solidFill>'
                f'{d}<a:round/>{ends}</a:ln>')

    def shape(self, x, y, w, h, prst="rect", fill=None, line=None, lw=0.75, dash=None, text=None,
              pt=9, align="center", anchor="ctr", bold=False, italic=False, color="1A1A1A",
              inset=0.04, head=None, tail=None, flip_h=False, flip_v=False, adj=None):
        n = len(self.items) + 1
        flips = (' flipH="1"' if flip_h else "") + (' flipV="1"' if flip_v else "")
        av = f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else ""
        fill_xml = (f'<a:solidFill><a:srgbClr val="{hexc(fill)}"/></a:solidFill>' if fill else "<a:noFill/>")
        sp = (f'<wps:wsp><wps:cNvPr id="{n}" name="Shape {n}"/><wps:cNvSpPr/>'
              f'<wps:spPr><a:xfrm{flips}><a:off x="{emu(x)}" y="{emu(y)}"/><a:ext cx="{emu(w)}" cy="{emu(h)}"/></a:xfrm>'
              f'<a:prstGeom prst="{prst}"><a:avLst>{av}</a:avLst></a:prstGeom>{fill_xml}'
              f'{self._ln(line, lw, dash, head, tail)}</wps:spPr>')
        if text:
            lines = text if isinstance(text, list) else [text]
            i = emu(inset)
            sp += (f'<wps:txbx><w:txbxContent>{_lines_to_paras(lines, pt, align, bold, italic, color)}'
                   f'</w:txbxContent></wps:txbx>'
                   f'<wps:bodyPr rot="0" vert="horz" wrap="square" lIns="{i}" tIns="0" rIns="{i}" bIns="0" '
                   f'anchor="{anchor}" anchorCtr="0"><a:noAutofit/></wps:bodyPr>')
        else:
            sp += "<wps:bodyPr/>"
        self.items.append(sp + "</wps:wsp>")

    def text(self, x, y, w, h, text, pt=9, align="left", **kw):
        self.shape(x, y, w, h, text=text, pt=pt, align=align, inset=kw.pop("inset", 0.02), **kw)

    def line(self, x1, y1, x2, y2, color="37474F", lw=0.75, dash=None, arrow=False):
        self.shape(min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1), prst="line", line=color, lw=lw,
                   dash=dash, tail="triangle" if arrow else None, flip_h=x2 < x1, flip_v=y2 < y1)

    def marker(self, cx, cy, size, kind="ellipse", color="1565C0", outline=None):
        self.shape(cx - size / 2, cy - size / 2, size, size, prst=kind, fill=color, line=outline or color, lw=0.5)

    def xml(self, doc_id, name, descr):
        cx, cy = emu(self.w), emu(self.h)
        body = "".join(self.items)
        inline = (f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
                  f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
                  f'<wp:docPr id="{doc_id}" name="{escape(name)}" descr="{escape(descr)}"/><wp:cNvGraphicFramePr/>'
                  f'<a:graphic><a:graphicData uri="{URI_GROUP}"><wpg:wgp><wpg:cNvGrpSpPr/>'
                  f'<wpg:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/>'
                  f'<a:chOff x="0" y="0"/><a:chExt cx="{cx}" cy="{cy}"/></a:xfrm></wpg:grpSpPr>'
                  f'{body}</wpg:wgp></a:graphicData></a:graphic></wp:inline>')
        return para(f"<w:r><w:drawing>{inline}</w:drawing></w:r>", align="center", after=160)


# ── Charts ─────────────────────────────────────────────────────────────────
def _col(i):
    s = ""
    i += 1
    while i:
        i, r = divmod(i - 1, 26)
        s = chr(65 + r) + s
    return s


def _rich(text, pt, bold=False, rot=None):
    bp = f'<a:bodyPr rot="{rot}" vert="horz"/>' if rot is not None else "<a:bodyPr/>"
    return (f'<c:tx><c:rich>{bp}<a:lstStyle/><a:p><a:pPr><a:defRPr sz="{int(pt * 100)}" b="{int(bold)}"/></a:pPr>'
            f'<a:r><a:rPr lang="en-US" sz="{int(pt * 100)}" b="{int(bold)}"><a:latin typeface="{FONT}"/>'
            f'<a:cs typeface="{FONT}"/></a:rPr><a:t>{escape(text)}</a:t></a:r></a:p></c:rich></c:tx>')


def _txpr(pt, color="404040", rot=None):
    bp = f'<a:bodyPr rot="{rot}" vert="horz"/>' if rot is not None else "<a:bodyPr/>"
    return (f'<c:txPr>{bp}<a:lstStyle/><a:p><a:pPr><a:defRPr sz="{int(pt * 100)}">'
            f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="{FONT}"/>'
            f'<a:cs typeface="{FONT}"/></a:defRPr></a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr>')


def _numcache(vals, fmt="General"):
    pts = "".join(f'<c:pt idx="{i}"><c:v>{v}</c:v></c:pt>' for i, v in enumerate(vals))
    return f"<c:numCache><c:formatCode>{fmt}</c:formatCode><c:ptCount val=\"{len(vals)}\"/>{pts}</c:numCache>"


def _axis(ax_id, cross_id, pos, a, pt):
    grid = ('<c:majorGridlines><c:spPr><a:ln w="6350"><a:solidFill><a:srgbClr val="E3E3E3"/></a:solidFill>'
            '</a:ln></c:spPr></c:majorGridlines>') if a.get("grid") else ""
    title = (f'<c:title>{_rich(a["title"], pt, rot=-5400000 if pos == "l" else None)}'
             f'<c:overlay val="0"/></c:title>') if a.get("title") else ""
    major = f'<c:majorUnit val="{a["major"]}"/>' if a.get("major") else ""
    return (f'<c:valAx><c:axId val="{ax_id}"/><c:scaling><c:orientation val="minMax"/>'
            f'<c:max val="{a["max"]}"/><c:min val="{a["min"]}"/></c:scaling><c:delete val="0"/>'
            f'<c:axPos val="{pos}"/>{grid}{title}<c:numFmt formatCode="{attr(a.get("fmt", "General"))}" sourceLinked="0"/>'
            f'<c:majorTickMark val="out"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>'
            f'<c:spPr><a:ln w="9525"><a:solidFill><a:srgbClr val="7F7F7F"/></a:solidFill></a:ln></c:spPr>'
            f'{_txpr(pt)}<c:crossAx val="{cross_id}"/><c:crosses val="min"/>'
            f'<c:crossBetween val="midCat"/>{major}</c:valAx>')


def scatter_chart_parts(series, xaxis, yaxis, pt=9, legend="t"):
    """Return (chart_xml_with_RID_placeholder, xlsx_bytes)."""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    sers, hidden = [], []
    for k, s in enumerate(series):
        cx, cy = _col(2 * k), _col(2 * k + 1)
        n = len(s["x"])
        ws[f"{cx}1"] = f"{s['name']} (x)"
        ws[f"{cy}1"] = s["name"]
        for i, (xv, yv) in enumerate(zip(s["x"], s["y"]), start=2):
            ws[f"{cx}{i}"] = xv
            ws[f"{cy}{i}"] = yv
        color = hexc(s.get("color", "1565C0"))
        dash = f'<a:prstDash val="{s["dash"]}"/>' if s.get("dash") else ""
        if s.get("lw", 1.5) > 0:
            ln = (f'<a:ln w="{int(s.get("lw", 1.5) * 12700)}" cap="rnd"><a:solidFill><a:srgbClr val="{color}"/>'
                  f'</a:solidFill>{dash}<a:round/></a:ln>')
        else:
            ln = "<a:ln><a:noFill/></a:ln>"
        if s.get("marker"):
            sym, size = s["marker"]
            mk = (f'<c:marker><c:symbol val="{sym}"/><c:size val="{size}"/><c:spPr><a:solidFill>'
                  f'<a:srgbClr val="{color}"/></a:solidFill><a:ln><a:solidFill><a:srgbClr val="{color}"/>'
                  f'</a:solidFill></a:ln></c:spPr></c:marker>')
        else:
            mk = '<c:marker><c:symbol val="none"/></c:marker>'
        dl = ""
        if s.get("label"):
            dl = (f'<c:dLbls><c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>'
                  f'<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{int(pt * 100)}" b="1">'
                  f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="{FONT}"/></a:defRPr>'
                  f'</a:pPr><a:endParaRPr lang="en-US"/></a:p></c:txPr><c:dLblPos val="r"/>'
                  f'<c:showLegendKey val="0"/><c:showVal val="0"/><c:showCatName val="0"/><c:showSerName val="1"/>'
                  f'<c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')
        sers.append(
            f'<c:ser><c:idx val="{k}"/><c:order val="{k}"/><c:tx><c:strRef><c:f>Sheet1!${cy}$1</c:f>'
            f'<c:strCache><c:ptCount val="1"/><c:pt idx="0"><c:v>{escape(s["name"])}</c:v></c:pt></c:strCache>'
            f'</c:strRef></c:tx><c:spPr>{ln}</c:spPr>{mk}{dl}'
            f'<c:xVal><c:numRef><c:f>Sheet1!${cx}$2:${cx}${n + 1}</c:f>{_numcache(s["x"])}</c:numRef></c:xVal>'
            f'<c:yVal><c:numRef><c:f>Sheet1!${cy}$2:${cy}${n + 1}</c:f>{_numcache(s["y"])}</c:numRef></c:yVal>'
            f'<c:smooth val="0"/></c:ser>')
        if s.get("legend") is False:
            hidden.append(k)
    buf = io.BytesIO()
    wb.save(buf)

    leg = ""
    if legend:
        entries = "".join(f'<c:legendEntry><c:idx val="{k}"/><c:delete val="1"/></c:legendEntry>' for k in hidden)
        leg = f'<c:legend><c:legendPos val="{legend}"/>{entries}<c:overlay val="0"/>{_txpr(pt, "262626")}</c:legend>'
    xml = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
           f'<c:chartSpace xmlns:c="{NSMAP["c"]}" xmlns:a="{NSMAP["a"]}" xmlns:r="{NSMAP["r"]}">'
           f'<c:date1904 val="0"/><c:roundedCorners val="0"/><c:chart><c:autoTitleDeleted val="1"/>'
           f'<c:plotArea><c:layout/><c:scatterChart><c:scatterStyle val="lineMarker"/><c:varyColors val="0"/>'
           f'{"".join(sers)}<c:axId val="5001"/><c:axId val="5002"/></c:scatterChart>'
           f'{_axis(5001, 5002, "b", xaxis, pt)}{_axis(5002, 5001, "l", yaxis, pt)}'
           f'<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr></c:plotArea>{leg}'
           f'<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart>'
           f'<c:spPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill><a:ln><a:noFill/></a:ln></c:spPr>'
           f'{_txpr(pt)}<c:externalData r:id="rId1"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>')
    return xml, buf.getvalue()


def _solid(color, alpha=None):
    a = f'<a:alpha val="{int(alpha * 1000)}"/>' if alpha is not None else ""
    return f'<a:solidFill><a:srgbClr val="{hexc(color)}">{a}</a:srgbClr></a:solidFill>'


def _bar_labels(s, pt):
    """Data labels for one bar series: s["label"] = dict(fmt, color, pos, bold, min)."""
    lb = s.get("label")
    if not lb:
        return ""
    hide = "".join(f'<c:dLbl><c:idx val="{i}"/><c:delete val="1"/></c:dLbl>'
                   for i, v in enumerate(s["values"]) if abs(v) < lb.get("min", -1))
    return (f'<c:dLbls>{hide}<c:numFmt formatCode="{attr(lb.get("fmt", "General"))}" sourceLinked="0"/>'
            f'<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr>'
            f'<c:txPr><a:bodyPr/><a:lstStyle/><a:p><a:pPr><a:defRPr sz="{int(pt * 100)}" b="{int(lb.get("bold", True))}">'
            f'{_solid(lb.get("color", "262626"))}<a:latin typeface="{FONT}"/></a:defRPr></a:pPr>'
            f'<a:endParaRPr lang="en-US"/></a:p></c:txPr><c:dLblPos val="{lb.get("pos", "outEnd")}"/>'
            f'<c:showLegendKey val="0"/><c:showVal val="1"/><c:showCatName val="0"/><c:showSerName val="0"/>'
            f'<c:showPercent val="0"/><c:showBubbleSize val="0"/></c:dLbls>')


def _cat_axis(ax_id, cross_id, pos, a, pt, reverse=False):
    title = (f'<c:title>{_rich(a["title"], pt, rot=-5400000 if pos == "l" else None)}'
             f'<c:overlay val="0"/></c:title>') if a.get("title") else ""
    k = a.get("skip", 1)
    skip = f'<c:tickLblSkip val="{k}"/><c:tickMarkSkip val="{k}"/>'
    return (f'<c:catAx><c:axId val="{ax_id}"/><c:scaling><c:orientation val="{"maxMin" if reverse else "minMax"}"/>'
            f'</c:scaling><c:delete val="0"/><c:axPos val="{pos}"/>{title}'
            f'<c:numFmt formatCode="General" sourceLinked="0"/><c:majorTickMark val="{a.get("tick", "none")}"/>'
            f'<c:minorTickMark val="none"/><c:tickLblPos val="low"/>'
            f'<c:spPr><a:ln w="9525">{_solid("7F7F7F")}</a:ln></c:spPr>{_txpr(pt, rot=0)}'
            f'<c:crossAx val="{cross_id}"/><c:crosses val="autoZero"/><c:auto val="1"/><c:lblAlgn val="ctr"/>'
            f'<c:lblOffset val="100"/>{skip}<c:noMultiLvlLbl val="0"/></c:catAx>')


def _val_axis(ax_id, cross_id, pos, a, pt, crosses="autoZero"):
    grid = (f'<c:majorGridlines><c:spPr><a:ln w="6350">{_solid("E3E3E3")}</a:ln></c:spPr></c:majorGridlines>'
            if a.get("grid", True) else "")
    title = (f'<c:title>{_rich(a["title"], pt, rot=-5400000 if pos == "l" else None)}'
             f'<c:overlay val="0"/></c:title>') if a.get("title") else ""
    major = f'<c:majorUnit val="{a["major"]}"/>' if a.get("major") else ""
    return (f'<c:valAx><c:axId val="{ax_id}"/><c:scaling><c:orientation val="minMax"/>'
            f'<c:max val="{a["max"]}"/><c:min val="{a["min"]}"/></c:scaling><c:delete val="0"/>'
            f'<c:axPos val="{pos}"/>{grid}{title}<c:numFmt formatCode="{attr(a.get("fmt", "General"))}" sourceLinked="0"/>'
            f'<c:majorTickMark val="out"/><c:minorTickMark val="none"/><c:tickLblPos val="nextTo"/>'
            f'<c:spPr><a:ln w="9525">{_solid("7F7F7F")}</a:ln></c:spPr>{_txpr(pt)}'
            f'<c:crossAx val="{cross_id}"/><c:crosses val="{crosses}"/><c:crossBetween val="between"/>{major}</c:valAx>')


def _chart_space(plot, pt, legend, hidden=()):
    leg = ""
    if legend:
        entries = "".join(f'<c:legendEntry><c:idx val="{k}"/><c:delete val="1"/></c:legendEntry>' for k in hidden)
        leg = f'<c:legend><c:legendPos val="{legend}"/>{entries}<c:overlay val="0"/>{_txpr(pt, "262626")}</c:legend>'
    return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<c:chartSpace xmlns:c="{NSMAP["c"]}" xmlns:a="{NSMAP["a"]}" xmlns:r="{NSMAP["r"]}">'
            f'<c:date1904 val="0"/><c:roundedCorners val="0"/><c:chart><c:autoTitleDeleted val="1"/>'
            f'<c:plotArea><c:layout/>{plot}<c:spPr><a:noFill/><a:ln><a:noFill/></a:ln></c:spPr></c:plotArea>{leg}'
            f'<c:plotVisOnly val="1"/><c:dispBlanksAs val="gap"/></c:chart>'
            f'<c:spPr>{_solid("FFFFFF")}<a:ln><a:noFill/></a:ln></c:spPr>'
            f'{_txpr(pt)}<c:externalData r:id="rId1"><c:autoUpdate val="0"/></c:externalData></c:chartSpace>')


def bar_chart_parts(categories, series, cat_axis, val_axis, pt=9, legend="t", horizontal=False,
                    grouping="clustered", gap=80, overlap=None):
    """Native bar/column chart with an embedded workbook.

    series: dict(name, values, color, alpha, point_colors, label, legend).
    Horizontal charts list the first category at the top.
    """
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws["A1"] = cat_axis.get("title") or "Category"
    for i, cat in enumerate(categories, start=2):
        ws[f"A{i}"] = cat
    n = len(categories)
    cat_ref = f"Sheet1!$A$2:$A${n + 1}"
    cat_cache = ("<c:strCache>" + f'<c:ptCount val="{n}"/>'
                 + "".join(f'<c:pt idx="{i}"><c:v>{escape(str(v))}</c:v></c:pt>' for i, v in enumerate(categories))
                 + "</c:strCache>")
    sers, hidden = [], []
    for k, s in enumerate(series):
        col = _col(k + 1)
        ws[f"{col}1"] = s["name"]
        for i, v in enumerate(s["values"], start=2):
            ws[f"{col}{i}"] = v
        sp = f'<c:spPr>{_solid(s.get("color", "1565C0"), s.get("alpha"))}<a:ln><a:noFill/></a:ln></c:spPr>'
        dpts = "".join(f'<c:dPt><c:idx val="{i}"/><c:invertIfNegative val="0"/><c:bubble3D val="0"/>'
                       f'<c:spPr>{_solid(pc, s.get("alpha"))}<a:ln><a:noFill/></a:ln></c:spPr></c:dPt>'
                       for i, pc in enumerate(s.get("point_colors") or []))
        sers.append(
            f'<c:ser><c:idx val="{k}"/><c:order val="{k}"/><c:tx><c:strRef><c:f>Sheet1!${col}$1</c:f>'
            f'<c:strCache><c:ptCount val="1"/><c:pt idx="0"><c:v>{escape(s["name"])}</c:v></c:pt></c:strCache>'
            f'</c:strRef></c:tx>{sp}<c:invertIfNegative val="0"/>{dpts}{_bar_labels(s, pt)}'
            f'<c:cat><c:strRef><c:f>{cat_ref}</c:f>{cat_cache}</c:strRef></c:cat>'
            f'<c:val><c:numRef><c:f>Sheet1!${col}$2:${col}${n + 1}</c:f>{_numcache(s["values"])}</c:numRef></c:val>'
            f'</c:ser>')
        if s.get("legend") is False:
            hidden.append(k)
    if overlap is None:
        overlap = 100 if grouping == "stacked" else 0
    plot = (f'<c:barChart><c:barDir val="{"bar" if horizontal else "col"}"/><c:grouping val="{grouping}"/>'
            f'<c:varyColors val="0"/>{"".join(sers)}<c:gapWidth val="{gap}"/><c:overlap val="{overlap}"/>'
            f'<c:axId val="6001"/><c:axId val="6002"/></c:barChart>'
            f'{_cat_axis(6001, 6002, "l" if horizontal else "b", cat_axis, pt, reverse=horizontal)}'
            f'{_val_axis(6002, 6001, "b" if horizontal else "l", val_axis, pt, crosses="max" if horizontal else "autoZero")}')
    buf = io.BytesIO()
    wb.save(buf)
    return _chart_space(plot, pt, legend, hidden), buf.getvalue()


def chart_inline(rid, doc_id, width, height, descr):
    inline = (f'<wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{emu(width)}" cy="{emu(height)}"/>'
              f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
              f'<wp:docPr id="{doc_id}" name="Chart {doc_id}" descr="{escape(descr)}"/><wp:cNvGraphicFramePr/>'
              f'<a:graphic><a:graphicData uri="{URI_CHART}"><c:chart r:id="{rid}"/></a:graphicData></a:graphic>'
              f'</wp:inline>')
    return para(f"<w:r><w:drawing>{inline}</w:drawing></w:r>", align="center", after=120)


# ── Tables ─────────────────────────────────────────────────────────────────
def _tc(content, width, span=1, shade=None, borders="", valign="center"):
    tcpr = (f'<w:tcW w:w="{width}" w:type="dxa"/>' + (f'<w:gridSpan w:val="{span}"/>' if span > 1 else "")
            + (f"<w:tcBorders>{borders}</w:tcBorders>" if borders else "")
            + (f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else "")
            + f'<w:vAlign w:val="{valign}"/>')
    return f"<w:tc><w:tcPr>{tcpr}</w:tcPr>{content}</w:tc>"


def table(rows, widths, pt=9, header_rows=1, borderless=False):
    """rows: list of rows; a row is a list of cells or {"section": text}.
    A cell is str or dict(text, bold, align, color, content) (content = raw xml)."""
    total = sum(widths)
    rule = '<w:{s} w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
    nil = "".join(f'<w:{s} w:val="nil"/>' for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
    out = [f'<w:tbl><w:tblPr><w:tblW w:w="{total}" w:type="dxa"/><w:jc w:val="center"/>'
           f'<w:tblBorders>{nil}</w:tblBorders><w:tblLayout w:type="fixed"/>'
           f'<w:tblCellMar><w:top w:w="{0 if borderless else 20}" w:type="dxa"/>'
           f'<w:left w:w="{0 if borderless else 80}" w:type="dxa"/>'
           f'<w:bottom w:w="{0 if borderless else 20}" w:type="dxa"/>'
           f'<w:right w:w="{0 if borderless else 80}" w:type="dxa"/></w:tblCellMar>'
           f'<w:tblLook w:val="0000"/></w:tblPr><w:tblGrid>'
           + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"]
    last = len(rows) - 1
    for r, row in enumerate(rows):
        is_header = r < header_rows
        b = ""
        if not borderless:
            if r == 0:
                b += rule.format(s="top", sz=12)
            if r == header_rows - 1:
                b += rule.format(s="bottom", sz=8)
            if r == last:
                b += rule.format(s="bottom", sz=12)
        trpr = "<w:trPr><w:cantSplit/>" + ("<w:tblHeader/>" if is_header else "") + "</w:trPr>"
        cells = []
        if isinstance(row, dict):
            txt = para(run(row["section"], pt, bold=True, color="1A237E"), keep_next=True)
            cells.append(_tc(txt, total, span=len(widths), shade="EEF1F8", borders=b))
        else:
            for j, cell in enumerate(row):
                c = cell if isinstance(cell, dict) else {"text": cell}
                if "content" in c:
                    content = c["content"]
                else:
                    al = c.get("align", "left" if j == 0 else "center")
                    content = para(run(c["text"], pt, c.get("bold", is_header), c.get("italic", False),
                                       c.get("color", "1A1A1A")), al, keep_next=is_header)
                cells.append(_tc(content, widths[j], borders=b, valign=c.get("valign", "center")))
        out.append(f"<w:tr>{trpr}{''.join(cells)}</w:tr>")
    out.append("</w:tbl>")
    return "".join(out)


# ── Package ────────────────────────────────────────────────────────────────
class DocxPackage:
    def __init__(self, path):
        with zipfile.ZipFile(path) as z:
            self.files = {n: z.read(n) for n in z.namelist()}
        self.doc = self.files["word/document.xml"].decode("utf8")
        self.rels = self.files["word/_rels/document.xml.rels"].decode("utf8")
        self.ct = self.files["[Content_Types].xml"].decode("utf8")
        self.n_charts = 0
        self.doc_id = 5000

    def next_id(self):
        self.doc_id += 1
        return self.doc_id

    def add_chart(self, chart_xml, xlsx_bytes):
        self.n_charts += 1
        k = self.n_charts
        self.files[f"word/charts/chart{k}.xml"] = chart_xml.encode("utf8")
        self.files[f"word/embeddings/Microsoft_Excel_Worksheet{k}.xlsx"] = xlsx_bytes
        self.files[f"word/charts/_rels/chart{k}.xml.rels"] = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'<Relationship Id="rId1" Type="{REL_PACKAGE}" Target="../embeddings/Microsoft_Excel_Worksheet{k}.xlsx"/>'
            "</Relationships>").encode("utf8")
        rid = f"rIdNativeChart{k}"
        self.rels = self.rels.replace(
            "</Relationships>", f'<Relationship Id="{rid}" Type="{REL_CHART}" Target="charts/chart{k}.xml"/></Relationships>')
        self.ct = self.ct.replace(
            "</Types>", f'<Override PartName="/word/charts/chart{k}.xml" ContentType="{CT_CHART}"/></Types>')
        return rid

    def chart(self, series, xaxis, yaxis, width, height, descr, pt=9, legend="t"):
        xml, xlsx = scatter_chart_parts(series, xaxis, yaxis, pt=pt, legend=legend)
        rid = self.add_chart(xml, xlsx)
        return chart_inline(rid, self.next_id(), width, height, descr)

    def bar_chart(self, categories, series, cat_axis, val_axis, width, height, descr, pt=9, legend="t", **kw):
        xml, xlsx = bar_chart_parts(categories, series, cat_axis, val_axis, pt=pt, legend=legend, **kw)
        rid = self.add_chart(xml, xlsx)
        return chart_inline(rid, self.next_id(), width, height, descr)

    def replace_placeholders(self, builders):
        pat = re.compile(r"<w:p>(?:(?!</w:p>).)*?NATIVEFIG_([A-Za-z0-9_]+?)(?=<|\s)(?:(?!</w:p>).)*?</w:p>", re.S)
        missing = []

        def sub(m):
            key = m.group(1)
            if key not in builders:
                missing.append(key)
                return m.group(0)
            return builders[key](self)

        self.doc = pat.sub(sub, self.doc)
        if missing:
            raise KeyError(f"no builder for: {missing}")

    def save(self, path):
        root = re.search(r"<w:document\b[^>]*>", self.doc).group(0)
        new_root = root
        for p, uri in NSMAP.items():
            if f"xmlns:{p}=" not in new_root:
                new_root = new_root.replace("<w:document", f'<w:document xmlns:{p}="{uri}"', 1)
        self.doc = self.doc.replace(root, new_root, 1)
        if 'Extension="xlsx"' not in self.ct:
            self.ct = self.ct.replace("<Types ", "<Types ", 1).replace(
                "<Default ", f'<Default Extension="xlsx" ContentType="{CT_XLSX}"/><Default ', 1)
        self.files["word/document.xml"] = self.doc.encode("utf8")
        self.files["word/_rels/document.xml.rels"] = self.rels.encode("utf8")
        self.files["[Content_Types].xml"] = self.ct.encode("utf8")
        order = ["[Content_Types].xml"] + [n for n in self.files if n != "[Content_Types].xml"]
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            for n in order:
                z.writestr(n, self.files[n])
