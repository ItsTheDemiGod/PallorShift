# Source verification v1 (Phase 7.1): Jung Theorem 4.1, full-text reading, retrieval retries, persistent homology

Date: **2026-12-09**. Documentation only. No model was fitted and no statistic was computed on project data. `data/`
was not read or written, and `results/` was not modified. The algebra in S1.4 and S4 is mathematics, not analysis of
data. Companion to `docs/prior_art_v1.md` (v1-Vn, v1-Un) and `docs/prior_art_v2_decomposition.md` (v2-Vn, v2-Un).

**Citation rule** (unchanged from Phases 6-7). Every statement about a paper's content below was read in that paper's
full text in this session, at the URL given. Where only part of a paper was read, the part is named. Where full text
was not obtained, that is stated, and nothing from the unread text is paraphrased. Desai et al. 2026 was not
re-attempted, on PI instruction.

---

## S0. PDF extraction (Part 0)

- Installed **pypdf 7.3.1** into `.venv` (`pip install pypdf`). It is pinned in `requirements.txt` and recorded in the
  CLAUDE.md environment notes.
- Tested on the arXiv PDF of Jung et al. (1702.04690): 10 pages, 57,501 characters extracted.
- Then used on six further PDFs:

  | PDF | Pages | Characters |
  |---|---|---|
  | Geusebroek 2001 | 13 | 56,207 |
  | Gevers 1999 | 12 | 40,715 |
  | The Calibration Transfer Gap | 32 | 123,186 |
  | Rahat 2026 | 16 | 54,753 |
  | Cohen-Steiner 2005/2007 | 9 | 47,775 |

- Phase 6's "PDF would not extract" failure is closed.

---

## S1. The gate: Jung et al. 2017, Theorem 4.1 (Part 1)

**Source.** Jung J, Concannon C, Shroff R, Goel S, Goldstein DG. *Simple rules for complex decisions.* arXiv
1702.04690.
- Read in full, section 4 to the end of the proof.
- The section was read twice: in the ar5iv HTML (https://ar5iv.labs.arxiv.org/html/1702.04690, LaTeX source of the
  equations) and in the arXiv PDF via pypdf.

### S1.1 Statement (verbatim, LaTeX as in the source)

> **Theorem 4.1.** For a binary classification task, let $Y$ be a continuous random variable that denotes the
> prediction score of a random instance, and let $Y_p$ and $Y_n$ denote the conditional distributions of $Y$ for
> positive and negative instances, respectively. Suppose $Y_p\sim N(\mu_p,\sigma^2)$ and $Y_n\sim N(\mu_n,\sigma^2)$.
> Then, for $\epsilon\sim N(0,\sigma_\epsilon^2)$ and $\hat Y = Y+\epsilon$,
> $$\mathrm{AUC}_{\hat Y}=\Phi\left(\frac{\Phi^{-1}(\mathrm{AUC}_Y)}{\sqrt{1+\gamma}}\right),$$
> where $\gamma=\sigma_\epsilon^2/\sigma^2$, and $\Phi$ is the CDF for the standard normal.

The proof, as written:
1. $\mathrm{AUC}_Y=\Pr(Y_p-Y_n>0)=\Phi\big((\mu_p-\mu_n)/(\sqrt2\sigma)\big)$.
2. "Define $\hat Y_p=Y_p+\epsilon$, so $\hat Y_p\sim N(\mu_p,\sigma^2+\sigma_\epsilon^2)$, with $\hat Y_n$ defined
   similarly". Hence $\mathrm{AUC}_{\hat Y}=\Phi\big((\mu_p-\mu_n)/\sqrt{2\sigma^2+2\sigma_\epsilon^2}\big)$.

### S1.2 Assumptions

| # | Assumption | Explicit or implicit |
|---|---|---|
| J1 | Scores are **binormal** within class: $Y\mid y=1\sim N(\mu_p,\sigma^2)$, $Y\mid y=0\sim N(\mu_n,\sigma^2)$. The text motivates this "on the logit scale rather than on the probability scale". | Explicit |
| J2 | **Equal within-class variances** (homoscedastic; "the homoscedasticity assumption guarantees the Bayes optimal classifier is a threshold rule on the scores"). | Explicit |
| J3 | Noise is **Gaussian**, $\epsilon\sim N(0,\sigma_\epsilon^2)$. | Explicit |
| J4 | Noise is **zero-mean**. For AUC only a *class-independent* mean matters: a common shift cancels in $\hat Y_p-\hat Y_n$. | Explicit (zero mean) |
| J5 | Noise is **additive**: $\hat Y=Y+\epsilon$, with unit coefficient on $Y$. | Explicit |
| J6 | Noise is **independent of the score $Y$**. Required for $\mathrm{Var}(\hat Y_p)=\sigma^2+\sigma_\epsilon^2$ and for $\hat Y_p$ to be normal. | **Implicit** (used in the proof, not stated) |
| J7 | Noise is **independent of the class**: the same $N(0,\sigma_\epsilon^2)$ for positives and negatives ("defined similarly"). | **Implicit** |
| J8 | Noise is **independent across instances**: the positive and negative draws in $\Pr(\hat Y_p>\hat Y_n)$ carry independent noise. | **Implicit** |
| J9 | AUC is the population probability $\Pr(Y_p>Y_n)$, not a sample estimate. | Implicit |

### S1.3 Definitions, mapped to our notation

| Jung | Meaning in Jung | Ours (Claim 1b) |
|---|---|---|
| $Y$ | true score of an instance | clean logit $s=w\cdot f$ (plus the model intercept) |
| $\hat Y$ | noisy score | perturbed logit $s'=w\cdot f'$ |
| $\sigma^2$ | **within-class** variance of $Y$, common to both classes (**not** the total variance) | $\sigma_w^2$, the pooled within-class variance of $s$ on the labelled clean set |
| $\sigma_\epsilon^2$ | variance of the added noise | $\mathrm{Var}(\varepsilon)$, the residual of $\Delta=s'-s$ regressed on $s$, **after rescaling (see S1.4)** |
| $\gamma$ | $\sigma_\epsilon^2/\sigma^2$ | $\gamma_{\mathrm{eff}}$ (S1.4), **not** the registered $\hat\gamma$ |
| $\mathrm{AUC}_Y$, $\mathrm{AUC}_{\hat Y}$ | population AUC of the true / noisy score | clean / perturbed AUROC |

**Exact or asymptotic.**
- The result is **exact**: a closed-form identity under J1-J9, at the population level. No asymptotics are involved.
- No sampling theory is given, so finite-sample AUROC variability is outside the theorem.
- Range of validity: none is stated beyond the assumptions. Jung et al. add the informal reading that for
  $\gamma\lesssim 1$ the noisy AUC "is comparable to the true AUC" (worked example: AUC 0.90 at $\gamma=0.5$ gives
  0.85).
- Their own estimate of $\gamma$ uses "the average within-class variance of the true scores" (footnote 9). On 22 UCI
  datasets they found $\gamma\approx0.22$ for 5-feature rules.

### S1.4 Mapping our decomposition onto the theorem (derivation; **finds an error in the registered P1**)

Our model is $\Delta=\alpha+\beta s+\varepsilon$, so $s'=\alpha+(1+\beta)s+\varepsilon$.

- For $1+\beta>0$, AUROC is invariant to the translation $\alpha$ and to the positive scale $(1+\beta)$. So
  $$\mathrm{AUROC}(s')=\mathrm{AUROC}\big(s+\varepsilon/(1+\beta)\big).$$
- Under J1-J8 this is Jung's setting with noise variance $\mathrm{Var}(\varepsilon)/(1+\beta)^2$. Therefore
  $$\boxed{\gamma_{\mathrm{eff}}=\frac{\mathrm{Var}(\varepsilon)}{(1+\beta)^2\,\sigma_w^2}=\frac{\hat\gamma}{(1+\beta)^2}},
  \qquad \mathrm{AUROC}(s')=\Phi\!\left(\frac{\Phi^{-1}(\mathrm{AUROC}(s))}{\sqrt{1+\gamma_{\mathrm{eff}}}}\right).$$

**Erratum (A7).**
- The Claim 1b wording registered in Phase 7 says P1 is "evaluated at the clean AUROC and $\hat\gamma$", with
  $\hat\gamma=\mathrm{Var}(\varepsilon)/\sigma_w^2$. That is correct only when $\beta=0$.
- When $\beta\neq0$, using $\hat\gamma$ mis-states the predicted AUROC: for $\beta>0$ (score expansion) it predicts too
  large a drop; for $-1<\beta<0$ (compression) too small a drop.
- No test has been run, so no result is affected. The correction is recorded in CLAUDE.md beside the registered
  wording. The wording itself is not silently rewritten: the amended wording goes into the Phase 10 registration
  document, for PI approval.

**P2 made precise under the same assumptions** (our derivation, not Jung's; to be checked in Phase 8). Suppose the
clean logit is calibrated, i.e. $\mathrm{logit}\,P(y=1\mid s)=s$, which under J1-J2 means
$(\mu_p-\mu_n)=\sigma_w^2$. Then $s'\mid y$ is normal with common variance
$(1+\beta)^2\sigma_w^2+\mathrm{Var}(\varepsilon)$, and the true logit in $s'$ is linear, with:
$$b=\frac{1}{(1+\beta)(1+\gamma_{\mathrm{eff}})},\qquad
a=\bar\mu\,\frac{\gamma_{\mathrm{eff}}}{1+\gamma_{\mathrm{eff}}}-\alpha\,b,\qquad \bar\mu=\tfrac12(\mu_p+\mu_n).$$
- At $\gamma_{\mathrm{eff}}=0$ this reduces to the registered $b=1/(1+\beta)$ and $a=-\alpha/(1+\beta)$.
- The registered phrase "attenuated by $\hat\gamma$" is the factor $1/(1+\gamma_{\mathrm{eff}})$.
- The intercept gains a term $\bar\mu\,\gamma_{\mathrm{eff}}/(1+\gamma_{\mathrm{eff}})$ that the registered wording
  omits.

### S1.5 VERDICT

**APPLIES WITH CONDITIONS.**
- The theorem's assumptions are distributional assumptions on the clean scores and on the residual. All of them can
  be tested on the Phase 4 derivation data, where labels exist.
- One mapping error in the registered wording (S1.4) must be corrected before Phase 10 registration.

**Conditions Phase 8 must check empirically, and how.** On Phase 4 derivation data only, non-confirmatory.

| # | Condition | Jung ref | How Phase 8 checks it | If it fails |
|---|---|---|---|---|
| C1 | Clean out-of-fold logits are approximately normal within each class | J1 | Per-class normal Q-Q plots and a Shapiro-Wilk test, on the Eyes-Defy clean logits. Also check that the binormal AUROC $\Phi((\hat\mu_p-\hat\mu_n)/\sqrt{\hat\sigma_p^2+\hat\sigma_n^2})$ agrees with the empirical clean AUROC | Use the nonparametric convolution in the last row |
| C2 | Equal within-class variances | J2 | Ratio $\hat\sigma_p^2/\hat\sigma_n^2$ with a bootstrap CI | Use the unequal-variance form $\Phi\big(D/\sqrt{\sigma_p^2+\sigma_n^2+2\sigma_\epsilon^2}\big)$. This is our extension of Jung's proof; label it as such |
| C3 | Residual $\varepsilon$ approximately Gaussian, per perturbation type and magnitude | J3 | Q-Q plot of OLS residuals | Nonparametric convolution |
| C4 | $\varepsilon$ independent of the class | J7 | Compare residual mean and variance between classes (labels are available on the derivation data) | **The mapping does not apply.** A class-dependent residual mean changes $\mu_p-\mu_n$ directly. Model it as such, or report the direct paired AUROC only |
| C5 | $\varepsilon$ independent of $s$, not merely uncorrelated (OLS guarantees only zero correlation): no heteroscedasticity or curvature | J6 | Binned residual variance and residual mean against $s$, plus a quadratic term test | Heteroscedastic noise breaks the closed form. Use the convolution, which conditions on $s$ |
| C6 | $1+\beta>0$ (the map is order-preserving at the affine level) | J5 | Bootstrap CI of $\beta$ | $\beta\le-1$ reverses the ranking: outside the theorem |
| C7 | Clean model calibrated (needed for P2 only) | — | Clean joint (a, b) CI covers (0, 1). Phase 4 baseline: a +0.02, b 1.05 | Use the general linear-logit form, with clean slope $c_1\ne1$ |
| C8 | Finite-sample size | J9 | Prediction interval = theorem value plus paired-bootstrap AUROC sampling variability at n = 217 | — |
| C9 | Independence across images | J8 | Perturbations are applied image by image; any common part goes into $\alpha$ | — |
| — | **Fallback (no J1/J3 needed)** | — | Predicted AUROC = $\Pr\big(s_p+\varepsilon_p/(1+\beta)>s_n+\varepsilon_n/(1+\beta)\big)$, by Monte Carlo over the empirical within-class clean scores and the empirical residuals. Still needs C4 and C5 | — |

**Issue for the PI (A2; not a correction).**
- In a paired stress test the perturbed images are the clean images, so their labels are known. ΔAUROC can therefore
  always be computed directly.
- The "label-free" property of Claim 1b does not buy access to an otherwise unobservable quantity. It buys:
  - (i) a mechanism, i.e. *why* AUROC moved: translation vs affine vs residual;
  - (ii) possibly lower-variance prediction than the direct n = 217 estimate;
  - (iii) applicability to perturbed *unlabelled* pools.
- Phase 8/10 should state which of these Claim 1b's value rests on. Phase 10 should not describe the predictor as
  recovering something that labels could not.

---

## S2. Full-text reading notes (Part 2)

### S2.1 Case mix versus coefficients

**Vergouwe Y, Moons KGM, Steyerberg EW 2010.** Am J Epidemiol 172:971-80, doi 10.1093/aje/kwq223.
- **Full text read** at https://pmc.ncbi.nlm.nih.gov/articles/PMC2984249/ (the PMC XML feed is barred by the
  publisher; the HTML page was used).
- **Establishes.**
  - Two families of validation difference:
    - *case mix*: the distribution of included predictors (scenario 1), or of omitted predictors (scenario 2);
    - *coefficients*: different predictor effects (scenario 3), or overfitting (scenario 4).
  - Shown by simulation (n = 500,000), one-predictor and ten-predictor logistic models:
    - case-mix changes in included predictors leave calibration intact (CITL 0, slope ≈ 1) but move the c-statistic
      with SD(lp): 0.898 at SD 2.1, 0.747 at SD 1.1, against 0.814 at development;
    - a shift in an *omitted* predictor's severity miscalibrates the intercept (CITL 0.7) at unchanged c;
    - different coefficients lower both the slope (0.79) and c;
    - overfitting gives slope 0.55.
  - Proposes two benchmarks:
    - the **case-mix-corrected value**: simulate outcomes from the model's own predicted risks on the validation
      case mix. This needs **no validation outcomes**;
    - the **refitted value**: an upper bound from refitting.
  - It states that for calibration both benchmarks are trivially perfect (intercept 0, slope 1).
- **Does not establish.**
  - Any prediction of calibration change.
  - Any per-instance or paired analysis.
  - Any image or perturbation setting.
  - Any noise-attenuation mapping.
  - It does not separate ranking failure from calibration failure. Its split is case mix vs coefficients, which cuts
    across that distinction: an omitted-predictor shift moves calibration only; coefficient error moves both.
- **Consequence for us.** The case-mix-corrected c is a *label-free predicted c-statistic under "model still
  correct"*. It is the closest clinical precedent to P1, and it must be cited as such. The delta is that Claim 1b
  predicts the change when the model is *not* still correct (via the residual) and predicts (a, b) too.

**Nieboer D, van der Ploeg T, Steyerberg EW 2016.** PLoS One 11:e0148820, doi 10.1371/journal.pone.0148820.
- **Full text read** via NCBI efetch (PMC4755533).
- **Establishes.**
  - In simulation and in 15 traumatic-brain-injury datasets, the Wang & Lee permutation test of c-statistic change
    misreads case-mix differences as heterogeneity, and vice versa.
  - The SD of the linear predictor and the benchmark c-statistics correctly identify the case-mix direction.
  - It notes the linear predictor "is often close to a normal distribution", and that SD is inappropriate if it is
    skewed.
- **Does not establish.** Anything about calibration (deferred explicitly: "Validation studies however should also
  aim to assess … calibration"); a perturbation setting; a prediction of the size of the c change.

### S2.2 Spisak 2022 (method of record for 5b)

**Spisak T 2022.** *Statistical quantification of confounding bias in machine learning models.* GigaScience
11:giac082, doi 10.1093/gigascience/giac082.
- **Full text read** via NCBI efetch (PMC9412867).

| Item | As stated in the paper |
|---|---|
| Null hypothesis (partial confounder test) | $\hat y \perp\!\!\!\perp c \mid y$: "whether the dependence of the model output on the confounder can likely be explained by the confounder's dependence on the target variable (i.e., whether there is any confounding bias in the model)". Two other nulls are listed: full ($y\perp\!\!\!\perp\hat y\mid c$) and $y\perp\!\!\!\perp c\mid\hat y$. |
| Procedure | (1) Model the conditional distribution $Q(c\mid y)$: a GAM for a numeric $c$, multinomial logit (mnlogit) for a categorical $c$. (2) Draw $m$ permuted copies $c_{\pi^{(j)}}$ with probability $\propto q^n(c_\pi\mid y)$, using the parallel-pairwise MCMC sampler of Berrett et al. (conditional permutation test). Copies keep $c$'s dependence on $y$ but break any extra link to $\hat y$. (3) Compute the statistic on the original and on each copy. (4) $p$ = the proportion of permuted statistics at least as extreme as the original. |
| Test statistic | The coefficient of determination $R^2$ between the model output $\hat y$ and the confounder ($T(y,\hat y,c)$ can be any predefined statistic; $R^2$ is the default). The empirical analyses used 1,000 permutations. |
| Assumptions | Distributional assumptions are placed on $c\mid y$ only (it must be modelled well), **none on the model output**. It is valid for non-normal, non-linear $\hat y$. Both $y$ and $c$ must be observed on the validation data. The model is not refitted. It applies to classification and regression, and to numeric or categorical confounders. The paper cites Shah & Peters' "no free lunch" result: no conditional-independence test is valid for all distributions, hence the assumption on $c\mid y$. Robustness to misspecifying $Q$ is studied by simulation. |
| Software | `mlconfound` (https://mlconfound.readthedocs.io) |

- **Consequence for 5b.**
  - Our setting is binary $y$ (WHO anaemia) and categorical $c$ (site India/Italy, or the Italy batch). There,
    $Q(c\mid y)$ is a $2\times K$ table and the mnlogit model is saturated. The test's only modelling assumption is
    therefore met exactly.
  - $R^2$ is a **test statistic, not a variance partition**. 5b must report the partial-confounder p-value and $R^2$
    as Spisak defines them, and must not relabel $R^2$ as "share of score variance due to site".

### S2.3 Roschewitz et al. 2023 (UPA)

Nat Commun 14:6608, doi 10.1038/s41467-023-42396-y. **Full text read** via NCBI efetch (PMC10587231).
- **Establishes.**
  - Unsupervised Prediction Alignment is *piecewise-linear CDF (histogram) matching of the model's output predictions*
    on an unlabelled "alignment set" to a reference prediction distribution. Three steps, no labels.
  - On mammography (new scanners, processing updates) and on WILDS Camelyon17, it restores the SEN/SPC operating
    point.
  - The paper states: "UPA guarantees that the ROC-AUC is identical before and after the alignment (as it does not
    change the relative order of the predictions)".
- **Its explicit assumptions and limits.**
  - "UPA focuses on addressing the effects of acquisition shift only". It does not address population, prevalence or
    annotation shift.
  - "we assume that the prevalence is (roughly) preserved".
  - "If the ROC-AUC of a model were to drop significantly from one domain to another, UPA is expected to perform
    suboptimally".
  - It should not be used for automatic recalibration when the causes of the shift are unknown.
  - Evaluation used alignment sets of 1,000 cases.
- **Does not establish.** Any test or predictor of *whether* the ranking survived. UPA presupposes the
  calibration-only regime. **Delta:** Claim 1b's classification (P3) is exactly the missing precondition check for a
  UPA-type repair.

### S2.4 Label-free performance and calibration estimators

Read here: full text for ATC, DoC, AoL, AutoEval, Popordanoska and Park; abstract only for the others.

| Method | Full-text verdict | Estimates | Separates ranking from calibration failure? |
|---|---|---|---|
| ATC (Garg 2022, arXiv 2201.04234; read at arxiv.org/html) | Learns a confidence threshold on source data; predicted accuracy = fraction of target points above it. Proves accuracy identification is as hard as identifying the optimal predictor | **Accuracy** (no AUC/AUROC anywhere in the text) | No |
| DoC (Guillory 2021, 2107.03315) | Accuracy change ≈ difference of average confidences. "AUC" appears only as the domain discriminator's AUC used as a baseline distance | **Accuracy change** | No |
| AoL (Baek 2022, 2206.13089) | Probit-scaled OOD vs ID agreement lies on the same line as accuracy; needs a model collection | **Accuracy** | No |
| AutoEval (Deng & Zheng 2021, 2007.02915) | Regression from dataset-level feature statistics to accuracy, trained on a meta-set of transformed datasets | **Accuracy** | No |
| Popordanoska 2023 (2312.08586); NeurIPS 2024 as LaSCal | Importance-reweighted labelled source gives a consistent, asymptotically unbiased CE estimate; **label shift only** ($p(X\mid Y)$ fixed) | **Calibration error** | No (assumes the label-shift structure) |
| Park 2020 (2003.00343) | Upper bound on covariate-shifted calibration error, via importance weights and domain-indistinguishable features; temperature scaling on that bound | **Calibration** (as a correction) | No |
| Li 2022, Flühmann 2025, PseudoCal, TransCal, Gong 2021, Tomani 2021 | Abstract-level only (v2 S2); no new full-text claim | Accuracy / Dice / confusion counts; or calibration | No (none claims to) |

**Our delta, stated precisely.** Every family above estimates *one* quantity (accuracy, or calibration error) under an
assumption about the shift. None outputs a classification of the shift into calibration-only vs ranking-degrading.
None predicts AUROC and (a, b) jointly. Claim 1b does both, at the price of needing paired images.

### S2.5 Kim et al. 2019 (TDA vs texture)

Front Comput Neurosci 13:52, doi 10.3389/fncom.2019.00052. **Full text read** via NCBI efetch (PMC6682685).
- **Establishes.**
  - On BRATS 2017 MRI (1p/19q codeletion; 13 codeleted vs 130 non-codeleted), persistent-homology barcode features
    (GUDHI; summarised by polynomial features and birth/death/bar-length statistics) predicted as well as or better
    than PyRadiomics texture features.
  - They were less susceptible to perturbation, measured by ICC; features with ICC < 0.75 were filtered.
- **The perturbations were geometric and noise-based:** rotation, sub-pixel translation, additive Gaussian noise, mask
  volume growth/shrinkage, and contour randomisation (following Zwanenburg).
- **Does not establish.**
  - Any robustness to **intensity / photometric transformations**: no gamma, gain or contrast change was applied, and
    the images were IQR-normalised beforehand.
  - Anything about colour.
- **Consequence for Claim 3.** It cannot be cited as evidence that topological features resist lighting or white
  balance. Its relevance to Claim 3 is limited to noise and segmentation robustness. The photometric argument must
  rest on S4 (proof), not on Kim.

### S2.6 Geusebroek 2001 and Gevers 1999 (colour invariance): what the classes actually are

**Geusebroek J-M, van den Boomgaard R, Smeulders AWM, Geerts H 2001.** *Color invariance.* IEEE TPAMI 23:1338-1350,
doi 10.1109/34.977559.
- Full text read from the authors' copy:
  https://ivi.fnwi.uva.nl/isis/publications/2001/GeusebroekTPAMI2001/GeusebroekTPAMI2001.pdf
- Sections 1-3 read in full; section 4.2 read for the RGB route.
- Table 1 is an image and did not extract. Its content was taken from the lemmas in section 3, which it summarises.

**Model.**
- Kubelka-Munk reflectance $E(\lambda,x)=e(\lambda,x)(1-\rho_f(x))^2R_\infty(\lambda,x)+e(\lambda,x)\rho_f(x)$; with
  constant Fresnel this is Shafer's dichromatic model.
- Validity is stated as: material "thick, i.e., not transparent nor translucent", and patches locally planar.
- Useful material classes named: dyed paper, textiles, opaque plastics, paint films, enamel, dental cements.

**Invariant classes** (each also generates a complete set by differentiation, Proposition 2):

| Class | Conditions assumed | Invariant to | Not invariant to |
|---|---|---|---|
| **H** ($E_\lambda/E_{\lambda\lambda}$; hue-like) | Equal-energy (white) illumination; dichromatic | viewpoint, surface orientation, illumination direction, illumination intensity, **Fresnel reflectance (highlights)** | **illumination colour** |
| **C** ($E_\lambda/E$ and higher spectral derivatives normalised by $E$) | Equal-energy illumination; **matte, dull** surface | viewpoint, surface orientation, illumination direction, illumination intensity | highlights; illumination colour |
| **W** ($E_x/E$; spatial derivatives normalised by intensity) | Equal-energy **and uniform** illumination; matte; **planar** (Mondrian world) | illumination intensity level only | shading/shadow edges (stated: "will include shadow edges"); geometry; colour |
| **N** ($\partial_x(E_\lambda/E)$; spatial change of spectral slope) | Matte surface; **single illumination spectrum** over the scene | viewpoint, surface orientation, illumination direction, illumination intensity, **illumination colour** | highlights. **It is only an edge (spatial-derivative) quantity**: it does not give the colour of a uniform region |
| **E** (raw spectral energy) | — | nothing ("sensitive to all the conditions cited") | everything |

- Section 3.5 (U, interreflections) did not extract legibly; nothing about it is recorded.
- The paper orders the classes from broad to narrow, and recommends "using the narrowest set of invariants for known
  imaging conditions".

**Measurement from RGB (section 4.2).**
- The spectral derivatives are approximated by a linear transform of RGB "when camera response is linearized". The
  RGB sensitivities are assumed to span a band similar to the human eye.

**Gevers T, Smeulders AWM 1999.** *Color-based object recognition.* Pattern Recognition 32:453-464,
doi 10.1016/S0031-3203(98)00036-3.
- Full text read from the authors' copy: https://staff.fnwi.uva.nl/th.gevers/pub/GeversPR99.pdf

| Model | Conditions | Invariant to | Not invariant to |
|---|---|---|---|
| normalised rgb, saturation S, $c_1c_2c_3$ ($c_1=\arctan(R/\max(G,B))$ etc.) | dichromatic, **white illumination**, matte dull surface | viewing direction, object geometry, illumination (direction/intensity) | highlights; illumination colour |
| hue H, $l_1l_2l_3$ | same, shiny allowed | the above **and highlights** | illumination colour |
| $m_1m_2m_3$ (ratio between **neighbouring pixels**: $C_1^{x_1}C_2^{x_2}/(C_1^{x_2}C_2^{x_1})$) | **narrow-band sensors**; illumination colour locally constant over the two pixels; matte | illumination **intensity and colour**, viewpoint, geometry, illumination direction | — (stated: under its assumptions) |

- Their stated result: "recognition accuracy degrades substantially for all color features other than $m_1m_2m_3$
  with a change in illumination color".

**What they establish, and what they do not, for this project.**
- They establish *conditional* invariances: each class is invariant to a named group of imaging changes *if* its
  physical model holds.
- The required conditions are opaque thick materials, dichromatic reflection, linearised sensor response, and (for
  colour constancy) narrow-band sensors or a single illuminant spectrum.
- **None of these is guaranteed for our images.**
  - Palpebral conjunctiva is translucent, vascularised tissue with sub-surface scattering, outside the Kubelka-Munk
    "not transparent nor translucent" condition.
  - Phone JPEGs are tone-mapped and gamma-encoded, not linear.
  - Phone sensors are not narrow-band.
- So the classes give a *theoretical prior* for ordering features by expected photometric robustness. They do not
  give a guarantee.
- Under the same diagonal (von Kries) model, our Phase 4 `white_balance` perturbation is exactly a per-channel gain in
  linear RGB. In linear space, an $m$-type neighbour ratio is unchanged by it: the gains cancel. This is our deduction,
  not their claim.
- `illuminant_change` (Bradford, non-diagonal) and `gamma` are not covered by any class's guarantee.

### S2.7 Ovadia 2019 and Hendrycks & Dietterich 2019 (checking Phase 6's record)

**Ovadia et al. 2019** (arXiv 1906.02530; full text at arxiv.org/html):
- **Confirmed.** "Classifiers on both datasets show poorer accuracy and calibration with increasing shift". This uses
  "80 different distortions (16 different types with 5 levels of intensity each … introduced by Hendrycks &
  Dietterich)".
- Methods reach comparable low ECE at small shift, and ensembles do best at larger shift.
- The Criteo tabular experiment reports degrading AUC and Brier score with increasing shift.
- Phase 6's v1-V1 summary stands.

**Hendrycks & Dietterich 2019** (arXiv 1903.12261; full text at arxiv.org/html):
- **Body now read.** The benchmark's metrics are the Corruption Error (CE, error normalised by AlexNet, summed over 5
  severities), mCE, relative mCE, the Flip Rate / mFR and a top-5 distance.
- **No calibration metric is used.** The authors explicitly avoid predicted probabilities: "nor do we directly use
  predicted class probabilities due to differences in model calibration".
- v1-U12 is resolved. "ImageNet-C/P reports no calibration metric" may now be asserted, citing the mFR passage.
- Phase 6 recorded nothing wrong here: it asserted nothing beyond the benchmark.

---

## S3. Retrieval retries (Part 3)

### S3.1 The two named retries

**"The Calibration Transfer Gap" (v1-U2): now VERIFIED, as a non-peer-reviewed preprint.**
- Neyigapula BS (independent researcher), *The Calibration Transfer Gap: When Recalibration Parameters Fail to
  Transfer under Distribution Shift*. Research Square preprint, posted 2026-10-16, doi 10.21203/rs.3.rs-11014477/v1.
- Verified against Crossref (type posted-content) and the Research Square PDF. Full text extracted with pypdf.
- Content (read):
  - The gap is the excess calibration error from transferring a source-fitted calibrator vs refitting on target, with
    disjoint target splits. It is **regime-dependent**: a sentiment shift gives a temperature-ECE gap of 0.003 → 0.021;
    a cross-genre NLI model shows none.
  - Parameter drift is associated with the gap, but the association weakens under independent estimation
    (ρ 0.64 → 0.35).
  - **Propositions 1-2: mean confidence, variance and accuracy do not identify the conditional-correctness curve.**
    Label-free heuristics fail to beat the source calibrator.
  - Text and tabular only; no medical imaging.
- Bearing:
  - It supports "identifying the regime becomes the central problem", the premise of Claim 1b.
  - Its identifiability result says *marginal* confidence summaries cannot do it. That is consistent with our view
    that an unpaired, distribution-level Phase 9 check is weak, and that pairing is what Claim 1b relies on.
  - Cite it as a preprint only.

**Retinal calibration paper (v1-U3): now VERIFIED, peer-reviewed.**
- Rahat SRUI, Shaikh MH, Sorna IJ, Mahajan M 2026. *Calibration failure and limited-label recalibration of retinal
  image classifiers under dataset shift.* Discover Artificial Intelligence 6:1549, doi 10.1007/s44163-026-02520-5.
- Route: the Springer collection page JSON-LD gave the DOI; Crossref confirmed it (journal-article, 2026-10-21); the
  full-text PDF came from link.springer.com (open access) and was read via pypdf.
- **What it says.**
  - Five EfficientNet-B0 models trained on APTOS 2019: internal AUC 0.997 ± 0.002, external Messidor-2 AUC
    **0.665 ± 0.066**, and accuracy 0.981 → 0.639. **Discrimination broke as well as calibration.**
  - Source-domain temperature scaling gave negligible target correction.
  - Labelled target recalibration (25-200 labels; temperature, Platt, beta, isotonic) improved ECE (temperature
    0.108 → 0.085; beta 0.061 at 200 labels) and Brier, "but did not restore discrimination or remove classification
    errors".
  - HCER@0.9 fell 0.220 → 0.001 only because coverage collapsed 0.667 → 0.005.
  - Prevalence differed between the datasets. The authors do not decompose the shift: "A scalar temperature has no
    intercept and is not a dedicated correction for label shift".
- **Correction of the Phase 6/7 snippet.** v2-U2 recorded a search-snippet claim that "zero-shot AUROC [was] within
  0.03-0.04 of target-trained networks". **The paper does not say this.** Its external AUC fell by about 0.33. The
  snippet was never cited, under the DO-NOT-CITE rule; this is why that rule exists.
- **Bearing on Claim 1.**
  - It is a medical-imaging case in the *strong-shift* regime, where ranking and calibration fail together, like our
    Phase 4 strong colour shifts.
  - It is **not** a case of "calibration fails while discrimination holds". It supports v1-F7 (strong shift breaks
    both) and the Claim 1b regime framing. It gives no support to Claim 1's calibration-only form.

### S3.2 Review of both UNVERIFIED tables

Retried only where an entry bears on a claim or on a method we intend to use.

| Entry | Bears on | Retried? | Outcome |
|---|---|---|---|
| v1-U1 Desai 2026 | Claim 1 context | **No** (PI instruction) | DO NOT CITE |
| v1-U2 Calibration Transfer Gap | Claim 1b | Yes | **VERIFIED** (preprint) |
| v1-U3 retinal calibration | Claim 1 | Yes | **VERIFIED** (Discover AI 2026) |
| v1-U4 Garcia-Casal 2023, WHO cutoff history | Claim 2 background | Yes: PubMed author+topic search (0 hits); Crossref bibliographic search | **Still unverified.** The nearest record is Garcia-Casal MN, Pasricha S-R, Sharma AJ, Peña-Rosas JP 2019, Ann NY Acad Sci, doi 10.1111/nyas.14090 (WHO technical meeting on Hb use). Not read, so not known to contain the "1968 / five studies" history. DO NOT CITE either until read |
| v1-U5 HemoCue / survey figures | Claim 2 background | No (sources unnamed in CLAUDE.md; nothing to retry) | DO NOT CITE |
| v1-U6 Hébert-Johnson; v1-U7 Pfohl; v1-U8 JMIR mammography; v1-U9 Podkopaev/Park plan; v1-U11 Nazim-E-Alam journal | none directly (fairness, or already covered by verified sources) | No | DO NOT CITE (Park 2020 itself is v2-V11, verified) |
| v1-U10 TCE venue | 5a (ECE methods) | Yes | **VERIFIED**: listed in PMLR v216 (UAI 2023, https://proceedings.mlr.press/v216/), title "TCE: A Test-Based Approach to Measuring Calibration Error" |
| v1-U12 Hendrycks body | Claim 1 framing | Yes | **VERIFIED / resolved** (S2.7) |
| v2-U1 LaSCal NeurIPS 2024 | label-free CE methods | Yes | **VERIFIED**: Crossref doi 10.52202/079017-2088, *Advances in Neural Information Processing Systems 37*, pp. 65386-65414, authors Popordanoska, Radevski, Tuytelaars, Blaschko |
| v2-U2, v2-U3 | (= v1-U3, v1-U2) | — | see above |
| v2-U4, U5, U6, U9 | not methods we will use | No | DO NOT CITE |
| v2-U7 Gevers photometric chapter | Claim 3 | No: superseded by reading Gevers & Smeulders 1999 in full | DO NOT CITE (not needed) |
| v2-U8 persistence invariance under monotone maps | Claim 3 | — | **Resolved by proof (S4)**, with verified references (Cohen-Steiner, Edelsbrunner & Harer, *Stability of Persistence Diagrams*, DCG 37:103-120, doi 10.1007/s00454-006-1276-5; author copy read; Edelsbrunner & Harer, *Computational Topology*, AMS 2010, doi 10.1090/mbk/069, record only) |

**Moved from unverified to verified: 5.**
- v1-U2, Calibration Transfer Gap (preprint);
- v1-U3, Rahat et al. 2026;
- v1-U10, TCE in PMLR v216;
- v1-U12, Hendrycks & Dietterich body;
- v2-U1, LaSCal in NeurIPS 37.

Plus one resolved by proof rather than by a source: v2-U8. **Still unverified after retry: 1** (v1-U4). Desai not
attempted.

---

## S4. Persistent homology under monotone intensity maps (Part 4)

### S4.1 Verdict on the proposed statement

**Correct, with four conditions the proposed wording omits.**
- Counts must be **threshold-free**. A count at a fixed intensity, or above a fixed persistence, is **not** invariant.
- The map must be **strictly** increasing. Rounding, clipping and quantisation are not.
- The map must act on **the filtration function itself**: no resampling or smoothing between the photometric change
  and the filtration.
- "Per-channel" maps preserve only filtrations built on **one channel** (or on a strictly increasing function of it),
  never on channel combinations.

### S4.2 Setting

- Let $K$ be the finite cubical or simplicial complex built on the masked pixel grid.
- Let $f:\mathrm{Vert}(K)\to\mathbb R$ be the filtration function, e.g. one colour channel. It is extended to cells
  by the lower-star rule $f(\sigma)=\max_{v\in\sigma}f(v)$.
- Sublevel complexes are $K_f(t)=\{\sigma: f(\sigma)\le t\}$.
- Persistent homology of $f$ is the homology of the nested family $\{K_f(t)\}_t$ with the inclusion-induced maps. Its
  persistence diagram $D(f)$ is the multiset of (birth, death) pairs; essential classes have death $+\infty$.
- Let $\varphi:\mathbb R\to\mathbb R$ be **strictly increasing**, and $g=\varphi\circ f$ (on vertices, then lower-star).

### S4.3 Proof

1. **The lower-star extension commutes with $\varphi$.** For every cell, since $\varphi$ is increasing,
   $g(\sigma)=\max_{v}\varphi(f(v))=\varphi(\max_v f(v))=\varphi(f(\sigma))$.
2. **Sublevel sets are re-indexed, not changed.** Since $\varphi$ is strictly increasing, for every $t$,
   $g(\sigma)\le\varphi(t)\iff f(\sigma)\le t$. So $K_g(\varphi(t))=K_f(t)$.
   - The two filtrations consist of *the same subcomplexes, in the same order, with the same inclusions*.
   - Only the real-valued labels of the steps differ.
   - Strictness also preserves ties exactly: $f(\sigma)=f(\tau)\iff g(\sigma)=g(\tau)$.
3. **Persistence depends only on the ordered family.** The homology groups $H_k(K_f(t))$ and the inclusion maps are
   determined by the subcomplexes. So a class born at $K_f(b)$ and dying entering $K_f(d)$ is born at
   $K_g(\varphi(b))$ and dies entering $K_g(\varphi(d))$. Hence
   $$D(g)=\{(\varphi(b),\varphi(d)) : (b,d)\in D(f)\},\qquad \varphi(+\infty):=+\infty .$$
4. **Pairing is identical.** Refine both filtrations to a simplexwise order by the same deterministic tie-break (e.g.
   dimension, then index). Step 2 gives the identical total order. The standard persistence algorithm sees an
   identical boundary-matrix column order. Therefore it pairs **the same creator cell with the same destroyer cell**,
   and the pairing structure is invariant. ∎

### S4.4 What is and is not invariant (Tiers)

**Invariant under every strictly increasing $\varphi$:**
- the number of points of $D$ (all pairs, including zero-persistence pairs if the simplexwise convention counts them);
- the number of essential classes, i.e. the Betti numbers of $K$;
- which pixels or cells create and destroy each feature (the pairing and its spatial location);
- the order of births and the order of deaths;
- any statistic that depends only on these ranks, e.g. Betti numbers indexed by **filtration rank (quantile)** rather
  than by intensity.

**Not invariant:**

1. **Lifetimes $d-b$.** Counterexample: pairs $(0.2,0.4)$ and $(0.6,0.8)$ both have lifetime 0.2. Under
   $\varphi(t)=t^2$ they become $(0.04,0.16)$ and $(0.36,0.64)$, with lifetimes 0.12 and 0.28. Lifetimes change, and
   even their **order** changes. So total persistence, persistence entropy, "longest bar" and persistence landscapes
   are not invariant.
2. **Betti numbers at a fixed intensity $t$.** $\beta_k(K_g(t))=\beta_k(K_f(\varphi^{-1}(t)))\ne\beta_k(K_f(t))$ in
   general. Neither is any count of features with lifetime above a fixed $\varepsilon$.
3. **Positive affine maps** $\varphi(t)=at+c$, $a>0$, are the exception within (1): every lifetime is multiplied by
   $a$. So ratios of lifetimes, and lifetimes normalised by the range or IQR of $f$, are invariant under affine maps
   only.
4. **Stability bound** (Cohen-Steiner, Edelsbrunner, Harer, Main Theorem, read in the author copy: "Let X be a
   triangulable space with continuous tame functions f, g : X → R. Then the persistence diagrams satisfy
   $d_B(D(f),D(g))\le\|f-g\|_\infty$").
   - With $g=\varphi\circ f$, every point moves by at most $\sup_{t\in f(X)}|\varphi(t)-t|$ in each coordinate. So
     each lifetime changes by at most twice that.
   - This bounds Tier-2 drift. It is small only when $\varphi$ is close to the identity on the occupied intensity
     range.

**Conditions that break Tier-1 invariance in practice:**
- **Non-strict maps.** Clipping at 0/255, 8-bit rounding after the map (our perturbation module re-encodes "with
  rounding and clipping"), and compressive maps on a quantised range merge distinct values. This creates ties, which
  can change the simplexwise order and the pairing, and creates or removes zero-persistence pairs. Invariance holds
  only up to quantisation; Phase 11 must measure this, not assume it.
- **Resampling or smoothing between the photometric change and the filtration.** Averaging does not commute with a
  nonlinear $\varphi$: $\varphi(\bar f)\ne\overline{\varphi(f)}$. A Gaussian pre-smoothing, the box resampling used to
  bring photos to mask size, or JPEG re-encoding destroys exact invariance for non-affine $\varphi$. They commute with
  affine maps up to rounding.
- **Channel combinations.** A per-channel monotone map (white-balance gains, per-channel gamma, exposure) is monotone
  on each channel, but not on a weighted sum or a ratio of channels.
  - Counterexample: pixels $p=(R,G)=(0.1,0.5)$ and $q=(0.3,0.2)$ have $R+G$ of 0.6 > 0.5. After an R-gain of 3 they
    become 0.8 < 1.1, so the order flips.
  - So filtrations on grayscale, L*, or any colour-weighted combination are **not** covered.
  - Non-diagonal maps (our Bradford `illuminant_change`) are not per-channel and are covered for no single channel.
- **Decreasing maps** turn sublevel into superlevel filtrations. They are not covered above.

### S4.5 Three-tier stratification for Claim 3 (to be pre-specified before Phase 11 computes anything)

| Tier | Features | Invariance class (exact, under the S4.4 conditions) | Expected photometric robustness |
|---|---|---|---|
| **Tier 1** | Order-based topological features on a **single channel** (or a strictly increasing function of one channel), computed on unsmoothed, unresampled pixel values: total pair counts, essential-class counts, rank-indexed Betti curves, pairing and location statistics; also purely geometric (mask) shape features | Invariant to all strictly increasing per-channel maps of that channel (gain, exposure, per-channel gamma), up to quantisation and clipping | Highest |
| **Tier 2** | Persistence-valued features (lifetimes, total persistence, entropy, landscapes); normalised or ratio representations (range- or IQR-normalised lifetimes; chromaticity ratios of the Gevers rgb/$c$ type; $m$-type neighbour ratios) | Partial: invariant to a sub-group only (positive affine maps for normalised lifetimes; common intensity scaling for chromaticity; diagonal gains in **linear** RGB for $m$-ratios). Otherwise drift is bounded by stability | Intermediate |
| **Tier 3** | Intensity texture on grayscale (GLCM, GLRLM, first-order statistics); any feature computed after a colour-weighted channel combination or after smoothing or resampling of a non-affinely mapped image; raw chromatic statistics (the frozen 191) | None guaranteed | Lowest |

Rules:
- The tier of each structural feature, **and the perturbation group it is claimed invariant to**, must be written into
  the Phase 11 pre-specification before any feature is computed.
- The quantisation and resampling conditions above must be measured on synthetic images first, not assumed.

---

## Adherence (A1-A8, B1-B12, C1-C3)

| Item | Status | Note |
|---|---|---|
| A1 | n/a | No result. |
| A2 | Verified | Every verdict carries its conditions (S1.5 table; S4.1). The "label-free" value question is raised to the PI (S1.5). |
| A3 | **Declared** | (1) Registered Claim 1b P1 mapping error, γ̂ vs $\hat\gamma/(1+\beta)^2$, recorded beside the wording; the amended wording is for the Phase 10 registration document. (2) Phase 9's role is narrowed (PI retraction, recorded in CLAUDE.md). (3) Claim 3 stratification goes from two to three tiers. (4) `requirements.txt` gains pypdf, and is committed although it was not in the phase's `git add` list, because the environment record requires the pin. |
| A4 | Verified | Full-text check of the load-bearing sources done (S2). Residuals: Geusebroek Table 1 and section 3.5 not extractable; six minor label-free methods remain abstract-level; v1-U4 unverified. |
| A5 | Verified | The retinal paper, which turned out to contradict our own earlier snippet, is reported at full weight (S3.1). |
| A6 | n/a | — |
| **A7** | **Declared, three corrections** | (1) P1 mapping (S1.4). (2) The v2-U2 snippet about the retinal paper was false. It was never cited; it is now recorded. (3) v2 S5 cited Kim 2019 for "topological features less perturbation-sensitive than texture" without noting that the perturbations were non-photometric. Narrowed in S2.5. |
| A8 | Verified | All work maps to Claims 1/1b (S1, S2.1-S2.4, S3), 2 (S2.2) and 3 (S2.5-S2.6, S4). No new side questions. |
| B1-B12 | Verified (n/a) | No dataset touched. B11/B12: the Geusebroek/Gevers validity conditions (opaque material, linear response) are stated as unmet for conjunctival phone images, beside the invariance table, not deferred to a limitations section. |
| C1-C3 | Verified | Claim 1 unchanged. Claim 1b keeps its registered wording, with an erratum beside it. Claim 3's stratification is refined, not re-scoped. |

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
