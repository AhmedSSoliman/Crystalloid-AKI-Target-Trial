"""
eICU-CRD 2.0: LR vs NS as first crystalloid -> 7-day incident AKI. Cohort extraction.

Mirrors the MIMIC-IV target trial (01_mimic):
  eligibility   adults, first ICU stay of the patient, first standalone LR or NS
                recorded within 24 h of ICU admission (time zero = that record)
  exposure      identity of the first standalone crystalloid (LR or NS);
                stays whose first record has both fluids are excluded
  baseline Cr   last creatinine in the 48 h before time zero
  outcome       max creatinine in (t0, t0 + 7 d]: rise >= 0.3 mg/dL or >= 1.5x baseline
                (same coding as 01_mimic/analysis/full_analysis.py); 48 h version for SA5
  confounders   measured at or before time zero only

Run:
    python3 extract_cohort.py            # writes cohort_eicu.parquet + flow_eicu.json
"""
import json
import os
import re
import time

import numpy as np
import pandas as pd

EICU = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "eicu-crd", "2.0"))
HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "_cache")
OUT = os.path.join(HERE, "cohort_eicu.parquet")
FLOW = os.path.join(HERE, "flow_eicu.json")
os.makedirs(CACHE, exist_ok=True)
CHUNK = 3_000_000
DAY, WEEK, H48 = 1440, 10080, 2880

# ── Standalone crystalloid definitions ─────────────────────────────────────
LR_RE = re.compile(r"lactated\s*ringer|ringer'?s?\s*lactate|(^|[\s\-(])LR($|[\s)(])", re.I)
NS_RE = re.compile(r"(^|[\s\-(])(0\.9\s*%?\s*)?(NS|N/S)($|[\s)(])|normal\s*saline|"
                   r"sodium\s*chloride\s*(\(normal saline\)\s*)?0\.9|0\.9\s*%?\s*(nacl|sodium\s*chloride)|"
                   r"nacl\s*0\.9", re.I)
# anything that makes the line a mixture, a carrier, a hypotonic or dextrose fluid, or a flush
NOT_STANDALONE = re.compile(
    r"0\.45|1/2|half|\bd5|d5\b|dextrose|kcl|potassium|mEq|w/|\bwith\b|heparin|insulin|fentanyl|"
    r"blood|flush|kvo|tko|premix|mcg|\bmg\b|units|bicarb|magnes|3\s*%|hypertonic|23\.4|"
    r"carrier|piggyback|\bpb\b|syringe|irrigation|propofol|precedex|dexmed|nicardipine|norepi|"
    r"phenyl|vasopressin|dilaudid|hydromorphone|morphine|midazolam|amiodarone|diltiazem|"
    r"pantop|esmolol|labetalol|nitro|epinephrine|dopamine|dobutamine|milrinone|lorazepam",
    re.I)
PRESSOR_RE = re.compile(r"norepinephrine|levophed|epinephrine|vasopressin|phenylephrine|neosynephrine|"
                        r"dopamine", re.I)


MIXTURE = re.compile(r"sheath|coolant|addit|calcium|pca|rider|carry|\bd10|1\.8|\b2\s*%|0\.5\s*ns|\bc\s*k\b|\bk\b|ivpb|\(ns\)|\.45|1\.5\s*%|abx|mvi|\+|-in$|\bin\s+(sodium|ns\b|nacl|normal|0\.9|lactated|lr\b)|\d\s*(g|gm|gram|k)\b|"
                     r"zosyn|unasyn|cef|vanco|antibiot|meropenem|pip|ampicillin|azithro|levo|metronid", re.I)
VOLUME_PREFIX = re.compile(r"^\s*volume[^-]*-\s*", re.I)
VOLUME_FLUID = re.compile(r"^\s*(\(?0?\.9\s*%?|sodium\s*chloride|lactated|normal\s*saline|ns\b|nacl)", re.I)


def classify(label):
    s = label.astype(str)
    vol = s.str.contains(VOLUME_PREFIX)
    rest = s.str.replace(VOLUME_PREFIX, "", regex=True)
    bad = s.str.contains(NOT_STANDALONE) | s.str.contains(MIXTURE) | (vol & ~rest.str.contains(VOLUME_FLUID))
    lr = s.str.contains(LR_RE) & ~bad
    ns = s.str.contains(NS_RE) & ~bad & ~lr
    return np.where(lr, "LR", np.where(ns, "NS", ""))


def cached(name, fn):
    p = os.path.join(CACHE, f"{name}.parquet")
    if os.path.exists(p):
        return pd.read_parquet(p)
    t = time.time()
    df = fn()
    df.to_parquet(p, index=False)
    print(f"  {name}: {len(df):,} rows ({time.time() - t:.0f}s)")
    return df


def read(table, usecols, filt=None):
    parts = []
    for ch in pd.read_csv(os.path.join(EICU, f"{table}.csv.gz"), usecols=usecols, chunksize=CHUNK,
                          low_memory=False):
        if filt is not None:
            ch = filt(ch)
        parts.append(ch)
    return pd.concat(parts, ignore_index=True)


# ── 1. Fluid administration records in the first 24 h ─────────────────────
def fluid_records():
    def io_filt(ch):
        ch = ch[(ch.intakeoutputoffset >= 0) & (ch.intakeoutputoffset <= DAY) & (ch.cellvaluenumeric > 0)]
        ch = ch[ch.cellpath.astype(str).str.contains("intake", case=False)]
        ch = ch.assign(fluid=classify(ch.celllabel))
        ch = ch[ch.fluid != ""]
        return ch.rename(columns={"intakeoutputoffset": "offset", "celllabel": "label"})[
            ["patientunitstayid", "offset", "fluid", "label"]]

    def inf_filt(ch):
        ch = ch[(ch.infusionoffset >= 0) & (ch.infusionoffset <= DAY)]
        rate = pd.to_numeric(ch.infusionrate, errors="coerce").fillna(0) + \
            pd.to_numeric(ch.drugrate, errors="coerce").fillna(0)
        ch = ch[rate > 0]
        ch = ch.assign(fluid=classify(ch.drugname))
        ch = ch[ch.fluid != ""]
        return ch.rename(columns={"infusionoffset": "offset", "drugname": "label"})[
            ["patientunitstayid", "offset", "fluid", "label"]]

    io = read("intakeOutput", ["patientunitstayid", "intakeoutputoffset", "cellpath", "celllabel",
                               "cellvaluenumeric"], io_filt).assign(source="intakeOutput")
    inf = read("infusionDrug", ["patientunitstayid", "infusionoffset", "drugname", "infusionrate", "drugrate"],
               inf_filt).assign(source="infusionDrug")
    return pd.concat([io, inf], ignore_index=True)


# ── 2. Creatinine ──────────────────────────────────────────────────────────
def creatinine():
    def f(ch):
        ch = ch[ch.labname.astype(str).str.strip().str.lower() == "creatinine"]
        ch = ch.assign(cr=pd.to_numeric(ch.labresult, errors="coerce"))
        return ch[(ch.cr > 0) & (ch.cr < 30)][["patientunitstayid", "labresultoffset", "cr"]]
    return read("lab", ["patientunitstayid", "labresultoffset", "labname", "labresult"], f)


# ── 3. Pre-t0 physiology and treatments (first 24 h only) ──────────────────
def vitals_periodic():
    def f(ch):
        ch = ch[(ch.observationoffset >= 0) & (ch.observationoffset <= DAY)]
        return ch
    return read("vitalPeriodic", ["patientunitstayid", "observationoffset", "heartrate", "sao2", "systemicmean"], f)


def vitals_aperiodic():
    def f(ch):
        return ch[(ch.observationoffset >= 0) & (ch.observationoffset <= DAY)]
    return read("vitalAperiodic", ["patientunitstayid", "observationoffset", "noninvasivemean"], f)


def pressors():
    def f(ch):
        ch = ch[(ch.infusionoffset >= 0) & (ch.infusionoffset <= DAY)]
        return ch[ch.drugname.astype(str).str.contains(PRESSOR_RE)][["patientunitstayid", "infusionoffset"]]
    return read("infusionDrug", ["patientunitstayid", "infusionoffset", "drugname"], f)


def diagnoses():
    def f(ch):
        return ch[ch.diagnosisoffset <= DAY]
    return read("diagnosis", ["patientunitstayid", "diagnosisoffset", "diagnosisstring"], f)


PAST = {  # past-history path keywords (recorded comorbidities)
    "ph_ckd": r"Renal.*(Insufficiency|Failure)|renal failure|dialysis",
    "ph_chf": r"Congestive Heart Failure",
    "ph_copd": r"COPD|Pulmonary.*Asthma",
    "ph_htn": r"Hypertension Requiring Treatment",
    "ph_diabetes": r"Diabetes",
    "ph_liver": r"Cirrhosis|Hepatic|Liver",
    "ph_cancer": r"Cancer|Hematologic Malignancy|metastas",
    "ph_cad": r"Myocardial Infarction|Angina|Coronary",
    "ph_stroke": r"Stroke|TIA",
}

DX_GROUPS = [  # APACHE admission diagnosis -> coarse group
    ("sepsis", r"sepsis"),
    ("cardiac_surgery", r"CABG|valve|aortic|cardiac surgery"),
    ("cardiac_arrest", r"arrest"),
    ("acs_chf_rhythm", r"infarction|angina|CHF|congestive|rhythm|cardiomyopathy|chest pain"),
    ("neuro", r"CVA|stroke|hemorrhage|hematoma|seizure|neuro|cranial|coma"),
    ("respiratory", r"pneumonia|respiratory|COPD|asthma|embolus|apnea|airway"),
    ("gi", r"GI |bleed|pancrea|hepat|bowel|GI-|cholecyst"),
    ("trauma", r"trauma|fracture|injury"),
    ("overdose", r"overdose|toxic|withdrawal|poison"),
    ("metabolic", r"DKA|ketoacidosis|diabet|hypoglyc|electrolyte|acid-base|renal"),
]


def group_dx(s):
    s = s.fillna("").astype(str)
    out = pd.Series("other", index=s.index)
    for name, pat in reversed(DX_GROUPS):
        out[s.str.contains(pat, case=False, regex=True)] = name
    return out


def main():
    t_start = time.time()
    flow = {}
    pt = pd.read_csv(os.path.join(EICU, "patient.csv.gz"), low_memory=False)
    flow["all_stays"] = int(len(pt))
    pt["age_n"] = pd.to_numeric(pt.age.replace("> 89", "90"), errors="coerce")
    pt = pt[pt.age_n >= 18]
    flow["adult"] = int(len(pt))
    # first ICU stay of each patient: earliest hospital stay, first unit visit
    pt = pt.sort_values(["uniquepid", "hospitaldischargeyear", "patienthealthsystemstayid", "unitvisitnumber"])
    pt = pt[pt.unitvisitnumber == 1].drop_duplicates("uniquepid", keep="first")
    flow["first_icu_stay"] = int(len(pt))

    fl = cached("fluids", fluid_records)
    fl = fl[fl.patientunitstayid.isin(pt.patientunitstayid)]
    first = fl.groupby("patientunitstayid").offset.min().rename("t0")
    fl = fl.merge(first, on="patientunitstayid")
    at0 = fl[fl.offset == fl.t0].groupby("patientunitstayid").fluid.agg(lambda s: "".join(sorted(set(s))))
    expo = pd.DataFrame({"t0": first, "fluid_type": at0})
    flow["first_fluid_lr_or_ns_24h"] = int(len(expo))
    flow["ambiguous_first_record_excluded"] = int((~expo.fluid_type.isin(["LR", "NS"])).sum())
    expo = expo[expo.fluid_type.isin(["LR", "NS"])]
    src = fl[fl.offset == fl.t0].groupby("patientunitstayid").source.first()
    expo["exposure_source"] = src
    flow["with_exposure"] = int(len(expo))

    df = pt.merge(expo, left_on="patientunitstayid", right_index=True)

    # creatinine
    cr = cached("creatinine", creatinine)
    cr = cr.merge(df[["patientunitstayid", "t0"]], on="patientunitstayid")
    cr["rel"] = cr.labresultoffset - cr.t0
    pre = cr[(cr.rel >= -H48) & (cr.rel <= 0)].sort_values("rel")
    base = pre.groupby("patientunitstayid").agg(baseline_creatinine=("cr", "last"), n_cr_pre=("cr", "size"))
    post = cr[(cr.rel > 0) & (cr.rel <= WEEK)]
    fu = post.groupby("patientunitstayid").agg(max_fu_creatinine=("cr", "max"), n_cr_fu=("cr", "size"))
    fu48 = post[post.rel <= H48].groupby("patientunitstayid").cr.max().rename("max_fu_creatinine_48h")
    df = df.merge(base, left_on="patientunitstayid", right_index=True, how="left") \
        .merge(fu, left_on="patientunitstayid", right_index=True, how="left") \
        .merge(fu48, left_on="patientunitstayid", right_index=True, how="left")
    flow["has_baseline_cr"] = int(df.baseline_creatinine.notna().sum())
    df = df[df.baseline_creatinine.notna()]
    flow["has_followup_cr"] = int(df.max_fu_creatinine.notna().sum())
    df = df[df.max_fu_creatinine.notna()]
    flow["eligible_both_cr"] = int(len(df))
    df = df[df.baseline_creatinine <= 4.0]
    flow["baseline_cr_le_4"] = int(len(df))

    # outcome
    b = df.baseline_creatinine
    df["aki_flag"] = (((df.max_fu_creatinine - b) >= 0.3) | ((df.max_fu_creatinine / b) >= 1.5)).astype(int)
    m48 = df.max_fu_creatinine_48h
    df["aki_48h"] = np.where(m48.notna(), (((m48 - b) >= 0.3) | ((m48 / b) >= 1.5)).astype(float), np.nan)
    # time of first AKI-qualifying value (for competing risks)
    q = post.merge(df[["patientunitstayid", "baseline_creatinine"]], on="patientunitstayid")
    q = q[((q.cr - q.baseline_creatinine) >= 0.3) | ((q.cr / q.baseline_creatinine) >= 1.5)]
    df = df.merge(q.groupby("patientunitstayid").rel.min().rename("aki_time_min"),
                  left_on="patientunitstayid", right_index=True, how="left")
    df["last_cr_time_min"] = df.patientunitstayid.map(post.groupby("patientunitstayid").rel.max())

    # death / discharge relative to t0
    df["hosp_dc_rel"] = df.hospitaldischargeoffset - df.t0
    df["hospital_expire_flag"] = (df.hospitaldischargestatus == "Expired").astype(int)
    df["died_7d"] = ((df.hospital_expire_flag == 1) & (df.hosp_dc_rel <= WEEK)).astype(int)
    df["discharged_alive_7d"] = ((df.hospital_expire_flag == 0) & (df.hosp_dc_rel < WEEK)).astype(int)

    # confounders: demographics and admission
    df["age"] = df.age_n
    df["female"] = (df.gender == "Female").astype(int)
    eth = df.ethnicity.fillna("Other/Unknown")
    df["eth_white"] = (eth == "Caucasian").astype(int)
    df["eth_black"] = (eth == "African American").astype(int)
    df["eth_hispanic"] = (eth == "Hispanic").astype(int)
    h = pd.to_numeric(df.admissionheight, errors="coerce") / 100
    w = pd.to_numeric(df.admissionweight, errors="coerce")
    bmi = w / h ** 2
    df["bmi"] = bmi.where((bmi > 10) & (bmi < 90))
    df["hours_from_icu_admit"] = df.t0 / 60
    df["hosp_to_icu_hours"] = -df.hospitaladmitoffset / 60
    df["admit_dx_group"] = group_dx(df.apacheadmissiondx)
    src = df.unitadmitsource.fillna("Other")
    df["admit_source"] = np.select(
        [src.str.contains("Emergency"), src.str.contains("Operating|Recovery|PACU", regex=True),
         src.str.contains("Floor|Step-Down|Other ICU|ICU", regex=True), src.str.contains("Direct")],
        ["ed", "or", "ward_icu", "direct"], "other")

    # APACHE predictor comorbidities (pre-existing conditions recorded at admission)
    apv = pd.read_csv(os.path.join(EICU, "apachePredVar.csv.gz"),
                      usecols=["patientunitstayid", "aids", "hepaticfailure", "lymphoma", "metastaticcancer",
                               "leukemia", "immunosuppression", "cirrhosis", "electivesurgery", "diabetes",
                               "readmit"])
    apv = apv.drop_duplicates("patientunitstayid").set_index("patientunitstayid").add_prefix("apache_")
    df = df.merge(apv, left_on="patientunitstayid", right_index=True, how="left")
    for c in [c for c in df.columns if c.startswith("apache_")]:
        df[c] = pd.to_numeric(df[c], errors="coerce").clip(lower=0)

    # past history
    ph = pd.read_csv(os.path.join(EICU, "pastHistory.csv.gz"), usecols=["patientunitstayid", "pasthistorypath"])
    ph = ph[ph.patientunitstayid.isin(df.patientunitstayid)]
    for k, pat in PAST.items():
        ids = set(ph.loc[ph.pasthistorypath.astype(str).str.contains(pat, case=False, regex=True),
                         "patientunitstayid"])
        df[k] = df.patientunitstayid.isin(ids).astype(int)

    # diagnoses charted at or before t0
    dx = cached("diagnosis_24h", diagnoses).merge(df[["patientunitstayid", "t0"]], on="patientunitstayid")
    dx = dx[dx.diagnosisoffset <= dx.t0]
    for k, pat in {"dx_sepsis": r"sepsis|septic", "dx_shock": r"shock", "dx_arf_resp": r"respiratory failure",
                   "dx_hypovolemia": r"hypovolemia|dehydration", "dx_gi_bleed": r"GI bleed|gastrointestinal bleed"}.items():
        ids = set(dx.loc[dx.diagnosisstring.astype(str).str.contains(pat, case=False, regex=True),
                         "patientunitstayid"])
        df[k] = df.patientunitstayid.isin(ids).astype(int)

    # pre-t0 vitals and vasopressors
    vp = cached("vitals_periodic_24h", vitals_periodic).merge(df[["patientunitstayid", "t0"]], on="patientunitstayid")
    vp = vp[vp.observationoffset <= vp.t0]
    g = vp.groupby("patientunitstayid")
    df = df.merge(pd.DataFrame({"hr_max_pre": g.heartrate.max(), "spo2_min_pre": g.sao2.min(),
                                "map_art_min_pre": g.systemicmean.min()}),
                  left_on="patientunitstayid", right_index=True, how="left")
    va = cached("vitals_aperiodic_24h", vitals_aperiodic).merge(df[["patientunitstayid", "t0"]],
                                                              on="patientunitstayid")
    va = va[va.observationoffset <= va.t0]
    df = df.merge(va.groupby("patientunitstayid").noninvasivemean.min().rename("map_nibp_min_pre"),
                  left_on="patientunitstayid", right_index=True, how="left")
    df["map_min_pre"] = df[["map_art_min_pre", "map_nibp_min_pre"]].min(axis=1)
    df.loc[(df.map_min_pre < 20) | (df.map_min_pre > 200), "map_min_pre"] = np.nan
    df.loc[(df.hr_max_pre < 20) | (df.hr_max_pre > 250), "hr_max_pre"] = np.nan
    df.loc[(df.spo2_min_pre < 50) | (df.spo2_min_pre > 100), "spo2_min_pre"] = np.nan
    pr = cached("pressors_24h", pressors).merge(df[["patientunitstayid", "t0"]], on="patientunitstayid")
    df["vasopressor_pre"] = df.patientunitstayid.isin(pr.loc[pr.infusionoffset <= pr.t0, "patientunitstayid"]) \
        .astype(int)

    # hospital
    hosp = pd.read_csv(os.path.join(EICU, "hospital.csv.gz"))
    df = df.merge(hosp, on="hospitalid", how="left")
    df["teaching"] = (df.teachingstatus.astype(str).str.lower() == "t").astype(int)
    df["region"] = df.region.fillna("Unknown")
    df["numbedscategory"] = df.numbedscategory.fillna("Unknown")
    df["year"] = df.hospitaldischargeyear

    keep = ["patientunitstayid", "uniquepid", "hospitalid", "fluid_type", "exposure_source", "t0",
            "baseline_creatinine", "n_cr_pre", "max_fu_creatinine", "max_fu_creatinine_48h", "n_cr_fu",
            "aki_flag", "aki_48h", "aki_time_min", "last_cr_time_min", "hosp_dc_rel", "hospital_expire_flag",
            "died_7d", "discharged_alive_7d", "age", "female", "eth_white", "eth_black", "eth_hispanic", "bmi",
            "hours_from_icu_admit", "hosp_to_icu_hours", "unittype", "admit_source", "admit_dx_group",
            "region", "numbedscategory", "teaching", "year", "vasopressor_pre", "hr_max_pre", "spo2_min_pre",
            "map_min_pre"] + \
        [c for c in df.columns if c.startswith(("apache_", "ph_", "dx_"))]
    df = df[keep].reset_index(drop=True)
    df.to_parquet(OUT, index=False)
    flow["analytic_by_arm"] = df.fluid_type.value_counts().to_dict()
    flow["aki_rate_by_arm"] = df.groupby("fluid_type").aki_flag.mean().round(4).to_dict()
    flow["exposure_source"] = df.exposure_source.value_counts().to_dict()
    flow["hospitals"] = int(df.hospitalid.nunique())
    json.dump(flow, open(FLOW, "w"), indent=1)
    print(json.dumps(flow, indent=1))
    print(f"wrote {OUT}  ({time.time() - t_start:.0f}s)")


if __name__ == "__main__":
    main()
