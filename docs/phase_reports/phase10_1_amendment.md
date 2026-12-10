# Phase 10.1: post-failure §11 amendment (one-shot), amended validation VALIDATED, anchor calibrated, prior-art update, run-readiness

**Date:** 2026-12-10. **Governing document:** `docs/claim3_registration_v2.md`, frozen at `ccca847` (tag
`claim3-v2-registration`); body unchanged, §14 entries only. **PI decision:** D-106 option 2 (a post-failure
amendment of §11 before any real data; consumes the one allowed fix; one-shot; option 3 if it fails).
**Verdict:** the amended validation is **VALIDATED** ((a′), (a″), (b), (c)-H1, (c′), (d) all PASS). The anchor was
then calibrated on Eyes-Defy clean tissue (the only real-image operation of the phase: one chromatic statistic, no
label). The one §11 fix is now consumed.

- **2026-12-10 (close-out):** Phase 10.1 close-out was interrupted during the full test run on 2026-12-10; completed in a resumed session without re-running validation or anchor; the aafe6be message says results were committed at close-out — they are committed in the commit that follows it.

## 1. Step 0 preconditions

Clean tree, HEAD `c0b64e7`, tags `claim3-v2-registration` and `claude-md-pre-split` present, in sync with origin.
`git diff claim3-v2-registration -- docs/claim3_registration_v2.md` before the phase: 114 added lines, 0 removed, all
at the end (§14). After the phase: §14 additions only (0 removed lines).

## 2. Commits (in order)

| Commit | Content |
|---|---|
| `c65840a` | §14 amendment entry, ledger D-106 ✅ and D-107-D-115, validation code and unit tests; **committed before execution** |
| `14a46aa` | execution deviation before any result: gudhi default e, at most 8 workers (§14; two runs stopped with no check evaluated) |
| `aafe6be` | anchor valid-range clarification before any anchored value (§14); floor check reads no label column |
| (close-out) | "phase 10.1: amended validation result, anchor, prior-art update, run-readiness (close-out resumed after interruption)" |

## 3. Original against amended criteria

| Check | Original §11 (failed in Phase 10) | Amended (§14, Phase 10.1) |
|---|---|---|
| (a) | 8-bit phantoms, every §5.1 member and level: ICC(A,1) ≥ 0.99 for ≥ 95% of Tier 1 features | **(a′)** float64 phantoms (no final rounding), strictly increasing maps without clipping (gamma exponents 0.5-2.0, exposure, white balance; fallback and anchored levels): every Tier 1 value identical within 1e-9, 100% |
| — | — | **(a″)** 8-bit: bottleneck(D(f), D(g)) ≤ ‖f − g‖∞ + 1e-9 for H0 and H1, 100% of cases |
| — | (a) at 8 bit | **(a‴)** the original (a) re-run at 8 bit: REPORTED, not a criterion; plus pairs with persistence ≤ δ against the change in pair counts |
| (b) | ρ(depth, `st2_h0_life_mean`) ≥ 0.9 in ≥ 90% | unchanged |
| (c) | `st1_h1_npairs` and `st3_frangi_density` below clean at k = 8 and σ = 3.5 in ≥ 90% | **(c)-H1** unchanged for `st1_h1_npairs`; **(c′)** Frangi known answer: ρ(measured density, true area fraction) ≥ 0.90 over 50 phantoms; the directional expectation withdrawn |
| (d) | Shrout & Fleiss, hand example, generic formula | unchanged |
| verdict | all of (a)-(d) | VALIDATED iff (a′), (a″), (b), (c)-H1, (c′), (d) all pass; else option 3 |

Reasons (D-107, A7, attributed to the planning-chat brief): (a) conflated an implementation test with a data property
already designated a finding by §7 H3-T1 (8-bit rounding makes compressive maps non-strict); the Frangi half of (c)
was physically wrong (blur widens vessels). Mechanism (D-108): the Cohen-Steiner-Edelsbrunner-Harer stability theorem.

## 4. Amended validation results (synthetic only; `scripts/phase10_1_validation.py run`, commit `14a46aa`, 46 min)

| Check | Threshold | Result | Verdict |
|---|---|---|---|
| (a′) | max abs Δ ≤ 1e-9, 100% | max abs Δ = **0** over 27,600 comparisons (50 phantoms × 23 maps × 24 features) | PASS |
| (a″) | 0 violations | **0** of 2,300 (H0 1,150, H1 1,150); max (bottleneck − sup) = 1.8e-15 | PASS |
| (b) | ≥ 90% of phantoms ρ ≥ 0.9 | 100% (ρ = 1.0) | PASS |
| (c)-H1 k = 8 | ≥ 90% below clean | 100% (median ratio 0.011) | PASS |
| (c)-H1 σ = 3.5 | ≥ 90% below clean | 100% (median ratio 0.007) | PASS |
| (c′) | ρ ≥ 0.90 | **ρ = 0.957** (true fraction 0.052-0.401) | PASS |
| (d) | exact | ICC(2,1) 0.2898, ICC(3,1) 0.7148; hand example and generic formula exact | PASS |
| engineering (not criteria) | — | deterministic re-run identical; 0 non-finite values | — |
| **VERDICT** | all six | **VALIDATED** | |

Reported beside (c′) (not criteria): MAE 0.147, bias −0.147: the Otsu threshold on vesselness under-segments
rasterised vessels, so the density ranks the area fraction well (ρ 0.957) but underestimates its level. Descriptive
resolution behaviour of the Frangi density (registered phantoms): it RISES in 100% of phantoms at every level; median
ratio to clean 1.10 / 1.53 / 1.88 at σ = 0.5 / 1.5 / 3.5 and 1.31 / 1.35 / 1.48 at k = 2 / 4 / 8.
`st1_h1_npairs` falls in 100% at every level (median ratios 0.68 / 0.048 / 0.007 blur; 0.21 / 0.045 / 0.011 downsample).

**(a‴) 8-bit shortfall, reported (carries forward to H3-T1 on real data):** share of Tier 1 features with ICC(A,1)
≥ 0.99 per map: white balance, all five maps 1.00 (G unchanged); exposure +0.15 to +1 EV 1.00, −0.5 EV 0.375, −1 EV
0.125; gamma exponent 1.25 / 1.5 / 1.75 1.00, 2.0 0.958; gamma fallback levels 0.917 / 0.667 / 0.375 (as in Phase 10);
compressive exponents 0.5 / 0.625 / 0.75 / 0.875: 0.208 / 0.125 / 0.500 / 0.625. Mechanism: the rounding change δ is
≈ 0.5 grey level for every map (white balance 3e-14); no pair has persistence ≤ δ, but compressive maps create about
2,650 H0 and 4,620 H1 pairs with persistence ≤ 2δ (median per phantom), and the lost pairs always fall inside that
pool (e.g. gamma fallback strong: H0 −498.5, H1 −372; exponent 0.5: −872 / −1,606). Expansive maps (exponent ≥ 1.25,
positive exposure) create almost no such pairs (0-121) and lose 0-16.5. So the 8-bit cost is confined to compressive
maps, as the stability theorem predicts. Figure: `results/figures/phase10_1_validation.{svg,pdf}`.

## 5. Anchor calibration (registration §5.1; `scripts/phase10_anchor.py`, commit `aafe6be`)

First run stopped at the white-balance range end (1667 K): one participant kept 26 valid pixels (< 50), so the frozen
EI is undefined there. §14 clarification (committed before any anchored value): the valid range is restricted to
magnitudes where the EI is defined for all 212 participants; no reduced-set mean. Restricted: white balance ≥ −4079.4
K; exposure ≤ +1.404 EV; gamma [0, 3] unchanged.

Clean mean `chr_idx_erythema` = 0.25206 (212 participants, combined mask, native pixels); r = 1.6356; tolerance 0.005.

| Member | Status | Mild | Moderate | Strong | Achieved EI ratio (mild / moderate / strong) |
|---|---|---|---|---|---|
| white balance (K shift) | anchored | −1880.8 | −2882.3 | −3505.8 (2998 K) | 1.184 / 1.375 / 1.643 |
| gamma (log2 exponent) | anchored | 0.2383 | 0.4766 | 0.7148 (exponent 1.641) | 1.177 / 1.393 / 1.643 |
| exposure (EV) | fallback (not reachable) | 0.1471 | 0.2942 | 0.4413 | 0.995 / 0.991 / 0.987 |
| Gaussian blur (σ px) | registered | 0.5 | 1.5 | 3.5 | — |
| downsample (k) | registered | 2 | 4 | 8 | — |
| JPEG (100 − quality) | registered | 10 | 25 | 50 | — |

Levels file: `config/claim3_perturbation_levels.json` (all 18 settings, registration tag and commit, calibration
commit, date, defined ranges, bisection status). **(a′) re-run at the anchored levels (K17): max abs Δ = 0, PASS;**
(a″) 0 violations; (a‴) all 24 Tier 1 features ICC(A,1) = 1.000 at all nine anchored levels (the anchored gamma is
expansive). **64 px floor** (dimensions and masks only): Eyes-Defy 0 / 0 / 0 of 212 blocked at k = 2 / 4 / 8; Girija
palm 0 / 0 / 23 of 2,680 (0.9%); Girija eye 147 (5.4%) / 1,311 (48.1%) / 2,709 (99.3%) of 2,728: only k = 2 is
evaluated on the secondary site, as declared in §5.2.

## 6. Prior-art update (D-114; `docs/prior_art_v1.md`, dated lines under S4 and "Phase 10.1 addition")

0 web-search queries; 16 URL fetches, all listed in the prior-art file.
- **Godau et al.** (MICCAI 2023, arXiv 2303.12540; MedIA 2025;102:103504) is **already V6** of prior_art_v1 (Phase 6,
  full text) and reused in prior_art_v2: the brief's "missed" premise was wrong; no A7 entry. Re-read: prevalence shift
  simulated by subsampling 30 tasks; class-wise calibration error and Brier rise with the prevalence gap;
  prevalence-aware re-calibration (weights + affine scaling with bias); acquisition shift explicitly set aside.
- **Re-grades (unchanged):** F1 ESTABLISHED; F2 ESTABLISHED (Godau does not state ECE's prevalence dependence); F6
  PARTIALLY ESTABLISHED (operational intercept correction, simulated shift, no predicted-vs-observed); F8 PARTIALLY
  ESTABLISHED (dose-response over prior shift only; no calibration-only vs ranking-degrading boundary).
- **What remains of Claim 1:** the first measurement of calibration transfer beside discrimination in surface-image
  anaemia screening, on natural cross-site and real paired-device shifts where acquisition and prior shift act together.
- **Adjacent prior art:** V50 Turkeš et al. 2021 PLoS ONE 16(9):e0257215 (publisher page; Crossref rate-limited); V51
  Cohen-Steiner et al. 2007 DCG 37(1):103-120 (Crossref); V52 Afifi & Brown ICCV 2019, doi 10.1109/ICCV.2019.00033
  (abstract only; the emulation pipeline is not described there).
- **TRIPOD+AI item 12e (verbatim):** "Specify all measures and plots used (and their rationale) to evaluate model
  performance (e.g., discrimination, calibration, clinical utility) and, if relevant, to compare multiple models"
  (Methods, Analytical methods, D;E; checklist version 11-January-2024). Audit framing: "proportion meeting the
  calibration part of TRIPOD+AI item 12e", with the caveat that 12e names calibration as an example. Riley et al. 2024
  BMJ 384:e074820: full text unreachable (403 / browser check), so it is NOT used.

## 7. Run-readiness (D-115; `scripts/phase11_claim3_run.py`; not run on real data)

Units (site, image, setting): 19 × (212 + 2,680 + 2,728) = 106,780. One JSON per unit, written atomically; existing
units skipped; failures logged to `failures.jsonl` and retried on restart; N workers (default 12) with a RAM guard;
commit and library versions per unit; floor-blocked downsampling units written as "blocked". End-to-end test on
synthetic phantoms (seeds 1000-1003, 256 px; `tests/test_phase11_runner.py`): hard stop after 10 units, restart
completes the rest, nothing recomputed, no stale tmp files, third start finds 0 units, 73 + 191 (+ `chr_n_pixels`)
features per unit. **Defect found during the test (A7, own error):** a hard-stopped driver left orphaned workers
running; fixed with a parent-death watchdog in the worker initializer, and the test now fails (timeout) rather than
hangs if it regresses. **Expected cost:** ≈ 1.0 GB of unit files (9.5 KB per unit; under `data/processed/`, git-ignored);
≈ 86 h serial (Phase 10 synthetic timing), ≈ 7-9 h wall at 8-12 workers; use 8 workers for Eyes-Defy (12 MP float
buffers on a 15 GB machine).

## 8. Tests and checks

- New: `tests/test_phase10_1_validation.py` (18 tests on tiny arrays: float maps strictly increasing and unclipped,
  Tier 1 identity on float images, unquantised phantom reproduces the registered one, bottleneck ≤ sup norm,
  δ ≤ 0.5, known-area phantom exact and deterministic, map grid), `tests/test_phase11_runner.py` (end-to-end).
- Full suite (resumed session, 2026-12-10): **221 passed, 1 xfailed** in 15 min 40 s; the strict xfail
  `tests/test_decomposition_generalised.py:42` still xfails; `tests/test_claude_md_size.py` and
  `tests/test_phase11_runner.py` pass. The runner's orphan-worker fix is covered by `test_phase11_runner.py`: the
  hard-stopped run (`--stop-after`, `os._exit`) is awaited by `subprocess.run(..., capture_output=True, timeout=600)`,
  which returns only when every worker has released the pipes, so a surviving orphan fails the test by timeout.
- `data/raw` untouched; no image or data file staged; privacy guard passes; registration body unchanged since the tag.

## 9. Declared items (A3) and own errors (A7)

1. Plumbing smoke test before the amendment commit, on NON-registered inputs (128 px phantoms, seeds 1000-1001,
   reduced grid, outputs outside the repository); no registered phantom run before `c65840a`.
2. Execution deviation (`14a46aa`): exact bottleneck (e = 0) infeasible (≈ 10 GB per H0 diagram, fails on H1);
   gudhi default e (error ≈ 1e-308) and ≤ 8 workers; two runs stopped before any check (logs kept).
3. Anchor valid range (`aafe6be`): EI undefined at the white-balance range end; restricted to the all-defined range.
4. Floor check reads only non-label columns (`usecols`), so no class column was loaded.
5. `scripts/phase10_validation.py`: (b) and (d) moved into functions `check_b`, `check_d` without change.
6. A7 (own): the runner's orphaned workers (§7), found and fixed in this phase.
7. A7 (brief): §11(a) and the Frangi half of (c) mis-specified (D-107). The brief's premise that Godau was missed was
   checked and found wrong (no A7 entry).

## 10. Adherence

- **A1:** validation reported against its thresholds; no claim made. **A2/B11:** limits beside each result (Frangi
  under-segmentation; 8-bit cost confined to compressive maps; anchor uses an approximate cross-pipeline ratio).
  **A3:** items in §9 declared. **A4:** prior art checked (D-114) before any Claim 3 result. **A5:** the Phase 10
  failure stands as a result; the amendment is labelled post-failure. **A6:** n/a. **A7:** §9 items 6-7. **A8:** D-109
  exploratory, outside the verdict. **A9:** D-106 ✅, D-107-D-115 entered at the start, closed at the end; D-116 ⏳;
  STATUS BOARD, OPEN list and checklist updated. **B1-B12:** no label loaded; the only real-image operation was the
  registered anchor statistic on clean Eyes-Defy tissue; aggregate outputs only. **C1:** Claim 3 wording unchanged;
  thresholds of the amendment set by the PI and unchanged after commit.
