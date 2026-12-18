# CausalAI Full Analysis: LR vs NS and Incident AKI

## Overview

Causal analysis of initial ICU fluid choice (Lactated Ringer's vs Normal Saline) and 7-day
creatinine-defined incident AKI using MIMIC-IV data.

**Estimand:** LR-minus-NS risk difference (augmented inverse probability weighting, AIPW).

## Data

Input: `CausalAI/parquet/cohort_enriched.parquet` (44,767 ICU stays; adds `cr_48h` for SA5).
No raw MIMIC-IV CSVs required. Patient-level files are git-ignored.

## Methods

| Step | Method |
|---|---|
| AKI outcome | KDIGO Stage 1: Cr rise >=0.3 mg/dL (48h) or >=1.5x baseline (7d) |
| Cohort restriction | Both creatinines available; baseline Cr <=4.0 mg/dL (prevalent-AKI proxy) |
| Propensity score | Logistic regression; trimmed to PS 0.05-0.95, refit on trimmed cohort |
| Covariates | Sex, age, race, baseline Cr (log), CKD proxy, hours from ICU admission, care unit. `los_hours` (total ICU stay) was removed on 2026-12-18 because it is measured after treatment |
| Primary estimator | AIPW with 200-iteration bootstrap 95% CI |
| Sensitivity analyses | SA1-SA8, PS matching (`ps_matching.py`), Fine-Gray and E-value (`extended_analyses.py`) |

## How to run

Submit `CausalAI/01_mimic/run_mimic_no_los.sh` with sbatch. It runs, in order:
`full_analysis.py`, `sensitivity_analyses.py`, `ps_matching.py`, `extended_analyses.py`.
Outputs go to `$MIMIC_OUT` (the job sets `results_no_los/`).

## Folders

| Folder | Contents |
|---|---|
| `results_no_los/` | Current results: `results_summary.csv`, `evalue_summary.csv`, `figures/` |
| `archive_superseded_with_los/` | Earlier results that adjusted for `los_hours`. Do not cite |

## Limitations

- Severity scores (SOFA) not available in this parquet; residual confounding likely.
- Comorbidities derived from hospitalization-wide ICD codes — pretreatment availability unverified.
- CKD proxy (Cr >1.5) is crude; true prevalent-AKI exclusion requires longitudinal Cr trajectories.
- Missing follow-up creatinine not imputed; assumed not event-free.
