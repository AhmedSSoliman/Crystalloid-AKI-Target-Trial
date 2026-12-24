**Lactated Ringer's versus normal saline as the initial crystalloid and acute kidney injury: a multi-cohort target-trial emulation in critical care and perioperative surgery**

**Authors:** Ahmed Soliman^1^, Daling Shi^1^

^1^ University of Florida, Gainesville, FL.

**\*** Correspondence: [corresponding author, address, telephone and email to be added].

**Keywords:** acute kidney injury; balanced crystalloids; lactated Ringer's; normal saline; target-trial emulation; causal inference

# ABSTRACT

**Background:** It is unresolved whether choosing Lactated Ringer's (LR) over 0.9% normal saline (NS) as the first intravenous crystalloid prevents acute kidney injury (AKI). Randomized trials tested fluid policies and do not isolate the initial choice.

**Methods:** We emulated the same target trial in MIMIC-IV (41,383 eligible ICU stays) and IDEALIST (144,021 eligible surgeries in 104,082 patients) and repeated the critical-care analysis in the multicenter eICU database (90 hospitals). Exposure was the first standalone LR or NS, and the outcome was KDIGO creatinine-defined AKI within seven days. The LR-minus-NS risk difference (RD) was estimated by augmented inverse-probability weighting after propensity-score trimming to [0.05, 0.95], with bootstrap confidence intervals.

**Results:** The adjusted RD was −1.57 percentage points (pp) (95% CI −2.71 to −0.66) in MIMIC-IV (n=38,342), +0.50 pp (+0.05 to +0.88) in IDEALIST (n=122,900) and +2.11 pp (−1.66 to +5.80) in eICU (n=9,660). The MIMIC-IV estimate was −0.91 pp (−1.95 to +0.18) when comorbidities came from codes of the index stay and −0.03 pp (−1.60 to +1.46) after propensity-score matching. Fine-Gray subdistribution hazard ratios were 0.97, 1.045 and 0.94, and each interval included 1.

**Conclusions:** Choosing LR over NS as the first crystalloid did not consistently lower seven-day AKI risk. The small reduction in MIMIC-IV was sensitive to comorbidity measurement and was not seen in surgery or in the multicenter replication.

# INTRODUCTION

Acute kidney injury (AKI) is among the most common and consequential complications of critical illness and surgery.[1,2] Nearly every hospitalized patient receives crystalloid, and the choice between Lactated Ringer's (LR) and 0.9% normal saline (NS) has drawn attention because NS carries a supraphysiologic chloride load that may cause hyperchloremic acidosis and renal vasoconstriction.[3]

Several large pragmatic randomized trials have compared balanced crystalloid policies with saline. SMART reported fewer major adverse kidney events with balanced solutions among critically ill adults,[9] SALT-ED reported a similar finding in non-critically ill emergency department patients,[4] and PLUS found no difference in 90-day mortality.[5] Each of these trials randomized a policy that governed all fluid given afterwards. The effect of the first crystalloid therefore remains untested, although this is the point where clinicians most often make a deliberate choice.

A target-trial emulation can address the initial-choice decision directly. Time zero is set at the first qualifying crystalloid, and exposure is assigned by that fluid whatever happens later, so the emulated trial randomizes at the clinically relevant moment.[6] Running the same framework in a single-center critical-care cohort, a perioperative cohort and a multicenter critical-care cohort shows whether an effect, if present, holds across settings.

This study aims to evaluate the effect of choosing LR versus NS as the first crystalloid on seven-day AKI. Parallel emulations in MIMIC-IV and IDEALIST share an estimand, trimming rule and AIPW estimator, and an external replication in eICU (90 US hospitals) adds hospital-level adjustment and a hospital-cluster bootstrap. Each cohort also has sensitivity, subgroup, propensity-score matching, Fine-Gray and E-value analyses, and the cohort-specific estimates are formally compared.

# METHODS

## Data sources

MIMIC-IV is a freely accessible critical-care database from Beth Israel Deaconess Medical Center that covers ICU admissions from 2008 to 2022.[7] We used its structured fluid, laboratory, diagnosis and outcome tables.

IDEALIST is a University of Florida Health perioperative database that links operating-room case records, medication administration, laboratory values and clinical outcomes for surgical encounters between 2012 and 2024. AKI outcomes came from the validated outcome pipeline (`aki_surgery_7d_without_race_correction`) and were linked to each surgery by its case number.

The eICU Collaborative Research Database (v2.0) contains 200,859 ICU stays from 208 US hospitals admitted in 2014 and 2015,[16] and we used it as an external, multicenter replication of the critical-care emulation. Fluid exposure came from the intake/output and infusion tables. Each free-text fluid label was classified by hand, and antibiotic piggybacks, drug carriers, potassium-added fluids and other mixed fluids were excluded. Because the first fluid in eICU depends mainly on the hospital, we added hospital indicators (for hospitals with at least 100 eligible stays) to the propensity and outcome models and computed confidence intervals from a 200-replicate bootstrap that resamples hospitals. All covariates were restricted to values measured at or before time zero. The Fine-Gray analysis used the timestamp of the first creatinine meeting KDIGO criteria.

## Target trial specification

We followed the target-trial emulation framework of Hernán and Robins.[6] The emulated trial would randomize eligible patients to LR or NS as the first standalone crystalloid and leave later fluid management to usual care.

In MIMIC-IV, eligible patients were adults in their first ICU stay (one stay per patient) who received a qualifying standalone LR or NS. They also needed a measured baseline creatinine of 4.0 mg/dL or less and an available follow-up creatinine. In IDEALIST, eligible records were adult surgeries with at least one standalone LR or NS given within the operative window, from 2 hours before surgery start to 1 hour after surgery stop. A baseline creatinine of 4.0 mg/dL or less and an available 7-day AKI outcome were also required. A patient could contribute more than one surgery, and the analysis accounted for this by resampling patients.

Time zero was the start of the first qualifying crystalloid in MIMIC-IV and the start of surgery in IDEALIST. Exposure was the identity of that first qualifying crystalloid. Fluids were classified with `iv_class` in MIMIC-IV and with `med_order_display_name` text patterns in IDEALIST, where `iv_class` mislabels LR as saline. The outcome was incident AKI within seven days of time zero by KDIGO stage 1 or higher creatinine criteria. These require a rise of at least 0.3 mg/dL within 48 hours or a value at least 1.5 times the pretreatment reference within 7 days.[10] The causal contrast was the LR-minus-NS risk difference under the assigned first fluid, regardless of later switching.

## Confounder adjustment

Covariates were chosen to describe patients before time zero, and total ICU length of stay was excluded. In MIMIC-IV, comorbidities came from diagnosis codes of hospital admissions that ended before time zero, with an indicator for any such admission. An earlier version of the MIMIC-IV analysis used codes from the index stay, which may include conditions that arose after the first fluid, and the GCS eye-opening score alone. The current definitions were chosen as primary before their estimates were seen, and the primary model was refit under the alternatives. Those comparisons were not prespecified.

The MIMIC-IV model used 38 covariates: sex, age, race (White, Black), log baseline creatinine, a CKD proxy (baseline creatinine above 1.5 mg/dL), hours from ICU admission to the first crystalloid, first care unit (16 indicators), CKD, liver disease, heart failure, sepsis, cancer, diabetes, electrolyte disorder, any prior admission, pretreatment vasopressor use, minimum total Glasgow Coma Scale (GCS) score, maximum heart rate, minimum SpO2, pretreatment creatinine slope, number of pretreatment creatinine measurements, and recorded calendar year (shifted in MIMIC-IV for de-identification). SA5, SA6a, the subgroups, PS matching and the Fine-Gray model used 35 of these or closely related covariates, with minimum arterial mean blood pressure in place of minimum SpO2, the creatinine trajectory and admission year.

The IDEALIST model used 43 numeric and 11 categorical covariates, which expanded to 148 model columns. They were age, BMI (values outside 10 to 100 set to missing), baseline creatinine and eGFR, creatinine summaries for the 7 days and for the 8 to 365 days before surgery, 16 comorbidity indicators, nephrotoxic medication exposure (NSAIDs, aminoglycosides, vancomycin, vasopressors or inotropes), admission year and month, time to surgery, days since and an indicator of a prior surgery within 7 days, night admission, preoperative albumin, lactate, white cell count, platelets and hemoglobin, sex, race, ethnicity, smoking status, CKD, emergent status, surgery type, site, specialty and payer. Numeric covariates with more than 1% missing values received a missingness indicator after median imputation, and categorical levels with fewer than 200 surgeries were pooled.

## Estimation

Propensity-score (PS) models were logistic regressions with an L2 penalty (C=1.0) fitted on standardized covariates. PS values were trimmed to [0.05, 0.95] and the PS model was refit on the trimmed cohort, which removed 3,041 of 41,383 MIMIC-IV stays (7.3%) and 21,121 of 144,021 IDEALIST surgeries (14.7%).

The primary estimand was the average treatment effect, expressed as a risk difference in the trimmed population and estimated by augmented inverse-probability weighting (AIPW). A logistic outcome model of AKI on treatment and covariates predicted each patient's risk under LR and under NS. The AIPW estimate combined these predictions with inverse-probability-weighted residuals. It is the mean of mu1 + A(Y − mu1)/e minus the mean of mu0 + (1 − A)(Y − mu0)/(1 − e), where e is the PS.

Confidence intervals were 95% percentile intervals from 200 bootstrap replicates. In IDEALIST each replicate resampled patients together with all their surgeries and reran the full pipeline of PS fit, trimming, refit and AIPW. In MIMIC-IV, where each patient contributes one stay, each replicate resampled stays from the trimmed cohort and refit both models.

## Sensitivity and subgroup analyses

The analyses are listed below. All were prespecified except SA11 and SA12, which were added when the IDEALIST pipeline was corrected. Differences between cohorts were tested with a normal approximation, using standard errors derived from each cohort's bootstrap interval.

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
| PS matching | 1:1 nearest-neighbor matching, caliper 0.2 SD of the logit PS (1,000 bootstrap replicates in IDEALIST) |
| Fine-Gray | Subdistribution hazard for AKI with death as the competing event; AKI dates were not available, so AKI was placed at nominal times (day 2 or 4 in MIMIC-IV, day 3.5 in IDEALIST)[13] |
| E-value | VanderWeele and Ding[8] |

# RESULTS

## Cohort characteristics

Table 1 summarizes both cohorts, and Figures 1 to 3 show cohort flow, covariate balance and propensity-score overlap. Unadjusted AKI rates differed between arms in opposite directions in the two cohorts, which reflects strong confounding by indication. After weighting, every covariate in both cohorts had an absolute standardized mean difference below 0.1.

| Characteristic | MIMIC-IV (Critical Care) | IDEALIST (Perioperative) |
|---|---|---|
| Eligible | 41,383 stays | 144,021 surgeries (104,082 patients) |
| PS-trimmed analytic cohort | 38,342 | 122,900 |
| LR first, n (%) | 14,309 (34.6%) | 89,055 (61.8%) |
| NS first, n (%) | 27,074 (65.4%) | 54,966 (38.2%) |
| Unadjusted AKI, LR | 26.5% | 9.6% |
| Unadjusted AKI, NS | 20.1% | 12.1% |
| PS model AUC | 0.835 | 0.863 |
| Covariates with \|SMD\| < 0.1 after weighting | 38/38 | 148/148 |
| Adjusted AKI RD, pp (95% CI) | −1.57 (−2.71, −0.66) | +0.50 (+0.05, +0.88) |
| E-value (CI limit) | 1.35 (1.20) | 1.26 (1.07) |
| Fine-Gray sHR (95% CI) | 0.97 (0.91, 1.03) | 1.045 (0.996, 1.096) |

**Table 1.** Cross-cohort comparison of key characteristics and primary results.

![Table 1](../analysis/figures/fig_unified_table1.png){ width=95% }

**Figure 1.** Cohort flow diagrams for (A) MIMIC-IV and (B) IDEALIST.

![Figure 1A](../../01_mimic/analysis/results_pre_t0/figures/fig_cohort_flow.png){ width=85% }

![Figure 1B](../../02_idealist/analysis/results_corrected/figures/fig_cohort_flow_idealist.png){ width=85% }

**Figure 2.** Covariate balance before and after IPTW in (A) MIMIC-IV and (B) IDEALIST. All absolute SMDs were below 0.1 after weighting in both cohorts. IPTW, inverse-probability-of-treatment weighting; SMD, standardized mean difference.

![Figure 2A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_pre_t0/figures/fig_love_plot.png){ width=48% }
![Figure 2B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_love_plot_idealist.png){ width=48% }

**Figure 3.** Propensity score overlap in (A) MIMIC-IV and (B) IDEALIST. Dashed lines mark the trimming bounds (0.05, 0.95).

![Figure 3A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_pre_t0/figures/fig_ps_overlap.png){ width=48% }
![Figure 3B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_ps_overlap_idealist.png){ width=48% }

## Primary results

In MIMIC-IV the AIPW-adjusted seven-day AKI risk was 21.6% with LR and 23.1% with NS, a risk difference of −1.57 pp (95% CI −2.71 to −0.66) and a risk ratio of 0.93 (0.88 to 0.97). In IDEALIST the adjusted risk was 11.9% with LR and 11.4% with NS. This gives a risk difference of +0.50 pp (95% CI +0.05 to +0.88) and a risk ratio of 1.04 (1.00 to 1.08), so LR was not associated with lower AKI risk in surgery. Figure 4 shows the two primary estimates side by side.

**Figure 4.** Primary AIPW estimates for MIMIC-IV (critical care) and IDEALIST (perioperative surgery). Points are adjusted risk differences and bars are 95% bootstrap CIs. AIPW, augmented inverse-probability weighting.

![Figure 4 — Primary comparison](../analysis/figures/fig_primary_comparison.png){ width=90% }

## Sensitivity analyses

Table 2 lists the sensitivity analyses. In MIMIC-IV the estimates for AKI alone lay between −1.6 and +0.1 pp. Trimming, estimator and baseline-creatinine choices left the estimate near −1.3 pp, whereas matching (−0.03 pp) and the 48-hour window (+0.10 pp) showed no difference. Every IDEALIST estimate lay between −0.5 and +0.9 pp. The composite of death or AKI was lower with LR in MIMIC-IV (−3.71 pp), a difference driven largely by mortality. The composite showed no difference in IDEALIST. Figure 5 shows the analyses shared by both cohorts, and Figure 7 shows the unadjusted cumulative incidence of AKI and death in each cohort.

The MIMIC-IV primary estimate also depended on the source of comorbidity data. Codes from the index stay gave −0.91 pp (−1.95, +0.18) with the GCS eye-opening score and −0.96 pp (−2.01, +0.05) with total GCS. Omitting comorbidity codes gave −1.48 pp (−2.65, −0.55), close to the primary estimate. A prior admission was on record for 32% of eligible MIMIC-IV patients, and prior codes captured 32% of the CKD and 4% of the sepsis coded during the index stay.

**Table 2.** Sensitivity analyses, risk difference in pp (95% CI).

| Analysis | MIMIC-IV | IDEALIST |
|---|---|---|
| Primary AIPW | −1.57 (−2.71, −0.66) | +0.50 (+0.05, +0.88) |
| SA1: No PS trimming | −1.27 (−2.53, −0.22) | −0.51 (−1.39, +0.26) |
| SA2: Baseline Cr 2.0 or less | −1.35 (−2.62, −0.13) | +0.56 (+0.07, +1.01) |
| SA3: Death or AKI | −3.71 (−4.71, −2.72) | +0.04 (−0.47, +0.49) |
| SA4: IPTW only | −1.26 (−2.24, −0.28) | +0.52 (+0.00, +1.00) |
| SA5: Shorter AKI window | +0.10 (−0.88, +0.91) | +0.37 (−0.09, +0.75) |
| SA6a: Baseline Cr 3.0 or less | −1.26 (−2.43, −0.10) | +0.51 (+0.09, +0.96) |
| PS matching | −0.03 (−1.60, +1.46); 6,505 pairs | +0.37 (−0.31, +1.02); 22,186 pairs |
| Fine-Gray sHR | 0.97 (0.91, 1.03) | 1.045 (0.996, 1.096) |
| SA11: ESRD excluded | | +0.54 (+0.08, +1.02) |
| SA12: First surgery per patient | | +0.93 (+0.34, +1.45) |

**Figure 5.** LR versus NS adjusted risk differences across the sensitivity analyses shared by MIMIC-IV and IDEALIST. Red marks intervals that exclude zero. SA5 uses a 48-hour window in MIMIC-IV and a 3-day window in IDEALIST.

![Figure 5 — Cross-cohort forest](../analysis/figures/fig_cross_cohort_forest.png){ width=100% }

## Subgroup analyses

Subgroup estimates for MIMIC-IV by ICU type and sex were as follows.

| Subgroup | n | RD, pp (95% CI) |
|---|---|---|
| MICU | 7,611 | −5.17 (−7.71, −2.61) |
| MICU/SICU | 6,557 | −2.11 (−4.11, −0.02) |
| CVICU | 8,930 | −0.31 (−2.66, +2.15) |
| Female | 16,378 | −0.25 (−1.83, +1.15) |
| Male | 22,029 | −2.18 (−3.52, −0.77) |

Subgroup estimates for IDEALIST by surgical service, sex and urgency were as follows.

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

In IDEALIST the difference between women and men was 1.12 pp (0.31 to 1.93), and the difference between elective and non-elective surgery was 2.38 pp (1.39 to 3.38). The MICU estimate was the largest departure from the primary result in MIMIC-IV. Seventeen subgroup estimates were computed across the three cohorts, so these findings are exploratory and need confirmation (Figure 6).

**Figure 6.** Subgroup forest plots for (A) MIMIC-IV by ICU type and sex and (B) IDEALIST by surgical service and sex.

![Figure 6A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_pre_t0/figures/fig_subgroup_forest.png){ width=48% }
![Figure 6B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_subgroup_forest_idealist.png){ width=48% }

**Figure 7.** Unadjusted competing-risks cumulative incidence functions in (A) MIMIC-IV (eligible cohort) and (B) IDEALIST (trimmed cohort). AKI is drawn at nominal times because onset dates were not available.

![Figure 7A — MIMIC-IV (critical care)](../../01_mimic/analysis/results_pre_t0/figures/fig_cif_competing.png){ width=48% }
![Figure 7B — IDEALIST (perioperative)](../../02_idealist/analysis/results_corrected/figures/fig_cif_idealist.png){ width=48% }

## Unmeasured confounding

The MIMIC-IV E-value was 1.35 with a confidence limit of 1.20. For the small excess risk with LR in IDEALIST, the E-value was 1.26 with a confidence limit of 1.07. Unmeasured confounders associated with both fluid choice and AKI by risk ratios of 1.20 in MIMIC-IV and 1.07 in IDEALIST could therefore move the respective intervals to include zero.

## External replication in eICU

Of 132,994 first adult ICU stays, 21,594 across 90 hospitals met all eligibility criteria (LR 1,906, NS 19,688). The PS model had an AUC of 0.830, reflecting large between-hospital variation in fluid choice. PS trimming retained 9,660 stays (LR 1,634, NS 8,026), and every covariate had an absolute SMD below 0.1 after weighting. The primary AIPW risk difference was +2.11 pp (95% CI −1.66 to +5.80), with AKI in 16.4% of the LR arm and 14.3% of the NS arm. All sensitivity analyses, PS matching (1,185 pairs; 0.00 pp, −2.43 to +2.83), and the sex and medical-surgical ICU subgroups had intervals that crossed zero (Figure 8). The Fine-Gray subdistribution hazard ratio was 0.94 (0.80 to 1.11) and the E-value was 1.56, with a confidence limit of 1.00. Only 9% of eligible patients received LR first, which explains the wide intervals.

**Figure 8.** eICU multicenter replication. AIPW risk differences for the primary analysis, sensitivity analyses, PS matching and subgroups, with intervals from a 200-replicate hospital-cluster bootstrap.

![Figure 8 — eICU replication](../../04_eicu/analysis/figures/fig_eicu_forest.png){ width=100% }

## Comparison across cohorts

The IDEALIST and MIMIC-IV primary estimates differed by 2.07 pp (approximately 0.97 to 3.18). The differences between IDEALIST and eICU (−1.61 pp, −5.35 to 2.13) and between MIMIC-IV and eICU (−3.68 pp, −7.55 to 0.18) were compatible with no difference. The two large cohorts therefore point in opposite directions, and the difference between them exceeds bootstrap uncertainty.

# DISCUSSION

Across three cohorts in critical care and perioperative surgery, choosing LR over NS as the first crystalloid did not consistently reduce seven-day AKI. In MIMIC-IV the primary risk difference was −1.57 pp in favor of LR. In IDEALIST it was +0.50 pp, with an interval that excludes a benefit of LR. The multicenter eICU replication was imprecise and compatible with either direction.

The MIMIC-IV association needs cautious interpretation. It disappeared after matching, and it moved to −0.91 pp with an interval including zero when comorbidities came from the index stay. Neither comorbidity source is ideal, because index-stay codes may record events after the first fluid and prior admissions miss most conditions coded in the index stay. Most of those conditions were more common among patients given NS first, so incomplete adjustment would tend to favor LR. The opposite signs in MIMIC-IV and IDEALIST may also come from differences in populations or AKI ascertainment. Modest unmeasured confounding could account for the signal in either cohort, given E-value confidence limits of 1.20 and 1.07.

Several features of routine care may explain why the initial choice has at most a small effect. The first crystalloid is usually a small share of the total fluid a patient receives, later fluids are often mixed, and one initial bag of LR differs only modestly from NS in chloride. SMART[9] and SALT-ED[4] randomized patients to a balanced or saline policy covering all fluids during the stay and found modest reductions in major adverse kidney events, while PLUS[5] found no mortality difference. A small or null effect of the first choice alone is consistent with those trials, because our emulation isolates a single decision that the trials did not test separately.

The subgroup estimates that departed most clearly from the primary results were the MICU estimate in MIMIC-IV (−5.17 pp) and the IDEALIST estimates for elective surgery (+2.19 pp) and for women (+1.24 pp). Many subgroups were examined and no mechanism was prespecified, so we treat these estimates as hypotheses. The lower composite of death or AKI with LR in MIMIC-IV was driven largely by mortality and should not be read as a kidney effect.

This study did not address the per-protocol effect of continued LR or NS, which future work should estimate. The perioperative emulation should also be repeated in a multicenter surgical cohort with urine-output criteria and intraoperative data on hemodynamics, blood products and total fluid volume.

Fluid choice depends strongly on setting, clinician and hospital, and measured covariates may not capture all of that dependence. Among the limitations of this study, intraoperative hemodynamics, blood products, total fluid volume and surgeon preference were unavailable. AKI was defined by creatinine alone because urine-output criteria were not available in any cohort. In MIMIC-IV, comorbidities came from prior admissions, which were on record for 32% of eligible patients, so residual confounding by comorbidity is likely. Total GCS was missing for 27.6% of eligible MIMIC-IV stays and was imputed at the median. AKI onset dates were not available in MIMIC-IV or IDEALIST, so the Fine-Gray models rest on nominal event times. Later switching between fluids dilutes the contrast between arms. MIMIC-IV and IDEALIST each come from one health system. The eICU replication extends the critical-care analysis to 90 hospitals, but no multicenter perioperative cohort was available. In MIMIC-IV the bootstrap replicates resample the trimmed cohort without repeating the trimming, which may slightly understate uncertainty. In eICU, creatinine is largely limited to the ICU stay, intake/output entries record charting times, which can differ from infusion start times, and only 9% of eligible patients received LR first.

# CONCLUSION

In a multi-cohort target-trial emulation of more than 160,000 analyzed ICU stays and surgeries, choosing LR over NS as the first crystalloid did not consistently reduce seven-day AKI across critical care and perioperative surgery. A small reduction in MIMIC-IV depended on comorbidity measurement and was absent after matching, surgical patients showed no benefit, and the multicenter replication was compatible with no effect. Since the evidence for the first crystalloid alone is weak and inconsistent, efforts to reduce AKI through fluid choice should focus on the overall fluid strategy.

**Acknowledgements:** [To be completed by the authors.]

**Author Contributions:** Ahmed Soliman contributed to conceptualization, methodology, software (all analysis pipelines), formal analysis, data curation, writing (original draft and revisions), visualization and project administration. Daling Shi contributed to conceptualization, methodology review, writing (review and editing) and validation.

**AI use:** [To be completed by the authors.]

**Supplementary Material:** Not applicable.

**Funding:** GMS 7858, Causal Artificial Intelligence for Health Research, University of Florida (coursework project).

**Conflicts of Interest:** None declared.

**Ethical Approval and Informed Consent to Participate:** [To be completed by the authors.]

**Data Availability:** MIMIC-IV and eICU-CRD data are available at physionet.org under a data use agreement. IDEALIST data are available to approved investigators through the University of Florida PRISMAP data governance framework. All analysis code is available in the project repository.

# REFERENCES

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
