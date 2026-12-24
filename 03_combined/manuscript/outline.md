---
title: "Manuscript Outline: MIMIC-IV, IDEALIST and eICU"
geometry: margin=1in
papersize: letter
fontsize: 11pt
mainfont: "Arial"
linestretch: 2.0
---

# Manuscript Outline

**Working Title:** Lactated Ringer's Versus Normal Saline as the Initial Crystalloid and Acute Kidney Injury: A Multi-Cohort Target-Trial Emulation in Critical Care and Perioperative Surgery

**Authors:** Ahmed Soliman · Daling Shi  
**Target Journal:** Critical Care Medicine / NEJM Evidence / JASN

---

## I. Abstract (~250 words)

- Background: trials tested fluid policies, not the first-fluid choice
- Methods: target-trial emulation, AIPW, two main cohorts plus eICU replication
- Results: MIMIC-IV −1.57 pp (−2.71 to −0.66), −0.03 pp after matching; IDEALIST +0.50 pp (+0.05 to +0.88); eICU +2.11 pp (−1.66 to +5.80)
- Conclusion: no consistent AKI benefit of LR as the first crystalloid; the MIMIC-IV reduction is sensitive to comorbidity measurement

---

## II. Introduction

1. Clinical context: LR vs NS debate, SMART and PLUS trials, residual uncertainty
2. Gap: no direct comparison of initial fluid choice effect across care settings
3. Target-trial emulation as the methodological solution
4. Aim: test whether any first-fluid effect is consistent across settings

---

## III. Methods

### A. Data Sources
- MIMIC-IV: critical-care EHR, BIDMC 2008–2022
- IDEALIST: perioperative EHR, University of Florida Health 2012–2024
- eICU-CRD: 208 US hospitals, 2014–2015 (multicenter replication)

### B. Target Trial Specification (parallel for both cohorts)
- Eligibility criteria
- Time zero definition
- Exposure: first standalone LR or NS
- Outcome: 7-day incident AKI (KDIGO Stage ≥1)
- Causal contrast: LR vs NS as assigned

### C. Propensity Score Model
- Covariates (ICU-focused for MIMIC; perioperative for IDEALIST)
- Logistic regression, SAGA solver
- PS trimming [0.05, 0.95]

### D. Estimation
- AIPW doubly-robust estimator
- Bootstrap CIs, 200 replicates (stays in MIMIC-IV, patients in IDEALIST, hospitals in eICU)

### E. Sensitivity Analyses (shared structure)
- SA1: No PS trimming
- SA2: Stricter baseline Cr ≤ 2.0
- SA3: Composite death-or-AKI
- SA4: IPTW-only
- SA5: Shorter AKI window (48h / 3-day)
- SA6a: Baseline Cr ≤ 3.0
- SA11 and SA12 (IDEALIST, added after the pipeline correction): ESRD excluded; first surgery per patient
- PS matching (1:1 NN)
- Fine-Gray competing risks
- E-value unmeasured confounding

### F. Subgroup Analyses
- Sex (Male, Female)
- Care-unit / surgery-type subgroups

### G. Cross-Cohort Comparison
- Unified Table 1 (baseline characteristics side-by-side)
- Cross-cohort forest plot
- Formal heterogeneity discussion

---

## IV. Results

### A. Cohort Flow and Baseline Characteristics
- Table 1 (unified, both cohorts)
- Figure 1A: MIMIC cohort flow
- Figure 1B: IDEALIST cohort flow

### B. Covariate Balance
- Figure 2: Love plots (MIMIC | IDEALIST)
- Figure 3: PS overlap (MIMIC | IDEALIST)

### C. Primary Results
- **Figure 4:** primary comparison, MIMIC-IV and IDEALIST
- MIMIC-IV: −1.57 pp (CI −2.71 to −0.66), E-value 1.35 (limit 1.20); −0.91 pp with index-stay comorbidity codes
- IDEALIST: +0.50 pp (CI +0.05 to +0.88), E-value 1.26 (limit 1.07)
- eICU: +2.11 pp (CI −1.66 to +5.80), E-value 1.56 (limit 1.00); Figure 8

### D. Sensitivity Analyses
- **Figure 5:** cross-cohort forest plot of the shared analyses
- Table 2: Full sensitivity results (both cohorts)

### E. Subgroup Analyses
- Figure 6: Subgroup forest (MIMIC ICU-type | IDEALIST surgery-type)
- Exploratory: medical ICU −5.17 pp; elective surgery +2.19 pp; women in IDEALIST +1.24 pp

### F. Competing Risks and Unmeasured Confounding
- Figure 7: CIF plots (MIMIC | IDEALIST)
- Fine-Gray sHR: MIMIC-IV 0.97 (0.91 to 1.03); IDEALIST 1.045 (0.996 to 1.096); eICU 0.94 (0.80 to 1.11)

---

## V. Discussion

1. **Main finding:** no consistent AKI benefit of LR as the first crystalloid; the MIMIC-IV reduction disappears after matching
2. **Opposite signs in MIMIC-IV and IDEALIST:** difference 2.07 pp (0.97 to 3.18); comorbidity measurement, populations, ascertainment or residual confounding
3. **Why the first choice may matter little:** small share of total fluid; later fluids are mixed
4. **Subgroups:** medical ICU, elective surgery and women; exploratory only
5. **Comparison with RCTs:** SMART, SALT-ED and PLUS tested policies for all fluids
6. **Future directions:** per-protocol effect; multicenter surgical cohort
7. **Limitations:** residual confounding, creatinine-only AKI, outcome linkage in IDEALIST, few LR-first patients in eICU, comorbidities known only from prior admissions in MIMIC-IV, nominal AKI event times

---

## VI. Conclusions

One paragraph: no consistent AKI reduction from the first-fluid choice; prevention efforts should address the overall fluid strategy.

---

## VII. Supporting Sections

- Author Contributions (CRediT)
- Data and Code Availability
- Funding (GMS 7858)
- Declaration of Competing Interests
- References (JAMIA/Vancouver style, ~20–25 citations)

---

## Figure List

| Figure | Description |
|---|---|
| 1A/1B | Cohort flow diagrams (MIMIC / IDEALIST) |
| 2 | Love plots — covariate balance before/after IPTW |
| 3 | PS overlap histograms |
| **4** | **Primary estimates comparison ** |
| **5** | **Cross-cohort forest plot (shared SAs)** |
| 6 | Subgroup forest plots |
| 7 | CIF competing risks |
| 8 | eICU replication forest plot |
| **T1** | **Unified Table 1** |
| T2 | Full sensitivity results table |
