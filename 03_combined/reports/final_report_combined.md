---
geometry: margin=1in
papersize: letter
fontsize: 11pt
mainfont: "Arial"
linestretch: 2.0
---

# Combined Final Report

**Course:** GMS 7858, Causal Artificial Intelligence for Health Research, University of Florida  
**Team:** Ahmed Soliman · Daling Shi  
**Date:** December 2026 (replaces the November 2026 version)  
**Project Title:** Lactated Ringer's Versus Normal Saline as the Initial Crystalloid and AKI: A Multi-Cohort Target-Trial Emulation

---

## 1. Project Overview

This project emulates target trials of the initial intravenous crystalloid choice (Lactated Ringer's [LR] or normal saline [NS]) on seven-day incident acute kidney injury (AKI). The two main cohorts are MIMIC-IV (critical care, n=38,342 after trimming) and IDEALIST (perioperative surgery, n=122,900 surgeries after trimming). The critical-care emulation was replicated in the multicenter eICU Collaborative Research Database (90 US hospitals, n=9,660 after trimming). All three analyses use augmented inverse-probability weighting (AIPW) with propensity-score trimming and bootstrap confidence intervals.

**Main finding.** No cohort gives consistent evidence that choosing LR over NS as the first crystalloid lowers seven-day AKI risk. In MIMIC-IV the primary estimate favors LR (−1.57 pp), although it is close to zero after propensity-score matching (−0.03 pp). It falls to −0.91 pp, with an interval that includes zero, when comorbidities come from index-stay codes. The IDEALIST estimate is a small excess risk with LR, and the eICU replication is imprecise but compatible with no effect. In IDEALIST, unmeasured confounding with a risk ratio of 1.07 could move the interval to include zero. The medical ICU, elective surgery and female subgroup findings are exploratory. In MIMIC-IV the lower composite of death or AKI was driven largely by mortality, so it is not evidence of kidney protection.

## 2. Corrections Since the Earlier Version

Earlier versions of this report, dated November 2026, described a protective effect of LR in surgery (−0.93 pp) and a setting-specific difference between cohorts. Those conclusions are withdrawn.

- **IDEALIST:** outcomes had been joined by hospital encounter and not by surgery, which duplicated 144,021 surgeries into 250,532 rows. The AIPW weights were also wrong, and the bootstrap did not account for repeat patients. All three were fixed and the analysis was rerun on December 15, 2026.
- **MIMIC-IV:** the models had adjusted for total ICU length of stay, which is measured after treatment. It was removed and the analysis was rerun on December 18, 2026. The primary estimate moved from −0.13 to −0.91 pp. A second rerun on December 21, 2026 moved it to −1.57 pp. The primary model now uses total GCS and comorbidities from admissions that ended before the first fluid. Two errors were also fixed: SA2 had omitted the clinical covariates, and SA3 had counted any in-hospital death instead of death within seven days.
- **eICU:** no change.

## 3. Key Results

Risk differences (RD) are LR minus NS in percentage points (pp). Fine-Gray rows report a subdistribution hazard ratio (sHR).

### MIMIC-IV (critical care)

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

### IDEALIST (perioperative surgery)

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

### eICU (multicenter critical care)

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

**Figure 1.** eICU replication: AIPW risk differences with 95% hospital-cluster bootstrap CIs.

![Figure 1 — eICU replication](../../04_eicu/analysis/figures/fig_eicu_forest.png){ width=100% }

## 4. Interpretation and Limitations

The first crystalloid is usually a small share of the fluid a patient receives, and later fluids are often mixed. SMART and SALT-ED randomized a policy covering all fluids, so a small or null effect of the first choice alone does not conflict with them.

Residual confounding is the main limitation, because fluid choice depends strongly on setting, clinician and hospital. AKI is defined by creatinine only. In IDEALIST, 148,129 of 458,482 cases with intraoperative LR or NS had a linked AKI outcome. In MIMIC-IV, comorbidities come from prior admissions, which were on record for 32% of eligible patients and captured 32% of the CKD and 4% of the sepsis coded in the index stay, so residual confounding is likely. AKI onset dates were not available in MIMIC-IV or IDEALIST, so their Fine-Gray models use nominal event times. MIMIC-IV bootstrap replicates do not repeat the trimming step, and only 9% of eligible eICU patients received LR first.

## 5. Methods Summary

- **Framework:** target-trial emulation (Hernán and Robins 2016)
- **Estimator:** AIPW with logistic propensity-score and outcome models
- **Covariates:** 38 in MIMIC-IV; 54 in IDEALIST (148 model columns); eICU adds hospital indicators
- **Trimming:** propensity score within [0.05, 0.95], then refit
- **Bootstrap:** 200 replicates in each cohort, resampling stays (MIMIC-IV), patients (IDEALIST) or hospitals (eICU)
- **Competing risks:** Fine-Gray subdistribution hazard with death as the competing event
- **Unmeasured confounding:** E-value (VanderWeele and Ding 2017)
- **Software:** Python with scikit-learn, pandas, lifelines and matplotlib on HiPerGator (UF Research Computing)

## 6. Author Contributions

**Ahmed Soliman:** Conceptualization, methodology, software, formal analysis, data curation, writing (original draft, all revisions), visualization, project administration.  
**Daling Shi:** Conceptualization, methodology review, writing (review and editing), validation.

---

## References

1. Hernán MA, Robins JM. Using Big Data to Emulate a Target Trial When a Randomized Trial Is Not Available. *Am J Epidemiol*. 2016;183(8):758–764.
2. Self WH, Semler MW, Wanderer JP, et al. Balanced Crystalloids versus Saline in Noncritically Ill Adults. *N Engl J Med*. 2018;378(9):819–828.
3. Semler MW, Self WH, Wanderer JP, et al. Balanced Crystalloids versus Saline in Critically Ill Adults. *N Engl J Med*. 2018;378(9):829–839.
4. Finfer S, Micallef S, Hammond N, et al. Balanced Multielectrolyte Solution versus Saline in Critically Ill Adults. *N Engl J Med*. 2022;386(9):815–826.
5. VanderWeele TJ, Ding P. Sensitivity Analysis in Observational Research: Introducing the E-Value. *Ann Intern Med*. 2017;167(4):268–274.
6. Johnson AEW, Bulgarelli L, Shen L, et al. MIMIC-IV, a freely accessible electronic health record dataset. *Sci Data*. 2023;10(1):1.
7. Pollard TJ, Johnson AEW, Raffa JD, et al. The eICU Collaborative Research Database, a freely available multi-center database for critical care research. *Sci Data*. 2018;5:180178.
