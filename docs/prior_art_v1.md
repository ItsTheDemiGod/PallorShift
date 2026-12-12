# Prior art search v1 (Phase 6; discharges commitment A4)

Date of search: **2026-12-09**. Author of record: the project (Claude Code session on instruction of the PI).
Scope: documentation only. No model was fitted, nothing under `data/` was read or written, nothing under `results/`
was modified.

**How to read this document.**
- Every paper named in S2 was retrieved from a primary record during this session. The URL it was checked against is
  given in the same row.
- Anything that could not be retrieved is in S3, marked DO NOT CITE, with the reason.
- Where only the metadata was verified and the content was not (for example, an abstract read but no full text),
  the row says so. A paper is cited only for what was actually read.

---

## S1. Search record (reproducible)

Engines and services:
- PubMed: through the PubMed connector, plus NCBI E-utilities (`esearch`, `esummary`, `efetch db=pmc`) for
  open-access full text.
- Crossref REST API (`api.crossref.org/works/<doi>`).
- arXiv: abstract pages and the export API (`export.arxiv.org/api/query?id_list=...`).
- Zenodo record pages and the PMC article page.
- Web search (general engine; "standard" and "extended" modes).
- Date: 2026-12-09 for every query.

| # | Area | Engine | Query (verbatim) | Outcome |
|---|---|---|---|---|
| 1 | Calibration under shift | Web | Ovadia "Can you trust your model's uncertainty" (earlier in the session) | Ovadia 2019 found; arXiv page read |
| 1 | Calibration under shift | Web (extended) | `which types of dataset shift preserve AUROC but break calibration systematic comparison image perturbation severity medical imaging calibration` | CRS-Bench 2026, Nazim-E-Alam 2026, Ma 2022 found |
| 1 | Calibration under shift | arXiv API | id_list `2006.16405,1706.04599,2506.14540` | Pampari & Ermon; Guo; Flores read |
| 2 | Corruption benchmarks | Web | Hendrycks Dietterich corruption benchmark (earlier in the session) | arXiv 1903.12261 read (abstract only) |
| 3 | Regime boundary | Web (extended) | regime boundary query (earlier in the session); the extended query in area 1 | No paper maps the boundary by perturbation type; see F8 |
| 3 | Regime boundary | Web | `calibration drift clinical prediction model discrimination maintained calibration deteriorated over time Davis JAMIA` | Davis 2017 found |
| 4 | Prior / label shift | PubMed | Saerens (earlier; 0 hits, out of PubMed scope) | — |
| 4 | Prior / label shift | Web | `Saerens Latinne Decaestecker 2002 "Adjusting the outputs of a classifier to new a priori probabilities" Neural Computation doi` | DOI found; Crossref record read |
| 4 | Prior / label shift | Web | Lipton BBSE (earlier) | arXiv 1802.03916 read |
| 4 | Prior / label shift | Web | `prevalence shift medical image analysis deployment calibration Godau MICCAI` | Godau 2023/2025 found |
| 4 | Prior / label shift | arXiv API | id_list `1901.06852` | Alexandari read |
| 5 | Clinical calibration | PubMed | Van Calster calibration hierarchy (earlier; 8 PMIDs) | 26772608 and 30763612 read; 31840873 off-topic |
| 5 | Clinical calibration | PubMed | `Calibration: the Achilles heel of predictive analytics` | 31842878 |
| 5 | Clinical calibration | PubMed | `Debray external validation clinical prediction models calibration case-mix` | 0 hits |
| 5 | Clinical calibration | PubMed | `new framework to enhance the interpretation of external validation studies of clinical prediction models` | 25179855 |
| 5 | Clinical calibration | PubMed | `Riley external validation big datasets IPD meta-analysis opportunities challenges BMJ 2016` | 27334381 |
| 5 | Clinical calibration | PubMed | `Steyerberg towards better clinical prediction models seven steps development ABCD validation` | 24898551 |
| 5 | Clinical calibration | PubMed | `Davis calibration drift regression machine learning acute kidney injury` | 28379439 |
| 6 | Decision curves | PubMed | `Vickers Elkin decision curve analysis Med Decis Making 2006` | 17099194 |
| 6 | Decision curves | arXiv API | id_list `2603.26184` | Hoessly 2026 |
| 7 | Shortcuts / site detection | PubMed | `Zech confounding variables pneumonia generalization cross-sectional PLoS Med` (0 hits), then `Zech JR[Author] pneumonia radiographs` | 30399157 |
| 7 | Shortcuts / site detection | Web + Crossref | `DeGrave Janizek Lee "AI for radiographic COVID-19 detection selects shortcuts over signal" Nature Machine Intelligence`; Crossref `10.1038/s42256-021-00338-7` | DeGrave 2021 |
| 7 | Shortcuts / site detection | PubMed | `Badgeley hip fracture confounding patient healthcare variables` | 31304378 |
| 7 | Shortcuts / site detection | PubMed | `Gichoya AI recognition of patient race medical imaging` | 35568690 |
| 7 | Shortcuts / site detection | Crossref / arXiv API | `10.1038/s42256-020-00257-z`; `1909.12475` | Geirhos 2020; Oakden-Rayner 2019 |
| 8 | Anaemia imaging | PubMed | `smartphone conjunctiva anemia calibration` | 1 hit (Collings 2016) |
| 8 | Anaemia imaging | PubMed | `anemia conjunctiva image deep learning` (sorted by date) | 14 hits |
| 8 | Anaemia imaging | E-utilities | six queries, below | 68 unique records; 41 with PMC full text |
| 8 | Anaemia imaging | PubMed | `Ghahroudi anemia machine learning non-invasive systematic review` | 0 hits; found through query 8b instead (PMID 42741536) |
| 8 | Anaemia imaging | PubMed | `Liao anemia chest X-ray deep learning BioData Mining` | 42711719 |
| 8 | Anaemia imaging | PubMed / Web | `Desai smartphone anemia severity deep learning rural India`; web with the exact title | **not found**: see S3 |
| 9 | Leakage | Web (extended) | `data augmentation before train test split leakage medical imaging inflated performance calibration` | inflation documented; no calibration result |
| 9 | Leakage | Web | `data leakage effect on calibration slope overoptimism internal validation patient-level split medical imaging calibration` | no calibration-slope-under-leakage result |
| 9 | Leakage | arXiv API | id_list `2202.12267` | Tampu 2022 |
| 10 | Colour vs structure | PubMed | `radiomics feature robustness reproducibility acquisition parameters systematic review` | 39123396, 41682554 |
| F2 | ECE and prevalence | Web | `expected calibration error depends on class prevalence imbalance base rate misleading comparison across datasets` | TCE (Matsubara 2023); Reinke 2024 |
| F3 | Pooled calibration | Web | `subgroup miscalibration hidden by overall calibration opposite directions cancel fairness calibration within groups clinical prediction` | Modenesi 2026; others unverified |
| F5 | Label threshold | Web | `dichotomizing continuous outcome threshold choice AUC stable sensitivity changes reference standard definition diagnostic accuracy` | no direct prior result |
| C2 | Label instrument | PubMed | `Locks capillary venous hemoglobin pregnant women Maharashtra` | 38943254 |
| C2 | Label instrument | PubMed | `Garcia-Casal hemoglobin thresholds anemia history 1968 Ann N Y Acad Sci` (0 hits), then `Garcia-Casal MN[Author] hemoglobin cutoffs anemia 2023` | unrelated paper only: S3 |
| Re-verify | Islomova et al. | Web (extended) + Zenodo | `Islomova Nishanova Qodirov smartphone anaemia pregnant women Uzbekistan hospital-level validation`; records 24330157, 24528767, 24628403 | still "manuscript under review"; no formal publication found |
| Re-verify | Hong et al. | PMC page + E-utilities efetch PMC12176424 | — | published version confirmed; full text has no "calibrat" string |

**Area-8 systematic query set** (NCBI `esearch db=pubmed retmax=200`, 2026-12-09). Hit counts are given in brackets.
- 8a [26]: `(anemia OR anaemia) AND conjunctiva AND (smartphone OR photograph* OR image*) AND (machine learning OR deep learning OR neural network OR algorithm)`
- 8b [22]: `(anemia OR anaemia) AND (fingernail OR "nail bed") AND (smartphone OR photograph* OR image*)`
- 8c [3]: `(anemia OR anaemia) AND palm AND (smartphone OR photograph* OR image*) AND (machine learning OR deep learning)`
- 8d [1]: `(anemia OR anaemia) AND tongue AND image* AND (machine learning OR deep learning)`
- 8e [7]: `(anemia OR anaemia) AND sclera AND image*`
- 8f [25]: `hemoglobin AND smartphone AND (image* OR photograph* OR camera) AND (non-invasive OR noninvasive)`

**Calibration screen.** For every record with PMC open-access full text, the body was fetched, with the reference
list removed. It was then searched for probability-calibration vocabulary: `calibration curve|plot|slope|intercept|belt|in-the-large`, `Hosmer`, `Lemeshow`, `Brier`, `expected calibration error`,
`ECE`, `reliability diagram`, `well-calibrated`, `miscalibrat`, `Platt`, `isotonic regression`, `temperature
scaling`. Every hit was then read in context by hand. "Calibration" in these papers almost always means a colour
card, a device or a per-user regression, not a calibrated risk.

**Coverage limits, declared.**
- PubMed has no machine-learning venues, so those were reached through arXiv and the web only.
- IEEE Xplore, ACM DL, Scopus and Web of Science were not searched directly.
- Full text was screened only where PMC holds it: 26 of the 42 on-topic anaemia papers. The other 16 were judged on
  the abstract alone.
- Two leads failed retrieval (S3).

---

## S2. Verified citations

"Verified against" is the URL whose content was read in this session. "Content read" says how much: **meta** =
bibliographic record only; **abs** = abstract; **full** = full text (or the relevant sections of it).

### S2a. Methods and shift literature

| ID | Authors | Year | Title | Venue | DOI / ID | Verified against | Content read | What it establishes (for this project) |
|---|---|---|---|---|---|---|---|---|
| V1 | Ovadia Y, Fertig E, Ren J, Nado Z, Sculley D, Nowozin S, Dillon JV, Lakshminarayanan B, Snoek J | 2019 | Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift | NeurIPS 2019 (arXiv comment) | 10.48550/arXiv.1906.02530 | https://arxiv.org/abs/1906.02530 ; https://arxiv.org/html/1906.02530v2 | abs + sections 3-4 | 16 corruptions × 5 intensities: "Classifiers on both datasets show poorer accuracy and calibration with increasing shift"; ECE, Brier, NLL; temperature scaling's low ECE does not survive increasing shift. **Accuracy and calibration degrade together under corruption.** |
| V2 | Hendrycks D, Dietterich T | 2019 | Benchmarking Neural Network Robustness to Common Corruptions and Perturbations | ICLR 2019 (arXiv comment) | 10.48550/arXiv.1903.12261 | https://arxiv.org/abs/1903.12261 | abs | ImageNet-C/P corruption benchmark. The abstract names no calibration metric; the body was NOT read, so "no calibration in ImageNet-C" is not asserted. |
| V3 | Lipton ZC, Wang Y-X, Smola A | 2018 | Detecting and Correcting for Label Shift with Black Box Predictors | ICML 2018 (arXiv comment) | 10.48550/arXiv.1802.03916 | https://arxiv.org/abs/1802.03916 | abs | BBSE: estimating and correcting label (prior) shift from a black-box predictor. |
| V4 | Saerens M, Latinne P, Decaestecker C | 2002 | Adjusting the Outputs of a Classifier to New a Priori Probabilities: A Simple Procedure | Neural Computation 14(1):21-41 | 10.1162/089976602753284446 | https://api.crossref.org/works/10.1162/089976602753284446 | meta (+ abstract via search snippet) | EM re-estimation of new priors and adjustment of posteriors without retraining: the prior-shift correction this project's intercept component instantiates. |
| V5 | Alexandari A, Kundaje A, Shrikumar A | 2019 (v1) | Maximum Likelihood with Bias-Corrected Calibration is Hard-To-Beat at Label Shift Adaptation | ICML 2020 (arXiv comment) | 10.48550/arXiv.1901.06852 | export.arxiv.org API, id 1901.06852 | abs | EM prior adaptation works when the source model is calibrated first; names medical diagnosis prevalence change as the use case. |
| V6 | Godau P, Kalinowski P, Christodoulou E, Reinke A, Tizabi M, Ferrer L, Jäger P, Maier-Hein L | 2025 (arXiv 2023) | Navigating prevalence shifts in image analysis algorithm deployment (arXiv title: Deployment of Image Analysis Algorithms under Prevalence Shifts) | Medical Image Analysis 102:103504 | 10.1016/j.media.2025.103504 ; arXiv 2303.12540 | https://api.crossref.org/works/10.1016/j.media.2025.103504 ; https://arxiv.org/abs/2303.12540 ; https://arxiv.org/html/2303.12540v2 | meta (journal) + full (arXiv v2) | 30 medical image classification tasks. Prevalence shift is **simulated by subsampling** real test sets (imbalance ratio 1-10). Prevalence-aware re-weighting keeps miscalibration "constantly close to 0"; temperature scaling alone "is not sufficient under prevalence shifts". The literature review found 1 of 53 works mentioning re-calibration. |
| V7 | Ma W, Chen C, Zheng S, Qin J, Zhang H, Dou Q | 2022 | Test-time Adaptation with Calibration of Medical Image Classification Nets for Label Distribution Shift | MICCAI 2022 (arXiv comment) | 10.48550/arXiv.2207.00769 | https://arxiv.org/abs/2207.00769 | meta | Label-distribution shift with calibration in medical image classification. Metadata only; not cited for results. |
| V8 | Pampari A, Ermon S | 2020 | Unsupervised Calibration under Covariate Shift | arXiv (submitted to UAI 2020) | 10.48550/arXiv.2006.16405 | export.arxiv.org API, id 2006.16405 | abs | "calibration is brittle and can be easily lost under minimal covariate shifts". |
| V9 | Guo C, Pleiss G, Sun Y, Weinberger KQ | 2017 | On Calibration of Modern Neural Networks | ICML 2017 (arXiv comment) | 10.48550/arXiv.1706.04599 | export.arxiv.org API, id 1706.04599 | abs | Modern networks are poorly calibrated; post-hoc temperature scaling. Background only. |
| V10 | Flores GA, Smith AH, Fukuyama JA, Wilson AC | 2025 | Aligning Evaluation with Clinical Priorities: Calibration, Label Shift, and Error Costs | arXiv preprint | 10.48550/arXiv.2506.14540 | export.arxiv.org API, id 2506.14540 | abs | Accuracy and AUC-ROC "fail to adequately reflect" calibration, robustness to distribution shift and asymmetric error costs; an evaluation framework that accounts for uncertainty in class prevalence. |
| V11 | Lin X, Ren H, Sun C, Chen Y | 2026 | CRS-Bench: A Reference-Relative Reliability Benchmark for Medical Image Encoders | arXiv preprint (submitted to WACV 2027) | 10.48550/arXiv.2608.22059 | https://arxiv.org/abs/2608.22059 ; https://arxiv.org/html/2608.22059 | full body (appendix not read) | "corruption can preserve discrimination while degrading confidence"; "class ranking can remain useful while probability estimates degrade"; discrimination loss vs calibration loss r = 0.63 over 43 cells. The design has 5 perturbation types × 3 severities, but **results are reported only in aggregate: per-type and per-severity results are not reported, and no type is named as rank-preserving or not.** |
| V12 | Nazim-E-Alam | 2026 | Cross-dataset transportability of pediatric chest X-ray deep learning across three countries: discrimination, calibration, operating-point failure, and limited-label recovery | arXiv preprint (the full text names Computer Methods and Programs in Biomedicine; not confirmed as published) | 10.48550/arXiv.2609.05140 | https://arxiv.org/abs/2609.05140 ; https://arxiv.org/html/2609.05140v1 | full body | Three-country transfer: AUROC 0.798 with ECE 0.258 (Bangladesh); AUROC 0.742 with slope 0.196 (Vietnam); "AUROC alone can mischaracterize deployment performance"; operating points fail. **No prior/prevalence decomposition** of the miscalibration, although cohort prevalence ranges from 15.8% to 73.0%. |
| V13 | Van Calster B, Nieboer D, Vergouwe Y, De Cock B, Pencina MJ, Steyerberg EW | 2016 | A calibration hierarchy for risk models was defined: from utopia to empirical data | J Clin Epidemiol 74:167-76 | 10.1016/j.jclinepi.2015.12.005 | PubMed PMID 26772608 | abs | Mean / weak / moderate / strong calibration; moderate calibration guarantees non-harmful decisions; flexible calibration assessment is problematic in small validation sets. |
| V14 | Van Calster B, McLernon DJ, van Smeden M, Wynants L, Steyerberg EW (STRATOS TG6) | 2019 | Calibration: the Achilles heel of predictive analytics | BMC Med 17:230 | 10.1186/s12916-019-1466-7 | PubMed PMID 31842878 | abs | Calibration "receives little attention"; poorly calibrated algorithms can be harmful for decisions; calibration curves need large samples. |
| V15 | Christodoulou E, Ma J, Collins GS, Steyerberg EW, Verbakel JY, Van Calster B | 2019 | A systematic review shows no performance benefit of machine learning over logistic regression for clinical prediction models | J Clin Epidemiol 110:12-22 | 10.1016/j.jclinepi.2019.02.004 | PubMed PMID 30763612 | abs | In 71 clinical ML studies, calibration was not addressed in 79% and AUC was used in 90%: the AUC-only habit is field-wide, not specific to anaemia. |
| V16 | Steyerberg EW, Vergouwe Y | 2014 | Towards better clinical prediction models: seven steps for development and an ABCD for validation | Eur Heart J 35(29):1925-31 | 10.1093/eurheartj/ehu207 | PubMed PMID 24898551 | abs | External validation by A = calibration-in-the-large, B = calibration slope, C = concordance, D = decision-curve usefulness. **This project's primary metric pair (a, b) plus AUROC plus net benefit is the ABCD, unchanged.** |
| V17 | Debray TPA, Vergouwe Y, Koffijberg H, Nieboer D, Steyerberg EW, Moons KGM | 2015 | A new framework to enhance the interpretation of external validation studies of clinical prediction models | J Clin Epidemiol 68(3):279-89 | 10.1016/j.jclinepi.2014.06.018 | PubMed PMID 25179855 | abs | Reproducibility-to-transportability scale via case-mix differences; interpret validation performance in light of case mix; then update the model. |
| V18 | Riley RD, Ensor J, Snell KIE, Debray TPA, Altman DG, Moons KGM, Collins GS | 2016 | External validation of clinical prediction models using big datasets from e-health records or IPD meta-analysis: opportunities and challenges | BMJ 353:i3140 | 10.1136/bmj.i3140 | PubMed PMID 27334381 | abs only (short) | Validation across clustered big data (multiple centres). Cited for the cluster-level validation design only; heterogeneity specifics not read. |
| V19 | Davis SE, Lasko TA, Chen G, Siew ED, Matheny ME | 2017 | Calibration drift in regression and machine learning models for acute kidney injury | JAMIA 24(6):1052-61 | 10.1093/jamia/ocx030 | PubMed PMID 28379439 | abs | **Real data, 9 years: "Discrimination was maintained for all models. Calibration declined"; changes in outcome rate were "strongly linked to increasing overprediction."** This is Claim 1's pattern plus a prior-shift mechanism, over time rather than across sites. |
| V20 | Vickers AJ, Elkin EB | 2006 | Decision curve analysis: a novel method for evaluating prediction models | Med Decis Making 26(6):565-74 | 10.1177/0272989X06295361 | PubMed PMID 17099194 | abs | Net benefit across threshold probabilities: the source of this project's net benefit and decision curves. |
| V21 | Hoessly L | 2026 | Why decision curves go above or below treat-all and treat-none: a PPV- and calibration-based guide for clinical prediction models | arXiv preprint | 10.48550/arXiv.2603.26184 | export.arxiv.org API, id 2603.26184 | abs | Net benefit expressed through PPV and observed event rates in threshold groups (calibration at the threshold). |
| V22 | Zech JR, Badgeley MA, Liu M, Costa AB, Titano JJ, Oermann EK | 2018 | Variable generalization performance of a deep learning model to detect pneumonia in chest radiographs: A cross-sectional study | PLoS Med | 10.1371/journal.pmed.1002683 | PubMed PMID 30399157 (esummary) | meta + abs (AUC mentioned) | PLoS Med 15:e1002683. External-site performance drop and hospital-system detection from radiographs (abstract-level claim). Full author list confirmed against the NCBI esummary record. |
| V23 | Badgeley MA, Zech JR, Oakden-Rayner L, Glicksberg BS, Liu M, Gale W, McConnell MV, Percha B, Snyder TM, Dudley JT | 2019 | Deep learning predicts hip fracture using confounding patient and healthcare variables | NPJ Digit Med 2:31 | 10.1038/s41746-019-0105-1 | PubMed PMID 31304378 | abs | **Scanner model AUC 1.00, scanner brand 0.98 vs fracture 0.78; fracture AUC 0.52 once patient and process variables are balanced.** The image encodes acquisition better than pathology. |
| V24 | DeGrave AJ, Janizek JD, Lee S-I | 2021 | AI for radiographic COVID-19 detection selects shortcuts over signal | Nat Mach Intell 3:610-619 | 10.1038/s42256-021-00338-7 | https://api.crossref.org/works/10.1038/s42256-021-00338-7 | meta (+ press summaries) | Dataset-of-origin shortcuts in COVID radiograph classifiers. |
| V25 | Gichoya JW, Banerjee I, Bhimireddy AR, … Zhang H (23 authors) | 2022 | AI recognition of patient race in medical imaging: a modelling study | Lancet Digit Health 4(6):e406-e414 | 10.1016/S2589-7500(22)00063-2 | PubMed PMID 35568690 | abs | Models recover non-clinical attributes from images (AUC 0.81-0.99), robustly to corruption. |
| V26 | Geirhos R, Jacobsen J-H, Michaelis C, Zemel R, Brendel W, Bethge M, Wichmann FA | 2020 | Shortcut learning in deep neural networks | Nat Mach Intell 2:665-673 | 10.1038/s42256-020-00257-z | https://api.crossref.org/works/10.1038/s42256-020-00257-z | meta | General shortcut-learning framing. |
| V27 | Oakden-Rayner L, Dunnmon J, Carneiro G, Ré C | 2019 | Hidden Stratification Causes Clinically Meaningful Failures in Machine Learning for Medical Imaging | ML4H at NeurIPS 2019 (extended abstract) | 10.48550/arXiv.1909.12475 | export.arxiv.org API, id 1909.12475 | abs | High overall performance hides failure on subsets (performance, not calibration). |
| V28 | Modenesi B, Chen T, Najafzadehkhoei S, Wang L, Diwan A, Knudsen B | 2026 | Where Is a Prediction Model Miscalibrated, and for Whom? Local Audits in Outcome-Learned Pockets | arXiv preprint | 10.48550/arXiv.2611.02639 | export.arxiv.org API, id 2611.02639 | abs | "Overall and group-level averages, and ranking metrics such as the AUC, can hide sets of observations for which a prediction model systematically over- or under-predicts." |
| V29 | Matsubara T, Tax N, Mudd R, Guy I | 2023 | TCE: A Test-Based Approach to Measuring Calibration Error | arXiv preprint (a PMLR v216 / UAI 2023 listing appeared in search results but was NOT opened) | 10.48550/arXiv.2306.14343 | export.arxiv.org API, id 2306.14343 | abs | Proposes a calibration error with "a consistent scale that is unaffected by class imbalance", motivated by existing metrics' prevalence-dependent scale. |
| V30 | Reinke A, Tizabi MD, Baumgartner M, … (Metrics Reloaded consortium) | 2024 | Understanding metric-related pitfalls in image analysis validation | Nat Methods 21:182-194 | 10.1038/s41592-023-02150-0 | https://api.crossref.org/works/10.1038/s41592-023-02150-0 | meta only | Metric pitfalls in image analysis, including prevalence dependence (from a search snippet only, not read). **Cite only for its existence until read.** |
| V31 | Fawcett T | 2006 | An introduction to ROC analysis | Pattern Recognition Letters 27:861-874 | 10.1016/j.patrec.2005.10.010 | https://api.crossref.org/works/10.1016/j.patrec.2005.10.010 | meta | Standard ROC reference (rank-based ROC/AUC). The monotone-invariance statement is textbook; this reference was checked only for metadata. |
| V32 | Tampu IE, Eklund A, Haj-Hosseini N | 2022 | Inflation of test accuracy due to data leakage in deep learning-based classification of OCT images | Sci Data 9:580 | 10.1038/s41597-022-01618-6 | export.arxiv.org API, id 2202.12267 (journal_ref and DOI fields) | abs | Improper (non-subject) splits inflate test accuracy. No calibration. |
| V33 | Trojani V, Bassi MC, Verzellesi L, Bertolini M | 2024 | Impact of Preprocessing Parameters in Medical Imaging-Based Radiomic Studies: A Systematic Review | Cancers 16(15):2668 | 10.3390/cancers16152668 | PubMed PMID 39123396 | abs | Radiomic feature values depend on preprocessing and acquisition (CT/MRI/CBCT/PET); 43 studies. |
| V34 | Felicetti F, Lamonaca F, Carnì DL, Costanzo S | 2026 | Image Quality Standardization in Radiomics: A Systematic Review of Artifacts, Variability, and Feature Stability | Sensors 26(3):1039 | 10.3390/s26031039 | PubMed PMID 41682554 | abs | 105 studies: noise, motion and acquisition parameters are major sources of radiomic feature instability. |
| V35 | Locks LM, Bhaise S, Dhurde V, Gugel A, Lauer J, Shah M, Goghari A, Hibberd PL, Patel A | 2024 | The prevalence of anemia during pregnancy and its correlates vary by trimester and hemoglobin assessment method in Eastern Maharashtra, India | Matern Child Nutr 20(4):e13684 | 10.1111/mcn.13684 | PubMed PMID 38943254 | abs | Same 200 women: first-trimester anaemia 51.1% by capillary HemoCue vs 37.5% by venous cyanmethaemoglobin; 56% of anaemic women had iron deficiency. **Confirms the CLAUDE.md figures.** |

### S2b. Anaemia image studies (area 8) and the competing works

| ID | Authors | Year | Title | Venue | DOI | Verified against | Content read | What it establishes |
|---|---|---|---|---|---|---|---|---|
| V36 | Ghahroudi MH et al. | 2026 | Applications of Machine Learning in Noninvasive Anemia Diagnosis: A Systematic Review Based on Cross-Industry … | Health Sci Rep | 10.1002/hsr2.73219 | PubMed PMID 42741536; PMC full text via efetch (PMC13572907) | full | Calibration is "not being efficiently utilized"; 46% high RoB in the analysis domain (mainly no optimism adjustment); "only a limited subset" externally validated; calls for "accurately calibrated models" for triage. **Confirms the CLAUDE.md characterisation; the "58 studies" count was not re-checked.** |
| V37 | Hong SG, Park SM, Kwon S, Sakthivel H, Leem JW, Steinhubl SR, Ngiruwonsanga P, Mangara J-LN, Twizere C, Kim YL | 2025 | Radiomic identification of anemia features in monochromatic conjunctiva photographs in school-age children | Biophotonics Discovery 2(2):022303 | 10.1117/1.BIOS.2.2.022303 | https://pmc.ncbi.nlm.nih.gov/articles/PMC12176424/ ; efetch PMC12176424 (PMID 40535314) | full | Published version confirmed (no newer version found). **No occurrence of "calibrat" in the full text**; metrics are AUC, DeLong, Kruskal-Wallis, ORs and Dice. CLAUDE.md "Related work" stands. |
| V38 | Islomova M (Zenodo creator); manuscript by Islomova, Nishanova and Qodirov | 2026 | Analysis code and plan: Hospital-level validation of smartphone image-based anaemia screening in pregnant women | Zenodo (software, MIT) | v1.0.0 10.5281/zenodo.24330157 (18 Nov 2026); v2 10.5281/zenodo.24528767 (25 Nov); v3 10.5281/zenodo.24628403 (28 Nov) | https://zenodo.org/records/24330157 ; /24528767 ; /24628403 | record pages (code read in Phase 3) | v3 is the latest (no newer-version banner). The manuscript is still described as "under review"; **no formal publication or preprint was found (web, extended).** A v1.0.0 record (24330157) not previously logged exists. The v3 description still lists Eyes-Defy files that are absent from the v3 file list. |
| V39 | Liao H-C, Tsai D-J, Chang S-Y, Lin C, Lin S-H, Fang W-H | 2026 | Chest-X-ray based deep feature-driven framework for anemia detection insights from a large hospital cohort | BioData Min 19(1) | 10.1186/s13040-026-00588-4 | PubMed PMID 42711719; PMC full text via efetch (PMC13555854) | full (main text; supplement not read) | n = 305,793; AUC 0.845 internal, 0.852 external; decision curves; "Following post-hoc recalibration" Brier 0.063 / scaled Brier 0.21 (internal) and 0.063 / 0.23 (external), with calibration curves "tracking tightly". **Correction to CLAUDE.md (A7):** the main text does not say the recalibration was fitted SEPARATELY on each validation set. Its methods are in the supplement, which was not read. The CLAUDE.md wording "recalibrates post hoc and separately on each validation set" is therefore unconfirmed and is downgraded to "recalibrates post hoc; whether the recaliber was fitted on the external set is not stated in the main text". |
| V40 | Collings S, Thompson O, Hirst E, Goossens L, George A, Weinkove R | 2016 | Non-Invasive Detection of Anaemia Using Digital Photographs of the Conjunctiva | PLoS One 11(4):e0153286 | 10.1371/journal.pone.0153286 | PubMed PMID 27070544; PMC4829242 full text | full | Conjunctival erythema index with an in-frame colour card; sensitivity 93% → 57% from training to internal validation. "Calibration" = the colour card. |
| V41 | Mannino RG et al. | 2018 | Smartphone app for non-invasive detection of anemia using only patient-sourced photos | Nat Commun | 10.1038/s41467-018-07262-2 | PubMed esummary PMID 30514831; PMC6279826 full text | full | Fingernail app; "calibration" = per-patient personalised regression, not probability calibration. |
| V42 | Mannino RG et al. | 2025 | Real-world implementation of a noninvasive, AI-augmented, anemia-screening smartphone … | PNAS | 10.1073/pnas.2424677122 | PubMed esummary PMID 40359048; PMC12107174 full text | full | Real-world app use; "calibration" = personalisation with lab values (MAE, RMSE, LOA). |
| V43 | Das S et al. | 2024 | NiADA (Non-invasive Anemia Detection App), a Smartphone-Based Application With Artificial Intelligence … | Cureus | 10.7759/cureus.65442 | PubMed esummary PMID 39071070; PMC full text | full | The NiADA release (dataset registry: PENDING). No probability calibration. |
| V44 | Banerjee K et al. | 2025 | Advancing Accuracy in Non-invasive Hemoglobin Estimation: A Comparative Clinical Study … | Cureus | 10.7759/cureus.88435 | PubMed esummary PMID 40842783; PMC12367197 full text | full | NiADA v3: "well-calibrated" is used loosely of accuracy; no calibration metric is reported. |
| V45 | Wemyss TA et al. | 2025 | Diagnosing anaemia via smartphone colorimetry of the eye in a population of pregnant women | Physiol Meas | 10.1088/1361-6579/adab4d | PubMed esummary PMID 39819705 | meta | Metadata only (no PMC full text). |
| V46 | Wemyss TA et al. | 2025 | Pitfalls in Using Pallor of the Eye to Detect Anaemia with Digital Cameras | Annu Int Conf IEEE EMBS | 10.1109/EMBC58623.2025.11253991 | PubMed esummary PMID 41336428 | meta | Metadata only; title is directly relevant to Claim 3. **Read before any Claim 3 text is written.** |

### S2c. Area 8 calibration table: do anaemia image studies assess calibration?

Screen as described in S1. "Prob. calibration" means any assessment of whether predicted probabilities (or a risk
score) match observed frequencies: curve, slope, intercept, Brier, ECE, Hosmer-Lemeshow or recalibration. Every
record below was retrieved by PMID through NCBI esummary; DOIs are from that record.

| PMID | First author, year | Body site / modality | Source checked | Prob. calibration assessed? |
|---|---|---|---|---|
| 42510489 | Nakahara 2026 | palpebral conjunctiva (slit lamp) | full | No |
| 41951905 | Denis 2026 | bulbar conjunctiva video | abstract | Not in abstract |
| 41312895 | Deotale 2026 | palm, nail, conjunctiva | abstract | Not in abstract |
| 43125734 | Cui 2026 | fingernail | abstract | Not in abstract |
| 42230796 | Hefner 2026 | eyelid, fingernail (face images) | full | No (the only "Platt" hit was an affiliation, Hasso-Plattner) |
| 41419564 | Ramos-Soto 2025 | conjunctiva, sclera | full | No |
| 40915068 | Camporeale 2025 | (Hb estimation, ViT) | abstract | Not in abstract |
| 40842783 | Banerjee 2025 | palpebral conjunctiva (NiADA) | full | No |
| 40535314 | Hong 2025 | conjunctiva (grey-level radiomics) | full | No |
| 40345683 | Sakthivel 2025 | conjunctiva (BMJ Open) | full | No |
| 39973037 | Sehar 2025 | conjunctiva | full | No |
| 39160365 | Lin 2025 | multiple body parts | abstract | Not in abstract |
| 40359048 | Mannino 2025 | fingernail | full | No (personalised regression) |
| 40928272 | Fu 2025 | tongue, face | abstract | Not in abstract |
| 39819705 | Wemyss 2025 | eye (pregnant women) | abstract | Not in abstract |
| 41336428 | Wemyss 2025 | eye (pitfalls) | abstract | Not in abstract |
| 40910296 | Arunnagiri 2025 | conjunctiva + spacer | full | No |
| 39024119 | Kato 2024 | palpebral conjunctiva | abstract | Not in abstract |
| 39640961 | Gordon 2024 | HEMO-AI | full | No |
| 39452408 | Berghout 2024 | (joint image processing) | full | No |
| 39358394 | Yakimov 2024 | skin and nails (dataset paper) | full | No |
| 39071070 | Das 2024 | conjunctiva (NiADA) | full | No |
| 38951831 | Chen 2024 | smartphone images | full | No |
| 38739605 | Zhao 2024 | conjunctiva | full | No |
| 38025943 | Mansour 2023 | lip mucosa | full | No |
| 37838394 | Çuvadar 2023 | conjunctiva | abstract | Not in abstract |
| 36867642 | Wemyss 2023 | face | full | No |
| 36710064 | Dimauro 2023 | conjunctiva | abstract | Not in abstract |
| 36949164 | Haggenmüller 2023 | smartphone (Bihar) | full | No |
| 36694237 | Appiahene 2023 | conjunctiva, palm, nail | full | No |
| 36530714 | Chen 2022 | (two-stage Hb) | full | No |
| 34260592 | Suner 2021 | conjunctiva | full | No |
| 33830065 | Hasan 2021 | (review of mobile Hb) | full | No |
| 33018380 | Hermoza 2020 | photographs | abstract | Not in abstract |
| 31694276 | Lobbes 2019 | sclera | full | No |
| 29758979 | Muthalagu 2018 | (screening tool) | abstract | Not in abstract |
| 30514831 | Mannino 2018 | fingernail | full | No (personalised regression) |
| 30815094 | Hasan 2018 | fingertip video (SmartHeLP) | abstract | Not in abstract |
| 29065671 | Chen 2017 | conjunctiva | full | No |
| 29060365 | Wang 2017 | fingertip (flash) | abstract | Not in abstract |
| 28110719 | Chen 2016 | palpebral conjunctiva | abstract | Not in abstract |
| 27070544 | Collings 2016 | conjunctiva | full | No (colour card) |
| 42711719 | Liao 2026 | **chest X-ray** (not a surface image) | full (main) | **Yes**: post-hoc recalibration, Brier and scaled Brier, calibration curves (see V39) |

**Result.**
- **0 of 26** full-text surface-image anaemia studies (conjunctiva, nail, palm, tongue, sclera, lip, face) assess
  probability calibration in any form.
- None of the 16 abstract-only records mentions it.
- The one anaemia-imaging study found that does assess it uses chest X-ray (Liao 2026).
- This agrees with the systematic review (V36).
- The remaining 26 of the 68 retrieved records were off-topic: veterinary FAMACHA (4), case reports, PPG/spectroscopy
  or biosensor devices, other diseases, and non-systematic reviews.

---

## S3. UNVERIFIED — DO NOT CITE

| U | What it is believed to be | Where the belief came from | Why verification failed |
|---|---|---|---|
| U1 | **Desai et al. 2026**, "Smartphone-based Non-Invasive Classification of Anemia Severity using Deep Learning: A Cross-Sectional Study in Rural India" (MAE 1.12 g/dL; any-anaemia sens/spec 70%; claims robustness across lighting, skin tone and phone). **Named in CLAUDE.md as one of the two published claims this project re-examines.** | CLAUDE.md (earlier sessions) | No PubMed record (query `Desai smartphone anemia severity deep learning rural India`: 0 hits). The web search on the exact title found no such paper. The closest real items were a SEWA Rural medRxiv **protocol** (10.1101/2025.04.10.25325591, seen in results, not opened) and a March 2026 news report naming Dr Shrey Desai of SEWA Rural. **The paper, its numbers and its robustness claim are unverified.** Until a primary record is retrieved, CLAUDE.md must not present them as a published claim (A7, declared in the adherence section). |
| U2 | "The Calibration Transfer Gap" (Research Square rs-11014477) | Phase 6 web search (summary carried over) | The PDF was fetched but its text was not extractable (compressed stream; no PDF library in the venv, and none added). Title, authors and claims are unknown. |
| U3 | "Calibration failure and limited-label recalibration of retinal image classifiers under dataset shift" | Phase 6 web search (ResearchGate 416494889) | ResearchGate returned HTTP 403. No author, venue or DOI obtained. |
| U4 | Garcia-Casal et al. 2023, *Ann NY Acad Sci*, history of the WHO Hb cutoffs (1968 expert group) | CLAUDE.md | PubMed: the title/journal query returned 0; an author query returned an unrelated Lancet Haematology paper (Ohuma et al. 2023, on which Garcia-Casal is a co-author). Not the cited paper. |
| U5 | HemoCue capillary vs venous agreement figures (CI width < 3 g/L venous; ≥ 12 g/L capillary; device bias up to 4 g/L) and "national surveys differed by median 16 pp (range 1-31)" | CLAUDE.md | The sources are not named in CLAUDE.md; not searched this phase. Only the Locks 2024 figures (V35) are verified. |
| U6 | Hébert-Johnson et al. 2018, multicalibration | Phase 6 search snippet (cited by a fairness paper) | The arXiv ID tried (1711.08536) belongs to an unrelated paper (Shankar et al.). Not retrieved. |
| U7 | Pfohl et al., *Scientific Reports* (2022?), subgroup calibration as a fairness criterion | Phase 6 search snippet (dspace.mit.edu PDF s41598-022-07167-7) | Snippet only; record not opened. |
| U8 | JMIR preprint 113449: pooled mammography model with near-perfect aggregate calibration (slope 0.97, ECE 0.015) hiding age-dependent miscalibration | Phase 6 search snippet | The preprint server showed a "Maintenance Notice"; not read. |
| U9 | Podkopaev & Ramdas 2021; Park et al. 2020 (label-shift calibration / PAC prediction sets) | Phase 6 plan (from memory) | Not searched; named from memory only. |
| U10 | Matsubara et al., TCE, published in PMLR v216 (UAI 2023) | Search result listing | Listing seen, not opened. The arXiv record (V29) is verified; the venue is not. |
| U11 | Nazim-E-Alam 2026 as published in *Computer Methods and Programs in Biomedicine* | Text inside the arXiv HTML | Journal record not found; cite as an arXiv preprint (V12). |
| U12 | Content of Hendrycks & Dietterich beyond the abstract (whether any calibration metric appears) | — | Body not read. V2 is cited only for the benchmark itself. |

Counts: **46 verified** citations in S2a/S2b (V1-V46), plus **34** further PubMed-verified anaemia records that appear
only in the S2c screen table (43 rows in S2c; 9 overlap with V-rows): **80 verified records in total**. **12 unverified** items (U1-U12).

---

## S4. Verdicts on the project's findings F1-F10

Scale: **ESTABLISHED** (the finding, as a general proposition, is in the verified literature); **PARTIALLY
ESTABLISHED** (the mechanism or a near variant is established, but a specific element is not found); **NOVEL AS FAR
AS SEARCHED** (no verified source found, within the declared coverage limits).

| F | Finding (project) | Verdict | Basis |
|---|---|---|---|
| F1 | AUROC is exactly invariant to monotone score-space distortion, so it is blind to calibration failure of that form | **ESTABLISHED** | AUROC is a rank statistic, as standard ROC theory sets out (V31, metadata). In real data, discrimination was maintained while calibration drifted (V19). Clinical prediction already treats calibration as a separate validation axis (V13, V14, V16). Medical-imaging restatements appeared in 2026 (V11, V12). The project's Phase 4 proof is a correct unit test of a known identity, not a discovery. |
| F2 | ECE falls with prevalence at fixed miscalibration, so raw cross-domain ECE comparison misleads | **ESTABLISHED** | The prevalence-dependent scale of calibration-error metrics motivates V29. Prevalence dependence of Brier-type metrics appears in V30 (per search snippet; not read). The project's Phase 4 table is a confirmation. |
| F3 | Pooled evaluation shows good calibration while per-stratum errors of opposite sign cancel | **ESTABLISHED** | V28 states it directly for calibration. Hidden stratification (V27) is the performance analogue. Mean calibration vs moderate calibration (V13) is the formal version. Cluster-level validation is recommended (V18). The project's Phase 5 synthetic demo illustrates a known effect. |
| F4 | Leakage (augment-then-split) inflates AUROC (+0.069) **and** flatters the calibration slope (0.54 → 0.91) | **PARTIALLY ESTABLISHED** | The AUROC/accuracy inflation is established (V32; the web search found many medical-imaging reports). **The calibration half (leakage making an overfit model look calibrated) was not found** in two targeted searches. It is NOVEL AS FAR AS SEARCHED, with two caveats: it rests on Girija, a dataset excluded for screening claims (B6), and it is a linear model. |
| F5 | Moving the anaemia cutoff (12.0/12.5/13.0) moves AUROC ≤ 0.03 while sensitivity nearly triples | **PARTIALLY ESTABLISHED** | Threshold- and prevalence-dependence of sensitivity, specificity and accuracy is textbook. Reference-standard method changes prevalence by 13.6 pp in the same women (V35). A paper showing AUROC stable vs sensitivity unstable under a change of the *reference* threshold was not found. Caveat: measured on Girija only (diagnostic, B6) and at a heaped Hb value. |
| F6 | The prior-shift intercept is predicted from prevalence and recovered (−2.21 observed vs −2.38 predicted); prevalence correction alone removes 72% of ICI | **PARTIALLY ESTABLISHED** | The correction is established (V3, V4, V5). Prevalence-aware adjustment restoring calibration on medical images is shown (V6), but under **simulated** subsampling, not a natural between-site shift. Prior shift driving over-prediction in real data is shown over time (V19). Not found: a predicted-vs-observed intercept decomposition on a **natural** cross-site medical-imaging shift; V12 has the shift and no decomposition. Caveat (A5): in the pilot the source model had no discrimination (AUROC 0.505). Its predictions were near-constant, so recovering the intercept is close to arithmetic on prevalences. This weakens F6 as evidence. |
| F7 | Strong chromatic shift breaks ranking as well as calibration (ΔAUROC −0.10 to −0.31) | **ESTABLISHED** | Under 16 corruption types × 5 severities, accuracy and calibration degrade together with severity (V1). Calibration is lost under minimal covariate shift (V8). The project's anaemia-specific magnitudes are new numbers for a known phenomenon. They are also the reason Claim 1's real-image prediction failed (Phase 4). |
| F8 | Regime boundary with dose-response: mild shift preserves ranking and moves calibration; strong shift breaks both | **PARTIALLY ESTABLISHED** | **Both regimes are documented:** "corruption can preserve discrimination while degrading confidence" (V11); accuracy and calibration both degrade with severity (V1); discrimination and calibration loss are only moderately correlated (r = 0.63, V11). Not found: a characterisation of **where** the boundary lies by perturbation type and magnitude, or a predictor of which side a shift falls on. V11 had the type × severity design but reported only aggregates. In the project, this was observed post hoc on the frozen Phase 4 battery (exploratory). |
| F9 | The image model encodes acquisition batch better than pathology (raw score separates Italy batches at 0.756; the India model's anaemia AUROC is 0.505) | **ESTABLISHED** | Scanner AUC 1.00 vs fracture 0.78, falling to 0.52 when confounders are balanced (V23). Also V22, V24, V25, V26. **On this very dataset**, Islomova et al. recognised site from colour at AUROC 0.998 and found the Italy 1-31 batch first (V38; Phase 3 record). |
| F10 | Chromatic features carry the shift; structural features are more stable under acquisition variation (Claim 3; not run) | **NOVEL AS FAR AS SEARCHED** (for anaemia imaging), on an **ESTABLISHED** methodological base | Feature instability under acquisition variation is a mature radiomics topic (V33, V34; CT/MRI/PET). In anaemia imaging, the structural advantage is argued from principle only (V37). No study comparing colour against structural features under controlled acquisition shift was found (S2c screen; V36). V46 ("Pitfalls in using pallor…") was not read and may bear on the chromatic half. Untested here: no structural extractor exists yet. |

- **2026-12-10 (Phase 10.1, appended; verdicts above unchanged as written).** Godau et al. re-read (arXiv v2 full
  text; MedIA 2025 Crossref record; the ScienceDirect page refused access, so the extension's abstract was not read).
  Premise check: Godau is **V6 of this file** (Phase 6, full text read) and is reused in prior_art_v2; it was not
  missed, so no A7 entry is made. Re-grades: **F1 ESTABLISHED, unchanged** (Godau Sec. 3 calls AUROC and balanced
  accuracy "prevalence-independent metrics", shown in supplementary figures only). **F2 ESTABLISHED, unchanged**
  (Godau measures class-wise calibration error and Brier score, which grow with the development-to-deployment
  prevalence gap; it does not state that ECE depends on prevalence at fixed miscalibration, so it adds nothing beyond
  V29/V30). **F6 PARTIALLY ESTABLISHED, unchanged** (prevalence-aware re-calibration, weights P_dep/P_cal plus affine
  scaling with a bias term, is the operational form of the prior-shift intercept correction, shown under SIMULATED
  subsampling on 30 tasks; no predicted-vs-observed intercept and no natural between-site shift; acquisition shift is
  explicitly set aside). **F8 PARTIALLY ESTABLISHED, unchanged** (Godau has a dose-response over prior-shift magnitude,
  imbalance ratio 1-10, but prior shift alone leaves ranking intact by construction; no boundary between
  calibration-only and ranking-degrading shifts). **What remains of Claim 1's contribution:** not the prior-shift
  correction (established, V3-V6), but the first measurement of calibration transfer beside discrimination in
  surface-image anaemia screening (0 of 26 studies), on natural cross-site and real paired-device shifts where
  acquisition (covariate) shift and prior shift act together, the case Godau explicitly sets aside.

**Called out (ESTABLISHED): F1, F2, F3, F7, F9.** None of these can be presented as a contribution. They are the
known background against which the project's measurements are made. F1 in particular is the mathematical core of
Claim 1 as written in CLAUDE.md ("discrimination metrics are structurally blind…"), and it is textbook.

---

## S5. Novelty statement per claim

**Claim 1 (calibration transfers worse than discrimination; the field's metrics are structurally blind to it).**
- The contribution has **shrunk**, and the general proposition is not new.
  - That AUROC cannot see calibration failure is a property of a rank statistic (F1).
  - That discrimination can hold while calibration fails under shift is documented on real clinical data (Davis 2017,
    V19).
  - It is the reason clinical prediction validates with the calibration intercept, the slope, concordance and
    decision curves (Steyerberg & Vergouwe 2014, V16; Van Calster 2016/2019, V13, V14). This project's framing and
    primary metrics are **standard in clinical prediction modelling** and are only new to this imaging field.
  - In medical imaging, the same point was made in 2026 for chest X-ray transfer (V12) and for corruptions (V11).
- The project's own real-image evidence cuts against the strong form: strong chromatic shift broke ranking too (F7;
  Phase 4 FAILED prediction), and that, too, is the established behaviour (V1).
- What remains defensible:
  - (i) This is the first measurement of calibration under transfer in **surface-image anaemia screening**, a field in
    which 0 of 26 full-text studies screened, and the field's own systematic review, report no probability
    calibration (S2c, V36). This is a contribution of application and measurement, not of concept.
  - (ii) The prior-shift account of the transfer intercept in that setting (F6), with the caveat that the pilot's
    source model had no discrimination.
  - (iii) The decision cost in net-benefit terms.
- Claim 1 is stated as pre-registered and reported as tested (C1 decision below). Its novelty must be described in
  these narrower terms in any manuscript.

**Claim 2 (the label instrument is part of the domain).**
- **Partly established, with a narrower novel remainder.**
  - Established: the instrument and blood source change measured anaemia prevalence substantially in the same people
    (Locks 2024, V35).
  - Established: prevalence differences propagate into the calibration intercept and can be corrected from the priors
    alone (Saerens, V4; Lipton, V3; Alexandari, V5; Godau, V6; Davis, V19).
- Not found:
  - a decomposition, in image-based anaemia screening, of transfer miscalibration into a label-definition / prevalence
    component versus a covariate component;
  - an empirical demonstration that changing the Hb reference threshold or instrument leaves AUROC nearly fixed while
    moving operating-point metrics severalfold (F5).
- That decomposition is the novel part. Its current evidence is thin:
  - a Girija diagnostic (excluded dataset, B6);
  - an India → Italy pilot whose source model has no discrimination.
- The paired-instrument test the claim needs (capillary vs venous vs lab in the same people) requires SEWA, which is
  still pending. On current data, the claim's novel half is **untested**, not supported.

**Claim 3 (chromatic features carry the shift; structural features carry the physiology).**
- **Novel as far as searched**, and unchanged in size by this search.
  - No study in the anaemia-imaging literature screened here compares chromatic with structural/morphological features
    under acquisition shift.
  - The one study using non-colour features (Hong, V37) argues their robustness from principle, and its full text
    contains no calibration.
  - The general methodology (feature stability under acquisition variation) is established in radiomics (V33, V34),
    so the contribution is its application and the paired comparison, not the idea of measuring feature stability.
- **The novelty is not a result.** The claim is untested; at current sizes the test of record is untestable (R4).
- V46 must be read before Claim 3 is written.

---

## S6. Consequences for Phase 7 (Claim 1b) and Phase 8 (Claim 3)

**Phase 7: Claim 1b registration and test.**
- The regime boundary is **PARTIALLY ESTABLISHED** (F8). That both regimes exist is published:
  - ranking can survive while calibration fails (V11);
  - both can fail together, increasingly with severity (V1);
  - the two kinds of loss are only moderately correlated (V11).
- A Claim 1b phrased as "there is a regime where AUROC holds and calibration fails, and a regime where both fail"
  would therefore restate published findings and should not be registered in that form.
- Not found, and therefore the useful contribution: a **predictive** account of the boundary. That is, a pre-specified,
  label-free quantity, measurable before outcomes are seen, that predicts on which side of the boundary a given shift
  falls. The natural candidate follows directly from F1: **the rank preservation of the model's scores under the
  shift** (e.g. Spearman ρ between clean and shifted scores on the same images).
  - If ρ ≈ 1, the shift acts monotonically on the score, so AUROC is preserved by construction and any change is
    calibration.
  - As ρ falls, ranking must degrade.
- Claim 1b, registered as data-derived, would then predict:
  - ΔAUROC as a function of ρ;
  - the calibration change at fixed ρ ≈ 1;
  - both on **perturbation types outside the frozen Phase 4 battery**, so the test is out of sample.
- Two further elements, not found in the literature, should be pre-specified: the dose-response shape per perturbation
  family, and the matched-magnitude comparison against the between-dataset scale.
- CRS-Bench (V11) had the type × severity design and did not report per-type results. Per-type reporting is the gap.
- Phase 7 must cite V1 and V11 as the source of both regimes and claim only the predictive boundary.

**Phase 8: structural extractor and Claim 3 comparison.**
- The search leaves Claim 3's novelty intact (F10), but nothing found changes its power problem (R4).
- The feasible, outcome-free contribution is the **label-free feature-stability comparison under the same
  perturbations**: chromatic vs structural features, magnitude-matched, with the within-person indoor/outdoor repeats
  if SEWA arrives. It is the radiomics stability methodology (V33, V34) applied to the anaemia structural-vs-colour
  question that Hong et al. (V37) left unmeasured.
- The calibration-difference test of record remains the confirmatory route only where power permits.
- Phase 8 must:
  - read V46 (Wemyss 2025, "Pitfalls in using pallor of the eye…") and Hong in full before writing;
  - cite the radiomics stability reviews for method;
  - not claim that measuring feature stability is new.

---

## S7. Journal venues (recorded, not decided)

Recorded as options only. The fit notes come from the venues of verified papers in this document. No submission
policy, scope statement or impact metric was checked.

| Venue | Why it is a candidate | Verified paper of the same genre published there |
|---|---|---|
| Diagnostic and Prognostic Research / BMC Medicine | Calibration and validation methodology (STRATOS lineage) | V14 (BMC Med) |
| Journal of Clinical Epidemiology | Validation-methodology framing; Claim 1's framing is native there | V13, V15, V17 |
| npj Digital Medicine | Shortcut and transportability work on medical images | V23 |
| Medical Image Analysis | Prevalence shift and calibration in image classification | V6 |
| Physiological Measurement | Smartphone anaemia colorimetry, including its pitfalls | V45 |
| Health Science Reports | The field's systematic review appeared there | V36 |
| PLOS Digital Health / PLoS Medicine | Generalisation failure of imaging models | V22 (PLoS Med) |
| Scientific Data | Dataset-integrity findings (Phase 1-3 audits) as a separate data-quality note | V32 |

No choice is made here. The choice depends on Phase 7 and 8 outcomes and on whether SEWA arrives.

---

## Adherence (commitments A1-A8, B1-B12, C1-C3)

| Item | Status | Note |
|---|---|---|
| A1 | Verified (n/a in part) | No new result; verdicts that rest on project results restate their caveats (F4, F5, F6). |
| A2 | Verified | Each verdict carries its limitation in the same row (S4). |
| A3 | Verified, with declarations | Declared drift: (1) Claim 1's novelty has shrunk to an application-and-measurement contribution (S5); (2) the C1 decision recorded below adds Claim 1b and does not reformulate Claim 1. |
| **A4** | **DISCHARGED for the searched areas, with named residuals** | All ten areas were searched and recorded reproducibly (S1). Residuals: (a) U2 and U3 could not be retrieved (both bear on Claim 1/1b and must be retrieved before Phase 7 text is written); (b) V46 and V30 were verified as records but not read; (c) IEEE Xplore, ACM DL, Scopus and WoS were not searched directly; (d) the abstract-only anaemia records (16) were not full-text screened. A4 is discharged **for claim-writing in the searched areas**. It is reopened automatically for any new claim (Claim 1b, Phase 7) and for the two unretrieved leads. |
| A5 | Verified | Five findings are declared ESTABLISHED (F1, F2, F3, F7, F9) at full weight. The F6 weakness (no source discrimination) is stated. |
| A6 | n/a | No pipeline work. |
| **A7** | **Two errors in earlier project records, declared** | (1) **Desai et al. 2026** (CLAUDE.md, "specific published claims") could not be verified from any primary source (U1). It must not be presented as a published claim until a primary record is retrieved. CLAUDE.md is annotated accordingly. (2) **Liao et al. 2026:** the CLAUDE.md statement that they recalibrate "separately on each validation set" is not supported by the main text read here (V39) and is downgraded to unconfirmed. Also: Garcia-Casal 2023 (U4) and the HemoCue/survey figures (U5) in CLAUDE.md remain unverified. |
| A8 | Verified | Every search bears on Claim 1, 2 or 3; nothing new was opened. Venue notes (S7) are recorded, not pursued. |
| B1-B9 | Verified (n/a) | No dataset was touched. Girija-derived findings are labelled diagnostic (F4, F5; B6). |
| B10 | Verified | Absent SEWA, the Claim 2 and 3 statements say "untested", not "suspended". |
| B11 | Verified | Dataset limitations sit next to F4, F5 and F6. |
| B12 | Verified | Claim 2's novel half and Claim 3 are reported as untested/unanswered, not as supported-with-limitations. |
| C1 | Verified | The PI decision is recorded verbatim in CLAUDE.md. Claim 1 is unchanged; Claim 1b is added as registered-but-untested and data-derived. |
| C2, C3 | Verified | No change. |

Verification of this document: every V-row lists the URL it was checked against in this session; S3 lists every lead
that failed. No paper is named outside S2 and S3. No analysis was run; `data/` and `results/` were not modified.

---

## Phase 8.2 corrections (2026-12-09; appended, earlier text left as written, A7)

- **v1-U4 Garcia-Casal 2023: now VERIFIED** from the local PDF (one of the eleven foundational papers): Garcia-Casal MN,
  Dary O, Jefferds ME, Pasricha S-R. *Ann NY Acad Sci* 2023;1524:37-50, doi:10.1111/nyas.14996. The 1968 cutoff
  history (p2), HemoCue figures (p6) and survey gap (p7) are all in it, so **v1-U5 is VERIFIED** too. The earlier
  verdict was wrong because the search went to PubMed and Crossref without first checking the PI's local
  foundational PDFs. Catalogue: CLAUDE.md "Foundational papers: the eleven".
- **V39 Liao 2026:** a local PDF exists; main text checked (p10: "evaluated and optimized across the independent
  testing cohorts. Following post-hoc recalibration..."). The supplement is still unread, so the "recalibrated
  separately on each validation set" question stays OUTSTANDING.
  *2026-12-09, Phase 8.3 addendum (CLAUDE.md D-065):* PARTIALLY SUPPORTED by the main text: only post-recalibration
  Brier (0.06306 / 0.06326) and scaled Brier (0.21283 / 0.22516) are reported, none before recalibration; the fit data
  and whether each set was fitted separately remain in the unread supplement. Earlier wording here stays as written.
- **v1-U1 Desai et al. 2026:** verified ABSENT from the eleven foundational PDFs. DO NOT CITE. The figures trace to a
  secondary local "literature analysis" document (8 Dec 2026). The only real Desai item is the SEWA protocol, medRxiv
  doi:10.1101/2025.04.10.25325591 (2025, no results). See CLAUDE.md.

## Phase 8.6 addition (2026-12-10): radiomics-robustness check for Claim 3 (appended; earlier text unchanged)

Question: has any published work compared the stability of CHROMATIC features against STRUCTURAL (shape, texture,
topology) features on clinical photographs under photometric versus resolution/compression shifts? 12 searches (the
cap; 10 web, 2 PubMed), listed in `docs/phase_reports/phase8_6_inputs_for_claim3.md` section 7. Verification levels
use the S2 legend (abs = abstract or abstract-level summary only; meta = metadata).

| # | Authors | Year | Title | Venue | DOI | Verified via | Level | What it compares; verdict |
|---|---|---|---|---|---|---|---|---|
| (v2-V40) | Zwanenburg A, Leger S, Agolli L, Pilz K, Troost EGC, Richter C, Löck S | 2019 | Assessing robustness of radiomic features by image perturbation | Sci Rep 9:614 | 10.1038/s41598-018-36938-4 | PubMed PMID 30679599 (PMC6345842) | abs | Already v2-V40. CT, 4,032 morphological/statistical/texture features; perturbations = noise, translation, rotation, volume, contour (NO photometric, NO resolution/compression arm); ICC(1,1), robust if the 95% CI lower bound ≥ 0.90; NTCV/TCV/RNCV/RCV chains approximate test-retest. **ADJACENT (method of record for D-081).** |
| V47 | (PLOS ONE authors, not read) | 2025 | On the robustness of [18F]-FDG-PET radiomic features to variations in image acquisition and reconstruction settings: A phantom study | PLoS One (22 Oct 2025) | 10.1371/journal.pone.0335219 | web search result pages (PMC12543125, RePEc) | abs | PET phantom; shape and entropy features most robust; matrix size the most damaging parameter. Greyscale PET, no colour. **ADJACENT.** Author list not verified. |
| V48 | Mäenpää T, Pietikäinen M | 2004 | Classification with color and texture: jointly or separately? | Pattern Recognit 37(8):1629-1640 | 10.1016/j.patcog.2003.11.011 | dblp record; abstract-level summaries | abs | Natural colour textures (not clinical): adding colour to texture raises accuracy under static illumination but NOT under varying illumination. Classification accuracy, not feature stability; no resolution/compression arm. **ADJACENT (closest found):** the photometric half of the crossover is anticipated qualitatively outside medicine. |
| V49 | Andrade D, Gifford HC, Das M | 2025 | Assessment of Influencing Factors and Robustness of Computable Image Texture Features in Digital Images | Tomography 11(8):87 | 10.3390/tomography11080087 | MDPI / PMC12390353 result pages | abs | GLCM features vs quantisation, offset, ROI size in DBT; vendor post-processing shifts texture. No colour. **NOT RELEVANT** to the colour-vs-structure question (supports texture = Tier 3, not invariant). |

Seen but not added (title or snippet only, not verified, NOT to be cited): a 2015 arXiv study of colour texture
descriptors under controlled lighting variation (arXiv 1508.01108); a JPEG2000 pathology texture study (Diagn Pathol
2010, 5(Suppl 1):S15) reporting that texture descriptors are compression-sensitive; smartphone melanoma and wound
feature papers that use colour and texture features but do not measure their stability.

**Verdict: no SAME QUESTION hit.** Closest: V48 (colour vs texture under illumination, non-clinical, accuracy not
stability) and v2-V40 (perturbation-chain ICC, CT, no photometric or resolution arm).
**Narrowest accurate novelty statement for Claim 3 (as far as searched):** no published work found measures, on
clinical photographs of a pallor site, the stability of chromatic against structural features under BOTH photometric
and resolution/compression perturbations in a crossed design, or reports that stability beside each family's
discriminative signal. Feature-robustness testing by perturbation (Zwanenburg 2019) and the instability of colour
under illumination change in natural textures (Mäenpää 2004) are prior art and are cited, not claimed.

## Phase 10.1 addition (2026-12-10): Godau re-check, adjacent prior art for Claim 3, TRIPOD+AI (appended; earlier text unchanged)

**Searches:** 0 web-search queries (cap 10). **URL fetches (16):** arxiv.org/html/2303.12540v2; Crossref
10.1016/j.media.2025.103504; sciencedirect.com PII S1361841525000519 (403, not read); Crossref
10.1371/journal.pone.0257215 (429, not read); journals.plos.org article page of that DOI; Crossref
10.1007/s00454-006-1276-5; arxiv.org/abs/1912.06960; Crossref bibliographic query "What Else Can Fool Deep Learning
Addressing Color Constancy Errors"; bmj.com/content/385/bmj-2023-078378 (403); tripod-statement.org; the TRIPOD+AI
checklist PDF (tripod-statement.org, version 11-January-2024, read); the TRIPOD+AI supplement PDF (not decodable);
Crossref 10.1136/bmj-2023-078378; bmj.com/content/384/bmj-2023-074820 (403); PMC10777854 (browser check, not read);
Crossref 10.1136/bmj-2023-074820.

| # | Authors | Year | Title | Venue | DOI | Verified via | Level | Use |
|---|---|---|---|---|---|---|---|---|
| V6 (record) | Godau P, Kalinowski P, Christodoulou E, Reinke A, Tizabi M, Ferrer L, Jäger P, Maier-Hein L | 2025 | Navigating prevalence shifts in image analysis algorithm deployment | Med Image Anal 102:103504 (May 2025) | 10.1016/j.media.2025.103504 | Crossref (PII S1361841525000520) | meta | unchanged; the MICCAI 2023 version (arXiv 2303.12540) is the full text read. Workflow (Sec. 2.1): estimate deployment prevalences → prevalence-aware re-calibration → configure the validation metric with deployment prevalences → prevalence-aware decision rule → external validation (D-111) |
| V50 | Turkeš R, Nys J, Verdonck T, Latré S | 2021 | Noise robustness of persistent homology on greyscale images, across filtrations and signatures | PLoS ONE 16(9):e0257215 | 10.1371/journal.pone.0257215 | publisher page (Crossref rate-limited) | abs | ADJACENT (Claim 3): "The results show that the sensitivity to noise of PH is influenced by the choice of filtrations and persistence signatures, and in particular, that PH features are often not robust to noise in a classification task." Supports measuring, not assuming, structural robustness (§11, H3-T1) |
| V51 | Cohen-Steiner D, Edelsbrunner H, Harer J | 2007 | Stability of Persistence Diagrams | Discrete Comput Geom 37(1):103-120 | 10.1007/s00454-006-1276-5 | Crossref; author copy read in Phase 7.1 (source_verification_v1 S4.4) | full | ADJACENT (Claim 3): basis of check (a″) and of the 8-bit shortfall mechanism (D-108) |
| V52 | Afifi M, Brown MS | 2019 | What Else Can Fool Deep Learning? Addressing Color Constancy Errors on Deep Neural Network Performance | ICCV 2019, pp. 243-252 (arXiv 1912.06960) | 10.1109/ICCV.2019.00033 | arXiv abstract; Crossref bibliographic search (top hit) | abs | ADJACENT (Claim 3 limitation, D-109): proposes "a novel augmentation method ... that can emulate accurate color constancy degradation". The abstract does not describe the emulation pipeline; the statement that in-camera WB acts before the sRGB rendering is general camera-pipeline background, not a quote from this paper, until the full text is read |
| V53 | Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, et al. (29 authors) | 2024 | TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods | BMJ 385:e078378 | 10.1136/bmj-2023-078378 | Crossref; checklist PDF read | full (checklist) | Claim 1 audit framing (below). Crossref lists a correction (10.1136/bmj.q902), not read |
| V54 | Riley RD, Archer L, Snell KIE, Ensor J, Dhiman P, Martin GP, Bonnett LJ, Collins GS | 2024 | Evaluation of clinical prediction models (part 2): how to undertake an external validation study | BMJ 384:e074820 | 10.1136/bmj-2023-074820 | Crossref | meta | NOT used for any claim: the full text was unreachable, so no sentence stating calibration as a minimum requirement could be quoted |

**TRIPOD+AI item 12e (verbatim, checklist version 11-January-2024; METHODS, "Analytical methods"; D;E):** "Specify all
measures and plots used (and their rationale) to evaluate model performance (e.g., discrimination, calibration,
clinical utility) and, if relevant, to compare multiple models". Related results item 23a (D;E, "Model performance"):
"Report model performance estimates with confidence intervals, including for any key subgroups (e.g.,
sociodemographic). Consider plots to aid presentation." **Framing for the 26-study audit (S2c):** "proportion meeting
the calibration part of TRIPOD+AI item 12e". Caveat, stated with it: 12e is a reporting item that names calibration
as an example ("e.g."), not a mandate to assess it; the framing measures whether a calibration measure was specified
and reported, which is what S2c recorded (0 of 26).

## Phase 12 additions (2026-12-12, D-131; Claim 1 v2)

Local check first (A4 rule): Roschewitz et al. 2023 (UPA) is already verified as v2-decomposition V16 and in
`docs/source_verification_v1.md` S2.3 (no A7 gap); Van Calster et al. 2019 is V14; Saerens et al. 2002 is V4 (the EM
prior correction used in Claim 1 v2 §4 A); Mannino et al. 2018 is V41 ("calibration" = per-patient personalised
regression, not probability calibration). One new entry, verified on PubMed (PMID 34270591, PMC8284642):

| ID | Authors | Year | Title | Venue | DOI | Source of verification | Read | Use |
|---|---|---|---|---|---|---|---|---|
| V55 | Young MF, Raines K, Jameel F, Sidi M, Oliveira-Streiff S, Nwajei P, McGlamry K, Ou J, Oladele A, Suchdev PS | 2021 | Non-invasive hemoglobin measurement devices require refinement to match diagnostic performance with their high level of usability and acceptability | PLoS One 16(7):e0254629 | 10.1371/journal.pone.0254629 | PubMed metadata (PMID 34270591) | abs | ADJACENT (Claim 1 mechanism, device axis): 299 refugees, the same smartphone Hb app on two phones had different bias (Apple −1.6 g/dL, Android −0.7 g/dL, SD 2.0 each) and different operating points (sensitivity / specificity 63.9 / 48.2% vs 36.1 / 67.6%). Device-specific bias moves a fixed threshold's operating point; reports bias and sensitivity / specificity, not probability calibration. |

**Novelty position of Claim 1: unchanged.** None of the five measures probability calibration under transfer in
surface-image anaemia screening; Young 2021 adds a published device-dependent operating-point shift (the mechanism
Collings shows in Claim 1 v2 analysis B), and Roschewitz 2023 remains the label-free repair precedent in medical
imaging (UPA, CDF matching of outputs), the closest prior art to the analysis B alignment.
