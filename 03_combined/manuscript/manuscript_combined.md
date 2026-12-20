---
geometry: margin=1in
papersize: letter
fontsize: 11pt
mainfont: "Arial"
linestretch: 2.0
---

# Lactated Ringer's Versus Normal Saline as the Initial Crystalloid and Acute Kidney Injury: A Multi-Cohort Target-Trial Emulation in Critical Care and Perioperative Surgery

**Authors:** Ahmed Soliman · Daling Shi  
**Affiliation:** University of Florida, Gainesville, FL  
**Date:** December 2026

---

## Abstract

**Background.** Whether selecting Lactated Ringer's (LR) rather than 0.9% normal saline (NS) as the first intravenous crystalloid prevents acute kidney injury (AKI) remains unresolved. Randomized trials of balanced-solution policies have reported conflicting results and do not isolate the effect of the initial choice.

**Methods.** We conducted parallel target-trial emulations in two cohorts: MIMIC-IV (critical care, 41,383 eligible ICU stays) and IDEALIST (perioperative surgery, 144,021 eligible surgeries in 104,082 patients). Time zero was the start of the first qualifying crystalloid (MIMIC) or surgery start (IDEALIST); exposure was the first standalone LR or NS. The outcome was KDIGO creatinine-defined incident AKI within seven days. The estimand was the LR-minus-NS risk difference (RD), estimated by augmented inverse-probability weighting (AIPW) after propensity-score (PS) trimming to [0.05, 0.95], with bootstrap confidence intervals (patient-cluster bootstrap in IDEALIST). Prespecified sensitivity, subgroup, matching, competing-risks and E-value analyses accompanied each primary estimate. The critical-care analysis was repeated in the multicenter eICU Collaborative Research Database (90 hospitals) with hospital indicators and a hospital-cluster bootstrap.

**Results.** In MIMIC-IV (n=38,320 after trimming), the adjusted RD was −0.91 percentage points (pp) (95% CI −1.86 to +0.14). In IDEALIST (n=122,900 after trimming), the adjusted RD was +0.50 pp (95% CI +0.05 to +0.88), a small difference that did not favor LR. In eICU (n=9,660 after trimming), the adjusted RD was +2.11 pp (95% CI −1.66 to +5.80). Fine-Gray subdistribution hazard ratios were 0.98 (0.93 to 1.04) in MIMIC-IV, 1.045 (0.996 to 1.096) in IDEALIST and 0.94 (0.80 to 1.11) in eICU. Sensitivity analyses gave estimates between −1.2 and +0.8 pp for AKI in every cohort; none showed a clinically meaningful benefit of LR. Two IDEALIST subgroups (elective surgery and women) showed higher AKI risk with LR and are treated as exploratory.

**Conclusions.** Across three cohorts covering critical care and perioperative surgery, choosing LR rather than NS as the first crystalloid did not meaningfully lower seven-day AKI risk. All primary estimates lay within about 1 pp of zero in the two large cohorts. These results do not support initial crystalloid choice as a lever for AKI prevention.

---

## 1. Introduction

### 1.1 Background

Acute kidney injury (AKI) is among the most common and consequential complications of critical illness and surgery.[1,2] Crystalloid resuscitation is a near-universal inpatient intervention, and the choice between Lactated Ringer's (LR) and 0.9% normal saline (NS) has drawn attention because the supraphysiologic chloride content of NS may cause hyperchloremic acidosis and renal vasoconstriction.[3]

Large pragmatic randomized trials have compared balanced crystalloid policies with saline. SMART reported fewer major adverse kidney events with balanced solutions among critically ill adults,[9] SALT-ED reported a similar finding in non-critically ill emergency department patients,[4] and PLUS found no difference in 90-day mortality.[5] These trials randomized a fluid policy that applied to all subsequent fluid, so they do not isolate the effect of the first crystalloid chosen, the point at which clinicians most often make an explicit choice.

### 1.2 Rationale

A target-trial emulation of the initial-choice decision addresses this question directly. By defining time zero at the first qualifying crystalloid and assigning exposure by that fluid regardless of later changes, we emulate a trial that randomizes at the clinically relevant decision point.[6] Applying the same framework to a critical-care cohort, a perioperative cohort and a multicenter critical-care cohort tests whether any effect is consistent across settings.

### 1.3 Contributions of This Work

1. Parallel target-trial emulations of initial crystalloid choice in critical care (MIMIC-IV) and perioperative surgery (IDEALIST), using the same estimand, trimming rule and AIPW estimator.
2. An external multicenter replication of the critical-care analysis in eICU (90 US hospitals) with hospital-level adjustment and a hospital-cluster bootstrap.
3. A prespecified set of sensitivity, subgroup, PS-matching, Fine-Gray and E-value analyses in each cohort.
4. A direct statistical comparison of the cohort-specific estimates.

---

## 2. Methods

### 2.1 Data Sources

**MIMIC-IV** is a freely accessible critical-care database from Beth Israel Deaconess Medical Center covering ICU admissions from 2008 to 2019.[7] We used structured fluid, laboratory, diagnosis and outcome tables.

**IDEALIST** is a University of Florida Health perioperative database linking operating-room case records, medication administration, laboratory values and clinical outcomes for surgical encounters between 2012 and 2024. AKI outcomes come from the validated outcome pipeline (`aki_surgery_7d_without_race_correction`) and were linked to each surgery by its case number.

**eICU Collaborative Research Database (v2.0)** contains 200,859 ICU stays from 208 US hospitals admitted in 2014 and 2015.[16] We used it as an external, multicenter replication of the critical-care emulation. Fluid exposure came from the intake/output and infusion tables; each free-text fluid label was classified by hand, and antibiotic piggybacks, drug carriers, potassium-added and other mixed fluids were excluded. Because first-fluid choice in eICU is driven mainly by hospital, hospital indicators (hospitals with at least 100 eligible stays) were added to the propensity and outcome models, all covariates were restricted to values measured at or before time zero, and confidence intervals came from a 200-replicate bootstrap that resamples hospitals. Fine-Gray analysis used the timestamp of the first creatinine meeting KDIGO criteria.

### 2.2 Target Trial Specification

We followed the target-trial emulation framework of Hernán and Robins.[6] The emulated trial would randomize eligible patients to receive either LR or NS as the first standalone crystalloid, with later fluid management proceeding as usual.

**Eligibility, MIMIC-IV:** Adults in their first ICU stay (one stay per patient) who received a qualifying standalone LR or NS, with a measured baseline creatinine of 4.0 mg/dL or less and a follow-up creatinine available.

**Eligibility, IDEALIST:** Adult surgeries with at least one standalone LR or NS administered within the operative window (surgery start minus 2 hours to surgery stop plus 1 hour), with a baseline creatinine of 4.0 mg/dL or less and a 7-day AKI outcome available. Patients could contribute more than one surgery; analyses accounted for this by resampling patients.

**Time zero:** Start of the first qualifying crystalloid (MIMIC-IV) or surgery start (IDEALIST).

**Exposure:** Identity of the first qualifying crystalloid (LR or NS). Fluids were classified using `iv_class` in MIMIC-IV and `med_order_display_name` text patterns in IDEALIST, where `iv_class` mislabels LR as saline.

**Outcome:** Incident AKI within seven days of time zero, defined by KDIGO stage 1 or higher creatinine criteria: a rise of at least 0.3 mg/dL within 48 hours, or at least 1.5 times the pretreatment reference within 7 days.[10]

**Causal contrast:** LR-minus-NS risk difference under the assigned first fluid, regardless of later switching.

### 2.3 Confounder Adjustment

All covariates were measured before time zero. Variables measured after time zero, including total ICU length of stay, were excluded.

**MIMIC-IV (37 covariates):** sex, age, race (White, Black), log baseline creatinine, a CKD proxy (baseline creatinine above 1.5 mg/dL), hours from ICU admission to the first crystalloid, first care unit (16 indicators), CKD, liver disease, heart failure, sepsis, cancer, diabetes, electrolyte disorder, pretreatment vasopressor use, minimum Glasgow Coma Scale, maximum heart rate, minimum SpO2, pretreatment creatinine slope and number of pretreatment creatinine measurements, and admission year.

**IDEALIST (43 numeric and 11 categorical covariates, 148 model columns):** age, BMI (values outside 10 to 100 set to missing), baseline creatinine and eGFR, creatinine summaries for the 7 days and the 8 to 365 days before surgery, 16 comorbidity indicators, nephrotoxic medication exposure (NSAIDs, aminoglycosides, vancomycin, vasopressors or inotropes), admission year and month, time to surgery, days since and indicator of a prior surgery within 7 days, night admission, preoperative albumin, lactate, white cell count, platelets and hemoglobin, sex, race, ethnicity, smoking status, CKD, emergent status, surgery type, site, specialty and payer. Numeric covariates with more than 1% missing values received a missingness indicator after median imputation, and categorical levels with fewer than 200 surgeries were pooled.

### 2.4 Estimation

PS models were logistic regressions with an L2 penalty (C=1.0) on standardized covariates. PS values were trimmed to [0.05, 0.95], and the PS model was refit on the trimmed cohort. This removed 3,063 of 41,383 MIMIC-IV stays (7.4%) and 21,121 of 144,021 IDEALIST surgeries (14.7%).

The primary estimand was the average treatment effect risk difference in the trimmed population, estimated by AIPW. The outcome model was a logistic regression of AKI on treatment and covariates, used to predict each patient's risk under LR and under NS. The AIPW estimate combined these predictions with inverse-probability-weighted residuals, mu1 + A(Y − mu1)/e minus mu0 + (1 − A)(Y − mu0)/(1 − e), where e is the PS.

Confidence intervals were 95% percentile intervals from 200 bootstrap replicates. In IDEALIST, each replicate resampled patients (with all their surgeries) and reran the full pipeline: PS fit, trimming, refit and AIPW. In MIMIC-IV, where each patient contributes one stay, each replicate resampled stays from the trimmed cohort and refit both models.

### 2.5 Sensitivity and Subgroup Analyses

| Label | Description |
|---|---|
| SA1 | No PS trimming (full eligible cohort) |
| SA2 | Stricter baseline creatinine (2.0 mg/dL or less) |
| SA3 | Composite outcome: death or AKI within 7 days |
| SA4 | IPTW-only estimator (no outcome model), with its own bootstrap |
| SA5 | Shorter AKI window (48 hours in MIMIC-IV; 3 days in IDEALIST) |
| SA6a | Baseline creatinine 3.0 mg/dL or less |
| SA7 | Subgroups by sex |
| SA8 | Subgroups by ICU type (MIMIC-IV) or surgical service (IDEALIST) |
| SA9 | Elective versus non-elective surgery (IDEALIST) |
| SA11, SA12 | Excluding end-stage renal disease; first surgery per patient (IDEALIST) |
| PS matching | 1:1 nearest-neighbor matching, caliper 0.2 SD of the logit PS |
| Fine-Gray | Subdistribution hazard for AKI with death as the competing event[13] |
| E-value | VanderWeele and Ding[8] |

Differences between cohorts were tested with a normal approximation, using standard errors derived from each cohort's bootstrap interval.

---

## 3. Results

### 3.1 Cohort Characteristics

**Table 1** summarizes both cohorts.

| Characteristic | MIMIC-IV (Critical Care) | IDEALIST (Perioperative) |
|---|---|---|
| Eligible | 41,383 stays | 144,021 surgeries (104,082 patients) |
| PS-trimmed analytic cohort | 38,320 | 122,900 |
| LR first, n (%) | 14,309 (34.6%) | 89,055 (61.8%) |
| NS first, n (%) | 27,074 (65.4%) | 54,966 (38.2%) |
| Unadjusted AKI, LR | 26.6% | 9.6% |
| Unadjusted AKI, NS | 20.1% | 12.1% |
| PS model AUC | 0.837 | 0.863 |
| Covariates with \|SMD\| < 0.1 after weighting | 37/37 | 148/148 |
| Adjusted AKI RD, pp (95% CI) | −0.91 (−1.86, +0.14) | +0.50 (+0.05, +0.88) |
| E-value (CI limit) | 1.25 (1.00) | 1.26 (1.07) |
| Fine-Gray sHR (95% CI) | 0.98 (0.93, 1.04) | 1.045 (0.996, 1.096) |

Unadjusted AKI rates differed between arms in opposite directions in the two cohorts, reflecting strong confounding by indication. After weighting, every covariate had an absolute standardized mean difference below 0.1 in both cohorts.

### 3.2 Primary Results

**MIMIC-IV (critical care).** The AIPW-adjusted seven-day AKI risk was 21.8% with LR and 22.7% with NS, an RD of −0.91 pp (95% CI −1.86 to +0.14). The interval includes zero.

**IDEALIST (perioperative surgery).** The adjusted AKI risk was 11.9% with LR and 11.4% with NS, an RD of +0.50 pp (95% CI +0.05 to +0.88), corresponding to a risk ratio of 1.04 (1.00 to 1.08). LR was not associated with lower AKI risk.

**Figure 4** shows the two primary estimates side by side.

### 3.3 Sensitivity Analyses

**Table 2.** Sensitivity analyses, risk difference in pp (95% CI).

| Analysis | MIMIC-IV | IDEALIST |
|---|---|---|
| Primary AIPW | −0.91 (−1.86, +0.14) | +0.50 (+0.05, +0.88) |
| SA1: No PS trimming | −1.18 (−2.60, −0.08) | −0.51 (−1.39, +0.26) |
| SA2: Baseline Cr 2.0 or less | +0.27 (−1.01, +1.35) | +0.56 (+0.07, +1.01) |
| SA3: Death or AKI | −4.15 (−5.25, −2.94) | +0.04 (−0.47, +0.49) |
| SA4: IPTW only | −0.64 (−1.72, +0.57) | +0.52 (+0.00, +1.00) |
| SA5: Shorter AKI window | +0.59 (−0.30, +1.61) | +0.37 (−0.09, +0.75) |
| SA6a: Baseline Cr 3.0 or less | −0.65 (−1.74, +0.13) | +0.51 (+0.09, +0.96) |
| PS matching | −1.03 (−2.44, +0.22); 6,491 pairs | +0.37 (−0.31, +1.02); 22,186 pairs |
| Fine-Gray sHR | 0.98 (0.93, 1.04) | 1.045 (0.996, 1.096) |
| SA11: ESRD excluded | | +0.54 (+0.08, +1.02) |
| SA12: First surgery per patient | | +0.93 (+0.34, +1.45) |

For AKI alone, every MIMIC-IV estimate lay between −1.2 and +0.6 pp and every IDEALIST estimate between −0.5 and +0.9 pp. In MIMIC-IV, the composite of death or AKI was lower with LR (−4.15 pp), driven by the mortality component rather than AKI. In IDEALIST, the composite showed no difference. **Figure 5** shows the shared analyses for both cohorts.

### 3.4 Subgroup Analyses

**MIMIC-IV, ICU type and sex:**

| Subgroup | n | RD, pp (95% CI) |
|---|---|---|
| MICU | 7,599 | −5.49 (−7.83, −2.85) |
| MICU/SICU | 6,560 | −1.86 (−3.88, +0.11) |
| CVICU | 8,927 | +0.92 (−1.21, +3.48) |
| Female | 16,350 | +0.35 (−1.52, +1.74) |
| Male | 21,982 | −1.53 (−3.08, −0.16) |

**IDEALIST, surgical service, sex and urgency:**

| Subgroup | n | RD, pp (95% CI) |
|---|---|---|
| Other services | 40,649 | +0.03 (−0.60, +1.03) |
| Orthopedics | 19,289 | +0.58 (−0.27, +1.38) |
| Neurosurgery | 5,959 | −0.62 (−3.20, +3.41) |
| Obstetrics and gynecology | 5,149 | −0.07 (−2.86, +5.12) |
| Burn surgery | 2,270 | −2.64 (−7.32, −0.00) |
| Female | 55,857 | +1.24 (+0.57, +1.79) |
| Male | 66,046 | +0.12 (−0.44, +0.63) |
| Elective | 37,157 | +2.19 (+1.29, +3.01) |
| Non-elective | 72,914 | −0.19 (−0.67, +0.34) |

The difference between women and men in IDEALIST was 1.12 pp (0.31 to 1.93), and between elective and non-elective surgery 2.38 pp (1.39 to 3.38). The MICU estimate in MIMIC-IV was the largest departure from the primary result. With more than 20 subgroup estimates across cohorts, these findings are exploratory and require confirmation.

### 3.5 Unmeasured Confounding

In MIMIC-IV, the E-value was 1.25 and the confidence limit was 1.00 because the interval includes zero. In IDEALIST, the E-value for the small excess risk with LR was 1.26, with a confidence limit of 1.07: an unmeasured confounder associated with both fluid choice and AKI by a risk ratio of 1.07 could move the interval to include zero.

### 3.6 External Replication in eICU

Of 132,994 first adult ICU stays, 21,594 met all eligibility criteria (LR 1,906, NS 19,688) across 90 hospitals. The PS model had an AUC of 0.830, reflecting strong between-hospital variation in fluid choice; PS trimming retained 9,660 stays (LR 1,634, NS 8,026), and all covariates had an absolute SMD below 0.1 after weighting. The primary AIPW risk difference was +2.11 pp (95% CI −1.66 to +5.80; AKI 16.4% LR vs 14.3% NS). Every sensitivity analysis, PS matching (1,185 pairs; 0.00 pp, −2.43 to +2.83), and the sex and medical-surgical ICU subgroups had intervals that crossed zero (**Figure 8**). The Fine-Gray subdistribution hazard ratio was 0.94 (0.80 to 1.11), and the E-value was 1.56 with a confidence limit of 1.00. Intervals were wide because only 9% of eligible patients received LR first.

### 3.7 Comparison Across Cohorts

The difference between the IDEALIST and MIMIC-IV primary estimates was 1.41 pp (approximately 0.32 to 2.50). The differences between IDEALIST and eICU (−1.61 pp, −5.35 to 2.13) and between MIMIC-IV and eICU (−3.02 pp, −6.88 to 0.84) were compatible with no difference. The MIMIC-IV and IDEALIST estimates point in opposite directions, but both are within about 1 pp of zero.

---

## 4. Discussion

### 4.1 Main Finding

In three cohorts covering critical care and perioperative surgery, choosing LR rather than NS as the first crystalloid did not produce a clinically meaningful reduction in seven-day AKI. The two large cohorts gave precise estimates: −0.91 pp in MIMIC-IV, with an interval that includes zero, and +0.50 pp in IDEALIST, with an interval that excludes a benefit of LR. The multicenter eICU replication was imprecise but also compatible with no effect.

The small difference in direction between MIMIC-IV and IDEALIST may reflect differences in populations, AKI ascertainment or residual confounding rather than true opposite effects. Neither estimate is large enough to change practice, and the IDEALIST signal could be removed by modest unmeasured confounding (E-value confidence limit 1.07).

### 4.2 Interpretation

Several factors may explain why the initial choice has little effect. The first crystalloid is usually a small share of the total fluid a patient receives, later fluids are often mixed, and the chloride difference between one initial bag of LR and NS is modest. Trials that showed kidney benefit randomized a policy applied to all fluids given during the stay,[4,9] so their results do not conflict with a near-null effect of the first choice alone.

### 4.3 Subgroups

The MICU estimate in MIMIC-IV (−5.49 pp) and the IDEALIST estimates for elective surgery (+2.19 pp) and women (+1.24 pp) were the largest departures from the overall results. Given the number of subgroups examined and the absence of a prespecified mechanism, we treat them as hypotheses. In MIMIC-IV, the lower composite of death or AKI with LR was driven by mortality and should not be read as a kidney effect.

### 4.4 Comparison With Randomized Trials

SMART[9] and SALT-ED[4] randomized patients to a balanced or saline policy for all fluids and found modest reductions in major adverse kidney events; PLUS[5] found no mortality difference. Our emulation isolates the first-choice decision and suggests that, on its own, this decision has little effect on AKI.

### 4.5 Limitations

1. **Residual confounding:** fluid choice is strongly driven by setting, clinician and hospital, and measured covariates may not capture all of this. Intraoperative hemodynamics, blood products, total fluid volume and surgeon preference were not available.
2. **AKI definition:** outcomes are creatinine-based; urine-output criteria were not available in any cohort.
3. **Later fluid exposure:** the per-protocol effect of continued LR or NS was not estimated; later switching dilutes the contrast between arms.
4. **Generalizability:** MIMIC-IV and IDEALIST are each from one health system. The eICU replication extends the critical-care analysis to 90 hospitals, but no multicenter perioperative cohort was available.
5. **MIMIC-IV bootstrap:** replicates resample the trimmed cohort rather than repeating the trimming, which may slightly understate uncertainty.
6. **eICU measurement:** creatinine in eICU is largely limited to the ICU stay, intake/output entries record charting rather than infusion start times, and only 9% of eligible patients received LR first.

---

## 5. Conclusions

In a multi-cohort target-trial emulation including more than 160,000 analyzed ICU stays and surgeries, choosing LR rather than NS as the first crystalloid did not meaningfully reduce seven-day AKI in critical care or perioperative surgery. Estimates in the two large cohorts were within about 1 pp of zero, and the multicenter replication was compatible with no effect. Efforts to reduce AKI through fluid choice should focus on the overall fluid strategy rather than the first crystalloid alone.

---

## Author Contributions

**Ahmed Soliman:** Conceptualization, methodology, software (all analysis pipelines), formal analysis, data curation, writing (original draft and revisions), visualization, project administration.  
**Daling Shi:** Conceptualization, methodology review, writing (review and editing), validation.

## Data and Code Availability

MIMIC-IV and eICU-CRD data are available at physionet.org under a data use agreement. IDEALIST data are available to approved investigators through the University of Florida PRISMAP data governance framework. All analysis code is available in the project repository.

## Funding

GMS 7858, Causal Artificial Intelligence for Health Research, University of Florida (coursework project).

## Declaration of Competing Interests

None declared.

---

## References

1. Hoste EAJ, Bagshaw SM, Bellomo R, et al. Epidemiology of acute kidney injury in critically ill patients: the multinational AKI-EPI study. *Intensive Care Med*. 2015;41(8):1411–1423.
2. Hobson CE, Yavas S, Segal MS, et al. Acute kidney injury is associated with increased long-term mortality after cardiothoracic surgery. *Circulation*. 2009;119(18):2444–2453.
3. Yunos NM, Bellomo R, Hegarty C, Story D, Ho L, Bailey M. Association between a chloride-liberal vs chloride-restrictive intravenous fluid administration strategy and kidney injury in critically ill adults. *JAMA*. 2012;308(15):1566–1572.
4. Self WH, Semler MW, Wanderer JP, et al. Balanced Crystalloids versus Saline in Noncritically Ill Adults. *N Engl J Med*. 2018;378(9):819–828.
5. Finfer S, Micallef S, Hammond N, et al. Balanced Multielectrolyte Solution versus Saline in Critically Ill Adults. *N Engl J Med*. 2022;386(9):815–826.
6. Hernán MA, Robins JM. Using Big Data to Emulate a Target Trial When a Randomized Trial Is Not Available. *Am J Epidemiol*. 2016;183(8):758–764.
7. Johnson AEW, Bulgarelli L, Shen L, et al. MIMIC-IV, a freely accessible electronic health record dataset. *Sci Data*. 2023;10(1):1.
8. VanderWeele TJ, Ding P. Sensitivity Analysis in Observational Research: Introducing the E-Value. *Ann Intern Med*. 2017;167(4):268–274.
9. Semler MW, Self WH, Wanderer JP, et al. Balanced Crystalloids versus Saline in Critically Ill Adults. *N Engl J Med*. 2018;378(9):829–839.
10. Khwaja A. KDIGO Clinical Practice Guidelines for Acute Kidney Injury. *Nephron Clin Pract*. 2012;120(4):c179–c184.
11. Austin PC. An Introduction to Propensity Score Methods for Reducing the Effects of Confounding in Observational Studies. *Multivariate Behav Res*. 2011;46(3):399–424.
12. Robins JM, Hernán MA, Brumback B. Marginal Structural Models and Causal Inference in Epidemiology. *Epidemiology*. 2000;11(5):550–560.
13. Fine JP, Gray RJ. A Proportional Hazards Model for the Subdistribution of a Competing Risk. *J Am Stat Assoc*. 1999;94(446):496–509.
14. Lühr R, Björk A, Bengtsson-Stigmar E, et al. Colloids versus crystalloids in the management of hypovolaemia. *Acta Anaesthesiol Scand*. 2000;44(6):723–728.
15. Raghunathan K, Murray PT, Beattie WS, et al. Choice of fluid in acute illness: what should be given? An international consensus. *Br J Anaesth*. 2014;113(5):772–783.
16. Pollard TJ, Johnson AEW, Raffa JD, Celi LA, Mark RG, Badawi O. The eICU Collaborative Research Database, a freely available multi-center database for critical care research. *Sci Data*. 2018;5:180178.

---

## Figures

**Figure 1A.** MIMIC-IV cohort flow diagram.

![Figure 1A](../../01_mimic/analysis/results_no_los/figures/fig_cohort_flow.png){ width=85% }

**Figure 1B.** IDEALIST cohort flow diagram.

![Figure 1B](../../02_idealist/analysis/results_corrected/figures/fig_cohort_flow_idealist.png){ width=85% }

**Figure 2.** Covariate balance before and after IPTW. (A) MIMIC-IV. (B) IDEALIST. All absolute SMDs were below 0.1 after weighting in both cohorts.

![Figure 2A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_no_los/figures/fig_love_plot.png){ width=48% }
![Figure 2B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_love_plot_idealist.png){ width=48% }

**Figure 3.** Propensity score overlap. (A) MIMIC-IV. (B) IDEALIST. Dashed lines mark the trimming bounds (0.05, 0.95).

![Figure 3A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_no_los/figures/fig_ps_overlap.png){ width=48% }
![Figure 3B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_ps_overlap_idealist.png){ width=48% }

**Figure 4.** Primary AIPW estimates for MIMIC-IV (critical care) and IDEALIST (perioperative surgery). Points are adjusted risk differences; bars are 95% bootstrap CIs.

![Figure 4 — Primary comparison](../analysis/figures/fig_primary_comparison.png){ width=90% }

**Figure 5.** LR versus NS adjusted risk differences across shared sensitivity analyses in MIMIC-IV and IDEALIST. Red marks intervals that exclude zero. SA5 uses a 48-hour window in MIMIC-IV and a 3-day window in IDEALIST.

![Figure 5 — Cross-cohort forest](../analysis/figures/fig_cross_cohort_forest.png){ width=100% }

**Figure 6.** Subgroup forest plots. (A) MIMIC-IV by ICU type and sex. (B) IDEALIST by surgical service and sex.

![Figure 6A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_no_los/figures/fig_subgroup_forest.png){ width=48% }
![Figure 6B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_subgroup_forest_idealist.png){ width=48% }

**Figure 7.** Competing-risks cumulative incidence functions. (A) MIMIC-IV. (B) IDEALIST.

![Figure 7A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_no_los/figures/fig_cif_competing.png){ width=48% }
![Figure 7B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_cif_idealist.png){ width=48% }

**Figure 8.** eICU multicenter replication: AIPW risk differences for the primary analysis, sensitivity analyses, PS matching and subgroups. Intervals are from a 200-replicate hospital-cluster bootstrap.

![Figure 8 — eICU replication](../../04_eicu/analysis/figures/fig_eicu_forest.png){ width=100% }

**Table 1.** Cross-cohort comparison of key characteristics and primary results.

![Table 1](../analysis/figures/fig_unified_table1.png){ width=95% }
