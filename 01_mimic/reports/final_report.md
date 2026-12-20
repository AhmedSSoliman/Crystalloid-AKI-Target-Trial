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

**Date:** December 2026 (results regenerated 2026-12-18 without the post-treatment ICU length-of-stay covariate)

---

## Abstract

**Background.** Lactated Ringer's (LR) and 0.9% sodium chloride (normal saline, NS) are the two most common resuscitation crystalloids in the intensive care unit (ICU). Randomized trials of balanced-solution policies (SMART, PLUS) reported conflicting kidney outcomes and do not isolate the effect of choosing LR over NS as the first recorded ICU fluid under subsequent usual care. We emulated a target trial of that decision in MIMIC-IV.

**Methods.** Among adults in their first ICU stay whose first qualifying standalone LR or NS administration began within 24 hours of ICU admission, time zero was the start of that administration, and assignment followed the initial fluid despite later switching. The outcome was in-hospital, creatinine-defined incident acute kidney injury (AKI) (KDIGO stage ≥1, meaning a rise of ≥0.3 mg/dL within 48 hours or ≥1.5 times the pretreatment reference within seven days), observed after time zero and before discharge or day seven. The estimand was the LR-minus-NS adjusted risk difference, estimated by augmented inverse-probability weighting (AIPW) with propensity-score (PS) trimming to [0.05, 0.95] and 200-replicate bootstrap 95% confidence intervals (CIs). Prespecified sensitivity, subgroup, competing-risks and unmeasured-confounding analyses accompanied the primary estimate.

**Results.** Of 44,767 extracted ICU stays, 41,383 met renal-eligibility criteria and 38,320 remained after PS trimming. The adjusted seven-day risk difference was −0.91 percentage points (pp) (95% CI −1.86 to +0.14). Estimates were −1.18 pp without trimming, −0.64 pp with IPTW only, −1.03 pp with 1:1 PS matching (6,491 pairs) and +0.59 pp with a 48-hour window, and the Fine-Gray subdistribution hazard ratio (sHR) was 0.98 (95% CI 0.93 to 1.04). A death-or-AKI composite favored LR (−4.15 pp), driven by mortality. In the medical ICU the estimate was −5.49 pp (CI −7.83 to −2.85), with no difference in the cardiovascular ICU. The primary E-value was 1.25 (CI bound 1.00).

**Conclusions.** Choosing LR over NS as the first recorded ICU fluid was not associated with a clinically meaningful difference in seven-day creatinine-defined incident AKI. Heterogeneity by ICU type is hypothesis-generating.

---

## 1. Introduction

Intravenous crystalloids are among the most frequently given treatments in critical care, and the choice between balanced solutions such as LR and 0.9% saline has been debated for a decade. The SMART trial reported fewer major adverse kidney events at 30 days with balanced crystalloids than with saline in critically ill adults, whereas the larger PLUS trial found no evidence that Plasma-Lyte 148 lowered death or AKI relative to saline.[^1][^2] Both trials compare treatment policies and products over an entire ICU course. Neither estimates the narrower decision a clinician makes at the bedside, which is the fluid to give first under subsequent usual care.

In routine data that decision is heavily confounded. ICU type, underlying illness, kidney function, hemodynamic state and pre-ICU fluids can each influence both the initial fluid and the later risk of AKI. An explicit target-trial specification keeps post-treatment information out of the baseline covariates and aligns follow-up with the moment of the decision.[^3] We therefore emulated a target trial of initial LR versus initial NS in MIMIC-IV[^4] and estimated an absolute risk difference in seven-day, in-hospital, creatinine-defined incident AKI, together with prespecified sensitivity, subgroup, competing-risks and unmeasured-confounding analyses. The report contributes (i) a decision-level estimand with an explicit target-trial protocol, (ii) a doubly robust absolute-risk estimate, (iii) a prespecified set of sensitivity analyses reported in full, (iv) competing-risks and E-value quantification, (v) a description of heterogeneity by ICU type, and (vi) a reproducible, seed-fixed analysis pipeline.

## 2. Methods

**Data source.** MIMIC-IV v3.1 is a de-identified electronic health record dataset that combines ICU treatment and hospital-wide laboratory records.[^4] Extraction used the raw source tables (`labevents`, `diagnoses_icd`, `inputevents`, `chartevents`, `patients`, `admissions`, `icustays`).

**Target trial, exposure and time zero.** Eligible patients were adults (≥18 years) in their first ICU stay whose first qualifying standalone LR or NS administration began within 24 hours of ICU admission. Time zero was the recorded start of that administration. Assignment followed the initial fluid and did not change with later switching, an intention-to-treat analogue for the first-fluid decision. Standalone fluids were separated from drug carriers and flushes by item label and administration fields. Completed infusion volume is known only after time zero and did not determine eligibility.

**Renal eligibility and outcome.** A pretreatment reference creatinine was defined from values before time zero. Patients with baseline creatinine above 4.0 mg/dL were excluded as a conservative proxy for prevalent AKI or advanced CKD, and the threshold was varied in sensitivity analyses. The outcome was in-hospital, creatinine-defined incident AKI (KDIGO stage ≥1), meaning a serum creatinine rise of ≥0.3 mg/dL within 48 hours or ≥1.5 times the pretreatment reference within seven days, after time zero and before discharge or day seven.[^5] A missing follow-up creatinine was never counted as no AKI, and urine-output criteria were not inferred.

**Confounders.** A prespecified causal diagram (Figure 1A) guided the adjustment set of 37 pretreatment covariates: sex, age and recorded race (White, Black); log baseline creatinine and a CKD proxy (baseline creatinine above 1.5 mg/dL); hours from ICU admission to the first fluid; first care unit (16 indicators); diagnosis-derived comorbidities available before time zero (CKD, liver disease, heart failure, sepsis, cancer, diabetes, electrolyte disorder); pretreatment vasopressor use; illness-severity proxies from the 24 hours before time zero (minimum GCS, maximum heart rate, minimum SpO₂); the pretreatment creatinine trajectory (slope and number of prior values); and admission year. Post-treatment quantities, including total ICU length of stay, were excluded from baseline adjustment. Race was treated as a recorded social and administrative variable and not as a biological proxy.

**Estimation.** The primary estimator was AIPW, which combines a logistic PS model and a logistic outcome model to estimate the marginal LR-minus-NS risk difference.[^6] Propensity scores were trimmed to [0.05, 0.95] (Crump restriction), which defines the primary target population, and the PS model was refit on the trimmed cohort. Covariate balance was assessed by standardized mean difference (SMD) before and after stabilized IPTW, with a target of |SMD| < 0.1. The 95% CIs were percentile bootstrap intervals from 200 replicates, each resampling stays from the trimmed cohort and refitting both models. Secondary and sensitivity analyses were 1:1 nearest-neighbor PS matching (caliper 0.2 × SD[logit PS]); no PS trimming (SA1); stricter baseline creatinine ≤2.0 (SA2) and ≤3.0 (SA6a); a death-or-AKI composite (SA3); IPTW only (SA4); a 48-hour creatinine window (SA5); sex (SA7) and ICU-type (SA8) subgroups; cumulative-incidence functions and a Fine-Gray sHR with death without AKI as the competing event (SA10); and an E-value for unmeasured confounding.[^7] Analyses used Python (scikit-learn, lifelines, joblib), and the random seed was fixed at 42.

## 3. Results

**Cohort.** Of 44,767 extracted ICU stays with LR or NS in the first 24 hours (14,916 LR; 29,851 NS), 41,383 had both a baseline and a follow-up creatinine with baseline creatinine ≤4.0 mg/dL (LR 14,309; NS 27,074). PS trimming removed 3,063 stays, and 38,320 formed the primary cohort (Figure 1B). The PS model AUC was 0.837 in the eligible cohort and 0.825 after trimming, and trimming removed the poor-overlap tails (Figure 2A). After stabilized IPTW all 37 covariates reached |SMD| < 0.1 (Figure 2B). Baseline characteristics appear in Table 1. Unadjusted seven-day AKI occurred in 26.6% of the LR group and 20.1% of the NS group.

**Primary estimand.** The adjusted seven-day LR-minus-NS risk difference was −0.91 pp (95% CI −1.86 to +0.14), with standardized seven-day risks of 21.8% (LR) and 22.7% (NS). The interval includes zero.

**Sensitivity and secondary analyses (Table 2, Figure 3A).** Without trimming the estimate was −1.18 pp (−2.60, −0.08). With baseline creatinine ≤2.0 it was +0.27 pp (−1.01, +1.35), with IPTW only −0.64 pp (−1.72, +0.57), with baseline creatinine ≤3.0 −0.65 pp (−1.74, +0.13), and with 1:1 PS matching −1.03 pp (−2.44, +0.22) on 6,491 pairs (Figures 5 and 6). The 48-hour window gave +0.59 pp (−0.30, +1.61). The death-or-AKI composite favored LR at −4.15 pp (−5.25, −2.94); AKI alone was close to null, so this reflects the mortality component.

**Subgroups (Figure 3B).** In the medical ICU, LR was associated with lower AKI risk (−5.49 pp [−7.83, −2.85]). The cardiovascular ICU estimate was null and in the opposite direction (+0.92 pp [−1.21, +3.48]), and the combined medical/surgical ICU estimate was −1.86 pp (−3.88, +0.11). The estimate was +0.35 pp (−1.52, +1.74) in women and −1.53 pp (−3.08, −0.16) in men.

**Competing risks (Figure 4A).** Cumulative-incidence functions for AKI were close between groups through day 7. The Fine-Gray sHR was 0.98 (95% CI 0.93 to 1.04), indicating no difference in the subdistribution hazard of AKI.

**Unmeasured confounding (Figure 4B).** The primary risk ratio was 0.960 (0.918 to 1.006), with an E-value of 1.25 for the point estimate and 1.00 for the CI bound. Because the interval already includes the null, no unmeasured confounding is needed for the data to be compatible with no effect.

**Table 2. Results summary for all analyses with 200-replicate bootstrap 95% CIs** (LR-minus-NS risk differences in pp unless noted; the Fine-Gray row is an sHR).

| Analysis | n | Estimate | 95% CI |
|---|---|---|---|
| Primary AIPW (PS-trimmed) | 38,320 | −0.91 pp | (−1.86, +0.14) |
| SA1: No PS trimming | 41,383 | −1.18 pp | (−2.60, −0.08) |
| SA2: Baseline Cr ≤2.0 | 35,737 | +0.27 pp | (−1.01, +1.35) |
| SA3: Composite death-or-AKI | 38,320 | −4.15 pp | (−5.25, −2.94) |
| SA4: IPTW-only | 38,320 | −0.64 pp | (−1.72, +0.57) |
| SA5: 48h creatinine window | 38,193 | +0.59 pp | (−0.30, +1.61) |
| SA6a: Baseline Cr ≤3.0 | 37,388 | −0.65 pp | (−1.74, +0.13) |
| SA7: Female | 16,350 | +0.35 pp | (−1.52, +1.74) |
| SA7: Male | 21,982 | −1.53 pp | (−3.08, −0.16) |
| SA8: CVICU | 8,927 | +0.92 pp | (−1.21, +3.48) |
| SA8: MICU | 7,599 | −5.49 pp | (−7.83, −2.85) |
| SA8: MICU/SICU | 6,560 | −1.86 pp | (−3.88, +0.11) |
| PS matching (1:1 NN) | 12,982 (6,491 pairs) | −1.03 pp | (−2.44, +0.22) |
| SA10: Fine-Gray sHR | 41,383 | 0.98 (sHR) | (0.93, 1.04) |

## 4. Discussion

Choosing LR over NS as the first recorded ICU fluid was not associated with a clinically meaningful difference in seven-day, in-hospital, creatinine-defined incident AKI. The primary estimate of −0.91 pp had an interval that included zero, and estimates under alternative trimming, baseline-creatinine rules, estimators, PS matching and the Fine-Gray model lay between −1.18 and +0.59 pp. This contrast is narrower than SMART and PLUS. The finding is consistent with the null result of PLUS and does not reproduce the balanced-crystalloid advantage of SMART for this decision and endpoint.[^1][^2]

Two findings generate hypotheses. The advantage of LR on the death-or-AKI composite came from mortality and should not be read as a kidney benefit, although it motivates a mortality-focused analysis. The ICU-type estimates differed, with lower AKI risk under LR in the medical ICU and no difference in the cardiovascular ICU, which suggests that any benefit of balanced fluids may be concentrated in medical-ICU phenotypes such as sepsis or metabolic acidosis. The 48-hour estimate had an interval that included zero, so the ascertainment window did not change the conclusion.

**Limitations.** The estimand is an observational analogue that depends on adequate control of measured confounding, positivity and a well-defined first-fluid contrast, and residual confounding by fluid dose and later care cannot be excluded. The analysis is single-center. Creatinine monitoring is unequal across patients, and the outcome is restricted to creatinine-defined, in-hospital AKI, so urine-output AKI is not captured. Baseline exclusion used a creatinine threshold as a proxy, without fully time-stamped trajectories. The competing-risks analysis uses coarse AKI event timing, so the shape of the cumulative-incidence curves is more reliable than their exact timing. The bootstrap resamples the trimmed cohort without repeating the trimming, which may slightly understate uncertainty.

**Conclusion.** For the bedside decision of which crystalloid to give first in the ICU, LR and NS gave similar seven-day creatinine-defined AKI risk overall, and the result held across the prespecified sensitivity analyses. Heterogeneity by ICU type is the most promising direction for prospective study.

## Author Contributions

Contributions are reported following the CRediT taxonomy. **Ahmed Soliman:** Conceptualization; Methodology (target-trial specification, estimand, confounder and DAG design); Software (extraction-to-figure pipeline, AIPW/IPTW, PS matching, competing-risks and E-value analyses); Formal analysis; Data curation; Visualization; Writing, original draft; Writing, review and editing. **Daling Shi:** Methodology (sensitivity-analysis and competing-risks design); Validation (independent review of estimation and results); Formal analysis (interpretation of subgroup and competing-risks findings); Writing, review and editing. Both authors approved the final report and take responsibility for its content. The authors declare no competing interests. MIMIC-IV v3.1 is available to credentialed users via PhysioNet, and the analysis code is archived with a fixed random seed (42) for reproducibility.

## Figures

The figures are organized into four composite panels, with sub-figures labeled A and B.

![Figure 1. Study design. (A) Prespecified causal DAG. (B) Cohort flow with sequential exclusions.](../analysis/results_no_los/figures/panels/panel_1_design.png){ width=98% }

![Figure 2. Positivity and covariate balance. (A) PS overlap, full vs trimmed. (B) Covariate love plot before and after IPTW.](../analysis/results_no_los/figures/panels/panel_2_balance.png){ width=98% }

![Figure 3. Treatment-effect estimates. (A) AIPW risk differences (primary and SA1 to SA4). (B) Subgroups by sex and ICU type.](../analysis/results_no_los/figures/panels/panel_3_effects.png){ width=98% }

![Figure 4. Competing risks and unmeasured confounding. (A) Cumulative-incidence functions. (B) E-value sensitivity curve.](../analysis/results_no_los/figures/panels/panel_4_competing.png){ width=98% }

![Figure 5. Propensity-score overlap before and after 1:1 matching.](../analysis/results_no_los/figures/fig_matching_ps.png){ width=88% }

![Figure 6. Covariate balance before and after 1:1 PS matching.](../analysis/results_no_los/figures/fig_matching_balance.png){ width=50% }

**Table 1. Baseline characteristics by initial ICU fluid group (primary cohort, before IPTW).**

![Table 1](../analysis/results_no_los/figures/table_1_baseline.png){ width=88% }

---

## References

[^1]: Semler MW, Self WH, Wanderer JP, et al. Balanced crystalloids versus saline in critically ill adults. N Engl J Med. 2018;378(9):829-839.

[^2]: Finfer S, Micallef S, Hammond N, et al. Balanced multielectrolyte solution versus saline in critically ill adults. N Engl J Med. 2022;386(9):815-826.

[^3]: Hernán MA, Robins JM. Using big data to emulate a target trial when a randomized trial is not available. Am J Epidemiol. 2016;183(8):758-764.

[^4]: Johnson AEW, Bulgarelli L, Shen L, et al. MIMIC-IV, a freely accessible electronic health record dataset. Sci Data. 2023;10(1):1.

[^5]: Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group. KDIGO clinical practice guideline for acute kidney injury. Kidney Int Suppl. 2012;2(1):1-138.

[^6]: Bang H, Robins JM. Doubly robust estimation in missing data and causal inference models. Biometrics. 2005;61(4):962-973.

[^7]: VanderWeele TJ, Ding P. Sensitivity analysis in observational research: introducing the E-value. Ann Intern Med. 2017;167(4):268-274.
