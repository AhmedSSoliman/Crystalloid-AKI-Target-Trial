"""
Replace two MIMIC-IV confounder groups with versions known before the first fluid (t0).

1. GCS: minimum TOTAL score (eye 220739 + verbal 223900 + motor 223901, charted at the
   same time) in the 24 h before t0. The earlier gcs_min_pre was eye opening only.
   Verbal is used as charted, so "No Response-ETT" counts as 1.
2. Comorbidities: ICD codes from EARLIER hospital admissions discharged before t0.
   The earlier flags used discharge codes of the index stay. has_prior_admission
   separates "no history on file" from "history without the condition".

Column names used by the analysis scripts are kept; old values move to *_stay / gcs_eye_min_pre.

  python3 extract_pre_t0_confounders.py --parquet cohort_enriched.parquet \
      --mimic /path/to/mimiciv/3.1 --out cohort_pre_t0.parquet
"""
import argparse
import os
import subprocess

import numpy as np
import pandas as pd

from extract_confounders import COMORBIDITY_ICD

EYE, VERBAL, MOTOR = 220739, 223900, 223901


def total_gcs(df, chart_path):
    """grep the three GCS items out of the 40 GB table, then parse only those rows."""
    header = open(chart_path).readline().strip().split(",")
    p = subprocess.Popen(["grep", "-E", f",({EYE}|{VERBAL}|{MOTOR}),", chart_path],
                         stdout=subprocess.PIPE, env={**os.environ, "LC_ALL": "C"})
    win = df[["stay_id", "fluid_starttime"]]
    parts = []
    for c in pd.read_csv(p.stdout, names=header, chunksize=2_000_000,
                         usecols=["stay_id", "charttime", "itemid", "value", "valuenum"]):
        c = c[c.itemid.isin([EYE, VERBAL, MOTOR]) & c.valuenum.notna()].merge(win, on="stay_id")
        c["charttime"] = pd.to_datetime(c.charttime)
        parts.append(c[(c.charttime < c.fluid_starttime)
                       & (c.charttime >= c.fluid_starttime - pd.Timedelta(hours=24))])
    if p.wait() != 0:
        raise RuntimeError("grep of chartevents failed")
    g = pd.concat(parts)
    ett = g[(g.itemid == VERBAL) & g.value.astype(str).str.contains("ETT")]
    w = g.pivot_table(index=["stay_id", "charttime"], columns="itemid", values="valuenum", aggfunc="min").reset_index()
    w["total"] = w[EYE] + w[VERBAL] + w[MOTOR]              # NaN unless all three are charted
    w = w.merge(ett[["stay_id", "charttime"]].drop_duplicates().assign(ett=1), how="left", on=["stay_id", "charttime"])
    w["total_ett15"] = np.where(w.ett.eq(1), 15, w.total)   # MIT mimic-code convention (variant only)
    return w.groupby("stay_id").agg(gcs_total=("total", "min"), gcs_total_ett15=("total_ett15", "min"),
                                    gcs_eye_check=(EYE, "min")).reset_index()


def prior_comorbidities(df, hosp):
    adm = pd.read_csv(os.path.join(hosp, "admissions.csv"), usecols=["subject_id", "hadm_id", "dischtime"],
                      parse_dates=["dischtime"])
    prior = df[["subject_id", "stay_id", "hadm_id", "fluid_starttime"]].rename(columns={"hadm_id": "index_hadm"}) \
        .merge(adm, on="subject_id")
    prior = prior[(prior.hadm_id != prior.index_hadm) & (prior.dischtime < prior.fluid_starttime)]
    dx = pd.read_csv(os.path.join(hosp, "diagnoses_icd.csv"), usecols=["hadm_id", "icd_code", "icd_version"],
                     dtype={"icd_code": str})
    dx = dx[dx.hadm_id.isin(prior.hadm_id)]
    dx["icd_code"] = dx.icd_code.str.strip().str.upper()
    out = pd.DataFrame({"stay_id": df.stay_id, "has_prior_admission": df.stay_id.isin(prior.stay_id).astype(int)})
    for name, maps in COMORBIDITY_ICD.items():
        hit = np.zeros(len(dx), bool)
        for ver, prefixes in maps.items():
            hit |= ((dx.icd_version == ver) & dx.icd_code.str.startswith(tuple(prefixes))).values
        out[name] = df.stay_id.isin(prior.loc[prior.hadm_id.isin(dx.hadm_id[hit]), "stay_id"]).astype(int).values
    return out


def main():
    ap = argparse.ArgumentParser()
    for a in ("--parquet", "--mimic", "--out"):
        ap.add_argument(a, required=True)
    a = ap.parse_args()
    df = pd.read_parquet(a.parquet)
    n = len(df)
    hosp = os.path.join(a.mimic, "hosp")

    com = prior_comorbidities(df, hosp)
    df = df.rename(columns={c: f"{c}_stay" for c in COMORBIDITY_ICD}).merge(com, on="stay_id", validate="1:1")
    print(f"has_prior_admission: {df.has_prior_admission.mean():.1%}")
    for c in COMORBIDITY_ICD:
        print(f"  {c:<22} index-stay codes {df[c + '_stay'].mean():6.1%}   prior admissions {df[c].mean():6.1%}")

    # Real calendar year is hidden (dates are shifted per patient); approximate it for a variant.
    pt = pd.read_csv(os.path.join(hosp, "patients.csv"), usecols=["subject_id", "anchor_year", "anchor_year_group"])
    df = df.merge(pt, on="subject_id", how="left", validate="1:1")
    df["approx_year"] = df.anchor_year_group.str[:4].astype(int) + 1 + df.year - df.anchor_year

    g = total_gcs(df, os.path.join(a.mimic, "icu", "chartevents.csv"))
    df = df.rename(columns={"gcs_min_pre": "gcs_eye_min_pre"}).merge(g, on="stay_id", how="left", validate="1:1")
    df = df.rename(columns={"gcs_total": "gcs_min_pre", "gcs_total_ett15": "gcs_min_pre_ett15"})
    same = (df.gcs_eye_check == df.gcs_eye_min_pre) | (df.gcs_eye_check.isna() & df.gcs_eye_min_pre.isna())
    print(f"eye score reproduces the earlier extraction in {same.mean():.2%} of stays")
    print(f"total GCS available: {df.gcs_min_pre.notna().mean():.1%} (eye only: {df.gcs_eye_min_pre.notna().mean():.1%})")
    print(df.groupby("fluid_type")[["gcs_min_pre", "gcs_min_pre_ett15"]].describe().T.to_string())
    assert len(df) == n and df.stay_id.is_unique
    assert df.gcs_min_pre.dropna().between(3, 15).all()
    assert same.mean() > 0.99, "GCS window does not match the earlier extraction"
    df.drop(columns=["gcs_eye_check"]).to_parquet(a.out, index=False)
    print(f"saved {a.out} {df.shape}")


if __name__ == "__main__":
    main()
