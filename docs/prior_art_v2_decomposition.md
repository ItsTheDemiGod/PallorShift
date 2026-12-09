# Prior art search v2: score-displacement decomposition (Phase 7; A4 reopened for Claim 1b)

Date of search: **2026-12-09**. Documentation only: no model fitted; `data/` not read or written; `results/` not
modified. Companion to `docs/prior_art_v1.md`; v1 IDs are cited as "v1-Vn".

Citation rule as in v1. Every paper in S2 was retrieved from a primary record in this session, and its verification
URL is given. The "Read" column says how much was read: **meta** = bibliographic record; **abs** = abstract;
**full** = the relevant body text. A paper is used only for what was read. Leads that could not be verified are in S3.
Desai et al. 2026 was not re-attempted, on instruction; it is being checked by the PI and remains DO NOT CITE (v1 U1).

**The idea under test.** For a linear model, the score is s = w·f.
- A perturbation moves the features from f to f′, so the score becomes s′ = s + Δ, with Δ = w·(f′ − f).
- Regress Δ on s: Δ = α + βs + ε.
  - If Var(ε) ≈ 0 and β ≈ 0, the shift is a pure translation: only calibration moves.
  - If Var(ε) ≈ 0 and β > −1, the score map is monotone (affine): slope and intercept move, and ranking is kept.
  - If Var(ε) is large, score-level noise is added: ranking degrades.
- The proposed label-free predictor is r = Var(ε)/Var(s). It is computed from w, f and f′ only, and predicts whether
  a shift breaks discrimination or only calibration.

---

## S1. Search record

Engines:
- web search (general engine; "standard"/"extended" modes);
- arXiv export API (`export.arxiv.org/api/query?id_list=…`), one batch of 32 IDs and one of 4;
- arXiv HTML (ar5iv) for full text;
- Crossref REST (`api.crossref.org/works/<doi>` and `works?query.bibliographic=`);
- NCBI E-utilities (`efetch db=pubmed rettype=abstract`) and the PMC ID converter;
- PubMed connector.

All queries were run on 2026-12-09.

| # | Area | Engine | Query (verbatim) | Leads obtained |
|---|---|---|---|---|
| 1 | Label-free performance estimation | Web (extended) | `label-free prediction whether distribution shift degrades discrimination or only calibration linear model score shift weight vector` | Flühmann 2025 (2507.22776); Podkopaev 2021 (not pursued: conformal coverage); no direct match |
| 1 | Label-free performance estimation | Web (extended) | `unsupervised estimation of AUROC and calibration error under dataset shift without labels medical imaging performance estimation` | Popordanoska 2023/LaSCal; Roschewitz 2023 (UPA); retinal lead (U2) |
| 1 | Label-free performance estimation | Web | `predicting out-of-distribution accuracy unlabeled data average thresholded confidence agreement on the line survey` | Garg 2022 (ATC); Baek 2022 (AoL); Yu 2024 survey |
| 1 | Label-free performance estimation | Web (extended) | `predict AUROC degradation from rank correlation between clean and perturbed model scores without labels corruption robustness` | Wei 2026 (paired evaluations); 2605.07551 (U4); no direct match |
| 1 | Label-free performance estimation | arXiv API | id_list incl. `2201.04234, 2206.13089, 2107.04649, 2106.13799, 2007.02915, 2107.03315, 2207.09957, 2507.22776, 2403.01874` | all resolved to the expected titles |
| 2 | Label-free calibration prediction | Web | `estimate calibration error on unlabeled target domain without labels predict miscalibration under covariate shift` | Park 2020; Wang 2020; Gong 2021; PseudoCal; 2605.21552, 2409.04241 (U5, U6) |
| 2 | Label-free calibration prediction | Web | `LaSCal label-shift calibration without target labels NeurIPS 2024 Popordanoska` | LaSCal venue (U1) |
| 2 | Label-free calibration prediction | arXiv API | id_list incl. `2312.08586, 2003.00343, 2007.08259, 2104.00742, 2307.07489, 2012.10988, 2507.07780` | resolved |
| 2 | Label-free calibration prediction | PubMed | `Roschewitz automatic correction performance drift acquisition shift` | PMID 37857643 |
| 3 | Linear models / covariate shift | Web | `case-mix linear predictor variance c-statistic external validation benchmark values disentangle case-mix from incorrect coefficients` | Vergouwe 2010; Nieboer 2016 |
| 3 | Linear models / covariate shift | Web | `feature perturbation projected onto weight vector linear classifier monotone transformation of score ranking preserved condition covariate shift` | Tripuraneni 2021; no direct match |
| 3 | Linear models / covariate shift | Web | `decompose prediction shift into component explained by original score and residual noise; score-level noise attenuates AUC; regression dilution ranking under covariate shift linear predictor` | **Jung et al. 2017 (Theorem 4.1)** |
| 3 | Linear models / covariate shift | NCBI efetch; ar5iv full text | PMIDs 20807737, 26881753; ar5iv 1702.04690 | Vergouwe and Nieboer abstracts; Jung Thm 4.1 text |
| 4 | Adversarial geometry | Web | `adversarial perturbation alignment with weight vector decomposition parallel orthogonal component random noise robustness linear classifier Fawzi` | Fawzi 2015/2018; Fawzi 2016 |
| 4 | Adversarial geometry | arXiv API / Crossref | `1502.02590, 1608.08967, 1412.6572, 1905.02175`; `10.1007/s10994-017-5663-3` | resolved |
| 5 | Clinical monitoring | Web | `clinical machine learning deployment monitoring without labels drift detection output distribution separate discrimination calibration degradation` | Kore 2024; Feng 2022; Dolin 2025; CheXstray |
| 5 | Clinical monitoring | arXiv API / NCBI | `1810.11953, 2202.02833, 2211.09781, 2506.05701`; PMID 38424096 | resolved |
| 6 | Confound variance | Web | `quantifying confounding bias machine learning predictions partial confounder test variance explained by confound versus target` | Spisak 2022; Chaibub Neto 2018 |
| 6 | Confound variance | arXiv API / NCBI | `2111.00814, 1805.07465`; PMID 36017878 | resolved |
| 7 | ECE identifiability | Web | `expected calibration error lower bound true calibration error binning underestimates bias identifiability distance from calibration` | Kumar 2019; Roelofs 2022; Berta 2026 |
| 7 | ECE identifiability | arXiv API | `1909.10155, 2012.08668, 2211.16886, 2309.12236, 2602.24230` | resolved |
| 8 | Photometric invariance | Web | `photometric invariant colour features illumination invariance classes colour constancy medical imaging dermoscopy classification` | Geusebroek 2001; Gevers chapter (U7) |
| 8 | Texture vs topology | Web | `texture radiomic features robustness to illumination intensity transformation versus shape topological persistent homology invariance` | Kim 2019; Cattell 2019; Zwanenburg 2019 |
| 8 | Photometric invariance | Crossref query | `Color invariance Geusebroek Smeulders`; `Color-based object recognition Gevers Smeulders` | 10.1109/34.977559; 10.1016/S0031-3203(98)00036-3 |
| v1 leads | — | Web | `"Calibration failure and limited-label recalibration of retinal image classifiers under dataset shift"`; `"Calibration Transfer Gap" Research Square preprint calibration discrimination` | still not retrievable (U2, U3) |

Coverage limits:
- IEEE Xplore, ACM DL, Scopus and OpenReview were not searched directly.
- Most ML papers were judged on the abstract; full text was read only where stated.
- The search engine is US-indexed and English-only.

---

## S2. Verified citations

| ID | Authors | Year | Title | Venue | DOI / ID | Verified against | Read | What it establishes |
|---|---|---|---|---|---|---|---|---|
| V1 | Garg S, Balakrishnan S, Lipton ZC, Neyshabur B, Sedghi H | 2022 | Leveraging Unlabeled Data to Predict Out-of-Distribution Performance | ICLR 2022 (arXiv comment) | 10.48550/arXiv.2201.04234 | arXiv API id 2201.04234 | abs | ATC: predicts target **accuracy** from a confidence threshold. Proves that identifying accuracy is "just as hard as identifying the optimal predictor", so every method rests on assumptions about the shift. |
| V2 | Baek C, Jiang Y, Raghunathan A, Kolter Z | 2022 | Agreement-on-the-Line: Predicting the Performance of Neural Networks under Distribution Shift | NeurIPS 2022 | 10.48550/arXiv.2206.13089 | arXiv API | abs | OOD agreement between model pairs is linear in ID agreement, with the same slope as accuracy, so OOD **accuracy** is predictable without labels. Needs multiple models. |
| V3 | Miller J, Taori R, Raghunathan A, Sagawa S, Koh PW, Shankar V, Liang P, Carmon Y, Schmidt L | 2021 | Accuracy on the Line: On the Strong Correlation Between Out-of-Distribution and In-Distribution Generalization | arXiv (ICML 2021 per citing works; not verified) | 10.48550/arXiv.2107.04649 | arXiv API | meta (+ description in V2's abstract) | ID and OOD **accuracy** are linearly related across models (as summarised by V2). |
| V4 | Jiang Y, Nagarajan V, Baek C, Kolter JZ | 2021 | Assessing Generalization of SGD via Disagreement | arXiv | 10.48550/arXiv.2106.13799 | arXiv API | meta | Disagreement-based error estimation (accuracy). |
| V5 | Deng W, Zheng L | 2021 | Are Labels Always Necessary for Classifier Accuracy Evaluation? | CVPR 2021 (arXiv comment) | 10.48550/arXiv.2007.02915 | arXiv API | abs | AutoEval: regresses **accuracy** on dataset-level feature statistics, using a meta-set of transformed datasets. |
| V6 | Guillory D, Shankar V, Ebrahimi S, Darrell T, Schmidt L | 2021 | Predicting with Confidence on Unseen Distributions | ICCV 2021 (arXiv comment) | 10.48550/arXiv.2107.03315 | arXiv API | abs | Difference of confidences (DoC) estimates **accuracy** change. Fréchet/MMD distributional distances "fail to induce reliable estimates". |
| V7 | Li Z, Kamnitsas K, Islam M, Chen C, Glocker B | 2022 | Estimating Model Performance under Domain Shifts with Class-Specific Confidence Scores | MICCAI 2022 (arXiv comment) | 10.48550/arXiv.2207.09957 | arXiv API | abs | Medical imaging: class-wise versions of TS, DoC and ATC estimate **class-wise accuracy** and Dice under imbalance. |
| V8 | Flühmann T, Bissoto A, Hoang T-D, Koch LM | 2025 | Label-free estimation of clinically relevant performance metrics under distribution shifts | UNSURE 2025 @ MICCAI (arXiv comment) | 10.48550/arXiv.2507.22776 | arXiv API | abs | Generalises confidence-based estimators to the **full confusion matrix** (counting metrics) on chest X-ray under real and simulated covariate and prevalence shift; reports failure modes. No AUROC; no calibration. |
| V9 | Yu H, Liu J, Zhang X, Wu J, Cui P | 2024 | A Survey on Evaluation of Out-of-Distribution Generalization | arXiv | 10.48550/arXiv.2403.01874 | arXiv API | meta | Survey covering OOD performance prediction. |
| V10 | Popordanoska T, Radevski G, Tuytelaars T, Blaschko MB | 2023 | Estimating calibration error under label shift without labels | arXiv preprint (NeurIPS 2024 version "LaSCal": U1) | 10.48550/arXiv.2312.08586 | arXiv API | abs | **Calibration error** estimated without target labels under **label shift**, via importance re-weighting of labelled source data. Claims to be the first such CE estimator. |
| V11 | Park S, Bastani O, Weimer J, Lee I | 2020 | Calibrated Prediction with Covariate Shift via Unsupervised Domain Adaptation | AISTATS 2020 (arXiv comment) | 10.48550/arXiv.2003.00343 | arXiv API | abs | Calibration under **covariate shift** from labelled source plus unlabelled target, via importance weighting and domain-invariant features. |
| V12 | Wang X, Long M, Wang J, Jordan MI | 2020 | Transferable Calibration with Lower Bias and Variance in Domain Adaptation | arXiv | 10.48550/arXiv.2007.08259 | arXiv API | abs | Domain-adaptation models gain accuracy "at the expense of well-calibrated probabilities"; TransCal calibrates on the unlabelled target. |
| V13 | Gong Y, Lin X, Yao Y, Dietterich TG, Divakaran A, Gervasio M | 2021 | Confidence Calibration for Domain Generalization under Covariate Shift | ICCV 2021 (journal_ref) | 10.48550/arXiv.2104.00742 | arXiv API | meta | Calibration for unseen target domains. |
| V14 | Hu D, Liang J, Wang X, Foo C-S | 2023 | PseudoCal: A Source-Free Approach to Unsupervised Uncertainty Calibration in Domain Adaptation | arXiv | 10.48550/arXiv.2307.07489 | arXiv API | abs | Calibration from unlabelled target data only (pseudo-target set). |
| V15 | Tomani C, Gruber S, Erdem ME, Cremers D, Buettner F | 2021 | Post-hoc Uncertainty Calibration for Domain Drift Scenarios | CVPR 2021 (arXiv comment) | 10.48550/arXiv.2012.10988 | arXiv API | abs | Post-hoc calibrators are over-confident under shift; perturbing the validation set before calibrating helps. |
| V16 | Roschewitz M, Khara G, Yearsley J, Sharma N, James JJ, Ambrózay É, Heroux A, Kecskemethy P, Rijken T, Glocker B | 2023 | Automatic correction of performance drift under acquisition shift in medical image classification | Nat Commun 14:6608 | 10.1038/s41467-023-42396-y | PubMed PMID 37857643; Crossref | abs | **Acquisition shift** (scanner hardware or processing) drifts clinically relevant metrics "even for models that generalise in terms of" AUROC. Unsupervised Prediction Alignment recalibrates with **no labels** and restores sensitivity/specificity. The closest clinical-imaging precedent for "ranking survives, operating point drifts, repair it label-free". |
| V17 | Roschewitz M, Mehta R, de Sousa Ribeiro F, Glocker B | 2025 | Where are we with calibration under dataset shift in image classification? | TMLR (10/2025) (journal_ref) | 10.48550/arXiv.2507.07780 | arXiv API | abs | Eight tasks under natural shift: improving calibration under shift often worsens in-distribution calibration; specialised shift-calibration methods are not clearly better than simple ones. |
| V18 | Vergouwe Y, Moons KGM, Steyerberg EW | 2010 | External validity of risk models: Use of benchmark values to disentangle a case-mix effect from incorrect coefficients | Am J Epidemiol 172(8):971-80 | 10.1093/aje/kwq223 | NCBI efetch PMID 20807737 | abs | **For a linear predictor, a change in validation performance is split into case mix (distribution of the linear predictor) and incorrect coefficients**, with benchmark values, by simulation. This is the clinical-epidemiology version of "is the shift in the score distribution or in the score-outcome relation?". |
| V19 | Nieboer D, van der Ploeg T, Steyerberg EW | 2016 | Assessing Discriminative Performance at External Validation of Clinical Prediction Models | PLoS One 11(2):e0148820 | 10.1371/journal.pone.0148820 | NCBI efetch PMID 26881753 | abs | Benchmark c-statistics and **the SD of the linear predictor** correctly identify case-mix heterogeneity; a permutation test does not. The c-statistic must be interpreted by separating case mix from coefficient error. |
| V20 | Tripuraneni N, Adlam B, Pennington J | 2021 | Covariate Shift in High-Dimensional Random Feature Regression | arXiv | 10.48550/arXiv.2111.08234 | arXiv API | abs | Exact asymptotics of test error under covariate shift; a partial order over shifts giving a sufficient condition for harm. Error, not ranking or calibration. |
| V21 | Jung J, Concannon C, Shroff R, Goel S, Goldstein DG | 2017 | Simple rules for complex decisions | arXiv preprint | 10.48550/arXiv.1702.04690 | arXiv API; full text at https://ar5iv.labs.arxiv.org/html/1702.04690 | full (section 4, Thm 4.1) | **Theorem 4.1:** with binormal homoscedastic scores and independent mean-zero Gaussian noise added to them, the AUC of the noisy score is a closed-form function of the true AUC and γ = σ²_ε/σ² (noise variance over **within-class** score variance); for γ ≲ 1 AUC is "comparable to the true AUC". **This is the quantitative core of the idea's third regime, already published** (in the context of simplified decision rules, not shift). |
| V22 | Fawzi A, Fawzi O, Frossard P | 2018 (arXiv 2015) | Analysis of classifiers' robustness to adversarial perturbations | Machine Learning 107:481-508 | 10.1007/s10994-017-5663-3 ; arXiv 1502.02590 | Crossref; arXiv API | abs | For linear and quadratic classifiers, robustness to random noise exceeds robustness to adversarial (boundary-aligned) perturbations by a factor ∝ √d. Geometry concerns misclassification, not which metric fails. |
| V23 | Fawzi A, Moosavi-Dezfooli S-M, Frossard P | 2016 | Robustness of classifiers: from adversarial to random noise | NIPS 2016 (arXiv comment) | 10.48550/arXiv.1608.08967 | arXiv API | abs | Semi-random noise regime; bounds depend on boundary curvature and subspace dimension. Misclassification only. |
| V24 | Goodfellow IJ, Shlens J, Szegedy C | 2014 | Explaining and Harnessing Adversarial Examples | arXiv | 10.48550/arXiv.1412.6572 | arXiv API | meta | Linearity account of adversarial examples (background; abstract not used). |
| V25 | Ilyas A, Santurkar S, Tsipras D, Engstrom L, Tran B, Madry A | 2019 | Adversarial Examples Are Not Bugs, They Are Features | arXiv | 10.48550/arXiv.1905.02175 | arXiv API | meta | Background only. |
| V26 | Rabanser S, Günnemann S, Lipton ZC | 2019 | Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift | NeurIPS 2019 (arXiv comment) | 10.48550/arXiv.1810.11953 | arXiv API | abs | Label-free shift **detection** (two-sample tests on reduced representations) and "shift malignancy"; it does not split ranking failure from calibration failure. |
| V27 | Soin A, Merkow J, Long J, Cohen JP, Saligrama S, Kaiser S, Borg S, Tarapov I, Lungren MP | 2022 | CheXstray: Real-time Multi-Modal Data Concordance for Drift Detection in Medical Imaging AI | arXiv | 10.48550/arXiv.2202.02833 | arXiv API | abs | Label-free monitoring of DICOM metadata, VAE appearance and **output probabilities** as a proxy for performance. One combined metric; no ranking/calibration split. |
| V28 | Kore A, Abbasi Bavil E, Subasri V, Abdalla M, Fine B, Dolatabadi E, Abdalla M | 2024 | Empirical data drift detection experiments on real-world medical imaging data | Nat Commun 15:1887 | 10.1038/s41467-024-46142-w | NCBI efetch PMID 38424096 | abs | Monitoring performance alone is a poor proxy for data drift; detection depends on sample size and patient features. |
| V29 | Feng J, Gossmann A, Pennello G, Petrick N, Sahiner B, Pirracchio R | 2022 | Monitoring machine learning (ML)-based risk prediction algorithms in the presence of confounding medical interventions | arXiv | 10.48550/arXiv.2211.09781 | arXiv API | abs | Score-based CUSUM monitoring of **calibration decay**, which **needs outcomes** (label-based). |
| V30 | Dolin P, Li W, Dasarathy G, Berisha V | 2025 | Statistically Valid Post-Deployment Monitoring Should Be Standard for AI-Based Digital Health | NeurIPS 2025 (journal_ref; position paper) | 10.48550/arXiv.2506.05701 | arXiv API | abs | Data-change detection and performance-degradation detection should be framed as **distinct** hypothesis tests. |
| V31 | Spisak T | 2022 | Statistical quantification of confounding bias in machine learning models | GigaScience 11:giac082 | 10.1093/gigascience/giac082 | NCBI efetch PMID 36017878; arXiv 2111.00814 | abs | **Partial confounder test:** does a model's prediction depend on a confounder after conditioning on the target. Non-parametric, controls type I error (`mlconfound`). |
| V32 | Chaibub Neto E | 2018 | Using permutations to detect, quantify and correct for confounding in machine learning predictions | arXiv | 10.48550/arXiv.1805.07465 | arXiv API | abs | Permutation approach to detect and **quantify** confounding in clinical ML predictions. |
| V33 | Kumar A, Liang P, Ma T | 2019 | Verified Uncertainty Calibration | NeurIPS 2019 (arXiv comment) | 10.48550/arXiv.1909.10155 | arXiv API | abs | Scaling recalibrators are "less calibrated than reported", and current techniques "cannot estimate how miscalibrated they are" (binned estimates understate continuous miscalibration). Debiased estimator. |
| V34 | Roelofs R, Cain N, Shlens J, Mozer MC | 2022 | Mitigating Bias in Calibration Error Estimation | AISTATS 2022 (arXiv comment) | 10.48550/arXiv.2012.08668 | arXiv API | abs | Framework for the **bias** of an ECE estimator at a given evaluation-set size; equal-mass bins less biased; ECE_sweep. |
| V35 | Błasiok J, Gopalan P, Hu L, Nakkiran P | 2023 | A Unifying Theory of Distance from Calibration | STOC 2023 (arXiv comment) | 10.48550/arXiv.2211.16886 | arXiv API | abs | Ground-truth distance from calibration; **ECE is discontinuous**; consistent measures with "fundamental lower and upper bounds" on estimating the distance. |
| V36 | Błasiok J, Nakkiran P | 2023 | Smooth ECE: Principled Reliability Diagrams via Kernel Smoothing | arXiv | 10.48550/arXiv.2309.12236 | arXiv API | meta | Consistent kernel-smoothed ECE. |
| V37 | Berta E, Braun S, Bach F, Jordan MI, Holzmüller D | 2026 | V-ECE: Estimating General Expected Calibration Errors | arXiv | 10.48550/arXiv.2602.24230 | arXiv API | abs | Binning estimators "often inconsistent"; CE written as the excess risk over the best recalibration. |
| V38 | Geusebroek J-M, van den Boomgaard R, Smeulders AWM, Geerts H | 2001 | Color invariance | IEEE TPAMI 23:1338-1350 | 10.1109/34.977559 | Crossref | meta | Physics-based colour invariants for illumination and geometry. **Content not read**; cited for existence only. |
| V39 | Gevers T, Smeulders AWM | 1999 | Color-based object recognition | Pattern Recognition 32:453-464 | 10.1016/S0031-3203(98)00036-3 | Crossref | meta | Photometric-invariant colour models. Content not read. |
| V40 | Zwanenburg A, Leger S, Agolli L, Pilz K, Troost EGC, Richter C, Löck S | 2019 | Assessing robustness of radiomic features by image perturbation | Sci Rep 9:614 | 10.1038/s41598-018-36938-4 | Crossref; arXiv API 1806.06719 | abs | 18 image-perturbation methods vs test-retest for the robustness (ICC) of 4,032 CT features: **perturbation as a stand-in for test-retest**. |
| V41 | Kim D, Wang N, Ravikumar V, Raghuram DR, Li J, Patel A, Wendt RE, Rao G, Rao A | 2019 | Prediction of 1p/19q Codeletion in Diffuse Glioma Patients Using Pre-operative Multiparametric Magnetic Resonance Imaging | Front Comput Neurosci 13:52 | 10.3389/fncom.2019.00052 | NCBI efetch PMID 31417387 | abs | **Persistent-homology (topological) features were "less susceptible to image-based perturbations" than texture features**, with equal or better prediction (MRI). |
| V42 | Cattell R, Chen S, Huang C | 2019 | Robustness of radiomic features in magnetic resonance imaging: review and a phantom study | Vis Comput Ind Biomed Art 2:19 | 10.1186/s42492-019-0025-6 | NCBI efetch PMID 32240418 | abs | First-order, shape, GLCM and GLRLM features under SNR, ROI, voxel and normalisation changes: "Many features are found to be non-robust". |
| V43 | Wei Y, Zhang C, Wang Y, Wang X, Shao B, Li H, Di L | 2026 | What Paired Evaluations Reveal under Visual Perturbations | arXiv | 10.48550/arXiv.2609.35583 | arXiv API | abs | **Paired clean/perturbed predictions on the same image**: sharp bounds on lost acceptance and confidence decrease, and ranking images for physical testing by their synthetic-perturbation response. Uses pairing, but for accuracy/acceptance, not for ranking vs calibration. |

v1 citations reused here: v1-V1 (Ovadia), v1-V4 (Saerens), v1-V6 (Godau), v1-V11 (CRS-Bench), v1-V12
(Nazim-E-Alam), v1-V16 (Steyerberg ABCD), v1-V17 (Debray), v1-V19 (Davis), v1-V23 (Badgeley), v1-V31 (Fawcett).

**Answers required for area 1, by family:**

| Family | Members (verified) | Predicts accuracy / discrimination? | Predicts calibration? | Distinguishes the two failure modes? |
|---|---|---|---|---|
| Confidence-based (ATC, DoC, TS-based, class-specific, confusion-matrix) | V1, V6, V7, V8 | **Accuracy** (V1, V6), class-wise accuracy and Dice (V7), confusion-matrix counts (V8). None estimates AUROC. | No. These methods *rely on* source calibration persisting (they convert confidence to expected correctness); a calibration failure is what breaks them (V7: imbalance-induced bias; V8: failure modes under simulated shift). | **No.** |
| Agreement-based / on-the-line | V2, V3, V4 | Accuracy (needs several models) | No | No |
| Meta-regression on dataset statistics (AutoEval) | V5 | Accuracy | No | No |
| Label-free calibration estimation / correction | V10, V11, V12, V13, V14, V15, V16 | No (V16 notes that AUROC can generalise while operating metrics drift, but does not predict it) | **Yes**: CE estimate under label shift (V10); calibration under covariate shift (V11-V15); label-free operating-point repair (V16) | **No.** Each assumes the failure is calibration and repairs it. None predicts whether the ranking has also failed. |
| Shift detection / monitoring | V26, V27, V28, v1-Davis, V29, V30 | Proxy for "performance" (V27); detection only (V26, V28) | Calibration decay **with labels** (V29) | **No.** V30 argues data change and performance degradation are separate tests, which is a framing, not a method. |

---

## S3. UNVERIFIED — DO NOT CITE

| U | Believed to be | Source of the belief | Why verification failed |
|---|---|---|---|
| U1 | Popordanoska et al., "LaSCal: Label-Shift Calibration without target labels", NeurIPS 2024 | Search snippets (neurips.cc poster page, proceedings PDF URL) | Venue pages appeared in results but were not opened. Cite the arXiv record (V10) only. |
| U2 | "Calibration failure and limited-label recalibration of retinal image classifiers under dataset shift" (ResearchGate 416494889). Snippet claims: zero-shot AUROC within 0.03-0.04 of target-trained networks; label-free prevalence correction did not fix calibration; 100-200 labelled target images did. | Phase 6 and Phase 7 web search snippets | ResearchGate HTTP 403 (Phase 6); an exact-title search finds no other host. **Highly relevant to Claim 1. Do not cite the snippet numbers.** |
| U3 | "The Calibration Transfer Gap" (Research Square rs-11014477) | Phase 6 lead | The exact-title search (Phase 7) returns nothing; the PDF text was unextractable (Phase 6). |
| U4 | arXiv 2605.07551, "Rank-Variance Scores for Importance Sampling and Data Pruning under Label Contamination" (label-free AUROC of a corruption) | Search snippet | Not opened. It concerns label noise, not covariate shift. |
| U5 | arXiv 2605.21552, Expectation Consistency Loss for calibration under covariate shift | Search snippet | Not opened. |
| U6 | arXiv 2409.04241, target-accuracy-based calibration under covariate shift | Search snippet | Not opened. |
| U7 | Gevers, chapter on photometric (quasi-)invariants (staff.science.uva.nl CIP06.pdf) | Search snippet | Not opened; no bibliographic record retrieved. |
| U8 | The statement that persistence pairings of a sublevel-set filtration are unchanged by a strictly monotone intensity map | The search engine's own reasoning (Phase 7) | No source found. It is a mathematical property to be proved or cited from a TDA text before use. |
| U9 | Podkopaev & Ramdas 2021 (UAI), distribution-free UQ under label shift | Search result listing (proceedings.mlr.press v161) | Listing seen, not opened. Not needed for any verdict. |
| — | Desai et al. 2026 | v1 U1 | **Not re-attempted, on PI instruction.** Status unchanged: DO NOT CITE. |

**Counts: 43 verified (V1-V43); 9 unverified (U1-U9), plus Desai carried over from v1.**

---

## S4. Verdict on the decomposition idea

### **ADJACENT, close to TAKEN on its quantitative core.**

What already exists and **must be cited as prior art**:

1. **The third regime's AUROC prediction is published.**
   - Jung et al. (V21), Theorem 4.1, gives AUC after adding independent Gaussian noise to binormal scores. The AUC is a
     closed-form function of the clean AUC and γ = noise variance / within-class score variance.
   - The proposed ratio r = Var(ε)/Var(s) is this γ with the total score variance in the denominator, under the
     assumption that ε is independent of the class.
   - The project cannot claim the mapping "residual-to-signal variance ratio → AUROC loss". It can claim only its use
     in a new setting.
2. **The first two regimes are elementary and/or clinical-standard.**
   - A score translation or positive affine map leaves AUROC unchanged (rank statistic: v1-V31; v1 F1 ESTABLISHED).
   - The recalibration intercept and slope then move in a determined way (Steyerberg ABCD: v1-V16).
   - The clinical-epidemiology split of validation performance into a **case-mix** effect (the distribution of the
     linear predictor, summarised by its SD) and an **incorrect-coefficient** effect is Vergouwe et al. 2010 (V18) and
     Nieboer et al. 2016 (V19). The proposed decomposition is a per-image, paired version of that idea.
3. **Label-free monitoring of each failure mode separately exists:**
   - accuracy and confusion counts (V1-V8);
   - calibration error and calibration repair (V10-V16);
   - in medical imaging specifically, label-free correction of operating-point drift under acquisition shift where
     AUROC generalises (V16).

What was **not found**, and is therefore the project's (within the declared coverage):
- (a) A **paired, per-image** decomposition of the score displacement Δ = w·(f′ − f) into a translation, an affine part
  in s, and a residual, used to **classify a shift in advance** as "calibration-only" or "discrimination-breaking".
  No surveyed family distinguishes the two failure modes (S2 table).
- (b) The joint prediction, from the same three numbers (α, β, Var(ε)), of **both** the AUROC change (via V21) **and**
  the expected calibration intercept and slope after the shift. The idea's analysis implies b ≈ 1/(1 + β), further
  attenuated by ε, and an intercept ≈ −α/(1 + β); this is not stated in any verified source.
- (c) Using this in a **stress-test** of an image-based screening model under physically parameterised photometric
  perturbations, separately for feature blocks (which also links to Claim 3).

**A limitation the search exposed, which the idea as written does not state.**
- The predictor needs f and f′ **for the same images**. In a natural deployment shift (a new site, a new phone) the
  same image is never observed both ways, so Δ is undefined and the predictor cannot be computed.
- It is therefore a **pre-deployment stress-test tool**: synthetic perturbations of a held-out labelled set, or
  within-person repeat captures (SEWA's about 87 indoor/outdoor repeats).
- It is not a deployment monitor. "Label-free, before deployment" is accurate only in that sense. Any natural-shift
  "validation" (planned Phase 9) can test it only at the distribution level: the observed score distribution against
  the one implied by (α, β, Var(ε)). It cannot test it per image.

---

## S5. Verdicts on the three smaller ideas

| Idea | Verdict | What exists (cite) | What is not found (ours) |
|---|---|---|---|
| **5a ECE identifiability bounds** (the range of true miscalibration consistent with a reported ECE at a given prevalence) | **ADJACENT** | ECE estimator bias as a function of n and binning (V34). Binned estimates understate miscalibration; it "cannot estimate how miscalibrated" scaling methods are (V33). ECE is discontinuous; consistency and lower/upper bounds for distance-from-calibration measures (V35, V36). Binning estimators are inconsistent (V37). ECE's prevalence-dependent scale (v1-F2, ESTABLISHED; TCE). | **Inversion:** given only a *reported* ECE, n, bin scheme and prevalence (as in published anaemia papers), the set of (a, b) or ICI values consistent with it, used as an evidential bound on published claims. Not found. Its value is as a literature-audit tool; the underlying bias theory is theirs. |
| **5b Score variance decomposition, site vs pathology** | **ADJACENT, bordering TAKEN** | Partial confounder test: does the prediction depend on a confounder conditional on the target (V31). Permutation detection and **quantification** of confounding (V32). Balanced test sets showing performance collapses when confounders are balanced (v1-V23). Case-mix vs coefficients for a linear predictor (V18, V19). | Only the specific reporting form: the share of the score variance attributable to batch/site vs to the label in one decomposition, on Eyes-Defy. **Use V31 (`mlconfound`) as the method of record rather than inventing a statistic**; a new statistic would need a reason V31 cannot meet. |
| **5c Structural feature invariance classes (Claim 3 stratification)** | **ADJACENT** | Physics-based colour invariance classes and photometric invariants (V38, V39; meta only). Perturbation-based feature robustness, including as a test-retest surrogate (V40, V42). **Topological features less perturbation-sensitive than texture features** (V41, MRI). | Classifying the *anaemia* structural candidates (vessel density/tortuosity, nail curvature, papillary texture) by the photometric transformation group they are invariant to, and using that class as a pre-registered stratification for the chromatic-vs-structural comparison. Not found. The invariance-of-persistence statement (U8) needs a citable source or a proof. |

---

## S6. Fallback contribution (the verdict is ADJACENT)

The idea survives only as an **application and test** of existing theory, not as new theory. Concretely:

1. **What is cited, not claimed.**
   - The AUROC-loss mapping: Jung et al. Theorem 4.1 (V21).
   - The case-mix vs coefficient framing: Vergouwe 2010 and Nieboer 2016 (V18, V19).
   - AUROC invariance to monotone maps (v1-F1).
   - Label-free accuracy estimation (V1-V8).
   - Label-free calibration repair, including in medical imaging (V10-V16).
2. **What is ours: an empirical, pre-registered test of whether the bridge works.**
   - Hypothesis: on a frozen linear model, the paired decomposition (α, β, Var(ε)), computed without labels on the
     perturbed set, predicts three things for perturbation types the model never saw:
     - (i) the observed ΔAUROC, via V21 with the within-class variance from the labelled clean set;
     - (ii) the observed calibration intercept and slope after the shift;
     - (iii) which regime (calibration-only vs ranking-breaking) the shift falls in.
   - If it predicts well, the contribution is a **pre-deployment stress-test protocol** for image-based screening
     models. Such a protocol tells a developer, before any labels are collected at a new site, which photometric
     variations a label-free recaliber (V16-type) can absorb and which need new labelled data.
   - If it predicts badly (for example, because ε is not independent of the class, or the scores are far from
     binormal), the result is a documented limit of V21 under realistic image shift. That is a negative result
     reported at full weight (A5).
3. **Per-block reporting.**
   - Run the same decomposition separately for the chromatic and the structural feature blocks. Report the share of
     each block's Var(Δ) that is residual under each perturbation.
   - This is a label-free, power-independent quantity that feeds Claim 3 directly. It is the one part of the plan that
     does not depend on outcome counts.
4. **Scope statement in any manuscript.** The predictor is a stress-test tool requiring paired images (S4
   limitation). It is not a deployment monitor, and must not be described as one.
5. **Ideas 5a-5c.**
   - 5a is pursued only as an audit tool for published anaemia ECE/accuracy claims, citing V33-V37.
   - 5b uses V31 as the method of record.
   - 5c is a stratification design citing V38-V42, with U8 resolved (cited or proved) before use.

---

## S7. Registerable form of Claim 1b

**Claim 1b (registered 2026-12-09; data-derived; untested).**

> For a frozen linear model applied to paired clean and perturbed versions of the same images, write the per-image
> logit displacement as Δ = α + β·s + ε (least squares on the clean logit s, computed without outcome labels), and let
> γ̂ = Var(ε) / σ²_w, where σ²_w is the pooled within-class variance of s on the labelled clean set. Then, for
> perturbation types and magnitudes not used to derive this claim:
> - **(P1)** the change in AUROC is predicted by the binormal noise relation of Jung et al. (Theorem 4.1) evaluated
>   at the clean AUROC and γ̂;
> - **(P2)** the post-shift calibration slope and intercept (joint logistic recalibration) are predicted by
>   b ≈ 1/(1 + β), attenuated by γ̂, and a ≈ −α/(1 + β);
> - **(P3)** a perturbation is classified in advance as calibration-only (γ̂ below a pre-registered threshold, with
>   1 + β > 0) or ranking-degrading (γ̂ above it), and the classification agrees with the observed paired-bootstrap
>   ΔAUROC CI (containing 0 vs excluding 0) at a pre-registered rate.

Quantities predicted:
- ΔAUROC (P1);
- the calibration slope and intercept after the shift (P2);
- the regime label (P3).

Inputs: w, the clean features f, the perturbed features f′, and the clean-set labels (for σ²_w and the clean AUROC
only). **No label on the perturbed set is used for the prediction.** The perturbed-set labels are used only to score
the prediction.

**Confirmatory data and conditions.** These are fixed in the Phase 10 registration document **before** any
out-of-battery perturbation is computed:
- Eyes-Defy (n = 217; WHO label).
- The model: the frozen 191-feature chromatic model of Phase 4, and a pre-specified reduced model.
- **Perturbation types outside the frozen Phase 4 battery.** The Phase 4 types were white balance, illuminant, exposure,
  gamma, melanin, JPEG, rotation and translation, so these are excluded as confirmatory evidence. Candidate new types
  (for example sensor noise, defocus blur, vignetting, hue rotation, tone-mapping curves) and their magnitudes are to
  be listed at registration.
- The P3 threshold, the agreement rate counted as success, and the tolerance for P1 and P2 errors are likewise set at
  registration.
- Girija may be used only as a diagnostic replication (B6).
- Natural-shift data (India → Italy; Girija as source) cannot test P1-P3 per image, because there are no pairs (S4).
  Phase 9 can test only the distribution-level implication.

**Not available as confirmatory evidence.** The regime boundary itself (mild shift moves calibration while ranking
holds; strong shift breaks both) was **derived from the Phase 4 perturbation data, post hoc**. Phase 4 results, and
any retrospective fit of the decomposition to them (Phase 8), are hypothesis-generating only.

**Prior art the claim must carry:** Jung et al. 2017 (V21) for P1; Vergouwe 2010 and Nieboer 2016 (V18, V19) for the
case-mix framing; Ovadia 2019 and CRS-Bench 2026 (v1) for the existence of both regimes; Roschewitz 2023 (V16) for
label-free repair of the calibration-only regime.

---

## Adherence (A1-A8, B1-B12, C1-C3)

| Item | Status | Note |
|---|---|---|
| A1 | n/a / verified | No result reported. Claim 1b's power and thresholds are deferred to registration (Phase 10) and declared as such. |
| A2 | Verified | Each verdict carries its limitation; the paired-image limitation sits in S4 next to the verdict. |
| A3 | **Declared** | (1) The idea as proposed ("label-free predictor … before deployment") is narrowed to a paired-image stress test (S4). (2) Its AUROC mapping is not ours (V21). (3) Phases 7-13 resequence the roadmap (PI decision, recorded in CLAUDE.md). |
| **A4** | **DISCHARGED for Claim 1b** in the eight areas searched (S1), with residuals: U2 and U3 still unretrieved (both bear on Claim 1, not 1b's mechanism); IEEE/ACM/Scopus/OpenReview not searched directly; V38/V39 metadata only. Reopens for 5a, 5b and 5c at the phases that build them, if their design changes. |
| A5 | Verified | The near-TAKEN finding (V21) is reported first and at full weight. |
| A6 | n/a | — |
| A7 | Verified | The Phase 6 statement "Claim 1b is worth registering only as a predictive boundary … candidate: Spearman ρ clean vs shifted" is superseded. The variance-ratio form is better founded (V21), and ρ is not used in the registered wording. No earlier error found. |
| **A8** | Verified | Mapping recorded in CLAUDE.md: ideas 1, 4 and 5a serve Claims 1 and 1b; 5b serves Claim 2; 3 serves Claim 3. The decomposition (idea 1) is Claim 1b's mechanism. |
| B1-B12 | Verified (n/a) | No dataset touched. Girija is restricted to diagnostic replication (B6) in S7. Natural-shift limits are stated as unanswerable per image, not covered by a limitation (B12). |
| C1 | Verified | Claim 1 unchanged; Claim 1b's wording replaces the placeholder, registered-but-untested and data-derived. |
| C2, C3 | Verified | — |
