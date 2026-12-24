"""Compute the aggregated numbers behind every manuscript figure and table.

Writes figure_data.json (aggregates only: histogram densities, SMDs, CIF
curves, cohort-flow counts, Table 1 rows). build_docx.py turns this file into
native Word charts, shape groups and tables.

    python3 tools/word_figures/compute_figure_data.py
"""
import json
import os
import sys
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MIMIC_DIR = os.path.join(ROOT, "01_mimic", "analysis", "results_pre_t0")
IDL_DIR = os.path.join(ROOT, "02_idealist", "analysis", "results_corrected")
MIMIC_PARQUET = os.path.join(ROOT, "parquet", "cohort_pre_t0.parquet")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "figure_data.json")

sys.path.insert(0, os.path.join(ROOT, "01_mimic", "analysis"))
import make_figures as mf  # noqa: E402
import extended_analyses as ea  # noqa: E402
import ps_matching as psm  # noqa: E402

N_BINS = 50
EDGES = np.linspace(0, 1, N_BINS + 1)


def hist_density(ps):
    counts, _ = np.histogram(ps, bins=EDGES)
    width = EDGES[1] - EDGES[0]
    return (counts / max(counts.sum(), 1) / width).round(4).tolist()


def ps_panel(ps, is_lr):
    return {"lr": hist_density(ps[is_lr]), "ns": hist_density(ps[~is_lr]),
            "n": int(len(ps)), "n_lr": int(is_lr.sum()), "n_ns": int((~is_lr).sum())}


def evalue_contour(rr):
    rr_obs = rr if rr >= 1 else 1 / rr
    e = rr_obs + np.sqrt(rr_obs * (rr_obs - 1))
    xs = np.linspace(rr_obs + 0.005, 6.0, 120)
    ys = rr_obs * (xs - 1) / (xs - rr_obs)
    keep = (ys > 0) & (ys <= 6.0)
    return {"rr_obs": float(rr_obs), "evalue": float(e),
            "x": xs[keep].round(4).tolist(), "y": ys[keep].round(4).tolist()}


def aj_curves(time, event, treat, grid):
    out = {}
    for arm, mask in (("lr", treat == 1), ("ns", treat == 0)):
        for cause, key in ((1, "aki"), (2, "death")):
            _, c = ea.aalen_johansen_cif(time[mask], event[mask], cause=cause, grid=grid)
            out[f"{key}_{arm}"] = c.round(5).tolist()
    return out


# ── MIMIC-IV ────────────────────────────────────────────────────────────────
def mimic():
    df = pd.read_parquet(MIMIC_PARQUET)
    enriched = ["ckd", "liver_disease", "heart_failure", "sepsis", "cancer", "diabetes",
                "electrolyte_disorder", "has_prior_admission", "vasopressor_pre", "gcs_min_pre", "hr_max_pre",
                "spo2_min_pre", "cr_slope_pre", "n_cr_pre", "year"]

    eligible = df.query("has_baseline_cr==1 and has_followup_cr==1").copy()
    eligible["aki_flag"] = (
        ((eligible["max_fu_creatinine"] - eligible["baseline_creatinine"]) >= 0.3)
        | ((eligible["max_fu_creatinine"] / eligible["baseline_creatinine"].replace(0, np.nan)) >= 1.5)
    ).astype(int)
    cohort = eligible.query("baseline_creatinine<=4.0").copy()
    cohort["female"] = (cohort["gender"] == "F").astype(int)
    cohort["race_white"] = (cohort["race_cat"] == "WHITE").astype(int)
    cohort["race_black"] = (cohort["race_cat"] == "BLACK").astype(int)
    cohort["log_baseline_cr"] = np.log1p(cohort["baseline_creatinine"])
    cohort["ckd_proxy"] = (cohort["baseline_creatinine"] > 1.5).astype(int)
    cohort["treat"] = (cohort["fluid_type"] == "LR").astype(int)
    cu = pd.get_dummies(cohort["first_careunit"], prefix="cu", drop_first=True).astype(int)
    cohort = pd.concat([cohort.reset_index(drop=True), cu.reset_index(drop=True)], axis=1)
    cov = (["female", "anchor_age", "race_white", "race_black", "log_baseline_cr", "ckd_proxy",
            "hours_from_icu_admit"] + list(cu.columns)
           + [c for c in enriched if c in cohort.columns])

    X, A = cohort[cov].values, cohort["treat"].values
    ps_full, auc = mf.fit_ps(X, A)
    keep = (ps_full >= 0.05) & (ps_full <= 0.95)
    ct = cohort[keep].reset_index(drop=True)
    Xt, At = X[keep], A[keep]
    ps_t, _ = mf.fit_ps(Xt, At)
    p_t = At.mean()
    w = np.where(At == 1, p_t / np.clip(ps_t, 1e-6, 1), (1 - p_t) / np.clip(1 - ps_t, 1e-6, 1))
    cdf = pd.DataFrame(Xt, columns=cov)
    ts = pd.Series(At)
    smd_b = {c: mf.smd_fn(cdf.loc[ts == 1, c].dropna().values, cdf.loc[ts == 0, c].dropna().values) for c in cov}
    smd_a = {c: mf.weighted_smd_fn(c, ts, cdf, w) for c in cov}

    def ordered_cols(cols):
        mf.DOMAINS["ICU Type"] = [c for c in cols if c.startswith("cu_")]
        out = []
        for dom in ["Demographics", "Kidney", "Comorbidities", "Severity", "Timing", "ICU Type"]:
            out += [(dom, c) for c in mf.DOMAINS[dom] if c in cols]
        seen = {c for _, c in out}
        return out + [("Other", c) for c in cols if c not in seen]

    love = [{"domain": d, "label": mf.clean_label(c), "before": round(float(smd_b[c]), 4),
             "after": round(float(smd_a[c]), 4)} for d, c in ordered_cols(cov)]

    # 1:1 greedy NN matching without replacement, exactly as ps_matching.py
    # (the source of the reported PS-matching estimate, n = 2 x pairs).
    mcoh, mcov_cols = psm.prepare_cohort(MIMIC_PARQUET)
    mX, mA_all = mcoh[mcov_cols].values, mcoh["treat"].values
    mps, _, _ = psm.fit_ps(mX, mA_all)
    mkeep = (mps >= 0.05) & (mps <= 0.95)
    coh_t, A_mt, ps_mt = mcoh[mkeep].reset_index(drop=True), mA_all[mkeep], mps[mkeep]
    logit = np.log(ps_mt / (1 - np.clip(ps_mt, 1e-6, 1 - 1e-6)))
    caliper = 0.2 * logit.std()
    lr_idx, ns_idx = np.where(A_mt == 1)[0], np.where(A_mt == 0)[0]
    m_lr, m_ns = psm.match_1to1(logit[lr_idx], logit[ns_idx], lr_idx, ns_idx, caliper)
    matched = coh_t.iloc[np.concatenate([m_lr, m_ns])].reset_index(drop=True)
    A_m = np.concatenate([np.ones(len(m_lr), int), np.zeros(len(m_ns), int)])
    smd_um = {c: psm.smd(c, A_mt, coh_t) for c in mcov_cols}
    smd_m = {c: psm.smd(c, A_m, matched) for c in mcov_cols}
    match_love = [{"domain": d, "label": mf.clean_label(c), "before": round(float(smd_um[c]), 4),
                   "after": round(float(smd_m[c]), 4)} for d, c in ordered_cols(mcov_cols)]
    match_before = ps_panel(ps_mt, A_mt == 1)
    match_after = {"lr": hist_density(ps_mt[m_lr]), "ns": hist_density(ps_mt[m_ns]),
                   "n": int(2 * len(m_lr)), "n_lr": int(len(m_lr)), "n_ns": int(len(m_ns))}

    _rs = pd.read_csv(os.path.join(MIMIC_DIR, "results_summary.csv")).set_index("analysis")
    _n_prim = int(_rs.loc["Primary AIPW (PS-trimmed)", "n"])
    n_all = len(df)
    flow = {
        "n_all": n_all, "n_lr_raw": int(df.fluid_type.eq("LR").sum()),
        "n_ns_raw": int(df.fluid_type.eq("NS").sum()),
        "n_no_cr": n_all - len(eligible), "n_eligible": len(eligible),
        "n_prev_aki": len(eligible) - int((eligible.baseline_creatinine <= 4.0).sum()),
        "n_primary": len(cohort), "n_lr": int(A.sum()), "n_ns": int((1 - A).sum()),
        "n_analytic": _n_prim, "n_trimmed": len(cohort) - _n_prim,
    }

    # Table 1 (same rows as make_figures.fig_table1)
    lr, ns = cohort[cohort.treat == 1], cohort[cohort.treat == 0]

    def pct(s, c):
        return f"{s[c].mean() * 100:.1f} ({s[c].sum():,.0f})"

    def miqr(s, c):
        q1, med, q3 = s[c].quantile([0.25, 0.5, 0.75])
        return f"{med:.1f} [{q1:.1f}–{q3:.1f}]"

    def smd(c):
        return f"{mf.smd_fn(lr[c].dropna().values, ns[c].dropna().values):.2f}"

    t1 = [{"section": "Demographics"}]
    t1 += [{"label": l, "lr": f(lr, c), "ns": f(ns, c), "smd": smd(c)} for l, f, c in [
        ("Age, years, median [IQR]", miqr, "anchor_age"), ("Female sex, % (n)", pct, "female"),
        ("Race: White, % (n)", pct, "race_white"), ("Race: Black, % (n)", pct, "race_black")]]
    t1 += [{"section": "Kidney function"},
           {"label": "Baseline creatinine, mg/dL, median [IQR]", "lr": miqr(lr, "baseline_creatinine"),
            "ns": miqr(ns, "baseline_creatinine"), "smd": smd("baseline_creatinine")},
           {"label": "CKD proxy (Cr > 1.5), % (n)", "lr": pct(lr, "ckd_proxy"), "ns": pct(ns, "ckd_proxy"),
            "smd": smd("ckd_proxy")}]
    t1 += [{"section": "History from admissions before t₀"}]
    t1 += [{"label": f"{l}, % (n)", "lr": pct(lr, c), "ns": pct(ns, c), "smd": smd(c)} for c, l in [
        ("has_prior_admission", "Any prior admission on record"), ("ckd", "CKD"), ("liver_disease", "Liver disease"), ("heart_failure", "Heart failure"),
        ("sepsis", "Sepsis"), ("cancer", "Cancer"), ("diabetes", "Diabetes"),
        ("electrolyte_disorder", "Electrolyte disorder")]]
    t1 += [{"section": "Severity (24 h before t₀)"},
           {"label": "Vasopressor before t₀, % (n)", "lr": pct(lr, "vasopressor_pre"), "ns": pct(ns, "vasopressor_pre"), "smd": smd("vasopressor_pre")},
           {"label": "GCS total score (3–15), minimum, median [IQR]", "lr": miqr(lr, "gcs_min_pre"), "ns": miqr(ns, "gcs_min_pre"), "smd": smd("gcs_min_pre")},
           {"label": "Heart rate maximum, median [IQR]", "lr": miqr(lr, "hr_max_pre"), "ns": miqr(ns, "hr_max_pre"), "smd": smd("hr_max_pre")}]
    t1 += [{"section": "Timing"},
           {"label": "Hours to first fluid, median [IQR]", "lr": miqr(lr, "hours_from_icu_admit"), "ns": miqr(ns, "hours_from_icu_admit"), "smd": smd("hours_from_icu_admit")},
           {"label": "ICU length of stay, h, median [IQR] (post-treatment; not adjusted)", "lr": miqr(lr, "los_hours"), "ns": miqr(ns, "los_hours"), "smd": smd("los_hours")}]
    t1 += [{"section": "Outcome (crude)"},
           {"label": "7-day AKI, % (n)", "lr": pct(lr, "aki_flag"), "ns": pct(ns, "aki_flag"), "smd": smd("aki_flag")}]

    # Competing-risks CIF (same construction as extended_analyses.fine_gray_analysis)
    ccoh, _ = ea.prepare_base(df)
    time, event = ea.build_competing_time_event(ccoh)
    grid = np.linspace(0, 7, 71)
    cif = {"grid": grid.round(3).tolist(), **aj_curves(time, event, ccoh["treat"].values, grid)}

    ev = pd.read_csv(os.path.join(MIMIC_DIR, "evalue_summary.csv")).iloc[0]
    return {
        "flow": flow, "auc": round(float(auc), 3),
        "ps_full": ps_panel(ps_full, A == 1), "ps_trim": ps_panel(ps_t, At == 1),
        "love": love, "match_love": match_love,
        "match_ps_before": match_before, "match_ps_after": match_after,
        "match_caliper": round(float(caliper), 3), "table1": t1,
        "table1_n": {"lr": int(len(lr)), "ns": int(len(ns))},
        "cif": cif, "evalue": evalue_contour(float(ev["rr"])),
    }


# ── IDEALIST ────────────────────────────────────────────────────────────────
IDL_LABELS = {
    "age": "Age", "bmi": "BMI", "baseline_creatinine": "Baseline creatinine", "egfr": "eGFR",
    "serum_creatinine_min_0_7": "Creatinine min (0–7 d)", "serum_creatinine_max_0_7": "Creatinine max (0–7 d)",
    "serum_creatinine_mean_0_7": "Creatinine mean (0–7 d)", "count_serum_creatinine_0_7": "No. creatinine tests (0–7 d)",
    "serum_creatinine_min_8_365": "Creatinine min (8–365 d)", "serum_creatinine_max_8_365": "Creatinine max (8–365 d)",
    "diabetes": "Diabetes", "liverd": "Liver disease", "ichf": "Heart failure", "icancer": "Cancer",
    "icpd": "Chronic pulmonary disease", "icvd": "Cerebrovascular disease", "imi": "Myocardial infarction",
    "ipvd": "Peripheral vascular disease", "htn_c": "Hypertension", "hypothy": "Hypothyroidism",
    "depress": "Depression", "anemia": "Anemia", "obese": "Obesity", "wghtloss": "Weight loss",
    "coag": "Coagulopathy", "alc_drug": "Alcohol/drug use", "nephrotoxic": "Nephrotoxic drugs",
    "nsaids": "NSAIDs", "aminoglycosides": "Aminoglycosides", "vancomycin": "Vancomycin",
    "pressors_inotropes": "Pressors/inotropes", "admit_year": "Admission year",
    "time_to_surgery_hours": "Hours admission to surgery", "days_since_last_surgery": "Days since last surgery",
    "prev_surgery_7d": "Surgery in prior 7 d", "night_admission": "Night admission",
    "wbc_mean_0_7": "WBC mean (0–7 d)", "plt_mean_0_7": "Platelets mean (0–7 d)",
    "hgb_mean_0_7": "Hemoglobin mean (0–7 d)", "sex_MALE": "Male sex",
}


def idealist():
    cohort = pd.read_parquet(os.path.join(IDL_DIR, "cohort_full_ps_idealist.parquet"),
                             columns=["fluid_type", "baseline_creatinine"])
    ps_full = np.load(os.path.join(IDL_DIR, "ps_full_idealist.npy"))
    ps_trim = np.load(os.path.join(IDL_DIR, "ps_trim_idealist.npy"))
    is_lr = cohort.fluid_type.eq("LR").values
    keep = (ps_full >= 0.05) & (ps_full <= 0.95)

    res = pd.read_csv(os.path.join(IDL_DIR, "results_summary_idealist.csv"))
    prim = res[res.analysis == "Primary AIPW (PS-trimmed)"].iloc[0]
    elig = cohort.baseline_creatinine <= 4.0
    flow = {
        # counts before eligibility come from the extract_cohort.py log (job 55793420)
        "n_linked": 148129, "n_no_cr": 275, "n_prev_aki": 3833,
        "n_all": len(cohort), "n_lr_raw": int(is_lr.sum()), "n_ns_raw": int((~is_lr).sum()),
        "n_primary": int(elig.sum()), "n_lr": int((is_lr & elig).sum()), "n_ns": int((~is_lr & elig).sum()),
        "n_analytic": int(prim.n), "n_trimmed": int(elig.sum()) - int(prim.n),
    }

    bal = pd.read_csv(os.path.join(IDL_DIR, "balance_idealist.csv"), index_col=0)
    bal = bal.reindex(bal.smd_before.abs().sort_values(ascending=False).index)
    love = [{"domain": "", "label": IDL_LABELS.get(k, k), "before": round(abs(float(r.smd_before)), 4),
             "after": round(abs(float(r.smd_after)), 4)} for k, r in bal.iterrows()]

    fg = pd.read_csv(os.path.join(IDL_DIR, "fg_data_idealist.csv"))
    grid = np.linspace(0, 7, 71)
    cif = {"grid": grid.round(3).tolist(),
           **aj_curves(fg["T"].values, fg["E"].values.astype(int), fg["A"].values, grid)}

    ev = pd.read_csv(os.path.join(IDL_DIR, "evalue_summary_idealist.csv")).iloc[0]
    return {
        "flow": flow,
        "ps_full": ps_panel(ps_full, is_lr),
        "ps_trim": ps_panel(ps_trim, is_lr[keep]) if len(ps_trim) == keep.sum() else None,
        "love": love, "cif": cif, "evalue": evalue_contour(float(ev["rr"])),
    }


EXPLORE_PARQUET = os.path.join(ROOT, "01_mimic", "00_exploratory", "cohort_analytic.parquet")
MIMIC_HOSP = os.path.abspath(os.path.join(ROOT, "..", "mimiciv", "3.1", "hosp"))
# Same ICD prefixes as 01_mimic/00_exploratory/mimic_iv_cohort_analysis.ipynb (cell 41)
COMORBIDITY_CODES = {
    "ckd": {9: ["585", "586", "V420", "V451", "V56"], 10: ["N18", "N19", "Z491", "Z492", "Z940", "Z992"]},
    "diabetes_uncomplicated": {9: ["2500", "2501", "2502", "2503"],
                               10: ["E100", "E101", "E109", "E110", "E111", "E119", "E120", "E129", "E130",
                                    "E139", "E140", "E149"]},
    "diabetes_complicated": {9: ["2504", "2505", "2506", "2507", "2508", "2509"],
                             10: ["E102", "E103", "E104", "E105", "E106", "E107", "E108", "E112", "E113",
                                  "E114", "E115", "E116", "E117", "E118"]},
    "chf": {9: ["398", "402", "404", "4254", "4255", "4257", "4258", "4259", "428"],
            10: ["I099", "I110", "I130", "I132", "I255", "I420", "I425", "I426", "I427", "I428", "I429",
                 "I43", "I50"]},
    "hypertension": {9: ["401", "402", "403", "404", "405"], 10: ["I10", "I11", "I12", "I13", "I15"]},
    "liver_disease": {9: ["070", "456", "570", "571", "572", "573", "V427"],
                      10: ["B18", "I85", "I864", "I982", "K70", "K711", "K713", "K714", "K715", "K717", "K72",
                           "K73", "K74", "K760", "K762", "K763", "K764", "K765", "K766", "K767", "K768",
                           "K769", "Z944"]},
    "sepsis": {9: ["038", "0031", "0202", "03682", "03693", "54021", "78552", "99591", "99592"],
               10: ["A02", "A20", "A22", "A24", "A26", "A32", "A39", "A40", "A41", "A42", "B37", "R6520",
                    "R6521"]},
    "copd": {9: ["490", "491", "492", "493", "494", "495", "496", "500", "501", "502", "503", "504", "505"],
             10: ["J40", "J41", "J42", "J43", "J44", "J45", "J46", "J47", "J60", "J61", "J62", "J63", "J64",
                  "J65", "J66", "J67"]},
    "fluid_electrolyte": {9: ["276"], 10: ["E86", "E87"]},
    "coagulopathy": {9: ["286", "2871", "2873", "2874", "2875"],
                     10: ["D65", "D66", "D67", "D68", "D691", "D693", "D694", "D695", "D696"]},
    "cancer_solid": {9: [str(c) for c in range(140, 196) if c != 173],
                     10: ["C0", "C1", "C2", "C3", "C4", "C5", "C6", "C70", "C71", "C72", "C73", "C74", "C75",
                          "C76"]},
    "metastatic_cancer": {9: ["196", "197", "198", "199"], 10: ["C77", "C78", "C79", "C80"]},
}


def explore():
    """Exploratory-cohort figures used in 01_mimic/proposal/formal_proposal_updated.docx."""
    c = pd.read_parquet(EXPLORE_PARQUET)
    lr = (c["fluid_type"] == "LR").values
    out = {"n": {"LR": int(lr.sum()), "NS": int((~lr).sum())}}

    edges = np.arange(0, 24.5, 0.5)
    h = c["hours_from_icu_admit"].clip(upper=24 - 1e-9)
    out["timing"] = {"edges": edges.tolist(),
                     "LR": np.histogram(h[lr], bins=edges)[0].tolist(),
                     "NS": np.histogram(h[~lr], bins=edges)[0].tolist()}

    b, f = c["has_baseline_cr"].astype(bool), c["has_followup_cr"].astype(bool)
    cats = {"Both available": b & f, "Baseline only": b & ~f, "Follow-up only": ~b & f, "Neither": ~b & ~f}
    out["availability"] = {k: {"LR": round(float(v[lr].mean() * 100), 2), "NS": round(float(v[~lr].mean() * 100), 2)}
                           for k, v in cats.items()}
    out["competing"] = {k: {"LR": round(float(c[col][lr].mean() * 100), 2),
                            "NS": round(float(c[col][~lr].mean() * 100), 2)}
                        for k, col in (("Died within 7 days", "died_7d"),
                                       ("Discharged alive before 7 days", "discharged_early_7d"))}

    dx = pd.read_csv(os.path.join(MIMIC_HOSP, "diagnoses_icd.csv"),
                     usecols=["hadm_id", "seq_num", "icd_code", "icd_version"])
    dx = dx[dx["hadm_id"].isin(set(c["hadm_id"].dropna().astype(int))) & (dx["seq_num"] > 1)]
    dx["icd_code"] = dx["icd_code"].astype(str).str.strip()
    com = []
    for name, codes in COMORBIDITY_CODES.items():
        pos = set()
        for ver, pfx in codes.items():
            sub = dx[dx["icd_version"] == ver]
            pos.update(sub.loc[sub["icd_code"].str.startswith(tuple(pfx)), "hadm_id"].tolist())
        flag = c["hadm_id"].isin(pos).astype(int)
        g1, g0 = flag[lr], flag[~lr]
        sd = np.sqrt((g1.var() + g0.var()) / 2)
        com.append({"name": name, "LR": round(float(g1.mean() * 100), 2), "NS": round(float(g0.mean() * 100), 2),
                    "smd": round(float((g1.mean() - g0.mean()) / sd if sd > 0 else 0), 4)})
    out["comorbidity"] = com
    return out


SECTIONS = {"mimic": mimic, "idealist": idealist, "explore": explore}


def main():
    """python3 compute_figure_data.py [section ...]; default recomputes every section."""
    wanted = sys.argv[1:] or list(SECTIONS)
    data = json.load(open(OUT)) if os.path.exists(OUT) and sys.argv[1:] else {}
    data["bins"] = EDGES.round(4).tolist()
    for k in wanted:
        data[k] = SECTIONS[k]()
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print(f"wrote {OUT}")
    for k in ("mimic", "idealist"):
        if k in wanted:
            print(k, "flow:", data[k]["flow"])


if __name__ == "__main__":
    main()
