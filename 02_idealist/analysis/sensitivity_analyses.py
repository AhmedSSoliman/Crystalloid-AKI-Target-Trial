"""
IDEALIST LR vs NS: sensitivity, subgroup, matching, Fine-Gray and E-value analyses
==================================================================================
Run after full_analysis.py. Uses the same pipeline and patient-cluster bootstrap.

  SA5  3-day AKI window              SA7  sex
  SA8  surgical service              SA9  elective vs non-elective
  SA11 end-stage kidney disease excluded
  SA12 first surgery per patient
"""
import os

import numpy as np
import pandas as pd
from lifelines import CoxPHFitter
from sklearn.neighbors import NearestNeighbors

from full_analysis import (N_BOOT, OUT_CSV, OUT_DIR, SEED, append_result, estimate, fit_trim,
                           load, patient_resampler)

MIN_ARM = 200


def match_pairs(ps, A):
    """1:1 nearest neighbour on logit PS, caliper 0.2 SD, each NS case used at most once."""
    lp = np.log(ps / (1 - ps))
    lr, ns = np.flatnonzero(A == 1), np.flatnonzero(A == 0)
    d, j = NearestNeighbors(n_neighbors=1).fit(lp[ns, None]).kneighbors(lp[lr, None])
    m = pd.DataFrame({"lr": lr, "ns": ns[j[:, 0]], "d": d[:, 0]})
    m = m[m.d <= 0.2 * lp.std()].sort_values("d").drop_duplicates("ns")
    return m.lr.to_numpy(), m.ns.to_numpy()


def evalue(rr):
    rr = 1 / rr if rr < 1 else rr
    return rr + np.sqrt(rr * (rr - 1))


def main():
    df, Xdf, A = load(os.path.join(OUT_DIR, "cohort_full_ps_idealist.parquet"))
    X, pid = Xdf.to_numpy(np.float64), df.patient_deiden_id.to_numpy()
    Y = df.aki_surgery_7d.to_numpy(float)

    def sub(name, m):
        m = np.asarray(m)
        if min(A[m].sum(), (1 - A[m]).sum()) < MIN_ARM:
            print(f"{name}: skipped, fewer than {MIN_ARM} surgeries in an arm")
            return
        estimate(name, X[m], A[m], Y[m], pid[m])

    y3 = pd.to_numeric(df.aki_surgery_3d_without_race_correction, errors="coerce")
    assert y3.notna().all()
    estimate("SA5: 3-day AKI window", X, A, y3.to_numpy(float), pid)
    for s in ("MALE", "FEMALE"):
        sub(f"SA7: {s} subgroup", df.sex.eq(s))
    services = list(dict.fromkeys(["OTHER", "ORTHO", "NEUROSURGERY", "BURN SURGERY"]
                                  + df.surgery_type.value_counts().index[:4].tolist()))
    for s in services:
        sub(f"SA8: {s}", df.surgery_type.eq(s))
    elective = df.emergent.eq("ROUTINE ELECTIVE")
    sub("SA9: Elective", elective)
    sub("SA9: Non-elective", df.emergent.isin(["EMERGENT", "URGENT", "TRAUMA CENTER"]))
    sub("SA11: ESRD excluded", ~df.ckd.eq("ESRD"))
    first = df.sort_values("time_zero", kind="stable").drop_duplicates("patient_deiden_id").index
    sub("SA12: First surgery per patient", df.index.isin(first))

    # Trimmed cohort for matching and Fine-Gray
    k, ps, _ = fit_trim(X, A)
    At, Yt, pt = A[k], Y[k], pid[k]

    i1, i0 = match_pairs(ps, At)
    diff, rd = Yt[i1] - Yt[i0], Yt[i1].mean() - Yt[i0].mean()
    draw = patient_resampler(pt[i1])                 # pairs resampled by the LR patient
    b = np.array([diff[draw(SEED + s)].mean() for s in range(max(N_BOOT, 1000))])
    lo, hi = np.percentile(b, [2.5, 97.5])
    print(f"PS matching: {len(i1):,} pairs  RD={rd*100:+.2f} ({lo*100:+.2f}, {hi*100:+.2f})")
    append_result(dict(analysis="PS Matching (1:1 NN caliper=0.2SD)", n=len(i1), rd=rd, rd_lower=lo, rd_upper=hi,
                       risk_lr=Yt[i1].mean(), risk_ns=Yt[i0].mean(), n_boot=len(b)))

    # Fine-Gray: deaths without AKI stay in the subdistribution risk set to day 7.
    # Event days are not available, so all AKI share one nominal time.
    dead = pd.to_numeric(df.surgery_death_7d, errors="coerce").fillna(0).to_numpy()[k]
    E = np.where(Yt == 1, 1, np.where(dead == 1, 2, 0))
    p = At.mean()
    W = np.where(At == 1, p / ps, (1 - p) / (1 - ps))
    fg = pd.DataFrame({"T": np.where(E > 0, 3.5, 7.0), "E": E, "A": At, "W": W})
    fg.to_csv(os.path.join(OUT_DIR, "fg_data_idealist.csv"), index=False)      # patient-level, not tracked
    d = pd.DataFrame({"T": np.where(E == 1, 3.5, 7.0), "ev": (E == 1).astype(int), "A": At, "W": W,
                      "pid": pd.factorize(pt)[0]})
    cph = CoxPHFitter().fit(d, "T", "ev", weights_col="W", cluster_col="pid", robust=True)
    shr = float(np.exp(cph.params_["A"]))
    lo, hi = np.exp(cph.confidence_intervals_.loc["A"].to_numpy())
    print(f"Fine-Gray sHR={shr:.3f} ({lo:.3f}, {hi:.3f})")
    append_result(dict(analysis="SA10: Fine-Gray sHR (AKI, death competing)", n=len(k), rd=shr, rd_lower=lo, rd_upper=hi,
                       risk_lr=np.average(Yt[At == 1], weights=W[At == 1]),
                       risk_ns=np.average(Yt[At == 0], weights=W[At == 0]), n_boot=0))

    r = pd.read_csv(OUT_CSV).set_index("analysis").loc["Primary AIPW (PS-trimmed)"]
    null = bool(r.rr_lower <= 1 <= r.rr_upper)
    ci = 1.0 if null else evalue(r.rr_upper if r.rr < 1 else r.rr_lower)
    pd.DataFrame([dict(quantity="Primary AIPW", risk_lr=r.risk_lr, risk_ns=r.risk_ns, rr=r.rr, rr_lower=r.rr_lower,
                       rr_upper=r.rr_upper, evalue_point=evalue(r.rr), evalue_ci=ci, crosses_null=null)]
                 ).to_csv(os.path.join(OUT_DIR, "evalue_summary_idealist.csv"), index=False)
    print(f"E-value={evalue(r.rr):.2f}, CI limit={ci:.2f}")

    res = pd.read_csv(OUT_CSV)
    bad = res[(res.rd < res.rd_lower) | (res.rd > res.rd_upper)]
    print(f"Intervals that exclude their estimate: {len(bad)} {bad.analysis.tolist()}")


if __name__ == "__main__":
    main()
