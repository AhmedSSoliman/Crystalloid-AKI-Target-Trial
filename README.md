# Crystalloid-AKI-Target-Trial

**Lactated Ringer's Versus Normal Saline as the Initial Crystalloid and Acute Kidney Injury: A Multi-Cohort Target-Trial Emulation in Critical Care and Perioperative Surgery**

Ahmed Soliman · Daling Shi  
University of Florida, GMS 7858: Causal Artificial Intelligence for Health Research  
December 2026

---

## Overview

This repository contains the full analysis pipeline, results, figures, and manuscripts for a multi-cohort target-trial emulation of the initial intravenous crystalloid choice (LR vs NS) on seven-day incident acute kidney injury (AKI). The same framework, augmented inverse-probability weighting (AIPW) with propensity-score trimming, is applied to two main cohorts and one multicenter replication. Risk differences (RD) are LR minus NS in percentage points (pp).

| Cohort | Setting | n (after trimming) | Primary RD, pp (95% CI) | E-value (CI limit) |
|---|---|---|---|---|
| **MIMIC-IV** | Critical care | 38,342 | −1.57 (−2.71, −0.66) | 1.35 (1.20) |
| **IDEALIST** | Perioperative surgery | 122,900 | +0.50 (+0.05, +0.88) | 1.26 (1.07) |
| **eICU-CRD** (replication) | Critical care, 90 US hospitals | 9,660 | +2.11 (−1.66, +5.80) | 1.56 (1.00) |

**Main finding:** no cohort gives consistent evidence that choosing LR over NS as the first crystalloid lowers seven-day AKI risk. In MIMIC-IV the primary estimate favors LR (−1.57 pp), although it is close to zero after propensity-score matching (−0.03 pp). It falls to −0.91 pp, with an interval that includes zero, when comorbidities come from index-stay codes. The small excess risk with LR in IDEALIST could be explained by modest unmeasured confounding.

**Correction (December 2026):** earlier versions of this repository reported a protective effect of LR in surgery (−0.93 pp). That result came from an outcome-linkage error and incorrect AIPW weights, and it is withdrawn. MIMIC-IV was also rerun without total ICU length of stay, a post-treatment variable. It was rerun again on December 21, which moved its primary estimate from −0.91 to −1.57 pp. The primary model now uses total GCS and comorbidities from admissions that ended before the first fluid. Two errors were also fixed: SA2 had omitted the clinical covariates, and SA3 had counted any in-hospital death instead of death within seven days. Superseded outputs are kept in the `archive_superseded*` folders and should not be cited.

**Known limitations of the MIMIC-IV analysis:** comorbidities come from prior admissions, which were on record for 32% of eligible patients and captured 32% of the CKD and 4% of the sepsis coded in the index stay, so residual confounding is likely. Total GCS is missing for 27.6% of eligible stays and is imputed at the median. AKI onset dates were not available in MIMIC-IV or IDEALIST, so their Fine-Gray models and cumulative-incidence figures use nominal event times.

---

## Repository Structure

```
Crystalloid-AKI-Target-Trial/
│
├── 01_mimic/                         # MIMIC-IV critical care analysis
│   ├── 00_exploratory/               # Feasibility notebook and EDA figures
│   │   └── archive/                  # Earlier notebook version (2026-10-04)
│   ├── analysis/
│   │   ├── full_analysis.py          # AIPW primary + SA1–6a + bootstrap
│   │   ├── sensitivity_analyses.py   # SA5–SA10, PS matching, Fine-Gray, E-value
│   │   ├── make_figures.py           # Individual publication figures
│   │   ├── make_paper_figures.py     # 4 composite panels (300 DPI)
│   │   ├── extract_confounders.py    # First extraction from raw MIMIC-IV tables
│   │   ├── extract_pre_t0_confounders.py # Total GCS, prior-admission comorbidities
│   │   ├── covariate_variants.py     # Primary model under alternative definitions
│   │   ├── results_pre_t0/           # Current results: CSVs + figures/
│   │   └── archive_superseded_*/     # Earlier results, do not cite
│   ├── run_mimic_pre_t0.sh           # HiPerGator sbatch script (current results)
│   ├── proposal/                     # Initial and formal proposals, requirements, slides
│   ├── manuscript/
│   │   └── manuscript.docx           # Full MIMIC paper
│   └── reports/
│       ├── final_report.docx         # GMS 7858 final report
│       └── progress_report.docx      # November 2026 progress report (superseded)
│
├── 02_idealist/                      # IDEALIST perioperative analysis
│   ├── analysis/
│   │   ├── extract_cohort.py         # Cohort extraction
│   │   ├── full_analysis.py          # AIPW primary + SA1–6a
│   │   ├── sensitivity_analyses.py   # SA5, SA7–9, PS matching, Fine-Gray, E-value
│   │   ├── make_figures_idealist.py  # 7 publication figures
│   │   ├── results_corrected/        # Current results (2026-12-15 fix): CSVs + figures/
│   │   └── archive_superseded/       # Pre-fix results, do not cite
│   ├── manuscript/
│   │   └── manuscript_idealist.docx  # Full IDEALIST paper
│   └── run_idealist.sh               # HiPerGator sbatch master script
│
├── 03_combined/                      # Combined multi-cohort paper
│   ├── analysis/
│   │   ├── make_combined_figures.py  # Cross-cohort figures
│   │   └── figures/                  # Primary comparison, cross-cohort forest, unified Table 1
│   ├── manuscript/
│   │   ├── manuscript_combined.docx         # Full combined paper
│   │   ├── Manuscript_Outline_CausalAI.docx # Editorial outline form (filled)
│   │   └── outline.md / outline.docx        # Working outline notes
│   └── reports/
│       ├── final_report_combined.docx       # Combined final report
│       └── progress_report_combined.docx    # Combined progress report
│
├── 04_eicu/                         # Multicenter ICU replication (eICU-CRD 2.0); see 04_eicu/README.md
│   └── analysis/                     # extract_cohort.py, full_analysis.py, results_summary_eicu.csv
│
├── tools/word_figures/               # Builds native, editable Word figures for all .docx files
└── parquet/                          # Local MIMIC cohort files (gitignored, not distributed)
```

---

## Methods

### Framework
Target-trial emulation (Hernán & Robins 2016). The emulated trial assigns patients at time zero to LR or NS as first crystalloid, with subsequent care proceeding as usual.

### Estimator
Augmented inverse-probability weighting (AIPW), doubly robust. PS trimming to [0.05, 0.95]. Bootstrap confidence intervals with 200 replicates, resampling stays (MIMIC-IV), patients (IDEALIST) or hospitals (eICU).

### Cohort Definitions

**MIMIC-IV:** Adults in first ICU stay, first qualifying standalone LR or NS within 24h of ICU admission, baseline creatinine ≤4.0 mg/dL, incident AKI outcome available.

**IDEALIST:** Adult surgical patients, first standalone intraoperative LR or NS in operative window, baseline creatinine ≤4.0 mg/dL, 7-day AKI outcome available. Fluid classification by `med_order_display_name` (NOT `iv_class`, which mislabels LR as "saline" in IDEALIST).

### Outcome
Incident AKI within 7 days: KDIGO Stage ≥1 (creatinine rise ≥0.3 mg/dL within 48h or ≥1.5× reference within 7 days).

### Sensitivity Analyses (shared across cohorts)
SA1: No PS trimming · SA2: Stricter Cr ≤ 2.0 · SA3: Composite death-or-AKI · SA4: IPTW-only · SA5: Shorter AKI window · SA6a: Cr ≤ 3.0 · PS matching (1:1 NN) · Fine-Gray competing risks · E-value

IDEALIST also has SA11 (end-stage renal disease excluded) and SA12 (first surgery per patient), added when the pipeline was corrected.

---

## Key Results

### MIMIC-IV (Critical Care)

| Analysis | n | RD (pp) | 95% CI | CI excludes null |
|---|---|---|---|---|
| Primary AIPW | 38,342 | −1.57 | (−2.71, −0.66) | Yes, favors LR |
| SA1: No PS trimming | 41,383 | −1.27 | (−2.53, −0.22) | Yes, favors LR |
| SA2: Baseline Cr ≤ 2.0 | 35,277 | −1.35 | (−2.62, −0.13) | Yes, favors LR |
| SA3: Death or AKI | 38,342 | −3.71 | (−4.71, −2.72) | Yes, favors LR |
| SA4: IPTW only | 38,342 | −1.26 | (−2.24, −0.28) | Yes, favors LR |
| SA5: 48-hour AKI window | 38,231 | +0.10 | (−0.88, +0.91) | No |
| SA6a: Baseline Cr ≤ 3.0 | 37,463 | −1.26 | (−2.43, −0.10) | Yes, favors LR |
| PS matching (1:1) | 6,505 pairs | −0.03 | (−1.60, +1.46) | No |
| Medical ICU subgroup | 7,611 | −5.17 | (−7.71, −2.61) | Yes, favors LR |
| Male subgroup | 22,029 | −2.18 | (−3.52, −0.77) | Yes, favors LR |
| Fine-Gray sHR | 41,383 | 0.97 | (0.91, 1.03) | No |
| E-value (CI limit) | | 1.35 | (1.20) | |

**MIMIC-IV primary estimate by confounder definition**

| Confounder definition | Covariates | n | Estimate (pp) | 95% CI |
|---|---|---|---|---|
| Primary: prior-admission comorbidities, total GCS | 38 | 38,342 | −1.57 | (−2.71, −0.66) |
| Index-stay comorbidities, GCS eye-opening score | 37 | 38,320 | −0.91 | (−1.95, +0.18) |
| Index-stay comorbidities, total GCS | 37 | 38,331 | −0.96 | (−2.01, +0.05) |
| Prior-admission comorbidities, GCS eye-opening score | 38 | 38,325 | −1.40 | (−2.52, −0.43) |
| No comorbidity codes, total GCS | 30 | 38,475 | −1.48 | (−2.65, −0.55) |
| Primary, intubated patients scored 15 | 38 | 38,379 | −1.12 | (−2.17, −0.13) |
| Primary, approximate calendar year | 38 | 37,679 | −1.72 | (−2.81, −0.67) |

### IDEALIST (Perioperative Surgery)

| Analysis | n | RD (pp) | 95% CI | CI excludes null |
|---|---|---|---|---|
| Primary AIPW | 122,900 | +0.50 | (+0.05, +0.88) | Yes, against LR |
| SA1: No PS trimming | 144,021 | −0.51 | (−1.39, +0.26) | No |
| SA2: Baseline Cr ≤ 2.0 | 119,756 | +0.56 | (+0.07, +1.01) | Yes, against LR |
| SA3: Death or AKI | 122,900 | +0.04 | (−0.47, +0.49) | No |
| SA4: IPTW only | 122,900 | +0.52 | (+0.00, +1.00) | Borderline |
| SA5: 3-day AKI window | 122,900 | +0.37 | (−0.09, +0.75) | No |
| SA6a: Baseline Cr ≤ 3.0 | 121,935 | +0.51 | (+0.09, +0.96) | Yes, against LR |
| SA11: ESRD excluded | 119,391 | +0.54 | (+0.08, +1.02) | Yes, against LR |
| SA12: First surgery per patient | 84,652 | +0.93 | (+0.34, +1.45) | Yes, against LR |
| PS matching (1:1) | 22,186 pairs | +0.37 | (−0.31, +1.02) | No |
| Elective surgery subgroup | 37,157 | +2.19 | (+1.29, +3.01) | Yes, against LR |
| Female subgroup | 55,857 | +1.24 | (+0.57, +1.79) | Yes, against LR |
| Burn surgery subgroup | 2,270 | −2.64 | (−7.32, −0.00) | Borderline |
| Fine-Gray sHR | 122,900 | 1.045 | (0.996, 1.096) | No |
| E-value (CI limit) | | 1.26 | (1.07) | |

Subgroup results are exploratory.

### eICU-CRD (Critical Care, Multicenter Replication)

| Analysis | n | RD (pp) | 95% CI | CI excludes null |
|---|---|---|---|---|
| Primary AIPW | 9,660 | +2.11 | (−1.66, +5.80) | No |
| SA1: No PS trimming | 21,594 | −1.83 | (−4.44, +2.60) | No |
| SA3: Death or AKI | 9,660 | +1.03 | (−3.28, +5.28) | No |
| SA5: 48-hour AKI window | 9,573 | +1.53 | (−1.78, +3.85) | No |
| SA9: No hospital indicators | 10,883 | −0.28 | (−2.82, +3.18) | No |
| PS matching (1:1) | 1,185 pairs | 0.00 | (−2.43, +2.83) | No |
| Fine-Gray sHR | 21,594 | 0.942 | (0.799, 1.112) | No |
| E-value (CI limit) | | 1.56 | (1.00) | |

---

## Figures

### Cross-Cohort Comparison (03_combined)

**Primary Estimates: Head-to-Head**  
*AIPW risk difference (pp) with 95% bootstrap CI — MIMIC-IV vs IDEALIST*

![Primary Comparison](03_combined/analysis/figures/fig_primary_comparison.png)

---

**Cross-Cohort Sensitivity Analysis Forest Plot**  
*Shared sensitivity analyses run identically in both cohorts*

![Cross-Cohort Forest](03_combined/analysis/figures/fig_cross_cohort_forest.png)

---

**Unified Baseline Characteristics (Table 1)**  
*Demographics and comorbidities side-by-side across both cohorts*

![Unified Table 1](03_combined/analysis/figures/fig_unified_table1.png)

---

### MIMIC-IV Figures (01_mimic)

*Regenerated with total GCS and prior-admission comorbidities (2026-12-21). Earlier figures are in the `01_mimic/analysis/archive_superseded_*` folders.*

**Panel 1 — Study Design & Cohort Flow**

![MIMIC Panel 1](01_mimic/analysis/results_pre_t0/figures/panels/panel_1_design.png)

---

**Panel 2 — Propensity Score Balance**

![MIMIC Panel 2](01_mimic/analysis/results_pre_t0/figures/panels/panel_2_balance.png)

---

**Panel 3 — Treatment Effect Estimates**

![MIMIC Panel 3](01_mimic/analysis/results_pre_t0/figures/panels/panel_3_effects.png)

---

**Panel 4 — Competing Events (Fine-Gray)**

![MIMIC Panel 4](01_mimic/analysis/results_pre_t0/figures/panels/panel_4_competing.png)

---

**Causal DAG**

![Causal DAG](01_mimic/analysis/results_pre_t0/figures/fig_causal_dag.png)

---

**Propensity Score Overlap**

![PS Overlap MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_ps_overlap.png)

---

**Love Plot — Covariate Balance**

![Love Plot MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_love_plot.png)

---

**AIPW Primary Estimates + Sensitivity Analyses**

![AIPW Results MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_aipw_results.png)

---

**Subgroup Forest Plot**

![Subgroup Forest MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_subgroup_forest.png)

---

**Cumulative Incidence Functions (Competing Risks)**

![CIF MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_cif_competing.png)

---

**E-Value Sensitivity**

![E-Value MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_evalue.png)

---

**PS Matching Balance**

![Matching Balance MIMIC](01_mimic/analysis/results_pre_t0/figures/fig_matching_balance.png)

---

### IDEALIST Figures (02_idealist)

**Cohort Flow Diagram**

![Cohort Flow IDEALIST](02_idealist/analysis/results_corrected/figures/fig_cohort_flow_idealist.png)

---

**Propensity Score Overlap**

![PS Overlap IDEALIST](02_idealist/analysis/results_corrected/figures/fig_ps_overlap_idealist.png)

---

**Love Plot — Covariate Balance**

![Love Plot IDEALIST](02_idealist/analysis/results_corrected/figures/fig_love_plot_idealist.png)

---

**AIPW Primary Estimates + Sensitivity Analyses**

![AIPW Results IDEALIST](02_idealist/analysis/results_corrected/figures/fig_aipw_results_idealist.png)

---

**Subgroup Forest Plot**

![Subgroup Forest IDEALIST](02_idealist/analysis/results_corrected/figures/fig_subgroup_forest_idealist.png)

---

**Cumulative Incidence Functions (Competing Risks)**

![CIF IDEALIST](02_idealist/analysis/results_corrected/figures/fig_cif_idealist.png)

---

**E-Value Sensitivity**

![E-Value IDEALIST](02_idealist/analysis/results_corrected/figures/fig_evalue_idealist.png)

---

### eICU Multicenter Replication (04_eicu)

**AIPW Forest Plot**  
*Primary analysis, sensitivity analyses, PS matching and subgroups; 95% CIs from a 200-replicate hospital-cluster bootstrap (90 hospitals)*

![eICU Forest](04_eicu/analysis/figures/fig_eicu_forest.png)

---

**Propensity-Score Overlap**  
*Full cohort and PS-trimmed cohort; dashed lines mark the trimming bounds (0.05, 0.95)*

![PS Overlap eICU](04_eicu/analysis/figures/fig_ps_overlap_eicu.png)

---

**Covariate Balance (Love Plot)**  
*All covariates |SMD| < 0.1 after IPTW*

![Love Plot eICU](04_eicu/analysis/figures/fig_love_plot_eicu.png)

---

**Competing-Risks Cumulative Incidence**  
*AKI and death before AKI by fluid group, with the Fine-Gray subdistribution hazard ratio*

![CIF eICU](04_eicu/analysis/figures/fig_cif_eicu.png)

---

## Reproducing the Analysis

### Dependencies
```bash
conda create -n causal_aki python=3.11
pip install pandas numpy scikit-learn matplotlib lifelines pyarrow joblib
```

### MIMIC-IV
```bash
cd 01_mimic
sbatch run_mimic_pre_t0.sh   # extraction, all analyses and figures -> analysis/results_pre_t0/
cd analysis
python3 make_paper_figures.py
```

### IDEALIST (HiPerGator)
```bash
cd 02_idealist
sbatch run_idealist.sh
```

### eICU replication
```bash
cd 04_eicu/analysis
python3 extract_cohort.py    # eICU-CRD 2.0 tables -> cohort_eicu.parquet (not tracked)
python3 full_analysis.py     # AIPW, sensitivity analyses, Fine-Gray, E-value -> aggregate CSV/JSON
python3 make_figures.py      # README gallery PNGs from the aggregate outputs
```

### Combined figures
```bash
cd 03_combined/analysis
python3 make_combined_figures.py
```

### Word manuscripts (native, editable figures)
Every figure in the `.docx` files (manuscripts, final report and the updated proposal in `01_mimic/proposal/`) is a native Word object, not an image. Distributions, bar charts and curves are Word charts with embedded data (right-click → *Edit Data*). Diagrams, forest plots, love plots and SMD plots are grouped shapes. Table 1 is a Word table.
```bash
python3 tools/word_figures/compute_figure_data.py   # aggregated figure data → figure_data.json
                                                    # (or name sections: mimic idealist explore)
python3 tools/word_figures/build_docx.py            # Markdown/template → .docx with native figures
python3 tools/word_figures/build_outline.py         # figures/tables appendix of the outline form
```
`formal_proposal_updated.docx` has no Markdown source; `build_docx.py` rebuilds it from the placeholder template in `tools/word_figures/reference/`, which overwrites text edits made directly in the .docx. Make text edits in that template, or edit the .docx in Word and skip rebuilding it.

---

## Data Availability

- **MIMIC-IV:** Freely available at [physionet.org](https://physionet.org/content/mimiciv/) under a data use agreement.
- **eICU-CRD:** Available at [physionet.org](https://physionet.org/content/eicu-crd/) under a data use agreement.
- **IDEALIST:** Available to approved investigators through the University of Florida PRISMAP data governance framework. Raw data are not included in this repository.

---

## Citation

If you use this code or methodology, please cite:

> Soliman A, Shi D. Lactated Ringer's Versus Normal Saline as the Initial Crystalloid and Acute Kidney Injury: A Multi-Cohort Target-Trial Emulation in Critical Care and Perioperative Surgery. University of Florida GMS 7858, December 2026.

---

## License

MIT License — code only. Data access governed by respective data use agreements.

---

## Contact

Ahmed Soliman · University of Florida  
GMS 7858 — Causal Artificial Intelligence for Health Research
