**Initial intraoperative crystalloid choice (Lactated Ringer's vs normal saline) and seven-day acute kidney injury: a target-trial emulation in the IDEALIST surgical cohort**

**Authors:** Ahmed Soliman^1^, Daling Shi^1^

^1^ University of Florida, Gainesville, FL.

**\*** Correspondence: [corresponding author, address, telephone and email to be added].

**Keywords:** acute kidney injury; perioperative care; lactated Ringer's; normal saline; target-trial emulation; causal inference

# ABSTRACT

**Background:** Lactated Ringer's (LR) and 0.9% normal saline (NS) are the most common intraoperative crystalloids. Large observational data have not isolated whether choosing LR as the first intraoperative fluid lowers postoperative acute kidney injury (AKI).

**Methods:** We emulated a target trial of initial intraoperative crystalloid choice in IDEALIST, a University of Florida Health perioperative cohort (144,021 eligible surgeries in 104,082 patients). Time zero was surgery start, exposure was the first standalone LR or NS in the operative window, and the outcome was KDIGO-defined AKI within seven days. The risk difference (RD) was estimated by augmented inverse-probability weighting after propensity-score trimming to [0.05, 0.95], with a 200-replicate bootstrap that resampled patients and repeated the full pipeline.

**Results:** Among 122,900 surgeries after trimming, adjusted seven-day AKI risk was 11.9% with LR and 11.4% with NS, an RD of +0.50 percentage points (pp) (95% CI +0.05 to +0.88). Sensitivity estimates ranged from −0.51 pp without trimming to +0.93 pp for first surgeries only. Propensity-score matching gave +0.37 pp (−0.31 to +1.02), the Fine-Gray subdistribution hazard ratio was 1.045 (0.996 to 1.096), and the E-value was 1.26 (confidence limit 1.07). Exploratory subgroups showed higher risk with LR in elective surgery (+2.19 pp) and in women (+1.24 pp).

**Conclusions:** LR as the first intraoperative crystalloid was not associated with lower seven-day AKI risk. The small excess risk with LR could be explained by modest unmeasured confounding.

# INTRODUCTION

Acute kidney injury (AKI) is a common and serious complication of surgery.[1] Intraoperative fluid management is one of the few modifiable determinants of postoperative outcome, and the chloride load of 0.9% normal saline has been proposed as a cause of renal vasoconstriction and kidney injury.

Pragmatic trials have compared balanced crystalloid policies with saline. SALT-ED reported fewer major adverse kidney events with balanced solutions in non-critically ill adults,[2] SMART reported a similar finding in critically ill adults,[6] and PLUS found no difference in 90-day mortality.[3] Because these trials randomized a policy that applied to all fluids, the effect of the first intraoperative fluid on its own has not been measured.

This study aims to evaluate whether choosing Lactated Ringer's (LR) or normal saline (NS) as the first intraoperative crystalloid affects seven-day AKI. We emulated the corresponding target trial in a surgical cohort of 144,021 surgeries and estimated the effect with doubly robust AIPW using 54 preoperative covariates. The bootstrap resamples patients and repeats PS fitting, trimming and estimation in every replicate. Sensitivity, subgroup, PS-matching, Fine-Gray and E-value analyses accompany the primary estimate.

# METHODS

## Data source

IDEALIST is a University of Florida Health perioperative database that links operating-room case records, medication administration records, laboratory results and clinical outcomes for surgical encounters between 2012 and 2024. Outcomes and preoperative covariates were linked to each surgery by its case number, so each surgery contributed exactly one row.

## Target trial emulation

We followed the target-trial emulation framework of Hernán and Robins.[4] The emulated trial would randomize patients at the start of surgery to LR or NS as the first standalone crystalloid and leave later fluid management to usual care.

Eligible records were adult surgeries in which the first standalone LR or NS was given within the operative window, defined as 2 hours before surgery start to 1 hour after surgery stop. Fluids were classified by medication order display name, and drug carriers, flushes and nebulizers were excluded. Each eligible surgery also needed a measured baseline creatinine of 4.0 mg/dL or less and an available 7-day AKI outcome. Patients could contribute more than one surgery.

Time zero was surgery start. Exposure was the identity of the first qualifying crystalloid (LR or NS), regardless of later switching. The outcome was incident AKI within seven days of time zero by KDIGO stage 1 or higher creatinine criteria, taken from the `aki_surgery_7d_without_race_correction` field of the IDEALIST outcome pipeline.[7]

## Covariates

The PS and outcome models used 43 numeric and 11 categorical preoperative covariates, which became 148 model columns after encoding. These were age; BMI (values outside 10 to 100 set to missing); baseline creatinine and eGFR; minimum, maximum, mean and count of creatinine in the 7 days before surgery and minimum and maximum in the 8 to 365 days before; 16 comorbidity indicators (diabetes, liver disease, heart failure, cancer, chronic pulmonary disease, cerebrovascular disease, myocardial infarction, peripheral vascular disease, hypertension, hypothyroidism, depression, anemia, obesity, weight loss, coagulopathy, alcohol or drug use); nephrotoxic exposures (any nephrotoxin, NSAIDs, aminoglycosides, vancomycin, vasopressors or inotropes); admission year; time from admission to surgery; days since and an indicator of a prior surgery within 7 days; night admission; preoperative albumin, lactate, white cell count, platelets and hemoglobin; and sex, race, ethnicity, smoking status, CKD, emergent status, surgery type, site, specialty, payer and admission month. Numeric covariates with more than 1% missing values received a missingness indicator after median imputation, and categorical levels with fewer than 200 surgeries were pooled.

## Estimation

The PS model was a logistic regression with an L2 penalty (C=1.0) fitted on standardized covariates. PS values were trimmed to [0.05, 0.95] and the model was refit on the trimmed cohort. The primary estimand was the average treatment effect, expressed as a risk difference in the trimmed population and estimated by AIPW with a logistic outcome model containing treatment and all covariates. The AIPW estimate is the mean of mu1 + A(Y − mu1)/e minus the mean of mu0 + (1 − A)(Y − mu0)/(1 − e). Here e is the PS, and mu1 and mu0 are the predicted risks under LR and NS.

Confidence intervals were 95% percentile intervals from 200 bootstrap replicates. Each replicate resampled patients together with all of their surgeries and repeated PS fitting, trimming, refitting and AIPW estimation.

## Sensitivity and subgroup analyses

The sensitivity and subgroup analyses are listed below. All were prespecified except SA11 and SA12, which were added when the analysis pipeline was corrected.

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
| PS matching | 1:1 nearest-neighbor matching, caliper 0.2 SD of the logit PS, patient-cluster bootstrap (1,000 replicates) |
| Fine-Gray | Subdistribution hazard for AKI with death within 7 days as the competing event, clustered by patient; AKI dates were not available, so all AKI was placed at one nominal time (day 3.5)[10] |
| E-value | VanderWeele and Ding[5] |

# RESULTS

## Cohort flow

Of 845,930 IDEALIST operating-room cases, 458,482 had at least one intraoperative standalone LR or NS, and 148,129 of these had a linked 7-day AKI outcome and preoperative covariates. We excluded 275 surgeries without a baseline creatinine and 3,833 with baseline creatinine above 4.0 mg/dL, which left 144,021 eligible surgeries in 104,082 patients (LR 89,055 [61.8%], NS 54,966 [38.2%]) (Figure 1). PS trimming removed 21,121 surgeries (14.7%), leaving 122,900 (LR 70,295, NS 52,605).

Unadjusted AKI rates were 9.6% with LR and 12.1% with NS. The PS model had an AUC of 0.863. After weighting, all 148 model columns had an absolute standardized mean difference below 0.1, with a maximum of 0.090 (Figure 2).

**Figure 1.** IDEALIST cohort flow diagram. LR, lactated Ringer's; NS, normal saline; PS, propensity score.

![Figure 1](../analysis/results_corrected/figures/fig_cohort_flow_idealist.png){ width=90% }

**Figure 2.** (A) Propensity score overlap before and after PS trimming. (B) Standardized mean differences before and after IPTW; all absolute SMDs were below 0.1 after weighting. IPTW, inverse-probability-of-treatment weighting; SMD, standardized mean difference.

![Figure 2A](../analysis/results_corrected/figures/fig_ps_overlap_idealist.png){ width=90% }

![Figure 2B](../analysis/results_corrected/figures/fig_love_plot_idealist.png){ width=90% }

## Primary result

The AIPW-adjusted seven-day AKI risk was 11.9% with LR and 11.4% with NS. The risk difference was +0.50 pp (95% CI +0.05 to +0.88), which corresponds to a risk ratio of 1.04 (1.00 to 1.08). LR was not associated with lower AKI risk.

## Sensitivity analyses

The sensitivity analyses are summarized below and in Figure 3.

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

In the trimmed population the estimates lay between +0.04 and +0.93 pp. The untrimmed analysis, which retains surgeries with extreme PS values where the weights are unstable, gave −0.51 pp with an interval that includes zero. No analysis showed a meaningful reduction in AKI with LR.

**Figure 3.** AIPW risk differences across the primary and sensitivity analyses. Points are estimates and bars are 95% bootstrap CIs. AIPW, augmented inverse-probability weighting.

![Figure 3](../analysis/results_corrected/figures/fig_aipw_results_idealist.png){ width=90% }

## Subgroup analyses

Subgroup estimates are shown below and in Figure 4.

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

Women and men differed by 1.12 pp (0.31 to 1.93), and elective and non-elective surgery differed by 2.38 pp (1.39 to 3.38). The burn surgery interval only just excluded zero and rests on 2,270 surgeries. Because many subgroups were examined, all of these findings are exploratory.

**Figure 4.** Subgroup forest plot of LR versus NS risk differences by sex and surgical service.

![Figure 4](../analysis/results_corrected/figures/fig_subgroup_forest_idealist.png){ width=90% }

## PS matching

One-to-one nearest-neighbor matching produced 22,186 matched pairs. The matched risk difference was +0.37 pp (95% CI −0.31 to +1.02), in the same direction as the primary estimate.

## Competing risks

With death within 7 days as the competing event, the Fine-Gray subdistribution hazard ratio for AKI was 1.045 (95% CI 0.996 to 1.096) (Figure 5).

**Figure 5.** Unadjusted cumulative incidence of AKI (primary event) and death without AKI (competing event) by fluid assignment in the trimmed cohort. Event dates were not available, so all events are drawn at day 3.5; only the final heights are informative.

![Figure 5](../analysis/results_corrected/figures/fig_cif_idealist.png){ width=90% }

## Unmeasured confounding

The E-value for the observed risk ratio was 1.26, with a confidence limit of 1.07 (Figure 6). An unmeasured confounder associated with both crystalloid choice and AKI by a risk ratio of 1.07 could move the confidence interval to include the null.

**Figure 6.** E-value sensitivity curve. The E-value of 1.26 (confidence limit 1.07) is the minimum strength of unmeasured confounding needed to explain away the observed association or its confidence limit.

![Figure 6](../analysis/results_corrected/figures/fig_evalue_idealist.png){ width=70% }

# DISCUSSION

Choosing LR over NS as the first intraoperative crystalloid was not associated with lower seven-day postoperative AKI risk. The primary estimate showed a small excess risk with LR of +0.50 pp, and the sensitivity analyses ranged from −0.51 to +0.93 pp. The composite of death or AKI, PS matching and the Fine-Gray analysis were each compatible with no effect.

A parallel target-trial emulation in MIMIC-IV critical-care data (38,342 stays after trimming) gave an adjusted risk difference of −1.57 pp (95% CI −2.71 to −0.66). That estimate depended on how comorbidities were measured and was close to zero after PS matching. A multicenter replication in eICU gave +2.11 pp (−1.66 to +5.80). The three cohorts therefore provide no consistent evidence that LR as the first crystalloid lowers AKI risk.

The first intraoperative crystalloid is usually followed by further fluids, often of mixed type, and its chloride load alone is modest. The trials that found kidney benefit randomized a policy for all fluids,[2,6] so a near-null effect of the first choice does not conflict with them. The small excess risk with LR may reflect residual confounding by factors such as procedure complexity or anesthetic practice, which can influence both fluid choice and AKI risk.

The higher AKI risks with LR in elective surgery and in women were the subgroup results with intervals furthest from zero. Neither was prespecified as a primary hypothesis. Both arose among nine subgroup estimates and should be examined in other cohorts before any interpretation.

Future studies should estimate the effect of continued LR or NS beyond the first fluid and should test these subgroup findings in surgical cohorts from other centers, ideally with intraoperative hemodynamic and total fluid data.

Several limitations apply. Intraoperative hemodynamics, blood product use, total fluid volume and surgeon or anesthesiologist preference were not available, and the E-value confidence limit of 1.07 shows that the primary estimate is sensitive to modest confounding. Only 148,129 of 458,482 cases with an intraoperative LR or NS had a linked 7-day AKI outcome, which may limit generalizability to the full surgical population. The outcome is based on creatinine alone because urine-output criteria are not available in IDEALIST. AKI dates were not available, so the Fine-Gray model places all AKI at one nominal time and cannot describe when AKI occurred. The effect of continued LR or NS beyond the first fluid was not estimated. The findings apply to UF Health surgical practice and may not generalize to other centers.

# CONCLUSION

In a large perioperative target-trial emulation of 122,900 surgeries after trimming, choosing LR over NS as the first intraoperative crystalloid was not associated with lower seven-day AKI risk. The small excess risk observed with LR was sensitive to modest unmeasured confounding. Intraoperative AKI prevention efforts should not rely on the choice of the first crystalloid alone.

**Acknowledgements:** [To be completed by the authors.]

**Author Contributions:** Ahmed Soliman contributed to conceptualization, methodology, software, formal analysis, data curation, writing (original draft and revisions), visualization and project administration. Daling Shi contributed to conceptualization, methodology review, writing (review and editing) and validation.

**AI use:** [To be completed by the authors.]

**Supplementary Material:** Not applicable.

**Funding:** GMS 7858, Causal Artificial Intelligence for Health Research, University of Florida (coursework project).

**Conflicts of Interest:** None declared.

**Ethical Approval and Informed Consent to Participate:** [To be completed by the authors.]

**Data Availability:** IDEALIST data are available to approved investigators through the University of Florida's PRISMAP data governance framework. Analysis code is available at the project repository.

# REFERENCES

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
