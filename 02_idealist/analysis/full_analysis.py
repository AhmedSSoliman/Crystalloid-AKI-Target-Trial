"""
IDEALIST LR vs NS -> 7-day post-surgical AKI: AIPW primary analysis
===================================================================
One pipeline is used for every point estimate and every bootstrap replicate:
  propensity score -> trim to [0.05, 0.95] -> refit on the trimmed cohort -> AIPW
so that each interval describes the same estimator as its point estimate.

  - AIPW doubly robust estimator with unstabilized inverse-probability weights
  - Percentile bootstrap that resamples patients (a patient can have several surgeries)
  - Design matrix built once on the full cohort, so the covariate set is fixed

Outputs go to $IDEALIST_OUT (default: analysis/results_corrected).

    python3 full_analysis.py --parquet <cohort_idealist.parquet>
"""
import argparse
import os

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits

SEED = 42
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.environ.get("IDEALIST_OUT", os.path.join(SCRIPT_DIR, "results_corrected"))
OUT_CSV = os.path.join(OUT_DIR, "results_summary_idealist.csv")
N_BOOT = int(os.environ.get("IDEALIST_N_BOOT", 200))
N_JOBS = int(os.environ.get("SLURM_CPUS_PER_TASK", 4))
PS_LOW, PS_HIGH = 0.05, 0.95
RARE = 200                      # categorical levels below this count are pooled
KEY = ["encounter_deiden_id_primary", "or_case_num"]

NUM_COLS = [
    "age", "bmi", "baseline_creatinine", "egfr",
    "serum_creatinine_min_0_7", "serum_creatinine_max_0_7",
    "serum_creatinine_mean_0_7", "count_serum_creatinine_0_7",
    "serum_creatinine_min_8_365", "serum_creatinine_max_8_365",
    "diabetes", "liverd", "ichf", "icancer", "icpd", "icvd", "imi", "ipvd",
    "htn_c", "hypothy", "depress", "anemia", "obese", "wghtloss", "coag", "alc_drug",
    "nephrotoxic", "nsaids", "aminoglycosides", "vancomycin", "pressors_inotropes",
    "admit_year", "time_to_surgery_hours", "days_since_last_surgery",
    "prev_surgery_7d", "night_admission",
    "serum_albumin_min_0_7", "serum_albumin_mean_0_7",
    "serum_lactate_min_0_7", "serum_lactate_max_0_7",
    "wbc_mean_0_7", "plt_mean_0_7", "hgb_mean_0_7",
]
CAT_COLS = ["sex", "race", "ethnicity", "smoking_status", "ckd", "emergent",
            "surgery_type", "site", "specialty", "payer", "admit_month"]


def design_matrix(df):
    """Numeric covariates (median imputed, with missingness indicators) and one-hot categoricals."""
    parts = {}
    for c in NUM_COLS:
        x = pd.to_numeric(df[c], errors="coerce").astype("float64")
        if c == "bmi":
            x = x.where(x.between(10, 100))          # implausible values treated as missing
        miss = x.isna()
        parts[c] = x.fillna(x.median())
        if miss.mean() > 0.01:
            parts[f"{c}__missing"] = miss.astype(float)
    for c in CAT_COLS:
        s = df[c].astype(object).where(df[c].notna(), "MISSING").astype(str)
        n = s.value_counts()
        s = s.where(s.map(n) >= RARE, "RARE")
        levels = s.value_counts().index[1:]          # most common level is the reference
        for lv in levels:
            parts[f"{c}={lv}"] = (s == lv).astype(float)
    X = pd.DataFrame(parts, index=df.index)
    return X.T.drop_duplicates().T                   # identical missingness indicators collapse


def logit_prob(X, y, X_new=None):
    """Ridge logistic regression on standardized covariates; returns predicted probabilities."""
    mu, sd = X.mean(0), X.std(0)
    ok = sd > 1e-9
    Z = (X[:, ok] - mu[ok]) / sd[ok]
    m = LogisticRegression(C=1.0, solver="newton-cholesky", max_iter=200).fit(Z, y)
    if m.n_iter_[0] >= 200:
        raise RuntimeError("logistic regression did not converge")
    return m.predict_proba(Z if X_new is None else (X_new[:, ok] - mu[ok]) / sd[ok])[:, 1]


def fit_trim(X, A, trim=True):
    """Return (kept row positions, propensity score refit on them, full-cohort score)."""
    ps0 = logit_prob(X, A)
    if not trim:
        return np.arange(len(A)), ps0, ps0
    keep = np.flatnonzero((ps0 >= PS_LOW) & (ps0 <= PS_HIGH))
    return keep, logit_prob(X[keep], A[keep]), ps0


def aipw_risks(X, A, Y, ps):
    mu1 = logit_prob(X[A == 1], Y[A == 1], X)
    mu0 = logit_prob(X[A == 0], Y[A == 0], X)
    ps = np.clip(ps, 1e-3, 1 - 1e-3)
    r1 = (mu1 + A / ps * (Y - mu1)).mean()
    r0 = (mu0 + (1 - A) / (1 - ps) * (Y - mu0)).mean()
    return r1, r0


def iptw_risks(X, A, Y, ps):
    ps = np.clip(ps, 1e-3, 1 - 1e-3)
    w1, w0 = A / ps, (1 - A) / (1 - ps)
    return (w1 * Y).sum() / w1.sum(), (w0 * Y).sum() / w0.sum()


def pipeline(X, A, Y, trim=True, estimator="aipw"):
    """Full estimator. Returns (risk LR, risk NS, analysed n)."""
    k, ps, _ = fit_trim(X, A, trim)
    f = aipw_risks if estimator == "aipw" else iptw_risks
    r1, r0 = f(X[k], A[k], Y[k], ps)
    return r1, r0, len(k)


def patient_resampler(patient):
    codes = pd.factorize(patient)[0]
    order = np.argsort(codes, kind="stable")
    n = codes.max() + 1
    start = np.searchsorted(codes[order], np.arange(n + 1))

    def draw(seed):
        pick = np.random.default_rng(seed).integers(0, n, n)
        return np.concatenate([order[start[i]:start[i + 1]] for i in pick])
    return draw


def _replicate(seed, draw, X, A, Y, kw):
    with threadpool_limits(1):
        i = draw(seed)
        r1, r0, _ = pipeline(X[i], A[i], Y[i], **kw)
    return r1, r0


def estimate(name, X, A, Y, patient, n_boot=None, **kw):
    """Point estimate and patient-cluster bootstrap interval from the same pipeline."""
    n_boot = N_BOOT if n_boot is None else n_boot
    r1, r0, n = pipeline(X, A, Y, **kw)
    draw = patient_resampler(patient)
    b = np.array(Parallel(n_jobs=N_JOBS)(
        delayed(_replicate)(SEED + s, draw, X, A, Y, kw) for s in range(n_boot)))
    rd, rr = b[:, 0] - b[:, 1], b[:, 0] / b[:, 1]
    row = dict(analysis=name, n=n, rd=r1 - r0,
               rd_lower=np.percentile(rd, 2.5), rd_upper=np.percentile(rd, 97.5),
               risk_lr=r1, risk_ns=r0, rr=r1 / r0,
               rr_lower=np.percentile(rr, 2.5), rr_upper=np.percentile(rr, 97.5),
               boot_mean=rd.mean(), boot_se=rd.std(ddof=1), n_boot=n_boot)
    flag = "" if row["rd_lower"] <= row["rd"] <= row["rd_upper"] else "  <-- INTERVAL EXCLUDES ESTIMATE"
    print(f"{name}: n={n:,}  RD={row['rd']*100:+.2f} pp "
          f"({row['rd_lower']*100:+.2f}, {row['rd_upper']*100:+.2f})  boot mean={row['boot_mean']*100:+.2f}{flag}",
          flush=True)
    append_result(row)
    return row


def append_result(row):
    df = pd.DataFrame([row])
    if os.path.exists(OUT_CSV):
        old = pd.read_csv(OUT_CSV)
        df = pd.concat([old[old.analysis != row["analysis"]], df], ignore_index=True)
    df.to_csv(OUT_CSV, index=False)


def load(parquet):
    df = pd.read_parquet(parquet)
    assert not df.duplicated(KEY).any(), "cohort must have one row per surgery"
    X = design_matrix(df)
    A = df.fluid_type.eq("LR").to_numpy().astype(int)
    return df, X, A


def smd_table(X, A, ps):
    w = np.where(A == 1, 1 / ps, 1 / (1 - ps))
    rows = []
    for c in X.columns:
        x = X[c].to_numpy()
        m1, m0 = x[A == 1].mean(), x[A == 0].mean()
        sd = np.sqrt((x[A == 1].var() + x[A == 0].var()) / 2)
        a1, a0 = np.average(x[A == 1], weights=w[A == 1]), np.average(x[A == 0], weights=w[A == 0])
        rows.append((c, (m1 - m0) / sd if sd > 0 else 0.0, (a1 - a0) / sd if sd > 0 else 0.0))
    return pd.DataFrame(rows, columns=["covariate", "smd_before", "smd_after"]).set_index("covariate")


def main(parquet):
    os.makedirs(OUT_DIR, exist_ok=True)
    df, Xdf, A = load(parquet)
    X, pid = Xdf.to_numpy(np.float64), df.patient_deiden_id.to_numpy()
    Y = df.aki_surgery_7d.to_numpy(float)
    print(f"{len(df):,} surgeries, {df.patient_deiden_id.nunique():,} patients, {X.shape[1]} model columns | "
          f"LR={A.sum():,} NS={(1-A).sum():,} | crude AKI LR={Y[A==1].mean():.4f} NS={Y[A==0].mean():.4f}", flush=True)

    keep, ps, ps0 = fit_trim(X, A)
    print(f"PS AUC={roc_auc_score(A, ps0):.3f}; trimmed {len(df)-len(keep):,} -> n={len(keep):,} "
          f"(LR {A[keep].sum():,}, NS {(1-A[keep]).sum():,})")
    bal = smd_table(Xdf.iloc[keep], A[keep], ps)
    bal.to_csv(os.path.join(OUT_DIR, "balance_idealist.csv"))
    print(f"|SMD| < 0.1 after weighting: {(bal.smd_after.abs() < .1).sum()}/{len(bal)}; max {bal.smd_after.abs().max():.3f}")

    # Patient-level intermediates for later steps and figures (not tracked by git)
    np.save(os.path.join(OUT_DIR, "ps_full_idealist.npy"), ps0)
    np.save(os.path.join(OUT_DIR, "ps_trim_idealist.npy"), ps)
    df.to_parquet(os.path.join(OUT_DIR, "cohort_full_ps_idealist.parquet"), index=False)
    df.iloc[keep].reset_index(drop=True).to_parquet(
        os.path.join(OUT_DIR, "cohort_trimmed_idealist.parquet"), index=False)

    estimate("Primary AIPW (PS-trimmed)", X, A, Y, pid)
    estimate("SA1: No PS trimming", X, A, Y, pid, trim=False)
    cr = df.baseline_creatinine.to_numpy(float)
    for lab, m in (("SA2: Stricter baseline Cr≤2.0", cr <= 2.0), ("SA6a: baseline Cr≤3.0", cr <= 3.0)):
        estimate(lab, X[m], A[m], Y[m], pid[m])
    comp = np.maximum(Y, pd.to_numeric(df.hospital_mortality, errors="coerce").fillna(0).to_numpy(float))
    estimate("SA3: Composite death-or-AKI", X, A, comp, pid)
    estimate("SA4: IPTW-only (no outcome model)", X, A, Y, pid, estimator="iptw")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--parquet", default=os.path.join(OUT_DIR, "cohort_idealist.parquet"))
    main(ap.parse_args().parquet)
