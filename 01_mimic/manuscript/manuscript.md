**Initial ICU fluid choice (Lactated Ringer's vs normal saline) and seven-day incident acute kidney injury in MIMIC-IV: a target-trial emulation**

**Authors:** Ahmed Soliman^1^, Daling Shi^1^

^1^ University of Florida, Gainesville, FL.

**\*** Correspondence: [corresponding author, address, telephone and email to be added].

**Keywords:** acute kidney injury; critical care; lactated Ringer's; normal saline; target-trial emulation; causal inference

# ABSTRACT

**Background:** Lactated Ringer's (LR) and 0.9% sodium chloride (normal saline, NS) are the two most common resuscitation crystalloids in intensive care. Trials of balanced-solution policies (SMART, PLUS) reported conflicting kidney outcomes and do not isolate the choice of the first ICU fluid under subsequent usual care.

**Methods:** Among adults in their first ICU stay whose first standalone LR or NS began within 24 hours of ICU admission, time zero was the start of that administration and assignment followed the initial fluid. The outcome was in-hospital, creatinine-defined incident AKI (KDIGO stage ≥1) within seven days. The LR-minus-NS risk difference was estimated by augmented inverse-probability weighting (AIPW) after propensity-score trimming to [0.05, 0.95], with 200-replicate bootstrap 95% confidence intervals (CIs).

**Results:** Of 41,383 eligible stays, 38,320 remained after trimming. The adjusted risk difference was −0.91 percentage points (pp) (95% CI −1.86 to +0.14). Estimates were −1.18 pp without trimming, −0.64 pp with IPTW only, −1.03 pp with 1:1 matching (6,491 pairs) and +0.59 pp with a 48-hour window. The Fine-Gray subdistribution hazard ratio was 0.98 (0.93 to 1.04). A death-or-AKI composite favored LR (−4.15 pp), driven by mortality, and the medical ICU showed a larger reduction (−5.49 pp). The E-value was 1.25 (CI limit 1.00).

**Conclusions:** Choosing LR over NS as the first ICU fluid was not associated with a clinically meaningful difference in seven-day creatinine-defined AKI. Heterogeneity by ICU type is hypothesis-generating.

# INTRODUCTION

Intravenous crystalloids are among the most frequently given treatments in critical care, and the choice between balanced solutions such as Lactated Ringer's and 0.9% saline has been debated for a decade. The SMART trial reported fewer major adverse kidney events at 30 days with balanced crystalloids than with saline in critically ill adults, whereas the larger PLUS trial found no evidence that Plasma-Lyte 148 lowered death or AKI relative to saline.[1,2] Both trials compare treatment policies and products over an entire ICU course. Neither estimates the effect of the narrower decision a clinician makes at the bedside, which is the fluid to give first under subsequent usual care.

In routine data that decision is heavily confounded. ICU type, underlying illness, kidney function, hemodynamic state and fluids received before ICU entry can each influence both the initial fluid and the later risk of AKI. An explicit target-trial specification keeps post-treatment information out of the baseline covariates and aligns follow-up with the moment of the decision.[4]

This study aims to evaluate the effect of initial LR versus initial NS on seven-day, in-hospital, creatinine-defined incident AKI by emulating a target trial in MIMIC-IV.[3] The estimand is defined at the decision level, with explicit eligibility, treatment assignment, time zero and estimand. We estimate the marginal LR-minus-NS risk difference with augmented inverse-probability weighting (AIPW), which remains consistent if either the propensity-score or the outcome model is correctly specified, and report it on the absolute (percentage-point) scale with bootstrap confidence intervals. The primary estimate is accompanied by a prespecified set of analyses covering trimming, baseline-creatinine rules, estimator choice, 1:1 PS matching as an independent design, a death-or-AKI composite, a 48-hour ascertainment window and sex and ICU-type subgroups. Competing risks are handled with IPTW-adjusted cumulative-incidence functions and a Fine-Gray subdistribution hazard ratio with death as the competing event, and sensitivity to unmeasured confounding is quantified with an E-value. The full pipeline from extraction to figures is scripted, seed-fixed and archived, so every reported number can be traced to code.

# METHODS

## Data source

MIMIC-IV v3.1 is a de-identified electronic health record dataset that combines ICU treatment and hospital-wide laboratory records.[3] All extraction was performed directly from the raw source tables (`labevents`, `diagnoses_icd`, `inputevents`, `icu/chartevents`, `patients`, `admissions`, `icustays`).

## Target trial, exposure and time zero

Eligible patients were adults (≥18 years) in their first ICU stay whose first qualifying standalone LR or NS administration began within 24 hours of ICU admission. Time zero was the recorded start of that administration. Assignment followed the initial fluid and did not change with later switching, which makes the analysis an intention-to-treat analogue for the first-fluid decision. Standalone fluids were separated from drug carriers and flushes by item label and administration fields. Completed infusion volume is known only after time zero and did not determine eligibility.

## Renal eligibility and outcome

A pretreatment reference creatinine was defined from measurements before time zero. Patients with a baseline creatinine above 4.0 mg/dL were excluded as a conservative proxy for prevalent AKI or advanced CKD, and this threshold was varied in sensitivity analyses. The outcome was in-hospital, creatinine-defined incident AKI (KDIGO stage ≥1), meaning a serum creatinine rise of ≥0.3 mg/dL within 48 hours or ≥1.5 times the pretreatment reference within seven days, observed after time zero and before discharge or day seven.[5] A missing follow-up creatinine was never counted as no AKI, and urine-output criteria were not inferred.

## Confounders

A prespecified causal diagram (Figure 1A) guided the adjustment set of 37 pretreatment covariates. These were sex, age and recorded race (White, Black); a log baseline creatinine and a CKD proxy (baseline creatinine above 1.5 mg/dL); hours from ICU admission to the first fluid; first care unit (16 indicators); diagnosis-derived comorbidities available before time zero (CKD, liver disease, heart failure, sepsis, cancer, diabetes, electrolyte disorder); vasopressor use before time zero; illness-severity proxies from the 24 hours before time zero (minimum GCS, maximum heart rate, minimum SpO₂); the pretreatment creatinine trajectory (slope and number of prior values); and admission year. Post-treatment quantities, namely completed first-fluid volume, total ICU length of stay and hospital mortality, were excluded from baseline adjustment. Race was treated as a recorded social and administrative variable and not as a biological proxy.

## Estimation

The primary estimator was AIPW, which combines a logistic propensity-score model and a logistic outcome model to estimate the marginal LR-minus-NS risk difference.[6] Propensity scores were trimmed to [0.05, 0.95] to enforce positivity (Crump restriction), which defines the primary target population, and the PS model was refit on the trimmed cohort. Covariate balance was assessed by standardized mean difference (SMD) before and after stabilized IPTW, with a target of |SMD| < 0.1, and the effective sample size and weight tails were reported. The 95% CIs were percentile bootstrap intervals from 200 replicates. Each replicate resampled stays from the trimmed cohort and refit the PS and outcome models.

## Secondary and sensitivity analyses

PS matching served as a secondary design, using 1:1 nearest-neighbor matching without replacement with a caliper of 0.2 × SD(logit PS). The sensitivity analyses were SA1, no PS trimming (full-cohort target); SA2, a stricter baseline rule (creatinine ≤2.0 mg/dL); SA3, a death-or-AKI composite outcome; SA4, IPTW only (no outcome model); SA5, a 48-hour creatinine window (KDIGO absolute criterion); SA6a, baseline creatinine ≤3.0 mg/dL; SA7, sex subgroups (female, male); and SA8, ICU-type subgroups (CVICU, MICU, MICU/SICU).

For competing risks we estimated cumulative-incidence functions by group with death without AKI as the competing event, and a Fine-Gray subdistribution hazard ratio (sHR) for AKI. The E-value was computed for the primary risk ratio and its CI bound. It gives the minimum strength of association, on the risk-ratio scale, that an unmeasured confounder would need with both treatment and outcome to explain away the result.[7]

Analyses were performed in Python, using scikit-learn for the PS and outcome models, lifelines for the Fine-Gray model and joblib for bootstrap parallelization. Code and figures are archived in the project repository, and the random seed was fixed at 42.

# RESULTS

## Cohort

There were 44,767 extracted ICU stays with LR or NS in the first 24 hours (14,916 LR; 29,851 NS). Of these, 41,383 had both a baseline and a follow-up creatinine and a baseline creatinine ≤4.0 mg/dL (LR 14,309; NS 27,074). PS trimming removed 3,063 stays and left 38,320 in the primary analytic cohort (Figure 1B). The propensity-score model had an AUC of 0.837 in the eligible cohort and 0.825 after trimming, and trimming removed regions of poor overlap at the tails (Figure 2A). After stabilized IPTW all 37 covariates reached |SMD| < 0.1 (Figure 2B). Table 1 shows baseline characteristics by group. Unadjusted seven-day AKI occurred in 26.6% of the LR group and 20.1% of the NS group.

**Table 1.** Baseline characteristics by initial ICU fluid group (primary analytic cohort, before IPTW).

![Table 1](../analysis/results_no_los/figures/table_1_baseline.png)

**Figure 1.** Study design. (A) Prespecified causal directed acyclic graph (DAG) identifying the measured confounders adjusted for and the post-treatment mediators excluded. (B) Cohort flow diagram with sequential exclusions from extraction to the primary analytic cohort.

![Figure 1](../analysis/results_no_los/figures/panels/panel_1_design.png)

**Figure 2.** Positivity and covariate balance. (A) Propensity-score distributions by fluid group in the full and PS-trimmed cohorts. (B) Covariate-balance love plot of standardized mean differences before and after stabilized IPTW.

![Figure 2](../analysis/results_no_los/figures/panels/panel_2_balance.png)

## Primary estimand

The adjusted seven-day LR-minus-NS risk difference in incident AKI was −0.91 percentage points (95% CI −1.86 to +0.14), with standardized seven-day risks of 21.8% (LR) and 22.7% (NS). The interval includes zero and excludes reductions larger than about 1.9 pp and increases larger than about 0.1 pp.

## Sensitivity and secondary analyses

Table 2 and Figure 3A give the sensitivity analyses. Without PS trimming the estimate was −1.18 pp (−2.60, −0.08). It was +0.27 pp (−1.01, +1.35) with baseline creatinine ≤2.0, −0.64 pp (−1.72, +0.57) with IPTW only, −0.65 pp (−1.74, +0.13) with baseline creatinine ≤3.0, and −1.03 pp (−2.44, +0.22) with 1:1 PS matching on 6,491 matched pairs (Figures 5 and 6). The 48-hour window gave +0.59 pp (−0.30, +1.61). The untrimmed estimate was the only AKI analysis whose interval excluded zero, and its upper limit was −0.08 pp.

The death-or-AKI composite favored LR at −4.15 pp (−5.25, −2.94). The AKI component alone was close to null, so this result reflects the mortality component and does not indicate a kidney effect.

**Table 2.** Full results summary. All analyses use 200-replicate bootstrap 95% confidence intervals. Estimates are LR-minus-NS risk differences in percentage points (pp) unless noted; the Fine-Gray row reports a subdistribution hazard ratio (sHR).

| Analysis | n | Estimate (pp) | 95% CI |
|---|---|---|---|
| Primary AIPW (PS-trimmed) | 38,320 | −0.91 | (−1.86, +0.14) |
| SA1: No PS trimming | 41,383 | −1.18 | (−2.60, −0.08) |
| SA2: Stricter baseline Cr ≤2.0 | 35,737 | +0.27 | (−1.01, +1.35) |
| SA3: Composite death-or-AKI | 38,320 | −4.15 | (−5.25, −2.94) |
| SA4: IPTW-only (no outcome model) | 38,320 | −0.64 | (−1.72, +0.57) |
| SA5: 48h creatinine window | 38,193 | +0.59 | (−0.30, +1.61) |
| SA6a: Baseline Cr ≤3.0 | 37,388 | −0.65 | (−1.74, +0.13) |
| SA7: Female subgroup | 16,350 | +0.35 | (−1.52, +1.74) |
| SA7: Male subgroup | 21,982 | −1.53 | (−3.08, −0.16) |
| SA8: CVICU | 8,927 | +0.92 | (−1.21, +3.48) |
| SA8: MICU | 7,599 | −5.49 | (−7.83, −2.85) |
| SA8: MICU/SICU | 6,560 | −1.86 | (−3.88, +0.11) |
| PS matching (1:1 NN, caliper=0.2·SD) | 12,982 (6,491 pairs) | −1.03 | (−2.44, +0.22) |
| SA10: Fine-Gray sHR (AKI, death competing) | 41,383 | 0.98 (sHR) | (0.93, 1.04) |

**Figure 3.** Treatment-effect estimates. (A) AIPW risk differences for the primary analysis and sensitivity analyses SA1 to SA4. (B) Subgroup analyses by sex (SA7) and ICU type (SA8).

![Figure 3](../analysis/results_no_los/figures/panels/panel_3_effects.png)

## Subgroups

The estimates differed by ICU type (Figure 3B). In the medical ICU, LR was associated with lower AKI risk, −5.49 pp (−7.83, −2.85). The cardiovascular ICU estimate was null and in the opposite direction (+0.92 pp, −1.21, +3.48), and the combined medical/surgical ICU estimate was −1.86 pp (−3.88, +0.11). By sex, the estimate was +0.35 pp (−1.52, +1.74) in women and −1.53 pp (−3.08, −0.16) in men.

## Competing risks

Through day 7 the cumulative-incidence functions for AKI were close between groups, and the competing event of death without AKI was also similar (Figure 4A). The Fine-Gray subdistribution hazard ratio for AKI with death as the competing event, estimated by an IPTW-weighted Cox model on the subdistribution risk set, was 0.98 (95% CI 0.93 to 1.04), indicating no difference in the subdistribution hazard of AKI.

## Unmeasured confounding

The primary risk ratio, derived from the standardized risks, was 0.960 (0.918 to 1.006). The E-value was 1.25 for the point estimate and 1.00 for the confidence-interval bound (Figure 4B). Because the interval already includes the null, no unmeasured confounding is needed for the data to be compatible with no effect.

**Figure 4.** Competing risks and unmeasured confounding. (A) Competing-risks cumulative-incidence functions (AKI and death without AKI) by fluid group. (B) E-value sensitivity curve for unmeasured confounding.

![Figure 4](../analysis/results_no_los/figures/panels/panel_4_competing.png)

**Figure 5.** Propensity-score overlap before and after 1:1 nearest-neighbor matching.

![Figure 5](../analysis/results_no_los/figures/fig_matching_ps.png)

**Figure 6.** Covariate balance before and after 1:1 PS matching.

![Figure 6](../analysis/results_no_los/figures/fig_matching_balance.png)

# DISCUSSION

Selecting Lactated Ringer's over normal saline as the first recorded ICU fluid was not associated with a clinically meaningful difference in seven-day, in-hospital, creatinine-defined incident AKI. The primary estimate of −0.91 pp had an interval that included zero. Estimates under alternative trimming, baseline-creatinine rules, estimators, PS matching and the Fine-Gray model lay between −1.18 and +0.59 pp. This contrast is narrower than the policy-level comparisons in SMART and PLUS. Our finding is consistent with the null result of PLUS, and for this decision and endpoint it does not reproduce the balanced-crystalloid advantage reported in SMART.[1,2]

Two findings generate hypotheses. The advantage of LR on the death-or-AKI composite came from mortality and should not be read as a kidney benefit, although it motivates a mortality-focused analysis. The ICU-type estimates differed, with a lower AKI risk under LR in the medical ICU (−5.49 pp) and no difference in the cardiovascular ICU. Any benefit of balanced fluids may therefore be concentrated in medical-ICU phenotypes such as sepsis or metabolic acidosis, and less present after cardiac surgery. The 48-hour window estimate (+0.59 pp) had an interval that included zero, which suggests that the choice of ascertainment window did not change the conclusion in this cohort.

Future work should test the medical-ICU finding in other critical-care cohorts and examine mortality as a separate outcome, since the composite result was driven by death.

The estimand is an observational analogue that depends on adequate control of measured confounding, positivity and a well-defined first-fluid contrast, and residual confounding by fluid dose and later care cannot be excluded. The analysis is single-center. Creatinine monitoring is unequal across patients, and the outcome is restricted to creatinine-defined, in-hospital AKI, so urine-output AKI is not captured. Baseline exclusion relied on a creatinine threshold as a proxy for prevalent AKI or advanced CKD, without fully time-stamped trajectories. The competing-risks analysis uses coarse event timing for AKI, so the shape of the cumulative-incidence curves is more reliable than their exact timing. The bootstrap resamples the trimmed cohort without repeating the trimming in each replicate, which may slightly understate uncertainty.

# CONCLUSION

For the bedside decision of which crystalloid to give first in the ICU, LR and NS gave similar seven-day creatinine-defined AKI risk overall, and the result held across the prespecified sensitivity analyses. Heterogeneity by ICU type is the most promising direction for prospective study.

**Acknowledgements:** [To be completed by the authors.]

**Author Contributions:** Contributions are reported following the CRediT taxonomy. Ahmed Soliman contributed to conceptualization; methodology (target-trial specification, estimand, confounder and DAG design); software (extraction-to-figure pipeline, AIPW/IPTW, PS matching, competing-risks and E-value analyses); formal analysis; data curation; visualization; writing (original draft); and writing (review and editing). Daling Shi contributed to methodology (sensitivity-analysis and competing-risks design); validation (independent review of estimation and results); formal analysis (interpretation of subgroup and competing-risks findings); and writing (review and editing). Both authors reviewed and approved the final manuscript and take responsibility for its content.

**AI use:** [To be completed by the authors.]

**Supplementary Material:** Not applicable.

**Funding:** This work was conducted as coursework for GMS 7858 (Causal Artificial Intelligence for Health Research), University of Florida. No external funding was received.

**Conflicts of Interest:** The authors declare no competing interests.

**Ethical Approval and Informed Consent to Participate:** [To be completed by the authors.]

**Data Availability:** MIMIC-IV v3.1 is available to credentialed users through PhysioNet under its data use agreement, and the authors cannot redistribute the raw data. The analysis code, derived cohort-construction logic and all figure- and table-generation scripts are archived in the project repository with a fixed random seed (42), so every reported estimate can be reproduced from the source tables.

# REFERENCES

1. Semler MW, Self WH, Wanderer JP, et al. Balanced Crystalloids versus Saline in Critically Ill Adults. *N Engl J Med.* 2018;378(9):829–839. doi:10.1056/NEJMoa1711584
2. Finfer S, Micallef S, Hammond N, et al. Balanced Multielectrolyte Solution versus Saline in Critically Ill Adults. *N Engl J Med.* 2022;386(9):815–826. doi:10.1056/NEJMoa2114464
3. Johnson AEW, Bulgarelli L, Shen L, et al. MIMIC-IV, a freely accessible electronic health record dataset. *Sci Data.* 2023;10(1):1. doi:10.1038/s41597-022-01899-x
4. Hernán MA, Robins JM. Using Big Data to Emulate a Target Trial When a Randomized Trial Is Not Available. *Am J Epidemiol.* 2016;183(8):758–764. doi:10.1093/aje/kwv254
5. Kidney Disease: Improving Global Outcomes (KDIGO) Acute Kidney Injury Work Group. KDIGO Clinical Practice Guideline for Acute Kidney Injury. *Kidney Int Suppl.* 2012;2(1):1–138.
6. Bang H, Robins JM. Doubly robust estimation in missing data and causal inference models. *Biometrics.* 2005;61(4):962–973. doi:10.1111/j.1541-0420.2005.00377.x
7. VanderWeele TJ, Ding P. Sensitivity Analysis in Observational Research: Introducing the E-Value. *Ann Intern Med.* 2017;167(4):268–274. doi:10.7326/M16-2607
