# Phase 12: Claim 1 v2, registration (frozen before analysis) and run

**Date:** 2026-12-12. **PI instruction** in the planning chat (D-126 to D-132; D-133 and the restart conditions added
by the PI during the phase). **Registration:** `docs/claim1_registration_v2.md`, frozen at `3f458fa`, tag
`claim1-v2-registration`. **Code:** `src/pallorshift/evaluation/claim1_v2.py`, `scripts/phase12_claim1_v2.py`,
`scripts/phase12_readme.py`, `scripts/phase12_precision.py`. **Tests:** `tests/test_claim1_v2.py` (15 known-answer),
`tests/test_phase12_script.py` (2 synthetic end-to-end). **Outputs:** `results/claim_1/v2/` (tables T1-T6 + figure
data, figures F1-F4 as SVG + PDF, precision check) and the dated v2 section of `results/claim_1/README.md`. **Claim 3
not touched** (no Claim 3 registration, levels file, runner, analysis code or dry-run output changed; the Claim 3
loader was imported, not modified).

## 0. Order of work, as executed

| step | what | commit |
|---|---|---|
| 0 | preconditions (clean, `8b2ea29`, in sync); orientation; prior-exposure audit | — |
| 1 | ledger entries D-126 to D-132 first | `3f458fa` |
| 2 | precision check on counts only (no model, no score) | `3f458fa` |
| 3 | registration written, committed, **tagged and pushed** | `3f458fa`, tag `claim1-v2-registration` |
| 4 | analysis code + synthetic tests, committed and pushed **before any real-data run** | `025a256` |
| 5a | analysis B (Collings) run; first attempt at A-features and C stopped for low memory (§3, E1) | — |
| 5b | PI checkpoint: B results, prior-art addition, D-133, §9 E1 | `3a7c777` |
| 5c | execution-only RAM guard (pause below 1.5 GB free) | `063cf2c` |
| 5d | A features (212 + 1,370 images, 0 failures, raw fingerprint unchanged) → A → C, sequential, 2 workers | results commit |
| 6 | prior-art additions (PubMed; no web search needed) | `3a7c777` |
| 7 | verification and close-out | results commit |

Free RAM before the restart 6.48 GB (6.38 GB at the start of A-features, 6.81 GB at the start of C); the guard never
paused (minimum observed 6.0 GB).

## 1. Prior-exposure declaration (STEP 0.3; registration §1)

- **Eyes-Defy ↔ Girija transfer: never computed before** (no transfer AUROC, calibration or transferred score
  distribution in `docs/`, `results/`, `logs/` or the ledger; the old Phase 9 "real-shift" item was a plan, retracted
  by D-027 before it was run). Known and overlapping: Girija eye within-dataset chromatic AUROC 0.736 (Phase 4),
  0.731 (Phase 3 Exp. 1), 0.697 at Hb < 12.0 (Exp. 3); Eyes-Defy within-dataset 0.786 (Phase 4, palpebral, WHO
  label); the Eyes-Defy → Girija tissue-statistic difference (Phase 4 magnitude calibration); India ↔ Italy transfers.
- **Collings:** all main metrics known (D-100, Phase 11c T5).
- **Phase 4 dose-response, single fold draw:** known (Phase 11c T6, D-010).
- **Cross-claim exposure (D-133):** A computes a labelled chromatic AUROC on the Eyes-Defy combined mask before the
  Claim 3 run; Claim 3 analysis code frozen at `9997ebc`.

## 2. Results (every number from `results/claim_1/v2/tables/`)

### 2.1 Precision check (registration §6; `precision_check.csv`)

Expected 90% CI half-width of ΔAUROC at true Δ = 0: A 0.063 / 0.057 / 0.049 at AUROC 0.75 / 0.80 / 0.85 (not
attainable except borderline at 0.85); B 0.063 / 0.058 / 0.052 at ρ = 0.75 (not attainable); C per seed 0.040 / 0.037
/ 0.032 at ρ = 0.75 (attainable). Eyes-Defy prevalence at Hb < 12.5: 89 / 211 (0.42); Girija eye after the Phase
8.6 manifest: 1,370 participants, 214 / 1,156.

### 2.2 Competence gate (T1)

| source model | home AUROC [95% CI] | gate |
|---|---|---|
| A-primary: Eyes-Defy (combined mask, Hb < 12.5) | 0.889 [0.843, 0.928] | PASS |
| A-secondary: Girija eye (class Hb < 12.5) | 0.754 [0.718, 0.788] | PASS |
| B: Collings LX5 EI (10-fold CV) | 0.811 [0.712, 0.896] | PASS |
| C: Eyes-Defy Phase 4 model (20 seeds) | median 0.788, median lower bound 0.725 | PASS 20/20 |
| D: India → Italy pilot (Phase 11c) | 0.505 [0.373, 0.634] | FAIL (cautionary) |

*Limitation, adjacent:* the Eyes-Defy home AUROC within India alone was 0.767 (T2c; Italy strata suppressed, < 10
events or non-events): the pooled 0.889 carries between-region signal (region and prevalence are confounded, R7).

### 2.3 A-primary, Eyes-Defy → Girija eye (PRIMARY; T2a, T2b, T3; F1, F2)

- AUROC 0.889 → 0.507; **ΔAUROC −0.383 (90% CI −0.434 to −0.331): DEGRADED.**
- Calibration fails: calibration-in-the-large −4.06 [−4.35, −3.77]; slope −0.002 [−0.005, 0.002]; ICI 0.374 (home
  0.037). **Regime R2 (ranking-degrading).**
- Clinical cost at the transported threshold (Youden on the home predictions, 0.330): sensitivity −0.358 [−0.451,
  −0.257], specificity −0.262 [−0.340, −0.182]: deterioration.
- Label-free EM correction: estimated target prevalence 0.414 against observed 0.156. EM cannot separate the classes
  when the target ranking carries no information, so the correction is ineffective (ICI 0.372; benefit forgone
  −0.2 [−1.8, 2.7] per 1,000 at 0.2). The known-prevalence correction (reference) recovers 10 [2, 17] and 28 [17, 38]
  net true positives per 1,000 at 0.2 / 0.3. The oracle was **rejected** (whole-target slope −0.002).
- Mandatory Girija caveat (D-095): "H-DEF supported by the pre-registered rule, but resting mainly on P1 (whole-number
  heaping); class = probable donor-deferral label at Hb <12.5; continuous Hb unusable."
- *Reading:* the home model's skill does not travel across this natural shift at all. AUROC would have flagged this
  shift; calibration also failed. AUROC is not blind here.

### 2.4 A-secondary, Girija eye → Eyes-Defy (supporting)

- AUROC 0.754 → 0.786; ΔAUROC +0.032 (90% CI −0.030 to +0.091): INDETERMINATE (precision §6).
- Calibration fails: calibration-in-the-large −1.17 [−1.81, −0.54]; slope 0.092 [0.054, 0.129]; ICI 0.179 (home
  0.030). **Regime R4.**
- Transported threshold: sensitivity +0.130 [0.034, 0.219], specificity −0.047 [−0.137, 0.040]: no deterioration by
  the registered criterion.
- EM over-corrected: estimate 0.871 against observed 0.422 (ICI 0.449 after correction; benefit forgone −82
  [−124, −41] per 1,000 at 0.3). The oracle (slope 0.092 > 0) was used: ICI 0.154.
- *Limitation, adjacent:* **within India alone the target AUROC was 0.504** (T2c): the pooled 0.786 reflects
  between-region separation, not within-population discrimination. The Girija caveat applies.

### 2.5 B, Collings LX5 → iPhone 5S (supporting; T4a-T4c; F3)

- Gate PASS (out-of-fold AUROC 0.811). Paired ΔAUROC −0.007 (90% CI −0.072 to +0.057): INDETERMINATE; **R4, as the
  precision check predicted** (not evidence either way). Model-free AUROCs 0.819 / 0.817.
- Calibration fails: calibration-in-the-large 3.91 [3.26, 4.55], slope 0.42 [0.23, 0.61], ICI 0.319 (home 0.067).
- Out-of-sample threshold (Youden inside 10 folds, median 18.1): sensitivity 0.684 → 0.158 (Δ −0.526 [−0.684,
  −0.368]); specificity 0.732 → 1.000. Clinical-cost deterioration: yes.
- Label-free alignment (20 cross-fitted splits; the evaluation half's LX5 values and labels never used): ICI 0.319 →
  0.087 (mean-ratio) / 0.067 (quantile), home 0.060; median recovery 0.874 (2.5-97.5%: 0.812-0.995) / 0.973
  (0.853-1.163); sensitivity at the source threshold 0.158 → 0.789 / 0.684 (home 0.684).
- *Limitation, adjacent:* n = 94, one centre, 2013-era devices, one colour measure; alignment is valid here because
  prevalence is identical on both devices by construction.

### 2.6 C, fold-repeated dose-response (supporting; T5, T5b; F1, F4)

20 fold seeds, all gate-passing. **No condition shows R1.** Modal regime R2 in 16 of 32 conditions (every white
balance, illuminant ≥ Eyes-Defy → Girija, every exposure, every melanin, gamma 3×), R3 in 14 (gamma 1 SD and
Eyes-Defy → Girija; every JPEG, rotation, translation), R4 in 2 (illuminant 1 SD; gamma 2×). Gamma at mild levels is
the closest to the Claim 1 pattern (ΔAUROC median −0.011 / −0.014, slope 0.73; R1 in 3 / 20 seeds). The white-balance
1-SD level (2,673 K) is larger than the Eyes-Defy → Girija level (1,300 K), which explains its larger ΔAUROC.
This closes D-057's fold-repeat item.

### 2.7 Overall verdict (T6; registration §7)

**PARTIALLY SUPPORTED** — rule 2: a real-shift analysis (A-primary) shows R2. Rule 1 (SUPPORTED ON REAL SHIFT) is not
met: neither A-primary nor B shows R1 (A-primary R2; B R4, at a precision the registration declared unable to show
equivalence). C does not show R1. D is UNINFORMATIVE and excluded.

**What this means for Claim 1, in plain terms.** Every gate-passing real-shift transfer (A-primary, A-secondary, B) broke calibration. On the
one natural shift with enough data to classify AUROC (A-primary), AUROC broke too, so the AUROC-blindness half of the
claim is not demonstrated on real data. The paired-device evidence (B) keeps the pattern "AUROC unchanged to within
±0.07, calibration and the operating threshold broken", but n = 94 cannot reach the registered ±0.05 margin.

## 3. Deviations and execution notes (A3)

1. **E1 (registration §9):** the first STEP 5 attempt ran A-feature extraction and C concurrently (4 workers each);
   Claude Code stopped both for low memory before any output was written. Restarted sequentially, 2 workers each,
   after a PI checkpoint. **A7, Claude Code's own error:** the Phase 11a RAM finding (D-123) was known and not
   applied.
2. **E2 (§9):** calibration-in-the-large diverged in 89 of 660 C rows (saturated logits); in all of them the slope CI
   excludes 1, so no regime depends on it. T5 medians of calibration-in-the-large for strong colour levels are not
   interpretable. F4 therefore plots the calibration slope (presentation only).
3. **Output-suppression fix after the code commit:** `threshold_metrics` now also suppresses a denominator count < 10
   (one PPV denominator of 6 in T4a); B re-run, every estimate identical (`3a7c777`).
4. **RAM guard** (`063cf2c`): batches with a pause below 1.5 GB free (PI condition); execution only.
5. **README generator** (`scripts/phase12_readme.py`) written after the code commit; it reads the tables only.
6. **F1, C rows** show the median over seeds with the median per-seed 90% CI (stated in the title).
7. **Registration §4 B iii interpretation, stated in the frozen body:** the mapping's target side uses the evaluation
   half's own unlabelled iPhone values (transductive, as in UPA); its LX5 values and labels never enter a fit.
8. **Two Claim 3 runner tests failed in the first full-suite run under load** (that run overlapped other work) and
   passed in isolation and in the idle close-out run; see §5.

## 4. Prior art (STEP 6; D-131)

Roschewitz 2023 was already verified (v2-decomposition V16, source_verification S2.3): **no A7 gap**. Van Calster 2019
(V14), Saerens 2002 (V4), Mannino 2018 (V41) already present. Added V55: Young MF et al. 2021, PLoS One
16(7):e0254629, doi 10.1371/journal.pone.0254629 (PubMed-verified): device-specific bias of one smartphone Hb app
(Apple −1.6, Android −0.7 g/dL) and different operating points; ADJACENT. Claim 1's novelty position unchanged.

## 5. Verification

- Full test suite on an idle machine at close-out (no other job running, 6.5 GB free): **261 passed, 1 xfailed**
  (the strict xfail `tests/test_decomposition_generalised.py:42` unchanged) in 38 min. The two Claim 3 runner tests
  that failed under load in the first run (`test_only_restricts_the_run_and_unit_format_is_unchanged`,
  `test_end_to_end_runner_then_analysis_writes_the_verdict`) PASS; they also passed in isolation earlier. The
  load-time failures are recorded here; no Claim 3 file was changed. `tests/test_claude_md_size.py` passes.
- `scripts/check_no_private_data.py` passes on every commit; participant-level predictions only in
  `data/processed/phase12/` (git-ignored); tracked tables aggregate, cells < 10 suppressed.
- `data/raw` unchanged (fingerprint asserted by the feature step for both datasets).
- Claim 3 files: no diff since `8b2ea29` (`git diff --stat 8b2ea29 -- docs/claim3_registration_v2.md config/
  scripts/phase11_* src/pallorshift/evaluation/claim3_analysis.py` is empty).
- Registration body unchanged since the tag (only §9 lines added).

## 6. Adherence to `docs/PROJECT_COMMITMENTS.md`

| # | Verified | Evidence / breach and resolution |
|---|---|---|
| A1 | Yes | Precision stated in advance (§6); INDETERMINATE outcomes (A-secondary, B) reported as not evidence either way |
| A2/B11 | Yes | Limitations adjacent to every result (Girija caveat, region signal, n = 94, EM assumption) |
| A3 | Yes | §3 lists 8 deviations/notes; registration §9 E1, E2; D-133 |
| A4 | Yes | Local prior-art lists checked before PubMed; V55 added |
| A5 | Yes | No R1 anywhere; the verdict is PARTIALLY SUPPORTED and is reported as such |
| A7 | Yes | Own error (concurrent jobs against the D-123 finding) declared; D-129 records the planning-chat error |
| A8 | Yes | Claim 1 only; Claim 3 untouched |
| A9 | Yes | D-126 to D-132 entered first; D-133, D-134 added; statuses closed; D-057 updated |
| B4/B5 | Yes | No outcome imputed; features imputed only as in Phase 4 (0 extraction failures here) |
| B8 | Yes | Tissue pixels only; no crop-geometry or fill feature |
| C1 | Yes | Claim wording unchanged |
| HC2/HC5 | Yes | Aggregates only; small cells suppressed |
