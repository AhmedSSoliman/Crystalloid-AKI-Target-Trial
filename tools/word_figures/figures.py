"""Native Word builders for every manuscript figure and image-table.

Each builder takes (pkg, pt) and returns body XML: shape groups for diagrams,
forest and love plots; native charts with embedded data for distributions and
curves; native tables for Table 1.
"""
import json
import math
import os

import pandas as pd

from ooxml import Group, para, run, table

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
D = json.load(open(os.path.join(HERE, "figure_data.json")))
MRES = pd.read_csv(os.path.join(ROOT, "01_mimic", "analysis", "results_pre_t0", "results_summary.csv"))
IRES = pd.read_csv(os.path.join(ROOT, "02_idealist", "analysis", "results_corrected", "results_summary_idealist.csv"))
ERES = pd.read_csv(os.path.join(ROOT, "04_eicu", "analysis", "results_summary_eicu.csv"))

LR, NS, RED, GRY, GRN, DARK, AMBER = "1565C0", "E65100", "B71C1C", "546E7A", "2E7D32", "37474F", "F9A825"
MIM, IDL = "1565C0", "2E7D32"
PAGE_W = 6.5


def minus(s):
    return s.replace("-", "−")


def nice_axis(lo, hi, target=6):
    raw = (hi - lo) / target
    mag = 10 ** math.floor(math.log10(raw))
    step = min(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    return math.floor(lo / step + 1e-9) * step, math.ceil(hi / step - 1e-9) * step, step


def fmt_tick(t, step):
    dec = max(0, -math.floor(math.log10(step) + 1e-9))
    if abs(round(step * 10 ** dec, 6) % 1) > 1e-9:
        dec += 1
    return minus(f"{t:.{dec}f}")


def panel_label(letter, title, pt):
    return para(run(f"{letter}   ", pt + 1, bold=True) + run(title, pt + 1, bold=True),
                keep_next=True, before=160, after=60)


def row_of(res, name):
    r = res[res.analysis == name]
    return None if r.empty else r.iloc[0]


def is_sig(r):
    return r.rd_lower > 0 or r.rd_upper < 0


def rd_text(r, dec=2):
    return minus(f"{r.rd * 100:+.{dec}f} ({r.rd_lower * 100:+.{dec}f}, {r.rd_upper * 100:+.{dec}f})")


# ── Forest plot (shape group) ──────────────────────────────────────────────
def forest(pkg, rows, cols, pt, descr, label_w=1.45, sub_w=0.0, label_head="Analysis", sub_head="",
           plot_head="Risk difference (95% CI)", xlabel="Risk difference, LR − NS (percentage points)",
           favours=("Favours LR", "Favours NS"), width=PAGE_W):
    rh = pt * 2.0 / 72
    head_h = rh * 1.2
    right_w = sum(w for _, w in cols)
    px0 = label_w + sub_w + 0.1
    pw = width - px0 - right_w - 0.1
    vals = [v for r in rows if r.get("est") is not None for v in (r["lo"], r["hi"], r["est"])]
    lo, hi, step = nice_axis(min(vals + [0]), max(vals + [0]), target=4)

    def X(v):
        return px0 + (v - lo) / (hi - lo) * pw

    n = len(rows)
    top = head_h + 0.04
    axis_y = top + n * rh + 0.04
    height = axis_y + 0.07 + rh * 0.95 + rh * 0.95 + rh + 0.04
    g = Group(width, height)
    ticks = [lo + i * step for i in range(int(round((hi - lo) / step)) + 1)]
    for t in ticks:
        g.line(X(t), top, X(t), axis_y, color="E6E6E6", lw=0.5)
    if lo < 0 < hi:
        g.line(X(0), top, X(0), axis_y, color=DARK, lw=0.75, dash="dash")

    g.text(0, 0, label_w, head_h, label_head, pt=pt, bold=True, anchor="b")
    if sub_w:
        g.text(label_w, 0, sub_w, head_h, sub_head, pt=pt, bold=True, anchor="b")
    g.text(px0, 0, pw, head_h, plot_head, pt=pt, bold=True, align="center", anchor="b")
    x = width - right_w
    for h, w in cols:
        g.text(x, 0, w, head_h, h, pt=pt, bold=True, align="center", anchor="b")
        x += w
    g.line(0, head_h + 0.02, width, head_h + 0.02, color="7F7F7F", lw=0.75)

    for i, r in enumerate(rows):
        y = top + i * rh
        cy = y + rh / 2
        if r.get("rule") and i:
            g.line(0, y, width, y, color="BFBFBF", lw=0.5)
        if r.get("kind") == "group":
            g.text(0, y, label_w + sub_w, rh, r["label"], pt=pt, bold=True, italic=True, color=GRY)
            continue
        if r.get("label"):
            g.text(0, y, label_w, rh, r["label"], pt=pt, bold=r.get("bold", False),
                   color=r.get("label_color", "1A1A1A"))
        if sub_w:
            g.text(label_w, y, sub_w, rh, r.get("sub", ""), pt=pt, bold=True, color=r.get("sub_color", r["color"]))
        col = r["color"]
        a, b = max(r["lo"], lo), min(r["hi"], hi)
        g.line(X(a), cy, X(b), cy, color=col, lw=2.0 if r.get("bold") else 1.4)
        diamond = r.get("marker") == "diamond"
        size = rh * (0.5 if diamond else 0.36)
        g.marker(X(r["est"]), cy, size, "diamond" if diamond else "ellipse", col)
        x = width - right_w
        for (h, w), c in zip(cols, r["cells"]):
            g.text(x, y, w, rh, c, pt=pt, align="center", bold=r.get("cell_bold", False),
                   color=r.get("cell_color", "1A1A1A"))
            x += w

    g.line(px0, axis_y, px0 + pw, axis_y, color="595959", lw=0.75)
    for t in ticks:
        g.line(X(t), axis_y, X(t), axis_y + 0.05, color="595959", lw=0.75)
        g.text(X(t) - 0.35, axis_y + 0.06, 0.7, rh * 0.95, fmt_tick(t, step), pt=pt - 1, align="center")
    fy = axis_y + 0.07 + rh * 0.95
    if favours and lo < 0 < hi:
        g.text(max(0, X(0) - 1.7), fy, min(1.68, X(0)), rh * 0.95, f"← {favours[0]}", pt=pt - 1,
               align="right", italic=True, color=GRY)
        g.text(X(0) + 0.02, fy, min(1.7, width - X(0) - 0.02), rh * 0.95, f"{favours[1]} →", pt=pt - 1,
               italic=True, color=GRY)
    x0 = max(0.0, px0 - 1.0)
    g.text(x0, fy + rh * 0.95, min(width, px0 + pw + 1.0) - x0, rh, xlabel, pt=pt, align="center")
    return g.xml(pkg.next_id(), "Forest plot", descr)


def est_row(r, label, color=None, primary=False, **kw):
    sig = is_sig(r)
    c = color or (RED if sig else (LR if primary else GRY))
    return dict(label=label, est=r.rd * 100, lo=r.rd_lower * 100, hi=r.rd_upper * 100, color=c,
                marker="diamond" if primary else "ellipse", bold=primary,
                cells=[f"{int(r.n):,}", f"{r.risk_lr * 100:.1f}", f"{r.risk_ns * 100:.1f}", rd_text(r)],
                cell_color=RED if sig else "1A1A1A", cell_bold=sig, **kw)


RISK_COLS = [("n", 0.62), ("LR %", 0.45), ("NS %", 0.45), ("RD, pp (95% CI)", 1.38)]


def aipw_forest(res, spec, pt, descr):
    def build(pkg):
        rows = [est_row(row_of(res, k), lab, primary=k.startswith("Primary")) for k, lab in spec]
        return forest(pkg, rows, RISK_COLS, pt, descr)
    return build


MIMIC_AIPW = [("Primary AIPW (PS-trimmed)", "Primary AIPW"), ("SA1: No PS trimming", "SA1: No PS trimming"),
              ("SA2: Stricter baseline Cr≤2.0", "SA2: Baseline Cr ≤ 2.0"),
              ("SA3: Composite death-or-AKI", "SA3: Death or AKI"),
              ("SA4: IPTW-only (no outcome model)", "SA4: IPTW only")]
IDL_AIPW = MIMIC_AIPW + [("SA5: 3-day AKI window", "SA5: 3-day AKI window"),
                         ("SA6a: baseline Cr≤3.0", "SA6a: Baseline Cr ≤ 3.0")]


def subgroup_forest(res, groups, pt, descr):
    def build(pkg):
        rows = []
        for gname, items in groups:
            rows.append(dict(kind="group", label=gname, rule=True))
            for k, lab in items:
                rows.append(est_row(row_of(res, k), "   " + lab))
        rows.append(dict(kind="group", label="Overall", rule=True))
        rows.append(est_row(row_of(res, "Primary AIPW (PS-trimmed)"), "   Primary AIPW", primary=True))
        return forest(pkg, rows, RISK_COLS, pt, descr)
    return build


MIMIC_SUB = [("ICU type (SA8)", [("SA8: Medical Intensive Care Unit (MICU)", "MICU"),
                                 ("SA8: Cardiac Vascular Intensive Care Unit (CVICU)", "CVICU"),
                                 ("SA8: Medical/Surgical Intensive Care Unit (MICU/SICU)", "MICU/SICU")]),
             ("Sex (SA7)", [("SA7: Female subgroup", "Female"), ("SA7: Male subgroup", "Male")])]
IDL_SUB = [("Surgical service (SA8)", [("SA8: BURN SURGERY", "Burn surgery"), ("SA8: ORTHO", "Orthopedics"),
                                       ("SA8: NEUROSURGERY", "Neurosurgery"), ("SA8: OTHER", "Other services")]),
           ("Sex (SA7)", [("SA7: FEMALE subgroup", "Female"), ("SA7: MALE subgroup", "Male")])]


def comb_primary(pt):
    def build(pkg):
        ev = {"m": D["mimic"]["evalue"]["evalue"], "i": D["idealist"]["evalue"]["evalue"]}
        rows = []
        for res, lab, col, k in ((MRES, "MIMIC-IV", MIM, "m"), (IRES, "IDEALIST", IDL, "i")):
            r = row_of(res, "Primary AIPW (PS-trimmed)")
            rows.append(dict(label=lab, est=r.rd * 100, lo=r.rd_lower * 100, hi=r.rd_upper * 100, color=col,
                             marker="diamond", bold=True, label_color=col,
                             cells=[f"{int(r.n):,}", f"{r.risk_lr * 100:.1f}", f"{r.risk_ns * 100:.1f}",
                                    rd_text(r), f"{ev[k]:.2f}"]))
        cols = [("n", 0.62), ("LR %", 0.42), ("NS %", 0.42), ("RD, pp (95% CI)", 1.36), ("E-value", 0.52)]
        return forest(pkg, rows, cols, pt, "Primary AIPW estimates by cohort", label_w=0.9,
                      label_head="Cohort")
    return build


COMB_SAS = [("Primary AIPW (PS-trimmed)", "Primary AIPW", "Primary AIPW (PS-trimmed)"),
            ("SA1: No PS trimming", "SA1: No PS trim", "SA1: No PS trimming"),
            ("SA2: Stricter baseline Cr≤2.0", "SA2: Cr ≤ 2.0", "SA2: Stricter baseline Cr≤2.0"),
            ("SA3: Composite death-or-AKI", "SA3: Death or AKI", "SA3: Composite death-or-AKI"),
            ("SA4: IPTW-only (no outcome model)", "SA4: IPTW only", "SA4: IPTW-only (no outcome model)"),
            ("SA5: 48h creatinine window", "SA5: Short AKI window¹", "SA5: 3-day AKI window"),
            ("SA6a: baseline Cr≤3.0", "SA6a: Cr ≤ 3.0", "SA6a: baseline Cr≤3.0"),
            ("PS Matching (1:1 NN caliper=0.2SD)", "PS matching (1:1)", "PS Matching (1:1 NN caliper=0.2SD)")]


def comb_forest(pt):
    def build(pkg):
        rows = []
        for mk, lab, ik in COMB_SAS:
            for res, key, coh, col in ((MRES, mk, "MIMIC-IV", MIM), (IRES, ik, "IDEALIST", IDL)):
                r = row_of(res, key)
                sig = is_sig(r)
                rows.append(dict(label=lab if coh == "MIMIC-IV" else "", sub=coh, sub_color=col,
                                 bold=lab.startswith("Primary"), rule=coh == "MIMIC-IV",
                                 est=r.rd * 100, lo=r.rd_lower * 100, hi=r.rd_upper * 100,
                                 color=RED if sig else col, marker="diamond" if lab.startswith("Primary") else "ellipse",
                                 cells=[f"{int(r.n):,}", rd_text(r)], cell_color=RED if sig else "1A1A1A",
                                 cell_bold=sig))
        cols = [("n", 0.68), ("RD, pp (95% CI)", 1.38)]
        return forest(pkg, rows, cols, pt, "Cross-cohort forest plot", label_w=1.55, sub_w=0.75,
                      sub_head="Cohort")
    return build


EICU_SPEC = [("Analyses", [("SA1: No PS trimming", "SA1: No PS trimming"),
                          ("SA2: Baseline Cr <= 2.0", "SA2: Baseline Cr ≤ 2.0"),
                          ("SA3: Composite death-or-AKI", "SA3: Death or AKI"),
                          ("SA4: IPTW only", "SA4: IPTW only"),
                          ("SA5: 48-hour AKI window", "SA5: 48-hour AKI window"),
                          ("SA6a: Baseline Cr <= 3.0", "SA6a: Baseline Cr ≤ 3.0"),
                          ("SA9: No hospital indicators", "SA9: No hospital indicators"),
                          ("PS matching (1:1 NN)", "PS matching (1:1)")]),
             ("Subgroups", [("SA7: Female", "Female"), ("SA7: Male", "Male"),
                            ("SA8: Med-Surg ICU", "Med-Surg ICU")])]


# ── Love plot (shape group) ────────────────────────────────────────────────
def love(rows, pt, descr, legend=("Before IPTW", "After IPTW"), domains=True, width=PAGE_W):
    def build(pkg):
        rh = pt * 1.5 / 72
        dom_w = 0.95 if domains else 0.0
        label_w = 2.15
        px0 = dom_w + label_w + 0.1
        pw = width - px0 - 0.2
        xmax_raw = max(max(r["before"], r["after"]) for r in rows) * 1.05
        _, hi, step = nice_axis(0, max(xmax_raw, 0.12), target=5)

        def X(v):
            return px0 + v / hi * pw

        leg_h = rh * 1.6
        top = leg_h + 0.06
        n = len(rows)
        axis_y = top + n * rh + 0.04
        height = axis_y + 0.07 + rh * 1.1 + rh * 1.2
        g = Group(width, height)
        if domains:
            fills = ["EEF4FB", "FFFFFF"]
            start, k = 0, 0
            for i in range(1, n + 1):
                if i == n or rows[i]["domain"] != rows[start]["domain"]:
                    y0, y1 = top + start * rh, top + i * rh
                    g.shape(0, y0, width, y1 - y0, fill=fills[k % 2], line=None)
                    g.text(0, y0, dom_w, y1 - y0, rows[start]["domain"], pt=pt, italic=True, color=GRY,
                           anchor="ctr")
                    start, k = i, k + 1
        ticks = [i * step for i in range(int(round(hi / step)) + 1)]
        for t in ticks:
            g.line(X(t), top, X(t), axis_y, color="E0E0E0", lw=0.5)
        g.line(X(0.1), top, X(0.1), axis_y, color=DARK, lw=1.0, dash="dash")
        for i, r in enumerate(rows):
            cy = top + i * rh + rh / 2
            g.text(dom_w, top + i * rh, label_w, rh, r["label"], pt=pt, align="right")
            g.line(X(r["before"]), cy, X(r["after"]), cy, color="BDBDBD", lw=0.6)
            g.marker(X(r["before"]), cy, rh * 0.48, "ellipse", "E53935")
            g.marker(X(r["after"]), cy, rh * 0.55, "diamond", LR)
        g.line(px0, axis_y, px0 + pw, axis_y, color="595959", lw=0.75)
        for t in ticks:
            g.line(X(t), axis_y, X(t), axis_y + 0.05, color="595959", lw=0.75)
            g.text(X(t) - 0.3, axis_y + 0.06, 0.6, rh * 1.1, fmt_tick(t, step), pt=pt, align="center")
        g.text(px0 - 0.3, axis_y + 0.07 + rh * 1.1, pw + 0.6, rh * 1.2,
               "Absolute standardized mean difference", pt=pt, align="center")
        # legend
        lx, ly = px0, leg_h / 2
        g.marker(lx + 0.05, ly, rh * 0.48, "ellipse", "E53935")
        g.text(lx + 0.12, 0, 1.2, leg_h, legend[0], pt=pt)
        g.marker(lx + 1.3, ly, rh * 0.55, "diamond", LR)
        g.text(lx + 1.37, 0, 1.2, leg_h, legend[1], pt=pt)
        g.line(lx + 2.5, ly, lx + 2.75, ly, color=DARK, lw=1.0, dash="dash")
        g.text(lx + 2.8, 0, 0.9, leg_h, "|SMD| = 0.10", pt=pt)
        pb = 100 * sum(r["before"] < 0.1 for r in rows) / n
        pa = 100 * sum(r["after"] < 0.1 for r in rows) / n
        g.text(0, 0, px0 - 0.1, leg_h, f"|SMD| < 0.10: {pb:.0f}% → {pa:.0f}%", pt=pt, bold=True,
               align="right" if not domains else "left", color=DARK)
        return g.xml(pkg.next_id(), "Love plot", descr)
    return build


# ── Cohort flow (shape group) ──────────────────────────────────────────────
STYLE = {"top": ("E3F2FD", LR), "mid": ("F3E5F5", "6A1B9A"), "elig": ("E8F5E9", GRN),
         "final": ("FFF8E1", "F57F17"), "lr": ("E3F2FD", LR), "ns": ("FFF3E0", NS), "excl": ("FFEBEE", RED)}


def flow(steps, arms, pt, descr, width=6.4):
    def build(pkg):
        lh = pt * 1.3 / 72
        cx, bw = 2.05, 3.7
        ex_x, ex_w = cx + bw / 2 + 0.25, width - (cx + bw / 2 + 0.25)
        y, prev, g_items = 0.0, None, []
        for kind, lines in steps:
            h = len(lines) * lh + 0.16
            if kind == "excl":
                g_items.append(("excl", y + 0.15, h, lines))
                y += h + 0.3
            else:
                if prev == "box":
                    y += 0.35
                g_items.append(("box", y, h, lines, kind))
                y += h
            prev = "excl" if kind == "excl" else "box"
        arm_y = y + 0.45
        arm_h = 2 * lh + 0.16
        height = arm_y + arm_h + 0.02
        g = Group(width, height)
        last_box_bottom = None
        pending_excl = []
        for item in g_items:
            if item[0] == "box":
                _, by, bh, lines, kind = item
                fill, edge = STYLE[kind]
                if last_box_bottom is not None:
                    g.line(cx, last_box_bottom, cx, by, color=DARK, lw=1.25, arrow=True)
                    for ey, eh in pending_excl:
                        g.line(cx, ey + eh / 2, ex_x, ey + eh / 2, color=RED, lw=1.0, arrow=True)
                pending_excl = []
                g.shape(cx - bw / 2, by, bw, bh, prst="roundRect", adj=12000, fill=fill, line=edge,
                        lw=1.5 if kind in ("top", "final") else 1.0, pt=pt,
                        text=[{"text": lines[0], "bold": kind in ("final",)}] + lines[1:])
                last_box_bottom = by + bh
            else:
                _, ey, eh, lines = item
                fill, edge = STYLE["excl"]
                g.shape(ex_x, ey, ex_w, eh, prst="roundRect", adj=12000, fill=fill, line=edge, lw=0.75,
                        pt=pt - 0.5, color=RED, text=lines)
                pending_excl.append((ey, eh))
        aw = 1.95
        for (label, lines, kind), ax in zip(arms, (cx - 1.05, cx + 1.05)):
            fill, edge = STYLE[kind]
            g.line(cx, last_box_bottom, ax, arm_y, color=DARK, lw=1.25, arrow=True)
            g.shape(ax - aw / 2, arm_y, aw, arm_h, prst="roundRect", adj=12000, fill=fill, line=edge, lw=1.5,
                    pt=pt, text=[{"text": label, "bold": True}] + lines)
        return g.xml(pkg.next_id(), "Cohort flow diagram", descr)
    return build


def mimic_flow(pt):
    f, p = D["mimic"]["flow"], D["mimic"]["ps_trim"]
    steps = [("top", ["MIMIC-IV v3.1: ICU stays with first LR or NS", "within 24 h of ICU admission",
                      f"n = {f['n_all']:,} (LR {f['n_lr_raw']:,}; NS {f['n_ns_raw']:,})"]),
             ("excl", ["Excluded: missing baseline or", "follow-up creatinine", f"n = {f['n_no_cr']:,}"]),
             ("mid", ["Baseline and follow-up creatinine present", f"n = {f['n_eligible']:,}"]),
             ("excl", ["Excluded: baseline Cr > 4.0 mg/dL", "(prevalent AKI proxy)", f"n = {f['n_prev_aki']:,}"]),
             ("elig", ["Eligible cohort (baseline Cr ≤ 4.0 mg/dL)",
                       f"n = {f['n_primary']:,} (LR {f['n_lr']:,}; NS {f['n_ns']:,})"]),
             ("excl", ["Excluded: propensity score", "outside [0.05, 0.95]", f"n = {f['n_trimmed']:,}"]),
             ("final", ["Primary analytic cohort (PS-trimmed)", f"n = {f['n_analytic']:,}"])]
    arms = [("Lactated Ringer's (LR)", [f"n = {p['n_lr']:,} ({100 * p['n_lr'] / p['n']:.1f}%)"], "lr"),
            ("Normal saline (NS)", [f"n = {p['n_ns']:,} ({100 * p['n_ns'] / p['n']:.1f}%)"], "ns")]
    return flow(steps, arms, pt, "MIMIC-IV cohort flow")


def idl_flow(pt):
    f, p = D["idealist"]["flow"], D["idealist"]["ps_trim"]
    steps = [("top", ["IDEALIST: cases with intraoperative LR or NS", "linked to outcome data",
                      f"n = {f['n_linked']:,} of 458,482 cases"]),
             ("excl", ["Excluded: missing", "baseline creatinine", f"n = {f['n_no_cr']:,}"]),
             ("mid", ["Baseline creatinine present", f"n = {f['n_linked'] - f['n_no_cr']:,}"]),
             ("excl", ["Excluded: baseline Cr > 4.0 mg/dL", "(prevalent AKI proxy)", f"n = {f['n_prev_aki']:,}"]),
             ("elig", ["Eligible cohort (baseline Cr ≤ 4.0 mg/dL)",
                       f"n = {f['n_primary']:,} (LR {f['n_lr']:,}; NS {f['n_ns']:,})"]),
             ("excl", ["Excluded: propensity score", "outside [0.05, 0.95]", f"n = {f['n_trimmed']:,}"]),
             ("final", ["Primary analytic cohort (PS-trimmed)", f"n = {f['n_analytic']:,}"])]
    arms = [("Lactated Ringer's (LR)", [f"n = {p['n_lr']:,} ({100 * p['n_lr'] / p['n']:.1f}%)"], "lr"),
            ("Normal saline (NS)", [f"n = {p['n_ns']:,} ({100 * p['n_ns'] / p['n']:.1f}%)"], "ns")]
    return flow(steps, arms, pt, "IDEALIST cohort flow")


# ── Causal DAG (shape group) ───────────────────────────────────────────────
def dag(pt):
    def build(pkg):
        W, H = 6.4, 3.55
        g = Group(W, H)
        L = (0.7, 0.0, 5.0, 0.95)
        A = (0.0, 1.55, 1.9, 0.62)
        Y = (W - 1.9, 1.55, 1.9, 0.62)
        M = (W / 2 - 1.05, 2.45, 2.1, 0.55)
        g.shape(*L, prst="roundRect", adj=10000, fill="ECEFF1", line=GRY, lw=1.0, pt=pt - 0.5, text=[
            {"text": "Measured confounders (L), adjusted", "bold": True, "pt": pt},
            "Age, sex, race · ICU type · baseline creatinine, CKD",
            "Comorbidities · illness severity (GCS, HR, SpO₂, vasopressors)",
            "Hours to first fluid · creatinine trajectory · calendar year"])
        g.shape(*A, prst="roundRect", adj=12000, fill="BBDEFB", line=LR, lw=2.0, pt=pt,
                text=[{"text": "Exposure (A)", "bold": True}, "Initial ICU fluid: LR vs NS"])
        g.shape(*Y, prst="roundRect", adj=12000, fill="FFCDD2", line="C62828", lw=2.0, pt=pt,
                text=[{"text": "Outcome (Y)", "bold": True}, "7-day incident AKI"])
        g.shape(*M, prst="roundRect", adj=12000, fill="FFF9C4", line=AMBER, lw=1.0, pt=pt - 0.5,
                text=[{"text": "Mediator (M), not adjusted", "bold": True}, "Post-treatment fluid management"])
        g.line(1.6, L[1] + L[3], A[0] + A[2] / 2, A[1], color="78909C", lw=1.25, arrow=True)
        g.line(W - 1.6, L[1] + L[3], Y[0] + Y[2] / 2, Y[1], color="78909C", lw=1.25, arrow=True)
        g.line(A[0] + A[2], A[1] + A[3] / 2, Y[0], Y[1] + Y[3] / 2, color=LR, lw=2.5, arrow=True)
        g.line(A[0] + A[2] * 0.75, A[1] + A[3], M[0], M[1] + M[3] / 2, color=AMBER, lw=1.25, dash="dash", arrow=True)
        g.line(M[0] + M[2], M[1] + M[3] / 2, Y[0] + Y[2] * 0.25, Y[1] + Y[3], color=AMBER, lw=1.25, dash="dash",
               arrow=True)
        ly = 3.3
        for x, col, dash, lw, label in ((0.0, "78909C", None, 1.25, "Confounding path (blocked by adjustment)"),
                                         (2.75, LR, None, 2.5, "Effect of interest"),
                                         (4.45, AMBER, "dash", 1.25, "Mediated path (excluded)")):
            g.line(x, ly + 0.11, x + 0.3, ly + 0.11, color=col, lw=lw, dash=dash)
            g.text(x + 0.34, ly, 2.4, 0.22, label, pt=pt - 1)
        return g.xml(pkg.next_id(), "Causal DAG", "Prespecified causal DAG")
    return build


# ── Charts ─────────────────────────────────────────────────────────────────
def step_xy(edges, dens):
    xs, ys = [edges[0]], [0.0]
    for i, d in enumerate(dens):
        xs += [edges[i], edges[i + 1]]
        ys += [d, d]
    return xs + [edges[-1]], ys + [0.0]


def ps_series(panel, trim_lines, ymax, labels=("LR", "NS")):
    e = D["bins"]
    lx, ly = step_xy(e, panel["lr"])
    nx, ny = step_xy(e, panel["ns"])
    s = [dict(name=labels[0], x=lx, y=ly, color=LR, lw=1.5), dict(name=labels[1], x=nx, y=ny, color=NS, lw=1.5)]
    if trim_lines:
        s += [dict(name="Trim bound 0.05", x=[0.05, 0.05], y=[0, ymax], color=RED, lw=1.0, dash="dash", legend=False),
              dict(name="Trim bound 0.95", x=[0.95, 0.95], y=[0, ymax], color=RED, lw=1.0, dash="dash", legend=False)]
    return s


def chart_pair(pkg, panels, pt, w=3.15, h=2.35, notes=("", "")):
    cells = []
    for (title, series, xa, ya, descr), note in zip(panels, notes):
        sub = para(run(note, pt - 1, italic=True, color=GRY), align="center", keep_next=True) if note else ""
        content = (para(run(title, pt, bold=True), align="center", keep_next=True, after=0 if note else 40)
                   + sub + pkg.chart(series, xa, ya, w, h, descr, pt=pt - 1))
        cells.append({"content": content, "valign": "top"})
    return table([cells], [4680, 4680], pt=pt, header_rows=0, borderless=True)


def ps_pair(key, pt, matching=False):
    def build(pkg):
        c = D[key]
        if matching:
            a, b = c["match_ps_before"], c["match_ps_after"]
            ta = f"(i) Before matching (n = {a['n']:,})"
            tb = f"(ii) After 1:1 matching ({b['n_lr']:,} pairs)"
        else:
            a, b = c["ps_full"], c["ps_trim"]
            auc = f"; AUC {c['auc']:.3f}" if "auc" in c else ""
            ta, tb = f"(i) Full cohort (n = {a['n']:,}{auc})", f"(ii) PS-trimmed (n = {b['n']:,})"
        ymax = nice_axis(0, max(a["lr"] + a["ns"] + b["lr"] + b["ns"]) * 1.05, 4)[1]
        xa = dict(title="Propensity score, P(LR)", min=0, max=1, major=0.2, fmt="0.0")
        ya = dict(title="Density", min=0, max=ymax, fmt="0.0", grid=True)
        notes = ("", "") if matching else ("Dashed lines: trimming bounds 0.05 and 0.95", " ")
        return chart_pair(pkg, [(ta, ps_series(a, not matching, ymax), xa, ya, "PS distribution " + ta),
                                (tb, ps_series(b, False, ymax), xa, ya, "PS distribution " + tb)], pt,
                          notes=notes)
    return build


def cif_pair(key, xlabel, pt):
    def build(pkg):
        c = D[key]["cif"]
        g = c["grid"]
        panels = []
        for ev, title, dash in (("aki", "(i) Incident AKI (primary event)", None),
                                ("death", "(ii) Death without AKI (competing event)", "dash")):
            top = max(c[f"{ev}_lr"] + c[f"{ev}_ns"])
            _, ymax, step = nice_axis(0, top * 1.1, 5)
            series = [dict(name="LR", x=g, y=c[f"{ev}_lr"], color=LR, lw=1.75, dash=dash),
                      dict(name="NS", x=g, y=c[f"{ev}_ns"], color=NS, lw=1.75, dash=dash)]
            xa = dict(title=xlabel, min=0, max=7, major=1, fmt="0")
            ya = dict(title="Cumulative incidence", min=0, max=ymax, major=step,
                      fmt="0%" if step >= 0.01 else "0.0%", grid=True)
            panels.append((title, series, xa, ya, "Cumulative incidence: " + title))
        return chart_pair(pkg, panels, pt)
    return build


def evalue_chart(key, pt):
    def build(pkg):
        e = D[key]["evalue"]
        E, rr = e["evalue"], e["rr_obs"]
        top = max(1.5, math.ceil(E * 1.6 * 4) / 4)
        # Bias contour RR_AU * RR_UY / (RR_AU + RR_UY - 1) = rr, on a grid dense near the asymptote
        xs = [rr + (top - rr) * (i / 160) ** 2.5 for i in range(1, 161)]
        pts = [(round(x, 4), round(rr * (x - 1) / (x - rr), 4)) for x in xs]
        pts = [p for p in pts if p[1] <= top]
        series = [dict(name=f"Joint confounding needed to explain RR = {rr:.3f}",
                       x=[p[0] for p in pts], y=[p[1] for p in pts], color=LR, lw=1.75),
                  dict(name=f"E-value = {E:.2f}", x=[round(E, 4)], y=[round(E, 4)], color=RED, lw=0,
                       marker=("circle", 8), label=True, legend=False)]
        ax = dict(min=1, max=top, major=0.25 if top <= 2 else 0.5, fmt="0.00" if top <= 2 else "0.0", grid=True)
        chart = pkg.chart(series, dict(ax, title="RR: unmeasured confounder – treatment"),
                          dict(ax, title="RR: unmeasured confounder – outcome"), 3.7, 3.0,
                          "E-value sensitivity curve", pt=pt - 1, legend="b")
        return chart
    return build


# ── Tables ─────────────────────────────────────────────────────────────────
def mimic_table1(pt):
    def build(pkg):
        n = D["mimic"]["table1_n"]
        rows = [["Characteristic", f"LR (n = {n['lr']:,})", f"NS (n = {n['ns']:,})", "|SMD|"]]
        for r in D["mimic"]["table1"]:
            if "section" in r:
                rows.append({"section": r["section"]})
            else:
                hi = float(r["smd"]) >= 0.1
                rows.append(["   " + r["label"], r["lr"], r["ns"],
                             {"text": r["smd"], "bold": hi, "color": RED if hi else "1A1A1A"}])
        return table(rows, [3900, 2130, 2130, 1200], pt=pt)
    return build


def comb_table1(pt):
    def build(pkg):
        m, i = D["mimic"], D["idealist"]
        mp, ip = row_of(MRES, "Primary AIPW (PS-trimmed)"), row_of(IRES, "Primary AIPW (PS-trimmed)")
        mf, i_f = row_of(MRES, "SA10: Fine-Gray sHR (AKI, death competing)"), \
            row_of(IRES, "SA10: Fine-Gray sHR (AKI, death competing)")

        def arm(c):
            p = c["ps_full"]
            return (f"{p['n_lr']:,} ({100 * p['n_lr'] / p['n']:.1f}%)", f"{p['n_ns']:,} ({100 * p['n_ns'] / p['n']:.1f}%)")

        def bal(rows_):
            return f"{sum(r['after'] < 0.1 for r in rows_)}/{len(rows_)}"

        ma, ia = arm(m), arm(i)
        rows = [["Characteristic", "MIMIC-IV (critical care)", "IDEALIST (perioperative)"],
                {"section": "Cohorts"},
                ["   Eligible cohort, n", f"{m['ps_full']['n']:,}", f"{i['ps_full']['n']:,}"],
                ["   PS-trimmed analytic cohort, n", f"{m['flow']['n_analytic']:,}", f"{i['flow']['n_analytic']:,}"],
                ["   LR arm (eligible), n (%)", ma[0], ia[0]],
                ["   NS arm (eligible), n (%)", ma[1], ia[1]],
                ["   Covariates with |SMD| < 0.1 after IPTW", bal(m["love"]), bal(i["love"])],
                {"section": "Primary result (AIPW, PS-trimmed)"},
                ["   Adjusted 7-day AKI risk, LR", f"{mp.risk_lr * 100:.1f}%", f"{ip.risk_lr * 100:.1f}%"],
                ["   Adjusted 7-day AKI risk, NS", f"{mp.risk_ns * 100:.1f}%", f"{ip.risk_ns * 100:.1f}%"],
                ["   Risk difference, pp (95% CI)", {"text": rd_text(mp), "bold": True, "color": RED} if is_sig(mp) else rd_text(mp), {"text": rd_text(ip), "bold": True, "color": RED}],
                ["   E-value (point estimate)", f"{m['evalue']['evalue']:.2f}", f"{i['evalue']['evalue']:.2f}"],
                ["   Fine-Gray sHR (95% CI)", f"{mf.rd:.3f} ({mf.rd_lower:.3f}–{mf.rd_upper:.3f})",
                 f"{i_f.rd:.3f} ({i_f.rd_lower:.3f}–{i_f.rd_upper:.3f})"]]
        return table(rows, [3800, 2780, 2780], pt=pt)
    return build


# ── Registry ───────────────────────────────────────────────────────────────
# ── Exploratory figures (01_mimic/proposal/formal_proposal_updated.docx) ──────
PROP_W = 7.2           # text width of the proposal (0.65 in margins)
COM_LABELS = {
    "ckd": "Chronic kidney disease", "diabetes_uncomplicated": "Diabetes, uncomplicated",
    "diabetes_complicated": "Diabetes, complicated", "chf": "Heart failure", "hypertension": "Hypertension",
    "liver_disease": "Liver disease", "sepsis": "Sepsis", "copd": "Chronic pulmonary disease",
    "fluid_electrolyte": "Fluid/electrolyte disorder", "coagulopathy": "Coagulopathy",
    "cancer_solid": "Solid tumor", "metastatic_cancer": "Metastatic cancer",
}


def side_by_side(panels, pt, width=PROP_W):
    """panels: [(title, builder(pkg, w) -> xml)], laid out in a borderless table."""
    def build(pkg):
        cw = int(width * 1440 / len(panels))
        cells = []
        for title, fn in panels:
            content = (para(run(title, pt, bold=True), align="center", keep_next=True, after=40)
                       + fn(pkg, width / len(panels) - 0.12))
            cells.append({"content": content, "valign": "top"})
        return table([cells], [cw] * len(panels), pt=pt, header_rows=0, borderless=True)
    return build


def explore_fig1(pt, h=2.3):
    e = D["explore"]
    cp = pt - 1

    def counts(pkg, w):
        return pkg.bar_chart(["LR", "NS"], [{"name": "ICU stays", "values": [e["n"]["LR"], e["n"]["NS"]],
                                             "point_colors": [LR, NS],
                                             "label": {"fmt": "#,##0", "pos": "outEnd"}}],
                             {}, {"title": "ICU stays", "min": 0, "max": 35000, "major": 5000, "fmt": "#,##0"},
                             w, h, "Cohort size by fluid group", pt=cp, legend=None, gap=90)

    def timing(pkg, w):
        t = e["timing"]
        top = nice_axis(0, max(t["NS"] + t["LR"]) * 1.05, target=5)
        ser = []
        for name, col in (("LR", LR), ("NS", NS)):
            x, y = step_xy(t["edges"], t[name])
            ser.append(dict(name=name, x=x, y=y, color=col, lw=1.5))
        return pkg.chart(ser, {"title": "Hours from ICU admission to first fluid", "min": 0, "max": 24, "major": 4},
                         {"title": "ICU stays", "min": 0, "max": top[1], "major": top[2], "fmt": "#,##0",
                          "grid": True},
                         w, h, "Timing of first LR or NS (30-minute bins)", pt=cp, legend="t")

    return side_by_side([("Cohort size by fluid group", counts),
                         ("Timing of first LR or NS (30-minute bins)", timing)], pt)


def explore_fig2(pt, h=2.55):
    rows = sorted(D["explore"]["comorbidity"], key=lambda r: -abs(r["smd"]))
    labels = [COM_LABELS[r["name"]] for r in rows]
    cp = pt - 1

    def prevalence(pkg, w):
        ser = [{"name": "LR", "values": [r["LR"] for r in rows], "color": LR},
               {"name": "NS", "values": [r["NS"] for r in rows], "color": NS}]
        return pkg.bar_chart(labels, ser, {}, {"title": "Prevalence (%)", "min": 0, "max": 70, "major": 10},
                             w, h, "Comorbidity prevalence by fluid group", pt=cp, legend="t", horizontal=True,
                             gap=40)

    def smd(pkg, w):
        rh = (h - 0.62) / len(rows)
        label_w, x0 = 1.4, 1.48
        x1 = w - 0.12
        lo, hi = -0.30, 0.15

        def X(v):
            return x0 + (v - lo) / (hi - lo) * (x1 - x0)

        top, bottom = 0.05, 0.05 + len(rows) * rh
        g = Group(w, h)
        for t in (-0.3, -0.2, -0.1, 0.0, 0.1):
            g.line(X(t), top, X(t), bottom, color="E3E3E3", lw=0.5)
        for i, r in enumerate(rows):
            y = top + i * rh
            g.text(0, y, label_w, rh, labels[i], pt=cp, align="right")
            v = r["smd"]
            g.shape(min(X(0), X(v)), y + rh * 0.18, abs(X(v) - X(0)), rh * 0.64,
                    fill=RED if abs(v) > 0.1 else GRN, line=None)
        g.line(X(0), top, X(0), bottom, color="262626", lw=0.75)
        for t in (-0.1, 0.1):
            g.line(X(t), top, X(t), bottom, color="E53935", lw=1.0, dash="dash")
        g.line(x0, bottom, x1, bottom, color="7F7F7F", lw=0.75)
        th = cp * 1.5 / 72
        for t in (-0.3, -0.2, -0.1, 0.0, 0.1):
            g.line(X(t), bottom, X(t), bottom + 0.04, color="7F7F7F", lw=0.75)
            g.text(X(t) - 0.25, bottom + 0.05, 0.5, th, fmt_tick(t, 0.1), pt=cp, align="center")
        g.text(x0 - 0.2, bottom + 0.05 + th, x1 - x0 + 0.4, th, "Standardized mean difference (LR vs NS)",
               pt=cp, align="center")
        ly = bottom + 0.1 + 2 * th
        sq = th * 0.6
        g.shape(x0 - 0.9, ly + (th - sq) / 2, sq, sq, fill=RED, line=None)
        g.text(x0 - 0.9 + sq + 0.04, ly, 0.75, th, "|SMD| > 0.1", pt=cp)
        g.shape(x0 + 0.05, ly + (th - sq) / 2, sq, sq, fill=GRN, line=None)
        g.text(x0 + 0.05 + sq + 0.04, ly, 0.75, th, "|SMD| ≤ 0.1", pt=cp)
        g.line(x0 + 0.95, ly + th / 2, x0 + 1.2, ly + th / 2, color="E53935", lw=1.0, dash="dash")
        g.text(x0 + 1.24, ly, 0.7, th, "|SMD| = 0.1", pt=cp)
        return g.xml(pkg.next_id(), "Comorbidity SMD", "Unadjusted standardized mean differences, LR vs NS")

    return side_by_side([("Comorbidity prevalence by fluid group", prevalence),
                         ("Unadjusted standardized mean difference", smd)], pt)


def explore_fig3(pt, h=2.3):
    e = D["explore"]
    cp = pt - 1
    colors = {"Both available": GRN, "Baseline only": "81C784", "Follow-up only": "FFB74D", "Neither": "EF9A9A"}

    def availability(pkg, w):
        ser = [{"name": k, "values": [v["LR"], v["NS"]], "color": colors[k],
                "label": {"fmt": '0"%"', "pos": "ctr", "color": "FFFFFF", "min": 5}}
               for k, v in e["availability"].items()]
        return pkg.bar_chart(["LR", "NS"], ser, {}, {"title": "Stays (%)", "min": 0, "max": 100, "major": 20},
                             w, h, "Creatinine data availability", pt=cp, legend="r", grouping="stacked", gap=60)

    def competing(pkg, w):
        ser = [{"name": k, "values": [v["LR"], v["NS"]], "color": c,
                "label": {"fmt": '0.0"%"', "pos": "outEnd", "bold": False}}
               for (k, v), c in zip(e["competing"].items(), (RED, GRY))]
        return pkg.bar_chart(["LR", "NS"], ser, {}, {"title": "Stays (%)", "min": 0, "max": 70, "major": 10},
                             w, h, "Competing events within 7 days", pt=cp, legend="t", gap=80)

    return side_by_side([("Creatinine data availability", availability),
                         ("Competing events within 7 days", competing)], pt)


def builders(pt):
    if "explore" in D:
        exp = {"explore_fig1": explore_fig1(pt), "explore_fig2": explore_fig2(pt), "explore_fig3": explore_fig3(pt)}
    else:
        exp = {}
    m, i = D["mimic"], D["idealist"]

    def compose(*parts):
        def build(pkg):
            out = []
            for p in parts:
                out.append(p if isinstance(p, str) else p(pkg))
            return "".join(out)
        return build

    b = {
        "mimic_dag": dag(pt),
        "mimic_flow": mimic_flow(pt),
        "mimic_ps": ps_pair("mimic", pt),
        "mimic_love": love(m["love"], pt - 1, "MIMIC-IV covariate balance"),
        "mimic_aipw": aipw_forest(MRES, MIMIC_AIPW, pt, "MIMIC-IV AIPW risk differences"),
        "mimic_sub": subgroup_forest(MRES, MIMIC_SUB, pt, "MIMIC-IV subgroup forest plot"),
        "mimic_cif": cif_pair("mimic", "Days since first fluid", pt),
        "mimic_evalue": evalue_chart("mimic", pt),
        "mimic_match_ps": ps_pair("mimic", pt, matching=True),
        "mimic_match_bal": love(m["match_love"], pt - 1, "Balance before/after PS matching",
                                legend=("Before matching", "After 1:1 matching")),
        "mimic_table1": mimic_table1(pt),
        "idl_flow": idl_flow(pt),
        "idl_ps": ps_pair("idealist", pt),
        "idl_love": love(i["love"], pt - 1, "IDEALIST covariate balance", domains=False),
        "idl_aipw": aipw_forest(IRES, IDL_AIPW, pt, "IDEALIST AIPW risk differences"),
        "idl_sub": subgroup_forest(IRES, IDL_SUB, pt, "IDEALIST subgroup forest plot"),
        "idl_cif": cif_pair("idealist", "Days since surgery", pt),
        "idl_evalue": evalue_chart("idealist", pt),
        "comb_primary": comb_primary(pt),
        "comb_forest": comb_forest(pt),
        "comb_table1": comb_table1(pt),
        "eicu_forest": subgroup_forest(ERES, EICU_SPEC, pt, "eICU replication forest plot"),
    }
    b["mimic_fig1"] = compose(panel_label("A", "Prespecified causal DAG", pt), b["mimic_dag"],
                              panel_label("B", "Cohort flow", pt), b["mimic_flow"])
    b["mimic_fig2"] = compose(panel_label("A", "Propensity-score overlap: full vs PS-trimmed cohort", pt),
                              b["mimic_ps"], panel_label("B", "Covariate balance before and after IPTW", pt),
                              b["mimic_love"])
    b["mimic_fig3"] = compose(panel_label("A", "AIPW risk differences: primary analysis and SA1–SA4", pt),
                              b["mimic_aipw"], panel_label("B", "Subgroups: ICU type (SA8) and sex (SA7)", pt),
                              b["mimic_sub"])
    b["mimic_fig4"] = compose(panel_label("A", "Competing-risks cumulative incidence by fluid group", pt),
                              b["mimic_cif"], panel_label("B", "E-value sensitivity to unmeasured confounding", pt),
                              b["mimic_evalue"])
    b.update(exp)
    return b


# Source PNG basename → builder key
IMAGE_KEYS = {
    "panel_1_design.png": "mimic_fig1", "panel_2_balance.png": "mimic_fig2",
    "panel_3_effects.png": "mimic_fig3", "panel_4_competing.png": "mimic_fig4",
    "fig_matching_ps.png": "mimic_match_ps", "fig_matching_balance.png": "mimic_match_bal",
    "table_1_baseline.png": "mimic_table1", "fig_cohort_flow.png": "mimic_flow",
    "fig_love_plot.png": "mimic_love", "fig_ps_overlap.png": "mimic_ps",
    "fig_subgroup_forest.png": "mimic_sub", "fig_cif_competing.png": "mimic_cif",
    "fig_cohort_flow_idealist.png": "idl_flow", "fig_ps_overlap_idealist.png": "idl_ps",
    "fig_love_plot_idealist.png": "idl_love", "fig_aipw_results_idealist.png": "idl_aipw",
    "fig_subgroup_forest_idealist.png": "idl_sub", "fig_cif_idealist.png": "idl_cif",
    "fig_evalue_idealist.png": "idl_evalue", "fig_primary_comparison.png": "comb_primary",
    "fig_cross_cohort_forest.png": "comb_forest", "fig_eicu_forest.png": "eicu_forest", "fig_unified_table1.png": "comb_table1",
    "fig_03_exposure.png": "explore_fig1", "fig_11_comorbidities.png": "explore_fig2",
    "fig_08_outcome_availability.png": "explore_fig3",
}
