---
title: "Initial Intraoperative Crystalloid Choice and Seven-Day Acute Kidney Injury: A Target-Trial Emulation in the IDEALIST Surgical Cohort"
geometry: margin=1in
papersize: letter
fontsize: 11pt
mainfont: "Arial"
linestretch: 2.0
---

# Initial Intraoperative Crystalloid Choice (Lactated Ringer's vs Normal Saline) and Seven-Day Acute Kidney Injury: A Target-Trial Emulation in the IDEALIST Surgical Cohort

**Authors:** Ahmed Soliman · Daling Shi  
**Affiliation:** University of Florida, Gainesville, FL  
**Date:** December 2026

---

## Abstract

**Background.** Lactated Ringer's (LR) and 0.9% normal saline (NS) are the most common intraoperative crystalloids. Whether choosing LR rather than NS as the first intraoperative fluid lowers postoperative acute kidney injury (AKI) has not been isolated in large observational data.

**Methods.** We emulated a target trial of initial intraoperative crystalloid choice in IDEALIST, a University of Florida Health perioperative cohort (144,021 eligible surgeries in 104,082 patients). Time zero was surgery start; exposure was the first standalone LR or NS given during the operative window. The outcome was KDIGO-defined AKI within seven days of surgery. The adjusted risk difference (RD) was estimated by augmented inverse-probability weighting (AIPW) after propensity-score (PS) trimming to [0.05, 0.95], with 95% confidence intervals (CIs) from a 200-replicate bootstrap that resampled patients and repeated the full pipeline.

**Results.** Among 122,900 surgeries after trimming, the adjusted seven-day AKI risk was 11.9% with LR and 11.4% with NS, an RD of +0.50 percentage points (pp) (95% CI +0.05 to +0.88). Estimates ranged from −0.51 pp without trimming to +0.93 pp when restricted to each patient's first surgery. The composite of death or AKI showed no difference (+0.04 pp, −0.47 to +0.49), PS matching gave +0.37 pp (−0.31 to +1.02), and the Fine-Gray subdistribution hazard ratio was 1.045 (0.996 to 1.096). The E-value was 1.26 (confidence limit 1.07). LR was associated with higher AKI risk in elective surgery (+2.19 pp) and in women (+1.24 pp); these subgroup findings are exploratory.

**Conclusions.** Choosing LR rather than NS as the first intraoperative crystalloid was not associated with lower seven-day AKI risk. The point estimate was a small excess risk with LR, of a size that modest unmeasured confounding could explain. These data do not support initial crystalloid choice as an intraoperative AKI prevention strategy.

---

## 1. Introduction

### 1.1 Background

Acute kidney injury (AKI) is a common and serious complication of surgery.[1] Intraoperative fluid management is a modifiable determinant of postoperative outcomes, and the chloride load of 0.9% normal saline has been proposed as a cause of renal vasoconstriction and kidney injury.

Pragmatic trials have compared balanced crystalloid policies with saline. SALT-ED reported fewer major adverse kidney events with balanced solutions in non-critically ill adults,[2] SMART reported a similar finding in critically ill adults,[6] and PLUS found no difference in 90-day mortality.[3] These trials randomized a policy applied to all fluids, so they do not isolate the effect of the first intraoperative fluid chosen.

### 1.2 Contributions of This Work

1. A target-trial emulation of initial intraoperative crystalloid choice in a large surgical cohort (144,021 surgeries).
2. Doubly robust AIPW estimation with 54 preoperative covariates and a bootstrap that resamples patients and repeats PS fitting, trimming and estimation in every replicate.
3. Prespecified sensitivity, subgroup, PS-matching, Fine-Gray and E-value analyses.

---

## 2. Methods

### 2.1 Data Source

IDEALIST is a University of Florida Health perioperative database linking operating-room case records, medication administration records, laboratory results and clinical outcomes for surgical encounters between 2012 and 2024. Outcomes and preoperative covariates were linked to each surgery by its case number, so that each surgery contributed exactly one row.

### 2.2 Target Trial Emulation

We followed the target-trial emulation framework of Hernán and Robins.[4] The emulated trial would randomize patients at the start of surgery to receive LR or NS as the first standalone crystalloid, with later fluid management proceeding as usual.

**Eligibility:** Adult surgeries whose first standalone LR or NS (classified by medication order display name, excluding drug carriers, flushes and nebulizers) was given within the operative window (surgery start minus 2 hours to surgery stop plus 1 hour), with a measured baseline creatinine of 4.0 mg/dL or less and a 7-day AKI outcome available. Patients could contribute more than one surgery.

**Time zero:** Surgery start.

**Exposure:** Identity of the first qualifying crystalloid (LR or NS), regardless of later switching.

**Outcome:** Incident AKI within seven days of time zero, defined by KDIGO stage 1 or higher creatinine criteria using the `aki_surgery_7d_without_race_correction` field from the IDEALIST outcome pipeline.[7]

### 2.3 Covariates

The PS and outcome models used 43 numeric and 11 categorical preoperative covariates (148 model columns after encoding): age; BMI (values outside 10 to 100 set to missing); baseline creatinine and eGFR; minimum, maximum, mean and count of creatinine in the 7 days before surgery and minimum and maximum in the 8 to 365 days before; 16 comorbidity indicators (diabetes, liver disease, heart failure, cancer, chronic pulmonary disease, cerebrovascular disease, myocardial infarction, peripheral vascular disease, hypertension, hypothyroidism, depression, anemia, obesity, weight loss, coagulopathy, alcohol or drug use); nephrotoxic exposures (any nephrotoxin, NSAIDs, aminoglycosides, vancomycin, vasopressors or inotropes); admission year; time from admission to surgery; days since and indicator of a prior surgery within 7 days; night admission; preoperative albumin, lactate, white cell count, platelets and hemoglobin; and sex, race, ethnicity, smoking status, CKD, emergent status, surgery type, site, specialty, payer and admission month. Numeric covariates with more than 1% missing values received a missingness indicator after median imputation, and categorical levels with fewer than 200 surgeries were pooled.

### 2.4 Estimation

The PS model was a logistic regression with an L2 penalty (C=1.0) on standardized covariates. PS values were trimmed to [0.05, 0.95] and the model was refit on the trimmed cohort. The primary estimand was the average treatment effect risk difference in the trimmed population, estimated by AIPW with a logistic outcome model including treatment and all covariates. The AIPW estimate is the mean of mu1 + A(Y − mu1)/e minus the mean of mu0 + (1 − A)(Y − mu0)/(1 − e), where e is the PS and mu1, mu0 are predicted risks under LR and NS.

Confidence intervals were 95% percentile intervals from 200 bootstrap replicates. Each replicate resampled patients with all of their surgeries and repeated PS fitting, trimming, refitting and AIPW estimation.

### 2.5 Sensitivity and Subgroup Analyses

| Label | Description |
|---|---|
| SA1 | No PS trimming (full eligible cohort, n=144,021) |
| SA2 | Stricter baseline creatinine (2.0 mg/dL or less) |
| SA3 | Composite outcome: death or AKI within 7 days |
| SA4 | IPTW-only estimator (no outcome model), with its own bootstrap |
| SA5 | 3-day AKI window |
| SA6a | Baseline creatinine 3.0 mg/dL or less |
| SA7 | Sex subgroups |
| SA8 | Surgical service subgroups (other, orthopedics, neurosurgery, burn, obstetrics and gynecology) |
| SA9 | Elective versus non-elective surgery |
| SA11 | Excluding end-stage renal disease |
| SA12 | First surgery per patient |
| PS matching | 1:1 nearest-neighbor matching, caliper 0.2 SD of the logit PS, patient-cluster bootstrap |
| Fine-Gray | Subdistribution hazard for AKI with death within 7 days as the competing event, clustered by patient[10] |
| E-value | VanderWeele and Ding[5] |

---

## 3. Results

### 3.1 Cohort Flow

Of 845,930 IDEALIST operating-room cases, 458,482 had at least one intraoperative standalone LR or NS. Of these, 148,129 had a linked 7-day AKI outcome and preoperative covariates. After excluding 275 surgeries without a baseline creatinine and 3,833 with baseline creatinine above 4.0 mg/dL, 144,021 surgeries in 104,082 patients were eligible (LR 89,055 [61.8%], NS 54,966 [38.2%]). PS trimming removed 21,121 surgeries (14.7%), leaving 122,900 (LR 70,295, NS 52,605).

Unadjusted AKI rates were 9.6% with LR and 12.1% with NS. The PS model had an AUC of 0.863. After weighting, all 148 model columns had an absolute standardized mean difference below 0.1 (maximum 0.090).

### 3.2 Primary Result

The AIPW-adjusted seven-day AKI risk was 11.9% with LR and 11.4% with NS, an RD of **+0.50 pp** (95% CI +0.05 to +0.88), corresponding to a risk ratio of 1.04 (1.00 to 1.08). LR was not associated with lower AKI risk.

### 3.3 Sensitivity Analyses

| Analysis | n | RD (pp) | 95% CI |
|---|---|---|---|
| Primary AIPW (PS-trimmed) | 122,900 | +0.50 | (+0.05, +0.88) |
| SA1: No PS trimming | 144,021 | −0.51 | (−1.39, +0.26) |
| SA2: Baseline Cr 2.0 or less | 119,756 | +0.56 | (+0.07, +1.01) |
| SA3: Death or AKI | 122,900 | +0.04 | (−0.47, +0.49) |
| SA4: IPTW only | 122,900 | +0.52 | (+0.00, +1.00) |
| SA5: 3-day AKI window | 122,900 | +0.37 | (−0.09, +0.75) |
| SA6a: Baseline Cr 3.0 or less | 121,935 | +0.51 | (+0.09, +0.96) |
| SA11: ESRD excluded | 119,391 | +0.54 | (+0.08, +1.02) |
| SA12: First surgery per patient | 84,652 | +0.93 | (+0.34, +1.45) |

Estimates in the trimmed population were between +0.04 and +0.93 pp. Without trimming, the estimate was −0.51 pp with an interval including zero; this analysis includes surgeries with extreme PS values, where weights are unstable. No analysis showed a meaningful AKI reduction with LR.

### 3.4 Subgroup Analyses

| Subgroup | n | RD (pp) | 95% CI |
|---|---|---|---|
| Female | 55,857 | +1.24 | (+0.57, +1.79) |
| Male | 66,046 | +0.12 | (−0.44, +0.63) |
| Elective | 37,157 | +2.19 | (+1.29, +3.01) |
| Non-elective | 72,914 | −0.19 | (−0.67, +0.34) |
| Other services | 40,649 | +0.03 | (−0.60, +1.03) |
| Orthopedics | 19,289 | +0.58 | (−0.27, +1.38) |
| Neurosurgery | 5,959 | −0.62 | (−3.20, +3.41) |
| Obstetrics and gynecology | 5,149 | −0.07 | (−2.86, +5.12) |
| Burn surgery | 2,270 | −2.64 | (−7.32, −0.00) |

The difference between women and men was 1.12 pp (0.31 to 1.93), and between elective and non-elective surgery 2.38 pp (1.39 to 3.38). The burn surgery interval only just excluded zero and is based on 2,270 surgeries. Given the number of subgroups examined, these findings are exploratory.

### 3.5 PS Matching

1:1 nearest-neighbor matching produced 22,186 matched pairs. The matched RD was +0.37 pp (95% CI −0.31 to +1.02), consistent in direction with the primary estimate.

### 3.6 Competing Risks

The Fine-Gray subdistribution hazard ratio for AKI, with death within 7 days as the competing event, was 1.045 (95% CI 0.996 to 1.096).

### 3.7 Unmeasured Confounding

The E-value for the observed risk ratio was 1.26, with a confidence limit of 1.07. An unmeasured confounder associated with both crystalloid choice and AKI by a risk ratio of 1.07 could move the confidence interval to include the null.

---

## 4. Discussion

### 4.1 Main Finding

Choosing LR rather than NS as the first intraoperative crystalloid was not associated with lower seven-day postoperative AKI risk. The primary estimate was a small excess risk with LR (+0.50 pp), and the sensitivity analyses ranged from −0.51 to +0.93 pp. The composite of death or AKI, PS matching and the Fine-Gray analysis were all compatible with no effect.

### 4.2 Comparison with Critical Care

In a parallel target-trial emulation in MIMIC-IV critical-care data (38,320 stays after trimming), the adjusted RD was −0.91 pp (95% CI −1.86 to +0.14), and a multicenter replication in eICU gave +2.11 pp (−1.66 to +5.80). None of the three cohorts showed a clinically meaningful AKI benefit of LR as the first crystalloid.

### 4.3 Interpretation

The first intraoperative crystalloid is usually followed by further fluids, often of mixed type, and its chloride load alone is modest. Trials that found kidney benefit randomized a policy for all fluids.[2,6] A near-null effect of the first choice alone is therefore not in conflict with those trials. The small excess risk with LR may reflect residual confounding, for example by procedure complexity or anesthetic practice that influence both fluid choice and AKI risk.

### 4.4 Subgroups

The higher AKI risk with LR in elective surgery and in women were the largest subgroup departures. Both were not prespecified as primary hypotheses and arise among more than ten subgroup comparisons. They should be examined in other cohorts before interpretation.

### 4.5 Limitations

1. **Unmeasured confounding:** intraoperative hemodynamics, blood product use, total fluid volume and surgeon or anesthesiologist preference were not available. The E-value confidence limit of 1.07 indicates the primary estimate is sensitive to modest confounding.
2. **Outcome linkage:** only 148,129 of 458,482 cases with an intraoperative LR or NS had a linked 7-day AKI outcome, which may limit generalizability to the full surgical population.
3. **AKI definition:** the outcome is based on creatinine only; urine-output criteria are not available in IDEALIST.
4. **Later fluid exposure:** the effect of continued LR or NS beyond the first fluid was not estimated.
5. **Generalizability:** findings apply to UF Health surgical practice and may not generalize to other centers.

---

## 5. Conclusions

In a large perioperative target-trial emulation (122,900 surgeries after trimming), choosing LR rather than NS as the first intraoperative crystalloid was not associated with lower seven-day AKI risk. The small excess risk observed with LR was sensitive to modest unmeasured confounding. Intraoperative AKI prevention efforts should not rely on the choice of the first crystalloid alone.

---

## Author Contributions

**Ahmed Soliman:** Conceptualization, methodology, software, formal analysis, data curation, writing (original draft and revisions), visualization, project administration.  
**Daling Shi:** Conceptualization, methodology review, writing (review and editing), validation.

## Data and Code Availability

IDEALIST data are available to approved investigators through the University of Florida's PRISMAP data governance framework. Analysis code is available at the project repository.

## Funding

GMS 7858, Causal Artificial Intelligence for Health Research, University of Florida (coursework project).

## Declaration of Competing Interests

None declared.

---

## References

1. Hobson CE, Yavas S, Segal MS, et al. Acute kidney injury is associated with increased long-term mortality after cardiothoracic surgery. *Circulation*. 2009;119(18):2444–2453.
2. Self WH, Semler MW, Wanderer JP, et al. Balanced Crystalloids versus Saline in Noncritically Ill Adults. *N Engl J Med*. 2018;378(9):819–828.
3. Finfer S, Micallef S, Hammond N, et al. Balanced Multielectrolyte Solution versus Saline in Critically Ill Adults. *N Engl J Med*. 2022;386(9):815–826.
4. Hernán MA, Robins JM. Using Big Data to Emulate a Target Trial When a Randomized Trial Is Not Available. *Am J Epidemiol*. 2016;183(8):758–764.
5. VanderWeele TJ, Ding P. Sensitivity Analysis in Observational Research: Introducing the E-Value. *Ann Intern Med*. 2017;167(4):268–274.
6. Semler MW, Self WH, Wanderer JP, et al. Balanced Crystalloids versus Saline in Critically Ill Adults. *N Engl J Med*. 2018;378(9):829–839.
7. Khwaja A. KDIGO Clinical Practice Guidelines for Acute Kidney Injury. *Nephron Clin Pract*. 2012;120(4):c179–c184.
8. Austin PC. An Introduction to Propensity Score Methods for Reducing the Effects of Confounding in Observational Studies. *Multivariate Behav Res*. 2011;46(3):399–424.
9. Robins JM, Hernán MA, Brumback B. Marginal Structural Models and Causal Inference in Epidemiology. *Epidemiology*. 2000;11(5):550–560.
10. Fine JP, Gray RJ. A Proportional Hazards Model for the Subdistribution of a Competing Risk. *J Am Stat Assoc*. 1999;94(446):496–509.

---

## Figures

**Figure 1.** IDEALIST cohort flow diagram. LR, lactated Ringer's; NS, normal saline; PS, propensity score.

![Figure 1](../analysis/results_corrected/figures/fig_cohort_flow_idealist.png){ width=90% }

**Figure 2A.** Propensity score overlap before and after PS trimming. **Figure 2B.** Standardized mean differences before and after IPTW. All absolute SMDs were below 0.1 after weighting.

![Figure 2A](../analysis/results_corrected/figures/fig_ps_overlap_idealist.png){ width=90% }

![Figure 2B](../analysis/results_corrected/figures/fig_love_plot_idealist.png){ width=90% }

**Figure 3.** AIPW risk differences across the primary and sensitivity analyses. Points are estimates; bars are 95% bootstrap CIs.

![Figure 3](../analysis/results_corrected/figures/fig_aipw_results_idealist.png){ width=90% }

**Figure 4.** Subgroup forest plot: LR versus NS risk differences by sex and surgical service.

![Figure 4](../analysis/results_corrected/figures/fig_subgroup_forest_idealist.png){ width=90% }

**Figure 5.** Competing-risks cumulative incidence functions for AKI (primary event) and death without AKI (competing event) by fluid assignment.

![Figure 5](../analysis/results_corrected/figures/fig_cif_idealist.png){ width=90% }

**Figure 6.** E-value sensitivity curve. The E-value of 1.26 (confidence limit 1.07) is the minimum strength of unmeasured confounding needed to explain away the observed association or its confidence limit.

![Figure 6](../analysis/results_corrected/figures/fig_evalue_idealist.png){ width=70% }
