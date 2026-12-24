# 04_eicu: multicenter ICU replication (eICU-CRD 2.0)

Same target trial as `01_mimic`, run in the eICU Collaborative Research Database
(208 US hospitals, 2014 to 2015). It tests whether the critical-care result in
MIMIC-IV (one hospital) holds across many hospitals.

## Run

```bash
cd 04_eicu/analysis
python3 extract_cohort.py                         # cohort_eicu.parquet + flow_eicu.json
python3 full_analysis.py --n-boot 200 --jobs 8    # results, balance, E-value, figure inputs
```

Raw data are read from `MDT/eicu-crd/2.0/`. Patient-level files (`cohort_eicu.parquet`,
`_cache/`) are git-ignored; only aggregate results are tracked.

## Target trial

| Element | Definition |
|---|---|
| Eligibility | Age 18 or older; first ICU stay of the patient (first hospital stay, unit visit 1) |
| Time zero | First standalone LR or NS record within 24 h of ICU admission |
| Exposure | Identity of that first fluid; stays whose first record has both fluids are excluded |
| Baseline creatinine | Last value in the 48 h before time zero; required, and at most 4.0 mg/dL |
| Outcome | Max creatinine in the 7 days after time zero rises 0.3 mg/dL or more, or to 1.5 times baseline (MIMIC coding) |
| Estimand | LR minus NS risk difference, AIPW, PS trimmed to [0.05, 0.95] |

**Standalone fluids.** Taken from administration records (`intakeOutput` intake rows with
volume > 0, `infusionDrug` rows with a rate > 0). Labels for antibiotic piggybacks, drug
carriers, potassium or other additives, dextrose, hypotonic or hypertonic saline, sheath and
coolant lines are excluded. The kept labels are listed by `extract_cohort.classify`.

**Confounders (all at or before time zero).** Age, sex, ethnicity, BMI, baseline creatinine
(log, and > 1.5 flag), number of prior creatinine tests, hours from hospital and from ICU
admission, ICU type, admission source, APACHE admission-diagnosis group, APACHE comorbidity
flags, past-history comorbidities, diagnoses charted before time zero (sepsis, shock,
respiratory failure, hypovolemia, GI bleeding), worst heart rate, SpO2 and MAP before time
zero, vasopressor before time zero, hospital region, size, teaching status, year, and an
indicator for each hospital with at least 100 eligible stays.

## Differences from MIMIC-IV

- **Hospital is a confounder.** Fluid choice varies mainly between hospitals, so the models
  include hospital indicators and the bootstrap resamples hospitals (cluster bootstrap).
  SA9 drops the hospital indicators to show their effect.
- **No post-treatment covariates.** Neither model uses ICU length of stay, which is measured
  after the fluid. It was removed from the MIMIC model on 2026-12-18.
- **Real AKI times.** Fine-Gray uses the time of the first creatinine that meets the AKI
  criteria; death without AKI is the competing event; follow-up ends at hospital discharge
  or day 7. Standard errors are clustered by hospital.
- **Follow-up.** eICU creatinine is recorded during the ICU stay and nearby hospital
  encounter only, so AKI after ICU discharge can be missed in both arms.
- **Exposure timing.** Intake/output records are charting times, which can lag the start
  of the infusion.
