"""README gallery PNGs for the eICU replication, drawn from aggregate outputs only.

Word documents use native figures built by tools/word_figures; these PNGs are for GitHub.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)
D = json.load(open(os.path.join(HERE, "figure_inputs_eicu.json")))
RES = pd.read_csv(os.path.join(HERE, "results_summary_eicu.csv"))
BAL = pd.read_csv(os.path.join(HERE, "balance_eicu.csv"))
LR, NS, GRY = "#1565C0", "#E65100", "#546E7A"


def forest():
    rows = RES[RES.analysis != "Fine-Gray sHR"].iloc[::-1]
    fig, ax = plt.subplots(figsize=(8, 0.42 * len(rows) + 1.2))
    for i, (_, r) in enumerate(rows.iterrows()):
        prim = r.analysis.startswith("Primary")
        c = LR if prim else GRY
        ax.plot([r.rd_lower * 100, r.rd_upper * 100], [i, i], color=c, lw=1.6)
        ax.plot(r.rd * 100, i, "D" if prim else "o", color=c, ms=7 if prim else 5)
        ax.text(11.5, i, f"{r.rd*100:+.2f} ({r.rd_lower*100:+.2f}, {r.rd_upper*100:+.2f})", va="center", fontsize=8)
    ax.axvline(0, color="k", lw=0.8, ls="--")
    ax.set_yticks(range(len(rows)), [a.replace("<=", "≤") for a in rows.analysis], fontsize=8)
    ax.set_xlim(-6, 11)
    ax.set_xlabel("Risk difference, LR − NS (percentage points)")
    ax.set_title("eICU replication: AIPW risk differences (95% hospital-cluster bootstrap CI)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_eicu_forest.png"), dpi=150)


def ps_overlap():
    mids = (np.linspace(0, 1, 51)[:-1] + 0.01)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.2), sharey=False)
    for ax, key, title in ((axes[0], "ps_full", f"Full cohort (n={D['n_cohort']:,})"),
                           (axes[1], "ps_trim", f"PS-trimmed, PS refit (n={D['n_trimmed']:,})")):
        ax.bar(mids, D[key]["lr"], width=0.02, color=LR, alpha=0.6, label="LR")
        ax.bar(mids, D[key]["ns"], width=0.02, color=NS, alpha=0.5, label="NS")
        for b in (0.05, 0.95):
            ax.axvline(b, color="k", ls="--", lw=0.8)
        ax.set_title(title, fontsize=10)
        ax.set_xlabel("Propensity score (probability of LR)")
    axes[0].set_ylabel("Density")
    axes[0].legend(frameon=False)
    fig.suptitle(f"eICU propensity-score overlap (AUC {D['auc']:.3f})", fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_ps_overlap_eicu.png"), dpi=150)


def love():
    b = BAL.reindex(BAL.smd_before.abs().sort_values().index)
    fig, ax = plt.subplots(figsize=(7, 0.22 * len(b) + 1.2))
    y = np.arange(len(b))
    ax.scatter(b.smd_before.abs(), y, color=NS, s=18, label="Before IPTW")
    ax.scatter(b.smd_after.abs(), y, color=LR, s=18, label="After IPTW")
    ax.axvline(0.1, color="k", ls="--", lw=0.8)
    ax.set_yticks(y, [l.replace("_", " ").replace("dx group ", "dx: ").replace("numbedscategory", "beds") for l in b.label], fontsize=7)
    ax.set_xlabel("|Standardized mean difference|")
    ax.set_title("eICU covariate balance (PS-trimmed cohort)", fontsize=10)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_love_plot_eicu.png"), dpi=150)


def cif():
    c, fg = D["cif"], D["fine_gray"]
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.step(c["grid"], np.array(c["aki_lr"]) * 100, where="post", color=LR, label="AKI, LR")
    ax.step(c["grid"], np.array(c["aki_ns"]) * 100, where="post", color=NS, label="AKI, NS")
    ax.step(c["grid"], np.array(c["death_lr"]) * 100, where="post", color=LR, ls="--", label="Death before AKI, LR")
    ax.step(c["grid"], np.array(c["death_ns"]) * 100, where="post", color=NS, ls="--", label="Death before AKI, NS")
    ax.set_xlabel("Days since first fluid")
    ax.set_ylabel("Cumulative incidence (%)")
    ax.set_title(f"eICU competing risks: Fine-Gray sHR {fg['shr']:.3f} ({fg['shr_lower']:.3f}, {fg['shr_upper']:.3f})",
                 fontsize=10)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_cif_eicu.png"), dpi=150)


if __name__ == "__main__":
    for f in (forest, ps_overlap, love, cif):
        f()
    print(sorted(os.listdir(OUT)))
