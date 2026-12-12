# PallorShift: project state (handoff document)

**Last updated: 2026-12-12, Phase 12 (Claim 1 v2: registration frozen, run; verdict PARTIALLY SUPPORTED; D-126 to D-134; next: Claim 3 staged run, D-134). Earlier: 2026-12-11, Phase 11c (Claim 1 results package `results/claim_1/`, D-125; Claim 3 untouched; earlier the same day Phase 11a: Claim 3 analysis code frozen, dry run PASSED, Phase 11b full run on PI instruction, D-124).** Read this at the start of every session,
after `CLAUDE.md` (STATUS BOARD, PHASE CHECKLIST) and `docs/DECISION_LEDGER.md` (moved out of CLAUDE.md 2026-12-10, D-102), which are the current state of every
decision (commitment A9). Every phase updates it. Where this file and CLAUDE.md disagree, CLAUDE.md is the record and this file is
corrected.

---

## 1. What the project is

PallorShift is a journal-paper project (author and PI: Demian Sharwin Xaxa, Karunya Institute of Technology and
Sciences). It is a **multi-dataset transportability benchmark for image-based anaemia screening, with calibration as the
primary endpoint.** Thesis: pallor (colour) is the wrong channel, because melanin, lighting and camera white balance
corrupt colour. Structural and morphological features should carry the physiology more robustly.

| Claim | Statement | Status in one line |
|---|---|---|
| **1** | Calibration transfers worse than discrimination, and the field's metrics are blind to it | Tested in part: prior-shift axis confirmed; strong-chromatic-shift prediction FAILED |
| **1b** | A paired per-image score-displacement decomposition (Δ = α + β·s + ε) predicts in advance whether a shift is calibration-only or ranking-degrading, and predicts ΔAUROC and (a, b) | Registered, data-derived, UNTESTED; generalised method FAILED its own synthetic validation |
| **2** | The label instrument is part of the domain (covariate, label and concept shift are distinct) | Definition axis partly shown; covariate and instrument axes not yet run |
| **3** | Chromatic features carry the shift; structural features carry the physiology | Untested on real data; registration FROZEN; §11 FAILED (D-105), one-shot amendment VALIDATED (D-112); anchor calibrated (D-113); analysis code frozen and dry run passed (Phase 11a); full run Phase 11b (D-124) |

---

## 2. Working protocol and standing commitments

- One phase per Claude Code session. Sessions are cleared, so CLAUDE.md is the project's entire memory. Each phase
  writes a report in `docs/phase_reports/`, updates CLAUDE.md (with a dated changelog) and updates this file.
- `docs/PROJECT_COMMITMENTS.md` (24 items; A9 added in Phase 8.3) governs every phase, and every phase report ends with an adherence section:
  - **A1** no claim without power (underpowered = INCONCLUSIVE + MDE);
  - **A2** limitation adjacent to the result;
  - **A3** no quiet drift;
  - **A4** prior art before a claim;
  - **A5** negative results at full weight;
  - **A6** pipeline derived, not assumed;
  - **A7** own errors reported;
  - **A8** scope = the three claims (side questions are parked);
  - **A9** decision ledger: every decision and change of position recorded in `docs/DECISION_LEDGER.md` (in CLAUDE.md until 2026-12-10), never deleted or silently
    edited;
  - **B1-B12** dataset correctness: audit before build; repair the repairable; never impute the outcome; a dataset
    excluded from analysis may still be evidence (B6); report each defect's cost; masking mandatory; proceed on
    available data (B10); limitations adjacent (B11); a limitation never substitutes for an unsupported result (B12);
  - **C1-C3** scope: claims change only by explicit agreement; any country in scope; deliverable = paper + derived
    pipeline.
- Hard constraints (CLAUDE.md):
  - existing data only;
  - patient images never leave the machine or enter a chat;
  - tracked outputs are aggregate-only, with cells < 10 suppressed;
  - figures only via `save_figure`;
  - pre-commit privacy guard installed;
  - seed 42;
  - **(6)** Claim 1b needs paired images, so it is a stress test, never a deployment monitor;
  - **(7)** the power ceiling, section 9.
- Citations: check the local catalogue of the eleven foundational papers first, then the verified lists in
  `docs/prior_art_v1.md`, `docs/prior_art_v2_decomposition.md` and `docs/source_verification_v1.md`. A paper in none of
  them is not cited.

---

## 3. Status of each claim, with the statistics

### Claim 1 (calibration transfers worse than discrimination)
- **Phase 12, Claim 1 v2 (2026-12-12; evidence of record; `docs/claim1_registration_v2.md`, tag
  `claim1-v2-registration`; `results/claim_1/v2/`; D-130, D-132): verdict PARTIALLY SUPPORTED.** Competence gate
  (home AUROC lower 95% CI ≥ 0.65) passed by Eyes-Defy, Girija eye, Collings LX5 and C; failed by India → Italy
  (UNINFORMATIVE, cautionary; its benefit-forgone figures withdrawn, D-129). A-primary Eyes-Defy → Girija eye (labels
  at Hb < 12.5): AUROC 0.889 → 0.507 (Δ −0.383, 90% CI −0.434 to −0.331), calibration fails: R2; EM prior correction
  ineffective. A-secondary R4 (within-India target AUROC 0.504). Collings R4 (Δ −0.007, −0.072 to +0.057; precision
  could not reach ±0.05), calibration fails, threshold sensitivity −0.53; label-free alignment recovers 87-97% of ICI.
  C fold-repeat (20 seeds): no condition R1. Cross-claim exposure for Claim 3: D-133. The bullets below are the
  earlier record; where they conflict, Phase 12 governs.
- **Confirmed (theory and synthetic):** AUROC is exactly invariant under strictly increasing score maps. Synthetic: AUROC
  change 0.0 while ECE rose 0.004 → 0.205 and slope fell to 0.51.
- **Confirmed on real data (prior-shift axis):** India → Italy pilot on Eyes-Defy. Observed intercept displacement
  −2.21 [−2.88, −1.54] vs predicted prior component −2.38 (remainder +0.18, not detectable). The prior correction
  removes 72% of ICI. Benefit forgone 113 / 213 per 1,000 at thresholds 0.2 / 0.3. Limitation: the India model had no
  source discrimination (out-of-fold AUROC 0.505), so this is mechanism only.
- **FAILED (pre-registered):** strong chromatic shift was expected to leave AUROC intact. On Eyes-Defy at
  dataset-scale magnitude it did not: ΔAUROC white balance −0.133, illuminant −0.309, exposure −0.152, melanin −0.105
  (gamma −0.027 [−0.076, +0.024] the exception). Beyond that scale the ranking inverted.
- **Real paired device shift (Phase 9, Collings 2016, n = 94; published measurements, supporting only):** a
  logistic model on palpebral EI fitted on the LX5 and applied to the iPhone 5S kept AUROC (0.819 → 0.817) but lost
  calibration (joint a +1.71 [1.03, 2.66], b 0.46 [0.28, 0.71]); the transferred threshold's sensitivity fell 0.684 →
  0.132. Limits: one haemato-oncology centre, two 2013-era devices, one chromatic summary, whole-pipeline shift.
- **Calibration-only harm,** Eyes-Defy: up to 338 [291, 378] net true positives per 1,000 forgone (white balance 2×;
  Phase 4 censored value; repaired 303 [281, 323], Phase 11c T6).
- **Phase 11c results package (`results/claim_1/README.md`, D-125):** pilot reproduced exactly; every Claim 1 number
  now in T1-T6 with source rows. New: **Italy → India** (plan v2 §1, first run): AUROC 0.873 → 0.757 (Δ −0.116
  [−0.249, 0.014], MDE80 0.19, INCONCLUSIVE) while calibration failed (calibration-in-the-large 5.88, slope 0.33, ICI
  0.545; prior correction removes only 39%, remainder +1.42 [0.24, 2.60]); caveat: Italy's home discrimination spans
  the 1-31 / 32-123 discontinuity. The pooled Italy prior correction leaves Italy 1-31 at ICI 0.491. Repaired CIs, ICI
  and benefit forgone done (D-057 part); D-010 verdict unchanged; fold-repeat not run.
- PI decision: Claim 1 is NOT reformulated; it is reported as tested, and Claim 1b is added.
- Novelty: the concept is established in clinical prediction (Davis 2017; Steyerberg & Vergouwe 2014; Van Calster).
  The contribution is the first measurement in surface-image anaemia screening (0 of 26 full-text studies assess
  calibration; Ghahroudi 2026 agrees).

### Claim 1b (decomposition)
- **Phase 8 formula gate PASSED** (synthetic binormal; max errors AUROC 0.0012, slope 0.0061, intercept 0.0187).
- **Jung conditions on Phase 4 data: C1, C3, C4, C5, C9 FAIL widely.** The closed form applies to no Phase 4
  condition. The MC fallback is admissible in 5 Eyes-Defy conditions and 0 Girija conditions.
- **Phase 8.1 generalised method FAILED its own registered synthetic validation:** D1 false FAILS on curved_monotone
  at prevalence 0.15, tercile-median range 0.24 vs bound 0.2. It was never applied to real data, so the Part 4 verdict
  was NOT EVALUATED.
- The frozen-model design fails D4 (apparent slope 8.6 / 3.6).
- **Decision D4:** a v3 registration is legitimate, because the failure was synthetic and no real-data result was seen.
  If v3 passes synthetic validation, runs on real data and fails, **there is no v4.**
- **P3 cannot be tested on the current cohorts** (section 9).
- Prior art: ADJACENT, close to TAKEN (Jung et al. 2017 Thm 4.1; Vergouwe 2010; Nieboer 2016). Ours is only the paired
  per-image decomposition used to classify a shift in advance.

### Claim 2 (label instrument is part of the domain)
- **Definition axis: partly shown** (Girija, diagnostic only). Labels at 12.0/12.5/13.0 give AUROC 0.697/0.730/0.710
  (moves ≤ 0.03) while sensitivity goes 0.086/0.174/0.232 and accuracy moves 8 points. Prevalence jumps +69.7 pp
  between Hb < 13.0 and < 13.1 (the heap).
- **Covariate axis: testable now,** with Spisak's partial confounder test (`mlconfound`, method of record). Not run.
- **Instrument axis:** needs SEWA's paired measurements, OR a simulation propagating Locks 2024's published shift
  (200 pregnant women; capillary HemoCue 51.1% vs venous 37.5% anaemic at Hb < 11.0; 13.6 pp). **It must be labelled a
  simulation grounded in published measurement, never our own measurement.**
- Synthetic: label noise alone (sd 0.8, bias +0.5) costs AUROC 0.801 → 0.776, slope 0.89, intercept +0.45 (risk R2).

### Claim 3 (chromatic vs structural)
- **Untested.** NOVEL AS FAR AS SEARCHED (F10). Hong et al. argued it from principle and never measured it.
- **Test redesigned by the PI (D-068, 2026-12-10; supersedes the Phase 5b `d_slope_departure` test of record,
  D-024):** 2×2 feature family (chromatic vs structural) × shift family (photometric vs resolution/compression); a
  pre-registered crossover prediction; every stability result beside each family's discriminative signal on Eyes-Defy;
  real shifts (Girija within-participant, Eyes-Defy India vs Italy). Formal v2 registration is the next phase.
- **Phase 8.5 gate (D-074):** Girija palm (median 1,061 px) and Eyes-Defy conjunctiva (1,329 native) FEASIBLE; Girija
  eye FEASIBLE by box (273) but tissue thickness 130 (marginal); Girija nail INFEASIBLE (127, also pre-compressed q≈75).
  Site choice is the PI's (D-078). Girija has NO same-tissue repeat captures (D-075).
- **Phase 8.6 (D-079 to D-093):** sites chosen by the PI: Eyes-Defy conjunctiva and Girija palm primary, Girija eye
  secondary, Girija nails out; families compared within site only. Primary analysis = perturbation chains with ICC
  (Zwanenburg 2019, D-081); real shifts supporting. Yakimov fails the gate (nail 48 / skin 47 px), so it is not a Claim
  3 site (D-087) and has no repeats (D-088). H-DEF SUPPORTED (D-089), so Girija's binary class may be used for a
  RELATIVE informativeness check on palm and eye, limitation adjacent. Exclusion manifests: palm 1,368 participants,
  eye 1,370 (D-090). Collings: paired LX5/iPhone erythema index, chromatic-only supporting evidence if the PI agrees
  (D-091). Prior art: no SAME QUESTION; novelty narrowed to the crossed photometric × resolution/compression design on
  a pallor site, beside informativeness (D-092). Wemyss V46 read by the PI: motivation, not competing (D-085).
  D-093 closed in Phase 9 (D-094 to D-097).
- **Phase 9: registration v2 FROZEN** (`docs/claim3_registration_v2.md`, `ccca847`, tag `claim3-v2-registration`).
  Structural family 73 features on sRGB green (Tier 1 24, Tier 2 20, Tier 3 29); photometric (white balance,
  exposure, gamma; strong level anchored to the Collings device-mean ratio r = 1.636) × resolution/compression (blur,
  downsample k 2/4/8, JPEG 90/75/50); ICC(A,1) primary; CONFIRMED only if Δ_photo > 0 and Δ_res < 0 on both
  Eyes-Defy conjunctiva and Girija palm; MDE80 Δ ≈ 0.05-0.08 (Eyes-Defy), 0.02-0.04 (Girija palm). Synthetic
  instrument validation (§11) before any real image. Collings device ICC(A,1) 0.21 vs ICC(C,1) 0.52: the chromatic
  side shifts in level more than in rank under a real device change (D-100).
- **Phase 10 (D-101 to D-106): built, validation FAILED.** Structural extractor (73 features) and the
  resolution/compression perturbations implemented after 18 clarifications (§14 K1-K18, D-103). §11 synthetic
  validation: (a) FAILED for gamma (8-bit level merging; Tier 1 share ≥ 0.99 only 0.375 at strong), (c) FAILED for
  Frangi density (blur widens vessels, so density rises), (b) and (d) passed. The one fix was NOT used; anchor not
  calibrated; no real image opened. Real run ≈ 86 h serial. Decided by the PI: D-106 option 2.
- **Phase 10.1 (D-106 to D-116): amended validation VALIDATED.** One-shot post-failure amendment of §11 (consumes the
  one fix), committed before execution (`c65840a`): (a′) float-phantom Tier 1 identity (max abs Δ 0 over 27,600), (a″)
  stability-theorem check (0 / 2,300 violations), (b), (c)-H1, (d) pass, (c′) Frangi known-answer ρ = 0.957. The 8-bit
  Tier 1 cost is confined to compressive maps (stability theorem; carried to H3-T1). Anchor: white balance −3505.8 K
  and gamma log2 0.7148 (r = 1.636), exposure fallback +0.4413 EV (`config/claim3_perturbation_levels.json`); 64 px
  floor leaves only k = 2 on Girija eye. Prior art: Godau already V6; F-verdicts unchanged. Resumable runner ready
  (≈ 1 GB, ≈ 7-9 h at 8-12 workers). **Next: Phase 11 real-data run (D-116).**
- **Phase 11a (D-117 to D-124): analysis code first, then a dry run.** The complete §6-§10 analysis
  (`evaluation/claim3_analysis.py`, `scripts/phase11_analyse.py`; §14 AC1-AC23) was tested on synthetic features with
  planted answers and pushed (`9997ebc`) before any real-image feature existed. Dry run on 9 images (no label, no
  outcome): every loader check passed. Finding: at the prescribed 8 / 12 workers RAM is exhausted (≈ 7 GB free on the
  15 GB machine), and real images cost 3-6× the phantom estimate: recommended Eyes-Defy 4, Girija palm 6, Girija eye 12
  workers, ≈ 52 h. Pre-run notes recorded (D-119; D-123 iii: 23 a*/b* histogram tail bins are 0 on clean tissue). AC21:
  the §4.1 mask-scale chromatic sensitivity is not built. **Next: Phase 11b on PI instruction (D-124).**
- Sites: conjunctiva, palm, nail bed. **Tongue dropped** (no dataset).
- Structural features must have their invariance tier (1/2/3) pre-specified before anything is computed.
- Power at real sizes: label-dependent Claim 3 is untestable (≤ 0.27 at slope 0.7). The label-free feature-stability
  route (including Girija under B6) is the realistic one.

---

## 4. Novelty verdicts F1-F10 (Phase 6, `docs/prior_art_v1.md` S4)

| # | Finding | Verdict |
|---|---|---|
| F1 | AUROC invariant to monotone score distortion, blind to that calibration failure | ESTABLISHED |
| F2 | ECE falls with prevalence at fixed miscalibration | ESTABLISHED |
| F3 | Pooled calibration hides opposite per-stratum errors | ESTABLISHED |
| F4 | Augment-then-split inflates AUROC (+0.069) and flatters the slope (0.54 → 0.91) | PARTIALLY ESTABLISHED (calibration half novel as far as searched) |
| F5 | Moving the cutoff moves AUROC ≤ 0.03 while sensitivity nearly triples | PARTIALLY ESTABLISHED |
| F6 | Prior-shift intercept predicted from prevalence (−2.21 vs −2.38) | PARTIALLY ESTABLISHED |
| F7 | Strong chromatic shift breaks ranking as well as calibration | ESTABLISHED |
| F8 | Regime boundary (mild: calibration only; strong: both) | PARTIALLY ESTABLISHED (boundary not mapped) |
| F9 | Model encodes acquisition batch better than pathology | ESTABLISHED |
| F10 | Claim 3 | NOVEL AS FAR AS SEARCHED (anaemia imaging) |

Claim 1b gate verdict (Phase 7): ADJACENT, close to TAKEN on its quantitative core.

---

## 5. Data position

- **Eyes-Defy-Anemia** (doi:10.21227/t5s2-4j73, CC BY 4.0): INCLUDED WITH RESTRICTIONS. 218 participants (217 with lab
  Hb); India 95 / Italy 123; WHO prevalence 41.9% (India 71.6%, Italy 18.9%). **Defect R7:** Italy 1-31 is a separate
  batch holding 21 of 23 Italian anaemic cases (67.7% vs 2.2% in Italy 32-123), so within Italy label ≈ batch.
- **Girija, Kaur, Sekhar** (doi:10.21227/n7km-nr64): **SCOPED (since 2026-12-09).** EXCLUDED for label-dependent
  analysis; INCLUDED for label-free analysis under B6.
  - Licence verified CC BY by the PI from the live record (closes the Phase 2 gap).
  - Deposit: conjunctiva, both palms, up to 10 nail-bed images per participant. **All three sites audited (palm and
    nail in Phase 8.5):** 1,320 participants have all three; palm/nail have no crop fill; class = Hb < 12.5 at every
    site (53 differ from the stated Hb < 12); no same-tissue repeats; some nail files are crops of one photograph.
  - Phase 8.6: H-DEF SUPPORTED: whole-number Hb 90.6% at ≥ 12.5 vs 37.9% below; a spike of 53 at exactly 12.5
    (D-089). Exclusion manifests for palm and eye (D-090).
  - Defects:
    - 1,479 participants, not the stated 1,485;
    - 71% of Hb exactly 13.0 g/dL, with 82.8% whole numbers;
    - the class is a 12.5 g/dL donor-eligibility cut;
    - 355 byte-identical photo groups across 72 participants, 25 of them with conflicting class;
    - pre-cropped conjunctiva with 42% black fill: fill-only features reach AUROC 0.654, so masking is mandatory;
    - no EXIF;
    - 19 zero-byte files.
- **CP-AnemiC:** DROPPED (withdrawn; 303 of 710 files byte-identical; prevalence 59.7% → 43.0% after dedup). Still used
  as a benchmark in 2025 papers (arXiv 2507.15151; iJOE doi:10.3991/ijoe.v21i07.54439). Use after the withdrawal is not
  shown.
- **Declined:** Blood_Dataset/(HH) (PPG, n = 108); Sabir et al. 2024 (PPG; prevalence > ~90%).
- **Leads screened (Phase 8.5, protocol B.5):** the 250-fingernail set is Yakimov et al. 2024 Sci Data (250 patients,
  venous CBC, 27.6% Hb < 120 g/L): CANDIDATE, licence unverified, not downloaded. Collings (tabular) and Kaggle
  Bangladesh (CSV only, licence unknown) EXCLUDED. ImageHB (4,430 paediatric, 4 sites) PENDING on request.
- **Yakimov et al. 2024** (Sci Data 11:1070; figshare, CC0): **INCLUDED WITH RESTRICTIONS (Phase 8.6, D-087).** 250
  patients, one 800×600 hand image each (PNG despite `.jpg`), fixed webcam box, venous CBC Hb 4.4-16.9 g/dL; prevalence
  < 12.0 / 12.5 / 13.0 = 27.6 / 36.8 / 47.2%; no sex/age; nail and skin boxes ~48 px (gate INFEASIBLE).
- **Collings 2016** (Dataverse, CC0): EXCLUDED (no images), but holds paired LX5/iPhone palpebral erythema index for
  94 patients (D-091).
- **Requested 2026-12-10 (D-083):** ImageHB; Hong et al. 2025 multi-device conjunctiva data.
- **Pending:** SEWA Rural (gated HF; protocol medRxiv 10.1101/2025.04.10.25325591); NiADA (release unknown).
- Leave-one-dataset-out: two datasets now pass for label-dependent analysis (Eyes-Defy, Yakimov), but they differ in
  body site, so transfer between them confounds site with dataset.
- Scarcity corroborated in print: Ramos-Soto et al. 2025, "no additional publicly available conjunctiva-sclera datasets
  with clinical hemoglobin ground truth currently exist".
- Full log: `docs/dataset_inclusion_protocol_v1.md` B.4.

---

## 6. Competing work and what must be cited to whom

| Work | What it shows | Cite for |
|---|---|---|
| Islomova, Nishanova, Qodirov (under review; Zenodo 10.5281/zenodo.24330157 v1.0.0, 24528767 v2, 24628403 v3) | Pooled AUROC inflated by site; Eyes-Defy site recognised from colour at 0.998; Italy 1-31 batch, found first | the site-shortcut and batch findings; differentiate on calibration and transfer |
| Hong et al., Biophotonics Discovery 2025 (PMC12176424) | Grayscale radiomics, AUC only; phones compared by Kruskal-Wallis (p = 0.368); shape features excluded; no colour-vs-radiomics comparison | the structural-robustness argument from principle (Claim 3 measures it) |
| Ramos-Soto et al., Sci Rep 2025;15:44142 | ViT on Eyes-Defy, 98.47% accuracy, augment-then-split (217 → 651), no calibration | data scarcity statement (limitations); an example of the leakage design |
| Ghahroudi et al., Health Sci Rep 2026;9:e73219 | 58 records; calibration not utilised; 46% (28/61) high RoB in the analysis domain | the field gap |
| Liao et al., BioData Min 2026;19:74 (paper 12; out of domain) | Chest X-ray, n = 305,793; calibration reported only after post-hoc recalibration "across the independent testing cohorts" (Brier 0.06306 / 0.06326; no pre-recalibration figures; fit data in the unread supplement); "external" = another branch, prevalence 8.8% vs 9.0%; Hb ≤ 10 g/dL | supporting evidence for Claim 1 (CLAUDE.md D-065, D-066) |
| Jung et al. 2017 Thm 4.1; Vergouwe 2010; Nieboer 2016; Spisak 2022 | AUROC under score noise; case-mix vs coefficients; partial confounder test | cited, not claimed (Claim 1b; Claim 2 method) |
| Locks 2024; Garcia-Casal 2023; Brehm 2024 | Instrument-driven prevalence shift; WHO cutoff history; HemoCue error | Claim 2 background and the instrument simulation |
| Eyes-Defy depositors (Dimauro et al.) | the dataset | required data citation |
| Wemyss et al. 2025 (Physiol Meas; EMBC "Pitfalls in Using Pallor of the Eye…") | **NOT READ** (metadata only); competing/adjacent work | must be read before any Claim 3 text is written (CLAUDE.md D-016) |

**Contrary evidence (not competing work):** Rahat et al., Discover AI 2026;6:1549 (doi:10.1007/s44163-026-02520-5):
retinal classifiers under shift, external AUC 0.997 → 0.665, so ranking broke together with calibration. Evidence
against Claim 1's strong form (CLAUDE.md D-016).

**Not citable:** Desai et al. 2026 (DO NOT CITE; section 7).

---

## 7. Open errors and corrections (Claude's own included)

| # | Error / open item | Status |
|---|---|---|
| E1 | **Desai et al. 2026** was presented in CLAUDE.md as a published robustness claim this project re-examines. It is absent from the eleven PDFs, PubMed, exact-title search and a medRxiv-targeted web search. PI assessment: probable origin is Claude. The figures first appear locally in a secondary "literature analysis" document (8 Dec 2026). The only real Desai item is the 2025 SEWA protocol (no results). | Removed from the framing; DO NOT CITE. The further PDF is Liao 2026, checked (Phase 8.3 addendum, D-064): nothing outstanding |
| E2 | Garcia-Casal 2023 marked UNVERIFIED in Phases 6 and 7.1 while it sat on disk as one of the eleven (web searched before local) | CORRECTED Phase 8.2 |
| E3 | Liao 2026 "recalibrated separately on each validation set" stated without support | Downgraded in Phase 6; main text checked Phase 8.2; PARTIALLY SUPPORTED by the main text (Phase 8.3 addendum, D-065); **supplement unread (outstanding, D-046)** |
| E4 | Phase 4 stored censored probabilities (clip 1e-12): Girija baseline (a, b) reported as (0.35, 1.24), truly (0.003, 1.02); strong-perturbation slopes biased | CORRECTED Phase 8 / 8.1 (AUROC verdicts unaffected) |
| E5 | Phase 5's "size 0.19" for the fixed-model block test was one source draw; the average is 0.07-0.09 | CORRECTED Phase 5b |
| E6 | Phase 2's "30 misaligned Eyes-Defy masks" was an artefact of the check itself | CORRECTED Phase 3 |
| E7 | Registered Claim 1b P1 used γ̂ instead of γ_eff = γ̂/(1+β)² | Erratum Phase 7.1; amended wording goes to the v3 registration |
| E8 | "Phase 9 doubles as real-shift validation of the decomposition" | RETRACTED by the PI, Phase 7.1 |
| E9 | Rahat 2026 snippet claimed AUROC held (it fell 0.997 → 0.665) | Never cited; corrected Phase 7.1 |
| E10 | Kim 2019 TDA robustness was over-read as photometric | Narrowed Phase 7.1 |
| E11 | "Lighting acts monotonically on a colour score" (Claim 1's real-image premise) | Falsified Phase 4 (perturbation) |
| E12 | Ghahroudi: 58 records vs PROBAST tallies of 61 (source inconsistency); "46%" = 28/61 | Recorded Phase 8.2 |
| E13 | Locks "one timepoint": venous drawn at enrolment or within 1 week | Recorded Phase 8.2 |
| E14 | "CP-AnemiC is used after withdrawal": only 2025 use is shown; the withdrawal date is unknown | Recorded Phase 8.2; date it before claiming |
| E15 | "WHO cutoffs slightly modified in 2001" (CLAUDE.md) | Not yet checked against Garcia-Casal |
| E16 | India → Italy pilot presented as Claim 1 "confirmed on real data" (planning chat); home AUROC 0.505 | A7 D-129 (Phase 12): UNINFORMATIVE; benefit forgone withdrawn |
| E17 | Phase 12: two memory-heavy jobs run concurrently against the D-123 RAM finding (Claude Code) | Both stopped before output; sequential restart (registration §9 E1) |

---

## 8. Agreed sequence of remaining work

The PHASE CHECKLIST in CLAUDE.md is the current version of this list. **Since 2026-12-12 (D-126) the order is:**
Claim 1 v2 (Phase 12, DONE) → Claim 3 staged run (§4.1 mask-scale sensitivity first; PI overlay check; 4 / 6 / 12
workers) → Claim 3 frozen analysis → Claim 2 (definition axis with Yakimov and the Girija 12.5 case; Spisak; Locks
simulation) → Claim 1b negative write-up (D-127) → synthesis and manuscript → derived screening pipeline.
Reproductions DROPPED (D-128). Unplaced: Phase 8 C3-C5 (D-057), ECE evidential bounds (D-040). The D-069 paragraph
below is superseded.

**Superseded (D-069, 2026-12-10):** Claim 3
v2 registration → Claim 3 build and run → Claim 1 finish (repaired CIs/ICI/benefit-forgone, fold-repeat dose-response,
ECE bounds) → Claim 2 → Claim 1b decision → reproductions → synthesis (one paper, D-070) → derived screening pipeline.
Phase 9 completed the registration; Phase 10 built the instrument but its §11 validation FAILED (D-105); next is the PI decision D-106. Phase 11c (2026-12-11) compiled the Claim 1 results package and did the repaired CIs/ICI/benefit-forgone part of the Claim 1 finish; the fold-repeat and Phase 8 C3-C5 remain. The text below is the superseded Phase 8.2
wording, kept for the record.

1. **Phase 8.5:** screen the three dataset leads with the Phase 2 protocol; run the full B1 audit on Girija's palm and
   nail images (label-free use only).
2. **Claim 3 (Phase 11, moved up by D1):** structural extractor for conjunctiva, palm and nail bed, invariance tiers
   pre-specified; chromatic vs structural on the same perturbations; label-free feature-stability analysis; the label
   test of record only where the power rule allows.
3. **Claim 2:** definition axis (complete and report); covariate axis (Spisak's test); instrument axis by the Locks
   simulation, labelled as a simulation.
4. **Claim 1b:** a v3 registration only if the PI chooses (knots / D1 bound / cross-fitted score). No v4. Confirmatory
   test (Phase 10) on out-of-battery perturbations, limited by section 9.
5. Phase 12: reproduce published pipelines on Eyes-Defy. Phase 13: ECE audit tool (scoped down), then synthesis and
   manuscript. The screening pipeline is designed only after the claims are tested.
6. Throughout: keep pursuing SEWA and NiADA (B10: never wait on them). Parked: Phase 5c efficiency; Girija depositor
   correspondence.

---

## 9. Power ceiling (HARD CONSTRAINT)

At n = 217 (Eyes-Defy) and n = 1,366 (Girija), **none of the blind-regime effects is distinguishable from zero**:

| Condition | ΔAUROC | MDE80 | CI contains 0 |
|---|---|---|---|
| Eyes-Defy gamma | −0.027 | 0.072 | yes |
| Girija exposure | −0.020 | 0.040 | yes |
| Eyes-Defy JPEG | +0.006 | 0.049 | yes |

"Calibration moved while AUROC held" **cannot be demonstrated on this data by any method.** P3 of Claim 1b cannot be
tested here. **Any future phase proposing to demonstrate the blind regime on these cohorts must be refused on this
basis.** It lifts only with a larger cohort (SEWA, NiADA, a Phase 8.5 lead) or a design whose MDE is shown in advance
to be below the effect. Other ceilings: Claim 3's label-dependent test has power ≤ 0.27 at slope 0.7 on available
data. India/Italy transfer is mechanism-only.
