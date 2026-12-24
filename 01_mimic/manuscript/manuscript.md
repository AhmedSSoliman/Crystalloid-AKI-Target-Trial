**Initial ICU fluid choice (Lactated Ringer's vs normal saline) and seven-day incident acute kidney injury in MIMIC-IV: a target-trial emulation**

**Authors:** Ahmed Soliman^1^, Daling Shi^1^

^1^ University of Florida, Gainesville, FL.

**\*** Correspondence: [corresponding author, address, telephone and email to be added].

**Keywords:** acute kidney injury; critical care; lactated Ringer's; normal saline; target-trial emulation; causal inference

# ABSTRACT

**Background:** Lactated Ringer's (LR) and 0.9% sodium chloride (normal saline, NS) are the two most common resuscitation crystalloids in intensive care. Trials of balanced-solution policies (SMART, PLUS) reported conflicting kidney outcomes and do not isolate the choice of the first ICU fluid under subsequent usual care.

**Methods:** Among adults in their first ICU stay whose first standalone LR or NS began within 24 hours of admission, time zero was the start of that fluid and assignment followed it. The outcome was in-hospital, creatinine-defined incident AKI (KDIGO stage ≥1) within seven days. The LR-minus-NS risk difference was estimated by augmented inverse-probability weighting (AIPW) after propensity-score trimming to [0.05, 0.95], with 200-replicate bootstrap 95% confidence intervals (CIs).

**Results:** Of 41,383 eligible stays, 38,342 remained after trimming. The adjusted risk difference was −1.57 percentage points (pp) (95% CI −2.71 to −0.66). It was −0.03 pp (−1.60 to +1.46) with 1:1 matching and +0.10 pp with a 48-hour window, and the Fine-Gray subdistribution hazard ratio was 0.97 (0.91 to 1.03). With index-stay comorbidity codes the estimate was −0.91 pp (−1.95 to +0.18). A death-or-AKI composite favored LR (−3.71 pp), and the medical ICU showed a larger reduction (−5.17 pp). The E-value was 1.35 (CI limit 1.20).

**Conclusions:** LR as the first ICU fluid was associated with slightly lower seven-day creatinine-defined AKI risk in the primary analysis. The association depended on how comorbidities were measured and was absent after matching, so it is not firm evidence of a kidney benefit.

# INTRODUCTION

Intravenous crystalloids are among the most frequently given treatments in critical care, and the choice between balanced solutions such as Lactated Ringer's and 0.9% saline has been debated for a decade. In critically ill adults, the SMART trial reported fewer major adverse kidney events at 30 days with balanced crystalloids than with saline. The larger PLUS trial found no evidence that Plasma-Lyte 148 lowered death or AKI relative to saline.[1,2] Because both trials compare treatment policies and products over an entire ICU course, neither estimates the effect of the narrower decision a clinician makes at the bedside, which is the fluid to give first under subsequent usual care.

In routine data that decision is heavily confounded, since ICU type, underlying illness, kidney function, hemodynamic state and fluids received before ICU entry can each influence both the initial fluid and the later risk of AKI. An explicit target-trial specification keeps post-treatment information out of the baseline covariates and aligns follow-up with the moment of the decision.[4]

This study aims to evaluate the effect of initial LR versus initial NS on seven-day, in-hospital, creatinine-defined incident AKI by emulating a target trial in MIMIC-IV.[3] The estimand is defined at the decision level, with explicit eligibility, treatment assignment, time zero and estimand. We estimate the marginal LR-minus-NS risk difference with augmented inverse-probability weighting (AIPW), which remains consistent if either the propensity-score or the outcome model is correctly specified, and report it on the absolute (percentage-point) scale with bootstrap confidence intervals. A prespecified set of further analyses covers trimming, baseline-creatinine rules, estimator choice, 1:1 PS matching as an independent design, a death-or-AKI composite, a 48-hour ascertainment window and sex and ICU-type subgroups. Competing risks are described with unadjusted cumulative-incidence functions and an IPTW-weighted Fine-Gray subdistribution hazard ratio with death as the competing event, and sensitivity to unmeasured confounding is quantified with an E-value. The full pipeline from extraction to figures is scripted, seed-fixed and archived, so every reported number can be traced to code.

# METHODS

## Data source

MIMIC-IV v3.1 is a de-identified electronic health record dataset that combines ICU treatment and hospital-wide laboratory records.[3] All extraction was performed directly from the raw source tables (`labevents`, `diagnoses_icd`, `inputevents`, `icu/chartevents`, `patients`, `admissions`, `icustays`).

## Target trial, exposure and time zero

Eligible patients were adults (≥18 years) in their first ICU stay whose first qualifying standalone LR or NS administration began within 24 hours of ICU admission. Time zero was the recorded start of that administration. Assignment followed the initial fluid and did not change with later switching, which makes the analysis an intention-to-treat analogue for the first-fluid decision. Standalone fluids were separated from drug carriers and flushes by item label and administration fields. Completed infusion volume is known only after time zero and did not determine eligibility.

## Renal eligibility and outcome

A pretreatment reference creatinine was defined from measurements before time zero. Patients with a baseline creatinine above 4.0 mg/dL were excluded as a conservative proxy for prevalent AKI or advanced CKD, and this threshold was varied in sensitivity analyses. The outcome was in-hospital, creatinine-defined incident AKI (KDIGO stage ≥1). It required a serum creatinine rise of ≥0.3 mg/dL within 48 hours or ≥1.5 times the pretreatment reference within seven days, observed after time zero and before discharge or day seven.[5] A missing follow-up creatinine was never counted as no AKI, and urine-output criteria were not inferred.

## Confounders

A prespecified causal diagram (Figure 1A) guided the adjustment set of 38 covariates. These were sex, age and recorded race (White, Black); a log baseline creatinine and a CKD proxy (baseline creatinine above 1.5 mg/dL); hours from ICU admission to the first fluid; first care unit (16 indicators); seven comorbidities and an indicator of any prior admission; vasopressor use before time zero; illness-severity proxies from the 24 hours before time zero (minimum total GCS, maximum heart rate, minimum SpO₂); the pretreatment creatinine trajectory (slope and number of prior values); and the recorded calendar year, which MIMIC-IV shifts for de-identification. Comorbidities (CKD, liver disease, heart failure, sepsis, cancer, diabetes, electrolyte disorder) were taken from diagnosis codes of hospital admissions that ended before time zero, and an indicator recorded whether the patient had any such admission. Total GCS was the sum of eye, verbal and motor scores charted together, with the verbal score of intubated patients used as charted (1). Post-treatment quantities, namely completed first-fluid volume, total ICU length of stay and hospital mortality, were excluded from baseline adjustment. Race was treated as a recorded social and administrative variable, with no biological interpretation.

## Estimation

The primary estimator was AIPW, which combines a logistic propensity-score model and a logistic outcome model to estimate the marginal LR-minus-NS risk difference.[6] Propensity scores were trimmed to [0.05, 0.95] to enforce positivity (Crump restriction), which defines the primary target population, and the PS model was refit on the trimmed cohort. Covariate balance was assessed by standardized mean difference (SMD) before and after stabilized IPTW, with a target of |SMD| < 0.1, and the effective sample size and weight tails were reported. The 95% CIs were percentile bootstrap intervals from 200 replicates, each of which resampled stays from the trimmed cohort and refit the PS and outcome models.

## Secondary and sensitivity analyses

PS matching served as a secondary design, using 1:1 nearest-neighbor matching without replacement with a caliper of 0.2 × SD(logit PS). The sensitivity analyses were SA1, no PS trimming (full-cohort target); SA2, a stricter baseline rule (creatinine ≤2.0 mg/dL); SA3, a composite of AKI or death within seven days; SA4, IPTW only (no outcome model); SA5, a 48-hour creatinine window (KDIGO absolute criterion); SA6a, baseline creatinine ≤3.0 mg/dL; SA7, sex subgroups (female, male); and SA8, ICU-type subgroups (CVICU, MICU, MICU/SICU). The primary analysis and SA1 to SA4 used all 38 covariates. SA5 to SA8, PS matching and the Fine-Gray model used 35, with minimum arterial mean blood pressure in place of minimum SpO₂, the creatinine trajectory and admission year.

An earlier version of this analysis took comorbidities from discharge codes of the index stay, which can record conditions that arose after the first fluid, and used the GCS eye-opening score alone. The definitions above replaced them, and the choice of primary analysis was fixed before the new estimates were seen. The primary model was then refit under six alternative definitions of comorbidity, GCS and calendar year (Table 3). These comparisons were not prespecified.

For competing risks we estimated unadjusted cumulative-incidence functions by group with death without AKI as the competing event, and a Fine-Gray subdistribution hazard ratio (sHR) for AKI. AKI onset times were not available, so AKI was placed at day 2 when the 48-hour creatinine met the criteria and at day 4 otherwise. The E-value was computed for the primary risk ratio and its CI bound. It gives the minimum strength of association, on the risk-ratio scale, that an unmeasured confounder would need with both treatment and outcome to explain away the result.[7]

Analyses were performed in Python, using scikit-learn for the PS and outcome models, lifelines for the Fine-Gray model and joblib for bootstrap parallelization. Code and figures are archived in the project repository, and the random seed was fixed at 42.

# RESULTS

## Cohort

There were 44,767 extracted ICU stays with LR or NS in the first 24 hours (14,916 LR; 29,851 NS). Of these, 41,383 had both a baseline and a follow-up creatinine and a baseline creatinine ≤4.0 mg/dL (LR 14,309; NS 27,074). PS trimming removed 3,041 stays and left 38,342 in the primary analytic cohort (Figure 1B). The propensity-score model had an AUC of 0.835 in the eligible cohort and 0.823 after trimming, and trimming removed regions of poor overlap at the tails (Figure 2A). After stabilized IPTW all 38 covariates reached |SMD| < 0.1 (Figure 2B). Table 1 shows baseline characteristics by group. A prior admission was on record for 28.6% of the LR group and 33.9% of the NS group, and total GCS was available for 72.4% of eligible stays. Unadjusted seven-day AKI occurred in 26.5% of the LR group and 20.1% of the NS group.

**Table 1.** Baseline characteristics by initial ICU fluid group (eligible cohort, n=41,383, before trimming and IPTW).

![Table 1](../analysis/results_pre_t0/figures/table_1_baseline.png)

**Figure 1.** Study design. (A) Prespecified causal directed acyclic graph (DAG) identifying the measured confounders adjusted for and the post-treatment mediators excluded. (B) Cohort flow diagram with sequential exclusions from extraction to the primary analytic cohort.

![Figure 1](../analysis/results_pre_t0/figures/panels/panel_1_design.png)

**Figure 2.** Positivity and covariate balance. (A) Propensity-score distributions by fluid group in the full and PS-trimmed cohorts. (B) Covariate-balance love plot of standardized mean differences before and after stabilized IPTW.

![Figure 2](../analysis/results_pre_t0/figures/panels/panel_2_balance.png)

## Primary estimand

The adjusted seven-day LR-minus-NS risk difference in incident AKI was −1.57 percentage points (95% CI −2.71 to −0.66), with standardized seven-day risks of 21.6% (LR) and 23.1% (NS).

## Sensitivity and secondary analyses

Table 2 and Figure 3A give the sensitivity analyses. The estimate was −1.27 pp (−2.53, −0.22) without PS trimming and −1.26 pp (−2.24, −0.28) with IPTW only. Restricting baseline creatinine gave −1.35 pp (−2.62, −0.13) at ≤2.0 and −1.26 pp (−2.43, −0.10) at ≤3.0. Two analyses showed no difference. PS matching on 6,505 pairs gave −0.03 pp (−1.60, +1.46) (Figures 5 and 6), and the 48-hour window gave +0.10 pp (−0.88, +0.91).

The composite of AKI or death within seven days favored LR at −3.71 pp (−4.71, −2.72). This difference is more than twice that for AKI alone, which indicates a large contribution from mortality.

**Table 2.** Full results summary. All analyses use 200-replicate bootstrap 95% confidence intervals. Estimates are LR-minus-NS risk differences in percentage points (pp) unless noted; the Fine-Gray row reports a subdistribution hazard ratio (sHR).

| Analysis | n | Estimate (pp) | 95% CI |
|---|---|---|---|
| Primary AIPW (PS-trimmed) | 38,342 | −1.57 | (−2.71, −0.66) |
| SA1: No PS trimming | 41,383 | −1.27 | (−2.53, −0.22) |
| SA2: Stricter baseline Cr ≤2.0 | 35,277 | −1.35 | (−2.62, −0.13) |
| SA3: Composite death-or-AKI | 38,342 | −3.71 | (−4.71, −2.72) |
| SA4: IPTW-only (no outcome model) | 38,342 | −1.26 | (−2.24, −0.28) |
| SA5: 48h creatinine window | 38,231 | +0.10 | (−0.88, +0.91) |
| SA6a: Baseline Cr ≤3.0 | 37,463 | −1.26 | (−2.43, −0.10) |
| SA7: Female subgroup | 16,378 | −0.25 | (−1.83, +1.15) |
| SA7: Male subgroup | 22,029 | −2.18 | (−3.52, −0.77) |
| SA8: CVICU | 8,930 | −0.31 | (−2.66, +2.15) |
| SA8: MICU | 7,611 | −5.17 | (−7.71, −2.61) |
| SA8: MICU/SICU | 6,557 | −2.11 | (−4.11, −0.02) |
| PS matching (1:1 NN, caliper=0.2·SD) | 13,010 (6,505 pairs) | −0.03 | (−1.60, +1.46) |
| SA10: Fine-Gray sHR (AKI, death competing) | 41,383 | 0.97 (sHR) | (0.91, 1.03) |

**Table 3.** Primary AIPW estimate under alternative confounder definitions, with 200-replicate bootstrap 95% confidence intervals.

| Confounder definition | Covariates | n | Estimate (pp) | 95% CI |
|---|---|---|---|---|
| Primary: prior-admission comorbidities, total GCS | 38 | 38,342 | −1.57 | (−2.71, −0.66) |
| Index-stay comorbidities, GCS eye-opening score | 37 | 38,320 | −0.91 | (−1.95, +0.18) |
| Index-stay comorbidities, total GCS | 37 | 38,331 | −0.96 | (−2.01, +0.05) |
| Prior-admission comorbidities, GCS eye-opening score | 38 | 38,325 | −1.40 | (−2.52, −0.43) |
| No comorbidity codes, total GCS | 30 | 38,475 | −1.48 | (−2.65, −0.55) |
| Primary, intubated patients scored 15 | 38 | 38,379 | −1.12 | (−2.17, −0.13) |
| Primary, approximate calendar year | 38 | 37,679 | −1.72 | (−2.81, −0.67) |

The comorbidity definition had the largest influence (Table 3). With index-stay codes the estimate was −0.91 pp (−1.95, +0.18) with the eye-opening score and −0.96 pp (−2.01, +0.05) with total GCS. Omitting comorbidity codes altogether gave −1.48 pp (−2.65, −0.55), close to the primary estimate. Prior admissions captured 32% of the CKD, 25% of the heart failure and 4% of the sepsis coded during the index stay. Scoring intubated patients as 15 gave −1.12 pp (−2.17, −0.13).

**Figure 3.** Treatment-effect estimates. (A) AIPW risk differences for the primary analysis and sensitivity analyses SA1 to SA4. (B) Subgroup analyses by sex (SA7) and ICU type (SA8).

![Figure 3](../analysis/results_pre_t0/figures/panels/panel_3_effects.png)

## Subgroups

The estimates differed by ICU type (Figure 3B). In the medical ICU, LR was associated with lower AKI risk, −5.17 pp (−7.71, −2.61). The combined medical/surgical ICU estimate was −2.11 pp (−4.11, −0.02), and the cardiovascular ICU showed no difference (−0.31 pp, −2.66, +2.15). By sex, the estimate was −0.25 pp (−1.83, +1.15) in women and −2.18 pp (−3.52, −0.77) in men.

## Competing risks

The unadjusted cumulative incidence of AKI at day 7 was 26.5% with LR and 20.1% with NS, and that of death without AKI was 1.4% with LR and 4.3% with NS (Figure 4A). These curves are not adjusted for confounding. The Fine-Gray subdistribution hazard ratio for AKI, with death as the competing event, was estimated by an IPTW-weighted Cox model on the subdistribution risk set. It was 0.97 (95% CI 0.91 to 1.03), indicating no difference in the subdistribution hazard of AKI.

## Unmeasured confounding

The primary risk ratio, derived from the standardized risks, was 0.932 (0.883 to 0.972). The E-value was 1.35 for the point estimate and 1.20 for the confidence-interval bound (Figure 4B). An unmeasured confounder associated with both fluid choice and AKI by a risk ratio of 1.20 could therefore move the interval to include the null.

**Figure 4.** Competing risks and unmeasured confounding. (A) Unadjusted cumulative-incidence functions (AKI and death without AKI) by fluid group in the eligible cohort; AKI is placed at nominal times (day 2 or day 4). (B) E-value sensitivity curve for unmeasured confounding.

![Figure 4](../analysis/results_pre_t0/figures/panels/panel_4_competing.png)

**Figure 5.** Propensity-score overlap before and after 1:1 nearest-neighbor matching.

![Figure 5](../analysis/results_pre_t0/figures/fig_matching_ps.png)

**Figure 6.** Covariate balance before and after 1:1 PS matching.

![Figure 6](../analysis/results_pre_t0/figures/fig_matching_balance.png)

# DISCUSSION

Selecting Lactated Ringer's over normal saline as the first recorded ICU fluid was associated with a seven-day, in-hospital, creatinine-defined AKI risk 1.57 pp lower in the primary analysis. The association was similar without trimming, with IPTW only and under stricter baseline-creatinine rules. It was absent after 1:1 matching and with a 48-hour window, and the Fine-Gray interval included the null.

The estimate also depended on how comorbidities were measured. Codes from the index stay gave −0.91 pp with an interval that included zero, while prior-admission codes gave nearly the same result as omitting comorbidities. Each source has a known weakness. Index-stay codes can include conditions that arose after the first fluid, and adjusting for those can bias the estimate. Prior admissions precede treatment but were on record for only 32% of eligible patients and missed most of the conditions coded in the index stay. Those conditions were more common in the NS group, apart from diabetes, so incomplete adjustment would tend to favor LR. An E-value limit of 1.20 is within the range such confounding could produce. We therefore regard the primary association as sensitive to confounder measurement and do not interpret it as evidence that LR protects the kidney.

This contrast is narrower than the policy-level comparisons in SMART and PLUS. The direction of the primary estimate agrees with SMART, and the matched, 48-hour and Fine-Gray results are closer to the null finding of PLUS.[1,2]

The advantage of LR on the death-or-AKI composite was driven largely by mortality and should not be read as a kidney benefit, although it motivates a mortality-focused analysis. The ICU-type estimates also differed, with a lower AKI risk under LR in the medical ICU (−5.17 pp) and no difference in the cardiovascular ICU. Any benefit of balanced fluids may therefore be concentrated in medical-ICU phenotypes such as sepsis or metabolic acidosis, and less present after cardiac surgery. Both findings are hypothesis-generating, and incomplete comorbidity adjustment may matter most in the medical ICU.

Future work should repeat this analysis with problem lists or time-stamped diagnoses that establish which conditions preceded the first fluid. The medical-ICU finding also needs testing in other critical-care cohorts, with mortality examined as a separate outcome.

The estimand is an observational analogue that depends on adequate control of measured confounding, positivity and a well-defined first-fluid contrast, and residual confounding by comorbidity, fluid dose and later care cannot be excluded. The analysis is single-center. Total GCS was missing for 27.6% of eligible stays and was imputed at the median, and it is affected by sedation and intubation. Creatinine monitoring is unequal across patients, and the outcome is restricted to creatinine-defined, in-hospital AKI, so urine-output AKI is not captured. Baseline exclusion relied on a creatinine threshold as a proxy for prevalent AKI or advanced CKD, without fully time-stamped trajectories. The competing-risks analysis uses coarse event timing for AKI, so the shape of the cumulative-incidence curves is more reliable than their exact timing. The bootstrap resamples the trimmed cohort without repeating the trimming in each replicate, which may slightly understate uncertainty.

# CONCLUSION

For the bedside decision of which crystalloid to give first in the ICU, LR was associated with a small reduction in seven-day creatinine-defined AKI risk that did not persist after matching and that varied with the source of comorbidity data. The evidence does not establish a kidney benefit of choosing LR first. Heterogeneity by ICU type merits prospective study.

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
