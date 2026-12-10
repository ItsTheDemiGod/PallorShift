# Phase 11a: Claim 3 analysis code (committed before any real feature) and dry run of the real loaders

**Date:** 2026-12-11. **Governing documents:** `docs/claim3_registration_v2.md` (frozen at `ccca847`, tag
`claim3-v2-registration`; body unchanged, §14 additions only) and `config/claim3_perturbation_levels.json` (unchanged).
**Result:** the complete Claim 3 analysis was written, tested on synthetic features with planted answers, committed
and pushed (`9997ebc`, 02:33 +05:30) BEFORE any real-image Claim 3 feature existed (D-117). The 9-image dry run then
PASSED every loader check (D-123), with one finding that matters for Phase 11b: the prescribed worker counts exhaust
the machine's RAM, and real images take 3-6× longer per unit than the Phase 10 phantom estimate. **No ICC, Δ, AUROC or
verdict was computed on real data, and no label was loaded.** The full run awaits the PI (D-124).

## 1. Step 0 preconditions

HEAD `449922f`, in sync with origin. The tree was NOT clean: `scripts/phase11_claim3_run.py` had an uncommitted edit
saved 2026-12-11 00:26 (an interrupted earlier attempt at this phase); no `data/processed/phase11*` output and no
analysis file existed. Stopped and reported; the PI kept the edit (D-120) and the phase restarted from Step 0.

## 2. The pre-existing runner edit (D-120), reviewed before commit

Diff summary (committed in `9997ebc`): `scripts/phase11_claim3_run.py | 20 +++++++++++++++-----`, 1 file changed, 15
insertions(+), 5 deletions(-). It adds `--only <file.json>` ({site: [image ids]}) and the test-only `--synthetic-n`.
Review:
- **No new flag → unchanged behaviour and unit format.** `image_ids(site, n_synthetic=len(SYNTHETIC_SEEDS))` returns
  the same lists (real sites ignore `n_synthetic`; synthetic gives `1000 + i` for i < 4 = the old `SYNTHETIC_SEEDS`);
  with `only=None` the id list is not filtered; `run_unit` is untouched, so the unit JSON is unchanged.
- **`--only` raises on unknown IDs:** `missing = set(only.get(site, [])) - set(ids)` → `ValueError` before any unit
  is queued. Two edge cases, both harmless and noted: a site named in `--only` but not in `--sites` is ignored; a site
  in `--sites` but absent from `--only` runs nothing.
- **`--synthetic-n` defaults to 4** and reproduces IDs 1000-1003.
- Tests added (`tests/test_claim3_analysis.py`): default IDs and `range(1000, 1004)`; unknown ID raises and writes
  nothing; `--only` restricts a run to one phantom (19 units) and every unit has exactly the old key set.

## 3. Commits (in order)

| Commit | Content |
|---|---|
| `9997ebc` | analysis module, script, tests, the runner edit, the dry-run script (not yet run), §14 AC1-AC23, ledger D-117-D-122; pushed 02:33:23 +05:30, before any real-image Claim 3 computation |
| (close-out) | "phase 11a: dry run on real images (no outcomes computed)": dry-run script timing option and checker fix, ledger D-123/D-124, this report, CLAUDE.md, CHANGELOG, PROJECT_STATE, adherence log |

## 4. Analysis code (`src/pallorshift/evaluation/claim3_analysis.py`, `scripts/phase11_analyse.py`)

Implements registration §6-§10 with K1-K18 and AC1-AC23:
- **Input / flow (§3, AC1-AC3):** reads every unit file (path-checked), builds per-site arrays; participant flow
  (release → manifest → listed → ok / blocked / failed per setting → all features at every evaluated setting); §3
  NaN rule once per site (failed units count as NaN); 64 px floor (> 10% blocked → setting not evaluated).
- **ICC (§6.1, AC4-AC7):** ICC(A,1) and ICC(C,1) per feature, member and level, vectorised over participant-cluster
  bootstrap weights (B = 2,000, seed 42; Girija palms of one participant resampled together); undefined ICC → NaN,
  never 1; Zwanenburg class; within-subject CV (descriptive, D-110).
- **Eligible sets (§6.2, K3):** white balance 18 luminance; exposure, gamma 49 (Tier 1 excluded); resolution 73;
  chromatic 191. Δ_member, Δ_photo, Δ_res at all three levels, per member and per tier, with CIs; family summaries.
- **Verdict (§7, AC9-AC11):** strong level, four arm CIs; CONFIRMED / PARTIALLY CONFIRMED (which) / NOT CONFIRMED;
  structural / chromatic dominance; each half: holds / opposite direction / INCONCLUSIVE (|Δ̂| < MDE 0.083 Eyes-Defy,
  0.041 Girija) / not detected / undefined; Girija eye secondary, never in the verdict; H3-T1 per site, member, level.
- **Informativeness (§6.3, AC12-AC14):** labels read only in `load_labels` (Eyes-Defy `y_who_sex_specific`; Girija
  `csv_class` = "Anemia"); per-feature |AUROC − 0.5| with CI; nested CV (folds of record / StratifiedGroupKFold,
  inner folds grouped by participant), the project's imputer + `default_model()`; D-095 caveat verbatim on every
  Girija output.
- **§6.4 matched information (AC22), §6.5 model level and H3-S (AC15-AC16), §9a India vs Italy (AC17), §9b left vs
  right palm (AC18), amendment v2.1 Italy strata for every Eyes-Defy result (AC19).**
- **Outputs (AC20):** `results/tables/phase11_*.csv` (14 tables), `phase11_verdict.json` (strict JSON), figure
  `phase11_delta` via `save_figure`. The script refuses a units path containing "dryrun" (AC23).
- **Not implemented (AC21, declared):** the §4.1 descriptive mask-scale chromatic sensitivity; it needs an extraction
  the runner does not make. Put to the PI (D-124).

**§14 "Analysis clarification before real data" (AC1-AC23)** was appended to the registration and committed with the
code (D-122). Body unchanged: `git diff claim3-v2-registration -- docs/claim3_registration_v2.md` removes 0 lines.

**Synthetic known-answer tests** (`tests/test_claim3_analysis.py`, 18 tests, all pass): masked ICC equals
`icc_two_condition_weighted` and never returns 1 for constant data; weighted AUROC and Newton (a, b) match sklearn and
`calibration_intercept_and_slope`; planted crossover on both sites → CONFIRMED; on one site → PARTIALLY CONFIRMED
naming that site; equal robustness → NOT CONFIRMED with both halves INCONCLUSIVE and the MDE stated; structural better
everywhere → structural dominance at both sites; planted Δ (from the exact ICC v / (v + σ²/2)) inside its CI; an
undefined ICC listed and excluded from the median (72 of 73 used); eligible sets exact, and wrecking ineligible
features leaves every photometric Δ unchanged; §3 drop and floor block (K2 → arm undefined); no participant on both
sides of any outer or inner fold; every Girija informativeness / matched output carries the caveat; an Eyes-Defy-shaped
site runs every analysis (strata, model level, H3-S, India vs Italy, figure); end to end, runner on 4 phantoms →
analysis → strict-JSON verdict; the script refuses dry-run output.
Two test-side errors fixed while writing the tests (A7, own): the planted-ICC formula was wrong ((v + σ²/4) / (v +
σ²/2) instead of v / (v + σ²/2)), and the generator first shared one error shock across both families, making Δ
unrealistically precise. Neither touched the analysis code.

**Full suite:** 239 passed, 1 xfailed (the strict xfail `tests/test_decomposition_generalised.py:42`, the only xfail
in the suite) in 19 min 7 s; `tests/test_claude_md_size.py` passes.

## 5. Dry run (Step 4; `scripts/phase11a_dryrun.py`, committed in `9997ebc` before it ran)

**Selection** (seed 42, from the runner's own post-exclusion lists, no label column read; one image per Girija
participant, the first kept path, so 9 images): Eyes-Defy ED-India-26, ED-Italy-29, ED-Italy-52; Girija palm P559,
P708, P1111; Girija eye P569, P715, P1109. Declared (A3): Girija image paths contain the class folder name; the
selection used participant IDs only, and paths were never printed or used for anything but loading and the side check.

| Check | Eyes-Defy | Girija palm | Girija eye |
|---|---|---|---|
| units written / expected | 57 / 57 | 57 / 57 | 57 / 57 |
| status | 57 ok | 57 ok | 52 ok, 5 blocked |
| failed units; unit vs path mismatches | 0; 0 | 0; 0 | 0; 0 |
| features per ok unit | 191 + 73 + `chr_n_pixels` | same | same |
| non-finite values | 0 | 0 | 0 |
| plausible-range violations | 0 | 0 | 0 |
| files | folder = ID, 1 photo each | file name = participant, side folder = manifest side | same |
| region / mask | mask aspect 0.7498 vs photo 0.75; Phase 3 align r ≥ 0.9996 | R = whole crop | R from `girija_tissue_mask` |
| tissue short side (px) | 1,180 / 1,494 / 1,236 | = Phase 8.5 exactly | = Phase 8.5 exactly (214 / 285 / 197) |
| 64 px floor | 0 blocked (k 2/4/8) | 0 blocked | k = 4: 2/3, k = 8: 3/3 blocked; 0 mismatches with `floor_allowed` |

- **Constancy:** 23 features are identical on all 9 clean images, all CIELAB a* / b* histogram tail bins (value 0: no
  tissue colour reaches them). Expected, not a loader defect; recorded as a pre-run note (D-123 iii): on the full data
  their ICCs will be undefined and left out (K6, AC4) unless a perturbation moves colours into those bins.
- **Own error (A7):** the first range check flagged skewness and kurtosis (unbounded, may be negative) as violations
  because a channel-range prefix matched them; the checker was corrected (finiteness only for skew / kurt) and re-run:
  0 violations. No feature value was involved beyond the range test.

**Timing and memory** (runner unit seconds; monitor of the runner and its workers every 0.25 s). The first run used
the prescribed counts (Eyes-Defy 8, Girija 12); a declared timing re-run (A3; same 9 images, same code, separate
directory `timing_w4_6_12/`, again no outcome) used Eyes-Defy 4, palm 6, eye 12.

| Site, workers | s per unit (mean) | s per image (19 units) | Phase 10 estimate per image | peak RSS total / per worker | min RAM available |
|---|---|---|---|---|---|
| Eyes-Defy, 8 | 40.7 | 773 | 172 | 7.76 / 1.74 GB | **0.0006 GB** |
| Eyes-Defy, 4 | 28.8 | 547 | 172 | 6.04 / 1.87 GB | 0.93 GB |
| Girija palm, 12 | 29.5 | 561 | 97 | 7.98 / 0.90 GB | **0.0045 GB** |
| Girija palm, 6 | 18.0 | 342 | 97 | 4.70 / 0.91 GB | 2.02 GB |
| Girija eye, 12 | 1.07 / 1.03 | 20 | 5.5 | 2.29 / 0.22 GB | 4.5 GB |

Machine: 15.2 GB RAM, of which only 7.05 GB was available with nothing running (other applications). At 8 / 12
workers RAM was exhausted; the runner's RAM guard only holds NEW submissions, so it cannot stop running workers. Real
images cost 3-6× the phantom estimate per unit (real tissue texture gives far more persistence pairs). The 9 images'
feature values were seen only for finiteness, count and range checks.

**Files for the PI's visual check** (git-ignored, never committed; not opened by Claude Code):
- `results/figures_private/phase11a_dryrun_overlay_eyes_defy_conjunctiva_{1,2,3}.png`
- `results/figures_private/phase11a_dryrun_overlay_girija_palm_{1,2,3}.png`
- `results/figures_private/phase11a_dryrun_overlay_girija_eye_{1,2,3}.png`
- `results/figures_private/phase11a_dryrun_photometric_strong_eyes_defy_conjunctiva_1.png`
- `results/figures_private/phase11a_dryrun_resolution_strong_eyes_defy_conjunctiva_1.png`

(Each overlay: the clean image with the outline of R, and with everything outside R darkened; numbering follows the
participant order above. The family panels show clean + the three members at the strong level, cropped to R's box.)

## 6. Full-run readiness (Step 5; NOT started)

Preconditions: start from the committed close-out HEAD (each unit records the commit); close other applications so
that ≥ 8 GB RAM is available (`.venv/Scripts/python -c "import psutil; print(psutil.virtual_memory().available/2**30)"`);
≥ 2 GB free disk. Output directory (default, git-ignored): `data/processed/phase11_claim3_units/`.

Site order and commands (recommended worker counts from §5; the prescribed 8 / 12 only if ≥ 12 GB is free at start):

```
.venv/Scripts/python scripts/phase11_claim3_run.py --sites eyes_defy_conjunctiva --workers 4 --ram-guard-gb 3
.venv/Scripts/python scripts/phase11_claim3_run.py --sites girija_eye --workers 12 --ram-guard-gb 3
.venv/Scripts/python scripts/phase11_claim3_run.py --sites girija_palm --workers 6 --ram-guard-gb 3
```

Order: the primary labelled site first, then the short secondary site, then the longest site last, so two complete
sites exist early.

| Site | units | workers | expected wall (steady-state units / s = workers / s per unit) |
|---|---|---|---|
| Eyes-Defy conjunctiva | 212 × 19 = 4,028 | 4 | ≈ 8.0 h (≈ 5.7 h at 8 workers, RAM exhausted) |
| Girija eye | 2,728 × 19 = 51,832 | 12 | ≈ 1.3 h |
| Girija palm | 2,680 × 19 = 50,920 | 6 | ≈ 42.5 h (≈ 34.8 h at 12 workers, RAM exhausted) |
| **total** | 106,780 | | **≈ 52 h** |

Limits of the estimate: from 57 units per site on 3 images; image size varies (Eyes-Defy tissue 1,180-1,494 px in the
sample); Windows and other load not controlled. **Disk:** 9.4-10.2 KB per unit (measured) → ≈ 1.07 GB.

**Resume after an interruption:** run the SAME command again. Units with a file are skipped; stale `*.tmp` files are
deleted at start; failed units (logged in `<out>/failures.jsonl` with a traceback) have no file and are retried. A
site is complete when a re-run prints `0 units to run` and `done 0, failed 0`. If units keep failing, stop and report
(do not edit code mid-run). Floor-blocked units are written as "blocked" and are never retried.

**Analysis on the completed run** (after all three sites are complete):

```
.venv/Scripts/python scripts/phase11_analyse.py --units data/processed/phase11_claim3_units --sites eyes_defy_conjunctiva girija_palm girija_eye --n-boot 2000
```

Writes `results/tables/phase11_*.csv`, `results/tables/phase11_verdict.json`, `results/figures/phase11_delta.{svg,pdf}`.
Not timed on real data (synthetic: 13 s for 160 participants at B = 50; the nested CV on Girija dominates).

## 7. Declared items (A3) and own errors (A7)

1. Step 0 found a pre-existing uncommitted runner edit; kept by PI decision (D-120), reviewed (§2), tested, committed
   with the analysis code.
2. §14 AC1-AC23 written and committed with the code before any real data (D-122); AC21 is a declared gap.
3. The dry-run script was committed with the analysis code, before it ran; after the run it gained a `timing` option
   (lower worker counts) and the checker correction below. Neither changes a unit or a feature.
4. A timing re-run of the same 9 images at lower worker counts (not in the prompt) was added after the first run
   exhausted RAM; same rule: no outcome computed.
5. A7 (own): the range checker's skew / kurtosis false positives (§5); two test-generator errors (§4).
6. One image per Girija participant (the prompt's "9 images"), so the dry run did not exercise a participant's second
   palm; the left/right pairing is covered by the synthetic tests only.
7. A redundant background pytest invocation was stopped before the dry run so it could not distort the timing.

## 8. Adherence

- **A1:** no claim made; the analysis labels underpowered non-detections INCONCLUSIVE with the §8 MDE (AC10).
  **A2/B11:** limitations adjacent in the code's outputs (Girija caveat, India-Italy confounding note, left/right note)
  and here (timing estimate limits). **A3:** §7 items. **A4:** no new claim; prior art unchanged since D-114.
  **A5:** n/a (no result). **A6:** n/a. **A7:** §7 item 5. **A8:** no side question pursued. **A9:** D-117 to D-122
  entered before the work they cover, D-121 / D-123 closed, D-124 ⏳ opened; STATUS BOARD, OPEN list and checklist
  updated.
- **B1:** audit before build: the loaders were checked on 9 images before the full run. **B2-B10:** no data repaired
  or excluded; `data/raw` untouched (0 of 21,771 files modified). **B4/B5:** no outcome used. **B8:** features only
  inside R (verified by the mask checks and the PI overlays). **B12:** no limitation used in place of a result.
- **C1:** Claim 3 wording, registration body and levels file unchanged. **C2, C3:** n/a.
- **Hard constraints:** no label loaded in the dry run; no patient image opened in the chat or committed (overlays
  git-ignored, privacy guard clean); dry-run outputs under `data/` (git-ignored); seed 42 everywhere.
