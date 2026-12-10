"""
eICU-CRD: LR vs NS -> 7-day incident AKI. Primary AIPW, sensitivity analyses,
PS matching, Fine-Gray competing risks, E-value and subgroups.

Same estimator as 01_mimic/analysis/full_analysis.py:
  - logistic PS, trimming to [0.05, 0.95], PS refit on the trimmed cohort
  - AIPW with one outcome model on (A, X)
  - 95% percentile bootstrap that repeats the whole estimation on each resample
Multicenter differences:
  - hospital indicators (hospitals with >= HOSP_MIN eligible stays) in the PS and outcome models
  - bootstrap resamples hospitals (cluster bootstrap), not patients
  - covariates are measured at or before time zero (MIMIC's ICU length of stay is not used)

Outputs (this folder): results_summary_eicu.csv, balance_eicu.csv, evalue_summary_eicu.csv,
figure_inputs_eicu.json (aggregates only). Patient-level arrays go to _cache/ (not tracked).

    python3 full_analysis.py [--n-boot 200] [--jobs 8]
"""
import argparse
import json
import os
import time
import warnings

warnings.filterwarnings("ignore")
import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.neighbors import NearestNeighbors
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

SEED = 42
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_cache")
COHORT = os.path.join(HERE, "cohort_eicu.parquet")
RES = os.path.join(HERE, "results_summary_eicu.csv")
BAL = os.path.join(HERE, "balance_eicu.csv")
EV = os.path.join(HERE, "evalue_summary_eicu.csv")
FIG = os.path.join(HERE, "figure_inputs_eicu.json")
PS_LO, PS_HI = 0.05, 0.95
HOSP_MIN = 100

NUM = ["age", "female", "eth_white", "eth_black", "eth_hispanic", "bmi", "log_baseline_cr", "ckd_proxy",
       "n_cr_pre", "hours_from_icu_admit", "hosp_to_icu_hours", "teaching", "vasopressor_pre", "hr_max_pre",
       "spo2_min_pre", "map_min_pre"]
CAT = ["unittype", "admit_source", "admit_dx_group", "region", "numbedscategory", "year"]
LABELS = {
    "age": "Age (years)", "female": "Female sex", "eth_white": "Ethnicity: White", "eth_black": "Ethnicity: Black",
    "eth_hispanic": "Ethnicity: Hispanic", "bmi": "BMI", "log_baseline_cr": "Log baseline creatinine",
    "ckd_proxy": "CKD proxy (Cr > 1.5)", "n_cr_pre": "No. creatinine tests pre-t0",
    "hours_from_icu_admit": "Hours from ICU admission to fluid", "hosp_to_icu_hours": "Hours from hospital to ICU admission",
    "teaching": "Teaching hospital", "vasopressor_pre": "Vasopressor before fluid", "hr_max_pre": "Heart rate max pre-t0",
    "spo2_min_pre": "SpO2 min pre-t0", "map_min_pre": "MAP min pre-t0",
    "apache_diabetes": "Diabetes (APACHE)", "apache_cirrhosis": "Cirrhosis", "apache_hepaticfailure": "Hepatic failure",
    "apache_immunosuppression": "Immunosuppression", "apache_metastaticcancer": "Metastatic cancer",
    "apache_lymphoma": "Lymphoma", "apache_leukemia": "Leukemia", "apache_aids": "AIDS",
    "apache_electivesurgery": "Elective surgery", "apache_readmit": "ICU readmission",
    "ph_ckd": "History: kidney disease", "ph_chf": "History: heart failure", "ph_copd": "History: COPD/asthma",
    "ph_htn": "History: hypertension", "ph_diabetes": "History: diabetes", "ph_liver": "History: liver disease",
    "ph_cancer": "History: cancer", "ph_cad": "History: coronary disease", "ph_stroke": "History: stroke/TIA",
    "dx_sepsis": "Sepsis diagnosis pre-t0", "dx_shock": "Shock diagnosis pre-t0",
    "dx_arf_resp": "Respiratory failure pre-t0", "dx_hypovolemia": "Hypovolemia pre-t0",
    "dx_gi_bleed": "GI bleeding pre-t0",
}


# ── data ───────────────────────────────────────────────────────────────────
def load(cr_max=4.0):
    df = pd.read_parquet(COHORT)
    df = df[df.baseline_creatinine <= cr_max].reset_index(drop=True)
    ap = [c for c in df.columns if c.startswith("apache_")]
    df[ap] = df[ap].fillna(0)  # blank = condition not recorded
    df["treat"] = (df.fluid_type == "LR").astype(int)
    df["log_baseline_cr"] = np.log1p(df.baseline_creatinine)
    df["ckd_proxy"] = (df.baseline_creatinine > 1.5).astype(int)
    df["year"] = df.year.astype(str)
    return df


def design(df, hospitals=True, hosp_levels=None):
    flags = [c for c in df.columns if c.startswith(("apache_", "ph_", "dx_"))]
    X = df[NUM + flags].astype(float)
    X = pd.concat([X, pd.get_dummies(df[CAT].astype(str), drop_first=True, dtype=float)], axis=1)
    if hospitals:
        if hosp_levels is None:
            vc = df.hospitalid.value_counts()
            hosp_levels = sorted(vc[vc >= HOSP_MIN].index)
        h = df.hospitalid.where(df.hospitalid.isin(hosp_levels), -1)
        X = pd.concat([X, pd.get_dummies(h.astype(int), prefix="hosp", dtype=float).iloc[:, 1:]], axis=1)
    return X, hosp_levels


def model():
    return Pipeline([("imp", SimpleImputer(strategy="median")), ("scl", StandardScaler()),
                     ("clf", LogisticRegression(max_iter=1000, C=1.0, solver="lbfgs"))])


def fit_ps(X, A):
    m = model().fit(X, A)
    return m.predict_proba(X)[:, 1]


def aipw(Y, A, ps, X):
    n = len(Y)
    m = model().fit(np.column_stack([A, X]), Y)
    mu1 = m.predict_proba(np.column_stack([np.ones(n), X]))[:, 1]
    mu0 = m.predict_proba(np.column_stack([np.zeros(n), X]))[:, 1]
    ps = np.clip(ps, 1e-6, 1 - 1e-6)
    p1 = (mu1 + A * (Y - mu1) / ps).mean()
    p0 = (mu0 + (1 - A) * (Y - mu0) / (1 - ps)).mean()
    return p1 - p0, p1, p0


def iptw(Y, A, ps):
    p = A.mean()
    w = np.where(A == 1, p / np.clip(ps, 1e-6, 1), (1 - p) / np.clip(1 - ps, 1e-6, 1))
    r1 = np.sum(A * w * Y) / np.sum(A * w)
    r0 = np.sum((1 - A) * w * Y) / np.sum((1 - A) * w)
    return r1 - r0, r1, r0


def estimate(df, outcome, trim=True, estimator="aipw", hospitals=True):
    """Whole pipeline on one data set: PS, trimming, PS refit, estimator."""
    d = df[df[outcome].notna()].reset_index(drop=True)
    X, _ = design(d, hospitals)
    X = X.values
    A, Y = d.treat.values, d[outcome].values.astype(float)
    ps = fit_ps(X, A)
    if trim:
        k = (ps >= PS_LO) & (ps <= PS_HI)
        X, A, Y = X[k], A[k], Y[k]
        ps = fit_ps(X, A)
    rd, r1, r0 = aipw(Y, A, ps, X) if estimator == "aipw" else iptw(Y, A, ps)
    return rd, r1, r0, len(Y)


def cluster_resample(df, rng):
    hosp = df.hospitalid.unique()
    pick = rng.choice(hosp, size=len(hosp), replace=True)
    groups = df.groupby("hospitalid").indices
    idx = np.concatenate([groups[h] for h in pick])
    return df.iloc[idx].reset_index(drop=True)


def run(df, label, outcome="aki_flag", n_boot=200, jobs=8, **kw):
    t = time.time()
    rd, r1, r0, n = estimate(df, outcome, **kw)

    def one(seed):
        b = cluster_resample(df, np.random.default_rng(seed))
        try:
            return estimate(b, outcome, **kw)[0]
        except Exception:
            return np.nan

    rds = np.array(Parallel(n_jobs=jobs)(delayed(one)(SEED + i) for i in range(n_boot))) if n_boot else np.array([])
    lo, hi = (np.nanpercentile(rds, 2.5), np.nanpercentile(rds, 97.5)) if n_boot else (np.nan, np.nan)
    print(f"  {label:<38} n={n:>7,}  RD={100 * rd:+.2f} pp  ({100 * lo:+.2f}, {100 * hi:+.2f})  "
          f"LR={100 * r1:.1f}% NS={100 * r0:.1f}%  [{time.time() - t:.0f}s]", flush=True)
    return {"analysis": label, "n": n, "rd": rd, "rd_lower": lo, "rd_upper": hi, "risk_lr": r1, "risk_ns": r0,
            "n_boot": int(np.isfinite(rds).sum())}


# ── balance ────────────────────────────────────────────────────────────────
def smd(x, A, w=None):
    w = np.ones(len(x)) if w is None else w
    x = np.where(np.isnan(x), np.nanmedian(x), x)
    m1, m0 = np.average(x[A == 1], weights=w[A == 1]), np.average(x[A == 0], weights=w[A == 0])
    v1 = np.average((x[A == 1] - m1) ** 2, weights=w[A == 1])
    v0 = np.average((x[A == 0] - m0) ** 2, weights=w[A == 0])
    s = np.sqrt((v1 + v0) / 2)
    return abs(m1 - m0) / s if s > 0 else 0.0


# ── matching ───────────────────────────────────────────────────────────────
def matching(df, n_boot, jobs):
    X, _ = design(df)
    X, A, Y = X.values, df.treat.values, df.aki_flag.values
    ps = fit_ps(X, A)
    k = (ps >= PS_LO) & (ps <= PS_HI)
    ps, A, Y = ps[k], A[k], Y[k]
    hosp = df.hospitalid.values[k]
    lg = np.log(ps / (1 - ps))
    cal = 0.2 * lg.std()
    li, ni = np.where(A == 1)[0], np.where(A == 0)[0]
    d, j = NearestNeighbors(n_neighbors=1).fit(lg[ni, None]).kneighbors(lg[li, None])
    used, ml, mn = set(), [], []
    for i in np.argsort(d[:, 0]):
        if d[i, 0] <= cal and j[i, 0] not in used:
            used.add(j[i, 0])
            ml.append(li[i])
            mn.append(ni[j[i, 0]])
    ml, mn = np.array(ml), np.array(mn)
    rd = Y[ml].mean() - Y[mn].mean()
    pair_h = hosp[ml]
    hs = np.unique(pair_h)
    by = {h: np.where(pair_h == h)[0] for h in hs}

    def one(seed):
        rng = np.random.default_rng(seed)
        idx = np.concatenate([by[h] for h in rng.choice(hs, len(hs))])
        return Y[ml[idx]].mean() - Y[mn[idx]].mean()

    rds = Parallel(n_jobs=jobs)(delayed(one)(SEED + i) for i in range(n_boot))
    lo, hi = np.percentile(rds, [2.5, 97.5]) if n_boot else (np.nan, np.nan)
    print(f"  {'PS matching (1:1, caliper 0.2 SD)':<38} pairs={len(ml):>6,}  RD={100 * rd:+.2f} pp  "
          f"({100 * lo:+.2f}, {100 * hi:+.2f})", flush=True)
    return {"analysis": "PS matching (1:1 NN)", "n": 2 * len(ml), "rd": rd, "rd_lower": lo, "rd_upper": hi,
            "risk_lr": Y[ml].mean(), "risk_ns": Y[mn].mean(), "n_boot": n_boot}, \
        {"pairs": int(len(ml)), "caliper": float(cal), "ps_trim": ps.tolist(), "A_trim": A.tolist(),
         "matched": np.concatenate([ml, mn]).tolist()}


# ── competing risks ────────────────────────────────────────────────────────
def time_event(df):
    """Days from t0. 1 = AKI (time of first qualifying creatinine), 2 = death without AKI,
    0 = censored at hospital discharge alive or day 7."""
    aki_t = df.aki_time_min / 1440
    dc_t = (df.hosp_dc_rel / 1440).clip(lower=0)
    ev = np.zeros(len(df), int)
    t = np.minimum(dc_t.fillna(7).values, 7.0)
    aki = (df.aki_flag == 1).values & aki_t.notna().values
    ev[aki] = 1
    t[aki] = aki_t.values[aki]
    death = (~aki) & (df.died_7d == 1).values
    ev[death] = 2
    t[death] = np.minimum(dc_t.values[death], 7.0)
    return np.clip(t, 1e-3, 7.0), ev


def aj_cif(t, e, cause, grid):
    order = np.argsort(t)
    t, e = t[order], e[order]
    at, s, cif, out, k = len(t), 1.0, 0.0, [], 0
    times = np.unique(t)
    vals = {}
    for u in times:
        m = t == u
        if at > 0:
            cif += s * (np.sum(m & (e == cause)) / at)
            s *= 1 - np.sum(m & (e != 0)) / at
        vals[u] = cif
        at -= m.sum()
    keys = np.array(sorted(vals))
    cv = np.array([vals[x] for x in keys])
    for g in grid:
        i = np.searchsorted(keys, g, side="right") - 1
        out.append(float(cv[i]) if i >= 0 else 0.0)
    return out


def fine_gray(df):
    from lifelines import CoxPHFitter
    X, _ = design(df)
    A = df.treat.values
    ps = np.clip(fit_ps(X.values, A), PS_LO, PS_HI)
    p = A.mean()
    w = np.where(A == 1, p / ps, (1 - p) / (1 - ps))
    t, e = time_event(df)
    ft = t.copy()
    ft[e == 2] = 7.0  # competing events stay in the subdistribution risk set
    d = pd.DataFrame({"T": ft, "E": (e == 1).astype(int), "treat": A, "w": w, "cl": df.hospitalid.values})
    cph = CoxPHFitter().fit(d, "T", "E", weights_col="w", robust=True, cluster_col="cl")
    ci = cph.confidence_intervals_.loc["treat"]
    grid = np.linspace(0, 7, 71)
    cif = {"grid": grid.round(3).tolist()}
    for nm, arm in (("lr", 1), ("ns", 0)):
        cif[f"aki_{nm}"] = aj_cif(t[A == arm], e[A == arm], 1, grid)
        cif[f"death_{nm}"] = aj_cif(t[A == arm], e[A == arm], 2, grid)
    res = {"shr": float(np.exp(cph.params_["treat"])), "shr_lower": float(np.exp(ci.iloc[0])),
           "shr_upper": float(np.exp(ci.iloc[1])), "n": int(len(df)), "n_aki": int((e == 1).sum()),
           "n_death_only": int((e == 2).sum())}
    print(f"  {'Fine-Gray sHR (IPTW, hospital-robust)':<38} n={len(df):>7,}  sHR={res['shr']:.3f} "
          f"({res['shr_lower']:.3f}, {res['shr_upper']:.3f})", flush=True)
    return res, cif


def evalue(r):
    def ev(rr):
        rr = 1 / rr if rr < 1 else rr
        return rr + np.sqrt(rr * (rr - 1))
    rr = r["risk_lr"] / r["risk_ns"]
    lo, hi = (r["risk_ns"] + r["rd_lower"]) / r["risk_ns"], (r["risk_ns"] + r["rd_upper"]) / r["risk_ns"]
    crosses = lo <= 1 <= hi
    return {"rr": rr, "rr_lower": lo, "rr_upper": hi, "evalue_point": ev(rr),
            "evalue_ci": 1.0 if crosses else ev(hi if rr < 1 else lo), "crosses_null": bool(crosses)}


def main(n_boot, jobs):
    t0 = time.time()
    df = load()
    print(f"Cohort: {len(df):,} (LR {df.treat.sum():,}, NS {(1 - df.treat).sum():,}); "
          f"{df.hospitalid.nunique()} hospitals; crude AKI LR {100 * df[df.treat == 1].aki_flag.mean():.1f}% "
          f"NS {100 * df[df.treat == 0].aki_flag.mean():.1f}%", flush=True)

    # PS diagnostics and balance on the primary cohort
    X, hosp_levels = design(df)
    A = df.treat.values
    ps_full = fit_ps(X.values, A)
    auc = roc_auc_score(A, ps_full)
    keep = (ps_full >= PS_LO) & (ps_full <= PS_HI)
    Xt, At = X.values[keep], A[keep]
    ps_t = fit_ps(Xt, At)
    p = At.mean()
    w = np.where(At == 1, p / ps_t, (1 - p) / (1 - ps_t))
    cols = [c for c in X.columns if not c.startswith("hosp_")]
    bal = pd.DataFrame({"covariate": cols,
                        "label": [LABELS.get(c, c.replace("_", ": ", 1)) for c in cols],
                        "smd_before": [smd(X[c].values[keep], At) for c in cols],
                        "smd_after": [smd(X[c].values[keep], At, w) for c in cols]})
    hcols = [c for c in X.columns if c.startswith("hosp_")]
    hb = [smd(X[c].values[keep], At) for c in hcols]
    ha = [smd(X[c].values[keep], At, w) for c in hcols]
    bal.to_csv(BAL, index=False)
    print(f"PS AUC {auc:.3f}; trimmed {int((~keep).sum()):,} -> {int(keep.sum()):,} "
          f"(LR {int(At.sum()):,}, NS {int((1 - At).sum()):,}); {len(hosp_levels)} hospital indicators; "
          f"|SMD|<0.1 before {100 * (bal.smd_before < .1).mean():.0f}% after {100 * (bal.smd_after < .1).mean():.0f}%; "
          f"hospital indicators max |SMD| before {max(hb):.2f} after {max(ha):.2f}", flush=True)
    np.save(os.path.join(CACHE, "ps_full_eicu.npy"), ps_full)

    R = []
    R.append(run(df, "Primary AIPW (PS-trimmed)", n_boot=n_boot, jobs=jobs))
    R.append(run(df, "SA1: No PS trimming", n_boot=n_boot, jobs=jobs, trim=False))
    R.append(run(load(2.0), "SA2: Baseline Cr <= 2.0", n_boot=n_boot, jobs=jobs))
    dfc = df.assign(composite=((df.hospital_expire_flag == 1) | (df.aki_flag == 1)).astype(int))
    R.append(run(dfc, "SA3: Composite death-or-AKI", outcome="composite", n_boot=n_boot, jobs=jobs))
    R.append(run(df, "SA4: IPTW only", n_boot=n_boot, jobs=jobs, estimator="iptw"))
    R.append(run(df, "SA5: 48-hour AKI window", outcome="aki_48h", n_boot=n_boot, jobs=jobs))
    R.append(run(load(3.0), "SA6a: Baseline Cr <= 3.0", n_boot=n_boot, jobs=jobs))
    R.append(run(df, "SA9: No hospital indicators", n_boot=n_boot, jobs=jobs, hospitals=False))
    mres, minfo = matching(df, n_boot, jobs)
    R.append(mres)
    for sex, lab in ((1, "SA7: Female"), (0, "SA7: Male")):
        R.append(run(df[df.female == sex].reset_index(drop=True), lab, n_boot=n_boot, jobs=jobs))
    for u in df.unittype.value_counts().index[:4]:
        sub = df[df.unittype == u].reset_index(drop=True)
        if sub.treat.sum() >= 300:
            R.append(run(sub, f"SA8: {u}", n_boot=n_boot, jobs=jobs))
    fg, cif = fine_gray(df)
    R.append({"analysis": "Fine-Gray sHR", "n": fg["n"], "rd": fg["shr"], "rd_lower": fg["shr_lower"],
              "rd_upper": fg["shr_upper"], "risk_lr": np.nan, "risk_ns": np.nan, "n_boot": 0})
    res = pd.DataFrame(R)
    res.to_csv(RES, index=False)
    ev = evalue(R[0])
    pd.DataFrame([{**ev, "rd": R[0]["rd"], "risk_lr": R[0]["risk_lr"], "risk_ns": R[0]["risk_ns"]}]).to_csv(EV, index=False)
    print(f"E-value {ev['evalue_point']:.2f} (CI {ev['evalue_ci']:.2f}); RR {ev['rr']:.3f}", flush=True)

    edges = np.linspace(0, 1, 51)

    def dens(x):
        c, _ = np.histogram(x, bins=edges)
        return (c / max(c.sum(), 1) / (edges[1] - edges[0])).round(4).tolist()

    ps_m = np.array(minfo["ps_trim"])[minfo["matched"]]
    a_m = np.array(minfo["A_trim"])[minfo["matched"]]
    json.dump({
        "n_cohort": int(len(df)), "auc": float(auc), "n_trimmed": int(keep.sum()),
        "arms_trimmed": {"LR": int(At.sum()), "NS": int((1 - At).sum())},
        "hospitals": int(df.hospitalid.nunique()), "hospital_indicators": len(hosp_levels),
        "ps_full": {"lr": dens(ps_full[A == 1]), "ns": dens(ps_full[A == 0])},
        "ps_trim": {"lr": dens(ps_t[At == 1]), "ns": dens(ps_t[At == 0])},
        "ps_matched": {"lr": dens(ps_m[a_m == 1]), "ns": dens(ps_m[a_m == 0])},
        "matching": {"pairs": minfo["pairs"], "caliper": minfo["caliper"]},
        "fine_gray": fg, "cif": cif,
        "hospital_smd_max": {"before": float(max(hb)), "after": float(max(ha))},
    }, open(FIG, "w"), indent=1)
    print(f"done in {(time.time() - t0) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-boot", type=int, default=200)
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    main(a.n_boot, a.jobs)
