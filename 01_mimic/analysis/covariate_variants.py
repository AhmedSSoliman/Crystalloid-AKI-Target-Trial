"""
Primary AIPW under alternative confounder definitions (same trimming and bootstrap).
The primary definition is "prior admissions + total GCS"; it was fixed before any result was seen.
Writes covariate_variants.csv to $MIMIC_OUT.
"""
import argparse
import os

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

import full_analysis as fa
import sensitivity_analyses as sa
from extract_confounders import COMORBIDITY_ICD

COM = list(COMORBIDITY_ICD)
STAY = [f"{c}_stay" for c in COM]
PRIOR = COM + ["has_prior_admission"]
REST = ["vasopressor_pre", "hr_max_pre", "spo2_min_pre", "cr_slope_pre", "n_cr_pre"]

ap = argparse.ArgumentParser()
ap.add_argument("--parquet", required=True)
ap.add_argument("--n-boot", type=int, default=200)
a = ap.parse_args()

cohort, cols = sa.prepare_base(pd.read_parquet(a.parquet))
base = [c for c in cols if c not in sa.ENRICHED_COMORBIDITY_COLS] + REST
VARIANTS = {
    "Primary: prior-admission comorbidities, total GCS": PRIOR + ["gcs_min_pre", "year"],
    "Earlier version: index-stay codes, eye-opening GCS": STAY + ["gcs_eye_min_pre", "year"],
    "Index-stay codes, total GCS": STAY + ["gcs_min_pre", "year"],
    "Prior-admission comorbidities, eye-opening GCS": PRIOR + ["gcs_eye_min_pre", "year"],
    "No comorbidity codes, total GCS": ["gcs_min_pre", "year"],
    "Primary, intubated scored 15 (mimic-code)": PRIOR + ["gcs_min_pre_ett15", "year"],
    "Primary, approximate real year": PRIOR + ["gcs_min_pre", "approx_year"],
}


def primary_aipw(X, A, Y):
    """Same estimator as full_analysis.py: trim, refit the PS, AIPW; bootstrap within the trimmed cohort."""
    ps, auc, _ = fa.fit_ps(X, A)
    k = (ps >= 0.05) & (ps <= 0.95)
    X, A, Y = X[k], A[k], Y[k]

    def est(i):
        return fa.aipw_estimate(Y[i], A[i], fa.fit_ps(X[i], A[i])[0], X[i])

    def boot(b):
        return est(np.random.default_rng(42 + b).integers(0, len(Y), len(Y)))[0]

    rd, r1, r0 = est(np.arange(len(Y)))
    b = Parallel(n_jobs=-1, prefer="threads")(delayed(boot)(b) for b in range(a.n_boot))
    lo, hi = np.percentile(b, [2.5, 97.5])
    return dict(n=int(k.sum()), rd=rd, rd_lower=lo, rd_upper=hi, risk_lr=r1, risk_ns=r0, ps_auc=auc)


rows = []
for name, extra in VARIANTS.items():
    r = primary_aipw(cohort[base + extra].values, cohort.treat.values, cohort.aki_flag.values)
    rows.append({**r, "analysis": name, "n_covariates": len(base + extra)})
out = pd.DataFrame(rows)
out.to_csv(os.path.join(sa.OUT_DIR, "covariate_variants.csv"), index=False)
print(out.to_string())
