---
geometry: margin=1in
papersize: letter
fontsize: 11pt
mainfont: "Arial"
linestretch: 2.0
---

# Initial ICU Fluid Choice (Lactated Ringer's vs Normal Saline) and Seven-Day Incident Acute Kidney Injury in MIMIC-IV: A Target-Trial Emulation

**Final Report, GMS 7858, Causal Artificial Intelligence for Health Research, University of Florida**

**Team members:** Ahmed Soliman; Daling Shi

**Date:** December 2026 (results regenerated 2026-12-21 with total GCS and comorbidities from admissions before the first fluid)

---

## Abstract

**Background.** Lactated Ringer's (LR) and 0.9% sodium chloride (normal saline, NS) are the two most common resuscitation crystalloids in the intensive care unit (ICU). Randomized trials of balanced-solution policies (SMART, PLUS) reported conflicting kidney outcomes and do not isolate the effect of choosing LR over NS as the first recorded ICU fluid under subsequent usual care. We emulated a target trial of that decision in MIMIC-IV.

**Methods.** Among adults in their first ICU stay whose first qualifying standalone LR or NS administration began within 24 hours of ICU admission, time zero was the start of that administration, and assignment followed the initial fluid despite later switching. The outcome was in-hospital, creatinine-defined incident acute kidney injury (AKI) (KDIGO stage ≥1, meaning a rise of ≥0.3 mg/dL within 48 hours or ≥1.5 times the pretreatment reference within seven days), observed after time zero and before discharge or day seven. The estimand was the LR-minus-NS adjusted risk difference, estimated by augmented inverse-probability weighting (AIPW) with propensity-score (PS) trimming to [0.05, 0.95] and 200-replicate bootstrap 95% confidence intervals (CIs). Prespecified sensitivity, subgroup, competing-risks and unmeasured-confounding analyses accompanied the primary estimate.

**Results.** Of 44,767 extracted ICU stays, 41,383 met renal-eligibility criteria and 38,342 remained after PS trimming. The adjusted risk difference was −1.57 percentage points (pp) (95% CI −2.71 to −0.66). It was −0.03 pp (−1.60 to +1.46) with 1:1 matching (6,505 pairs) and +0.10 pp with a 48-hour window, and the Fine-Gray subdistribution hazard ratio was 0.97 (0.91 to 1.03). When comorbidities came from codes of the index stay, the estimate was −0.91 pp (−1.95 to +0.18). A death-or-AKI composite favored LR (−3.71 pp), and the medical ICU showed a larger reduction (−5.17 pp). The E-value was 1.35 (CI limit 1.20).

**Conclusions.** LR as the first ICU fluid was associated with slightly lower seven-day creatinine-defined AKI risk in the primary analysis. The association depended on how comorbidities were measured and was absent after matching, so it is not firm evidence of a kidney benefit.

---

## 1. Introduction

Intravenous crystalloids are among the most frequently given treatments in critical care, and the choice between balanced solutions such as LR and 0.9% saline has been debated for a decade. The SMART trial reported fewer major adverse kidney events at 30 days with balanced crystalloids than with saline in critically ill adults, whereas the larger PLUS trial found no evidence that Plasma-Lyte 148 lowered death or AKI relative to saline.[^1][^2] Both trials compare treatment policies and products over an entire ICU course. Neither estimates the narrower decision a clinician makes at the bedside, which is the fluid to give first under subsequent usual care.

In routine data that decision is heavily confounded. ICU type, underlying illness, kidney function, hemodynamic state and pre-ICU fluids can each influence both the initial fluid and the later risk of AKI. An explicit target-trial specification keeps post-treatment information out of the baseline covariates and aligns follow-up with the moment of the decision.[^3] We therefore emulated a target trial of initial LR versus initial NS in MIMIC-IV[^4] and estimated an absolute risk difference in seven-day, in-hospital, creatinine-defined incident AKI, together with prespecified sensitivity, subgroup, competing-risks and unmeasured-confounding analyses. The report contributes (i) a decision-level estimand with an explicit target-trial protocol, (ii) a doubly robust absolute-risk estimate, (iii) a prespecified set of sensitivity analyses reported in full, (iv) competing-risks and E-value quantification, (v) a description of heterogeneity by ICU type, and (vi) a reproducible, seed-fixed analysis pipeline.

## 2. Methods

**Data source.** MIMIC-IV v3.1 is a de-identified electronic health record dataset that combines ICU treatment and hospital-wide laboratory records.[^4] Extraction used the raw source tables (`labevents`, `diagnoses_icd`, `inputevents`, `chartevents`, `patients`, `admissions`, `icustays`).

**Target trial, exposure and time zero.** Eligible patients were adults (≥18 years) in their first ICU stay whose first qualifying standalone LR or NS administration began within 24 hours of ICU admission. Time zero was the recorded start of that administration. Assignment followed the initial fluid and did not change with later switching, an intention-to-treat analogue for the first-fluid decision. Standalone fluids were separated from drug carriers and flushes by item label and administration fields. Completed infusion volume is known only after time zero and did not determine eligibility.

**Renal eligibility and outcome.** A pretreatment reference creatinine was defined from values before time zero. Patients with baseline creatinine above 4.0 mg/dL were excluded as a conservative proxy for prevalent AKI or advanced CKD, and the threshold was varied in sensitivity analyses. The outcome was in-hospital, creatinine-defined incident AKI (KDIGO stage ≥1), meaning a serum creatinine rise of ≥0.3 mg/dL within 48 hours or ≥1.5 times the pretreatment reference within seven days, after time zero and before discharge or day seven.[^5] A missing follow-up creatinine was never counted as no AKI, and urine-output criteria were not inferred.

**Confounders.** A prespecified causal diagram (Figure 1A) guided the adjustment set of 38 covariates. These were sex, age and recorded race (White, Black); a log baseline creatinine and a CKD proxy (baseline creatinine above 1.5 mg/dL); hours from ICU admission to the first fluid; first care unit (16 indicators); seven comorbidities and an indicator of any prior admission; vasopressor use before time zero; illness-severity proxies from the 24 hours before time zero (minimum total GCS, maximum heart rate, minimum SpO₂); the pretreatment creatinine trajectory (slope and number of prior values); and the recorded calendar year, which MIMIC-IV shifts for de-identification. Comorbidities (CKD, liver disease, heart failure, sepsis, cancer, diabetes, electrolyte disorder) were taken from diagnosis codes of hospital admissions that ended before time zero, and an indicator recorded whether the patient had any such admission. Total GCS was the sum of eye, verbal and motor scores charted together, with the verbal score of intubated patients used as charted (1). Post-treatment quantities, including total ICU length of stay, were excluded from baseline adjustment. Race was treated as a recorded social and administrative variable and not as a biological proxy.

**Estimation.** The primary estimator was AIPW, which combines a logistic PS model and a logistic outcome model to estimate the marginal LR-minus-NS risk difference.[^6] Propensity scores were trimmed to [0.05, 0.95] (Crump restriction), which defines the primary target population, and the PS model was refit on the trimmed cohort. Covariate balance was assessed by standardized mean difference (SMD) before and after stabilized IPTW, with a target of |SMD| < 0.1. The 95% CIs were percentile bootstrap intervals from 200 replicates, each resampling stays from the trimmed cohort and refitting both models. Secondary and sensitivity analyses were 1:1 nearest-neighbor PS matching (caliper 0.2 × SD[logit PS]); no PS trimming (SA1); stricter baseline creatinine ≤2.0 (SA2) and ≤3.0 (SA6a); a composite of AKI or death within seven days (SA3); IPTW only (SA4); a 48-hour creatinine window (SA5); sex (SA7) and ICU-type (SA8) subgroups; cumulative-incidence functions and a Fine-Gray sHR with death without AKI as the competing event (SA10); and an E-value for unmeasured confounding.[^7] The primary analysis and SA1 to SA4 used all 38 covariates. SA5 to SA8, PS matching and the Fine-Gray model used 35, with minimum arterial mean blood pressure in place of minimum SpO₂, the creatinine trajectory and admission year. An earlier version used comorbidity codes from the index stay and the GCS eye-opening score alone. The new definitions were chosen as primary before their estimates were seen, and Table 3 compares the alternatives. AKI onset times were not available, so the competing-risks analysis placed AKI at day 2 when the 48-hour creatinine met the criteria and at day 4 otherwise. Analyses used Python (scikit-learn, lifelines, joblib), and the random seed was fixed at 42.

## 3. Results

**Cohort.** Of 44,767 extracted ICU stays with LR or NS in the first 24 hours (14,916 LR; 29,851 NS), 41,383 had both a baseline and a follow-up creatinine with baseline creatinine ≤4.0 mg/dL (LR 14,309; NS 27,074). PS trimming removed 3,041 stays, and 38,342 formed the primary cohort (Figure 1B). The PS model AUC was 0.835 in the eligible cohort and 0.823 after trimming, and trimming removed the poor-overlap tails (Figure 2A). After stabilized IPTW all 38 covariates reached |SMD| < 0.1 (Figure 2B). Baseline characteristics appear in Table 1. Unadjusted seven-day AKI occurred in 26.5% of the LR group and 20.1% of the NS group.

**Primary estimand.** The adjusted seven-day LR-minus-NS risk difference was −1.57 pp (95% CI −2.71 to −0.66), with standardized seven-day risks of 21.6% (LR) and 23.1% (NS).

**Sensitivity and secondary analyses (Table 2, Figure 3A).** The estimate was −1.27 pp (−2.53, −0.22) without PS trimming and −1.26 pp (−2.24, −0.28) with IPTW only. Restricting baseline creatinine gave −1.35 pp (−2.62, −0.13) at ≤2.0 and −1.26 pp (−2.43, −0.10) at ≤3.0. Two analyses showed no difference. PS matching on 6,505 pairs gave −0.03 pp (−1.60, +1.46) (Figures 5 and 6), and the 48-hour window gave +0.10 pp (−0.88, +0.91). The composite of AKI or death within seven days favored LR at −3.71 pp (−4.71, −2.72). This difference is more than twice that for AKI alone, which indicates a large contribution from mortality.

**Confounder definitions (Table 3).** The comorbidity definition had the largest influence. With index-stay codes the estimate was −0.91 pp (−1.95, +0.18) with the eye-opening score and −0.96 pp (−2.01, +0.05) with total GCS. Omitting comorbidity codes altogether gave −1.48 pp (−2.65, −0.55), close to the primary estimate. Prior admissions captured 32% of the CKD, 25% of the heart failure and 4% of the sepsis coded during the index stay. Scoring intubated patients as 15 gave −1.12 pp (−2.17, −0.13).

**Subgroups (Figure 3B).** In the medical ICU, LR was associated with lower AKI risk, −5.17 pp (−7.71, −2.61). The combined medical/surgical ICU estimate was −2.11 pp (−4.11, −0.02), and the cardiovascular ICU showed no difference (−0.31 pp, −2.66, +2.15). By sex, the estimate was −0.25 pp (−1.83, +1.15) in women and −2.18 pp (−3.52, −0.77) in men.

**Competing risks (Figure 4A).** The unadjusted cumulative incidence of AKI at day 7 was 26.5% with LR and 20.1% with NS, and that of death without AKI was 1.4% and 4.3%. After weighting, the Fine-Gray sHR was 0.97 (95% CI 0.91 to 1.03), indicating no difference in the subdistribution hazard of AKI.

**Unmeasured confounding (Figure 4B).** The primary risk ratio was 0.932 (0.883 to 0.972), with an E-value of 1.35 for the point estimate and 1.20 for the CI bound.

**Table 2. Results summary for all analyses with 200-replicate bootstrap 95% CIs** (LR-minus-NS risk differences in pp unless noted; the Fine-Gray row is an sHR).

| Analysis | n | Estimate | 95% CI |
|---|---|---|---|
| Primary AIPW (PS-trimmed) | 38,342 | −1.57 pp | (−2.71, −0.66) |
| SA1: No PS trimming | 41,383 | −1.27 pp | (−2.53, −0.22) |
| SA2: Baseline Cr ≤2.0 | 35,277 | −1.35 pp | (−2.62, −0.13) |
| SA3: Composite death-or-AKI | 38,342 | −3.71 pp | (−4.71, −2.72) |
| SA4: IPTW-only | 38,342 | −1.26 pp | (−2.24, −0.28) |
| SA5: 48h creatinine window | 38,231 | +0.10 pp | (−0.88, +0.91) |
| SA6a: Baseline Cr ≤3.0 | 37,463 | −1.26 pp | (−2.43, −0.10) |
| SA7: Female | 16,378 | −0.25 pp | (−1.83, +1.15) |
| SA7: Male | 22,029 | −2.18 pp | (−3.52, −0.77) |
| SA8: CVICU | 8,930 | −0.31 pp | (−2.66, +2.15) |
| SA8: MICU | 7,611 | −5.17 pp | (−7.71, −2.61) |
| SA8: MICU/SICU | 6,557 | −2.11 pp | (−4.11, −0.02) |
| PS matching (1:1 NN) | 13,010 (6,505 pairs) | −0.03 pp | (−1.60, +1.46) |
| SA10: Fine-Gray sHR | 41,383 | 0.97 (sHR) | (0.91, 1.03) |

**Table 3. Primary AIPW estimate under alternative confounder definitions** (200-replicate bootstrap 95% CIs).

| Confounder definition | Covariates | n | Estimate (pp) | 95% CI |
|---|---|---|---|---|
| Primary: prior-admission comorbidities, total GCS | 38 | 38,342 | −1.57 | (−2.71, −0.66) |
| Index-stay comorbidities, GCS eye-opening score | 37 | 38,320 | −0.91 | (−1.95, +0.18) |
| Index-stay comorbidities, total GCS | 37 | 38,331 | −0.96 | (−2.01, +0.05) |
| Prior-admission comorbidities, GCS eye-opening score | 38 | 38,325 | −1.40 | (−2.52, −0.43) |
| No comorbidity codes, total GCS | 30 | 38,475 | −1.48 | (−2.65, −0.55) |
| Primary, intubated patients scored 15 | 38 | 38,379 | −1.12 | (−2.17, −0.13) |
| Primary, approximate calendar year | 38 | 37,679 | −1.72 | (−2.81, −0.67) |

## 4. Discussion

Selecting Lactated Ringer's over normal saline as the first recorded ICU fluid was associated with a seven-day, in-hospital, creatinine-defined AKI risk 1.57 pp lower in the primary analysis. The association was similar without trimming, with IPTW only and under stricter baseline-creatinine rules. It was absent after 1:1 matching and with a 48-hour window, and the Fine-Gray interval included the null.

The estimate also depended on how comorbidities were measured. Codes from the index stay gave −0.91 pp with an interval that included zero, while prior-admission codes gave nearly the same result as omitting comorbidities. Each source has a known weakness. Index-stay codes can include conditions that arose after the first fluid, and adjusting for those can bias the estimate. Prior admissions precede treatment but were on record for only 32% of eligible patients and missed most of the conditions coded in the index stay. Those conditions were more common in the NS group, apart from diabetes, so incomplete adjustment would tend to favor LR. An E-value limit of 1.20 is within the range such confounding could produce. We therefore regard the primary association as sensitive to confounder measurement and do not interpret it as evidence that LR protects the kidney.

This contrast is narrower than the policy-level comparisons in SMART and PLUS. The direction of the primary estimate agrees with SMART, and the matched, 48-hour and Fine-Gray results are closer to the null finding of PLUS.[^1][^2]

The advantage of LR on the death-or-AKI composite was driven largely by mortality and should not be read as a kidney benefit, although it motivates a mortality-focused analysis. The ICU-type estimates also differed, with a lower AKI risk under LR in the medical ICU (−5.17 pp) and no difference in the cardiovascular ICU. Any benefit of balanced fluids may therefore be concentrated in medical-ICU phenotypes such as sepsis or metabolic acidosis, and less present after cardiac surgery. Both findings are hypothesis-generating, and incomplete comorbidity adjustment may matter most in the medical ICU.

Future work should repeat this analysis with problem lists or time-stamped diagnoses that establish which conditions preceded the first fluid. The medical-ICU finding also needs testing in other critical-care cohorts, with mortality examined as a separate outcome.

**Limitations.** The estimand is an observational analogue that depends on adequate control of measured confounding, positivity and a well-defined first-fluid contrast, and residual confounding by comorbidity, fluid dose and later care cannot be excluded. The analysis is single-center. Total GCS was missing for 27.6% of eligible stays and was imputed at the median, and it is affected by sedation and intubation. Creatinine monitoring is unequal across patients, and the outcome is restricted to creatinine-defined, in-hospital AKI, so urine-output AKI is not captured. Baseline exclusion relied on a creatinine threshold as a proxy for prevalent AKI or advanced CKD, without fully time-stamped trajectories. The competing-risks analysis uses coarse event timing for AKI, so the shape of the cumulative-incidence curves is more reliable than their exact timing. The bootstrap resamples the trimmed cohort without repeating the trimming in each replicate, which may slightly understate uncertainty.

**Conclusion.** For the bedside decision of which crystalloid to give first in the ICU, LR was associated with a small reduction in seven-day creatinine-defined AKI risk that did not persist after matching and that varied with the source of comorbidity data. The evidence does not establish a kidney benefit of choosing LR first. Heterogeneity by ICU type merits prospective study.

## Author Contributions

Contributions are reported following the CRediT taxonomy. **Ahmed Soliman:** Conceptualization; Methodology (target-trial specification, estimand, confounder and DAG design); Software (extraction-to-figure pipeline, AIPW/IPTW, PS matching, competing-risks and E-value analyses); Formal analysis; Data curation; Visualization; Writing, original draft; Writing, review and editing. **Daling Shi:** Methodology (sensitivity-analysis and competing-risks design); Validation (independent review of estimation and results); Formal analysis (interpretation of subgroup and competing-risks findings); Writing, review and editing. Both authors approved the final report and take responsibility for its content. The authors declare no competing interests. MIMIC-IV v3.1 is available to credentialed users via PhysioNet, and the analysis code is archived with a fixed random seed (42) for reproducibility.

## Figures

The figures are organized into four composite panels, with sub-figures labeled A and B.

![Figure 1. Study design. (A) Prespecified causal DAG. (B) Cohort flow with sequential exclusions.](../analysis/results_pre_t0/figures/panels/panel_1_design.png){ width=98% }

![Figure 2. Positivity and covariate balance. (A) PS overlap, full vs trimmed. (B) Covariate love plot before and after IPTW.](../analysis/results_pre_t0/figures/panels/panel_2_balance.png){ width=98% }

![Figure 3. Treatment-effect estimates. (A) AIPW risk differences (primary and SA1 to SA4). (B) Subgroups by sex and ICU type.](../analysis/results_pre_t0/figures/panels/panel_3_effects.png){ width=98% }

![Figure 4. Competing risks and unmeasured confounding. (A) Unadjusted cumulative-incidence functions. (B) E-value sensitivity curve.](../analysis/results_pre_t0/figures/panels/panel_4_competing.png){ width=98% }

![Figure 5. Propensity-score overlap before and after 1:1 matching.](../analysis/results_pre_t0/figures/fig_matching_ps.png){ width=88% }

![Figure 6. Covariate balance before and after 1:1 PS matching.](../analysis/results_pre_t0/figures/fig_matching_balance.png){ width=50% }

**Table 1. Baseline characteristics by initial ICU fluid group (eligible cohort, n=41,383, before trimming and IPTW).**

![Table 1](../analysis/results_pre_t0/figures/table_1_baseline.png){ width=88% }

---

## References

[^1]: Semler MW, Self WH, Wanderer JP, et al. Balanced crystalloids versus saline in critically ill adults. N Engl J Med. 2018;378(9):829-839.

[^2]: Finfer S, Micallef S, Hammond N, et al. Balanced multielectrolyte solution versus saline in critically ill adults. N Engl J Med. 2022;386(9):815-826.

[^3]: Hernán MA, Robins JM. Using big data to emulate a target trial when a randomized trial is not available. Am J Epidemiol. 2016;183(8):758-764.

[^4]: Johnson AEW, Bulgarelli L, Shen L, et al. MIMIC-IV, a freely accessible electronic health record dataset. Sci Data. 2023;10(1):1.

[^5]: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group. KDIGO clinical practice guideline for acute kidney injury. Kidney Int Suppl. 2012;2(1):1-138.

[^6]: Bang H, Robins JM. Doubly robust estimation in missing data and causal inference models. Biometrics. 2005;61(4):962-973.

[^7]: VanderWeele TJ, Ding P. Sensitivity analysis in observational research: introducing the E-value. Ann Intern Med. 2017;167(4):268-274.
