# CausalAI Full Analysis: LR vs NS and Incident AKI

## Overview

Causal analysis of initial ICU fluid choice (Lactated Ringer's vs Normal Saline) and 7-day
creatinine-defined incident AKI using MIMIC-IV data.

**Estimand:** LR-minus-NS risk difference (augmented inverse probability weighting, AIPW).

## Data

Input: `parquet/cohort_analytic.parquet` (44,767 ICU stays; 14,916 LR / 29,851 NS).
No raw MIMIC-IV CSVs required — all analysis runs from this parquet.

**Note:** Severity scores (SOFA, APACHE) and comorbidity flags are absent from the parquet
and require re-extraction from raw MIMIC-IV chartevents/diagnoses_icd for the final analysis.

## Methods

| Step | Method |
|---|---|
| AKI outcome | KDIGO Stage 1: Cr rise ≥0.3 mg/dL (48h) OR ≥1.5× baseline (7d) |
| Cohort restriction | Both creatinines available; baseline Cr ≤4.0 mg/dL (prevalent-AKI proxy) |
| Propensity score | Logistic regression; trimmed to PS 0.05–0.95 |
| Primary estimator | AIPW with 500-iteration bootstrap 95% CI |
| Sensitivity analyses | SA1 no trim; SA2 stricter Cr≤2.0; SA3 death-or-AKI composite; SA4 IPTW-only |

## How to run

```bash
cd /blue/prismap-ai-core/Ahmed/DigitalTwins/MDT/CausalAI
python3 causal_ai/analysis/full_analysis.py --parquet parquet/cohort_analytic.parquet
```

Outputs:
- `causal_ai/analysis/results_summary.csv` — primary + 4 sensitivity estimates
- `causal_ai/analysis/figures/` — 5 publication-quality figures (300 DPI)

## Outputs

| File | Description |
|---|---|
| `figures/fig_cohort_flow.png` | CONSORT-style cohort flow |
| `figures/fig_ps_overlap.png` | Propensity score overlap by group |
| `figures/fig_love_plot.png` | SMD love plot before/after IPTW |
| `figures/fig_aipw_results.png` | Forest plot of all estimates |
| `figures/fig_competing_events.png` | 7-day outcomes by fluid group |
| `results_summary.csv` | Tabular results (RD, 95% CI, group risks) |

## Limitations

- Severity scores (SOFA) not available in this parquet; residual confounding likely.
- Comorbidities derived from hospitalization-wide ICD codes — pretreatment availability unverified.
- CKD proxy (Cr >1.5) is crude; true prevalent-AKI exclusion requires longitudinal Cr trajectories.
- Missing follow-up creatinine not imputed; assumed not event-free.
