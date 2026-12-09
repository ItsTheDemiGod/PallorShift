# Phase 8.3: decision ledger and record hygiene (2026-12-09; documentation and docstrings only)

No analysis was run, no data was loaded, and no computation module or result file changed. The only reads outside
documentation were a read-only directory listing of `data/raw/eyes_defy/` and `data/raw/girija/` (file names and counts,
no image opened) and read-only inspection of loader code for D-018. HEAD at start: `e8fd3be`, working tree clean.

## 1. What was added

- **Commitment A9** (decision ledger) in `docs/PROJECT_COMMITMENTS.md` as Amendment 2, with an adherence-log row.
- **Four sections at the top of CLAUDE.md:** STATUS BOARD, LEDGER PROTOCOL, PHASE CHECKLIST, DECISION LEDGER
  (D-001 to D-061) with a final "Unsourced — PI to confirm" list.
- **ARCHIVE** section (last in CLAUDE.md): 15 roadmap blocks moved verbatim.
- **Pointer stubs** for Phases 6, 7 and 7.1 in `docs/phase_reports/`.
- CLAUDE.md line count: **1,499 before, 2,335 after.**

## 2. Seed entries D-001 to D-021: confirmed or contradicted by the repository

| ID | Result | Note |
|---|---|---|
| D-001 | Confirmed | CLAUDE.md "PI decision on C1" (verbatim quote), commit `ff280ec` |
| D-002 | Confirmed | Phase 8.2 decision D1 and the agreed NEXT line; the checklist adds later phases (reproduction, ECE, synthesis) from the Phase 7 sequence |
| D-003 | Confirmed | decision D3 |
| D-004 | Confirmed | correction 4, Phase 7.1 |
| D-005 | Confirmed, OPEN | decision D3 instrument bullet; not yet run |
| D-006 | Confirmed | decision D2. The `structural.py` docstring still named "papillary texture" (tongue) and "Phase 3": fixed |
| D-007 | Confirmed | registry and protocol B.4 |
| D-008 | Confirmed | commit `4fea4a0` |
| D-009 | Confirmed | amendment v2.1 (authored by the PI), commit `01acce1`: pooled primary + sensitivity at the discontinuity |
| D-010 | Confirmed, with a precision | registered wording is "AUROC stays approximately unchanged while the calibration slope and intercept move". The prediction already failed at dataset scale (ΔAUROC −0.10 to −0.31); 0.187/0.171 are the 2×/3× white-balance values after the censoring repair (0.264/0.324 before) |
| D-011 | Confirmed | phase8_1 report section 2; strict xfail at `tests/test_decomposition_generalised.py:42` |
| D-012 | Confirmed, OPEN | decision D4 |
| D-013 | Confirmed | Desai section and "Corrected 2026-12-09" |
| D-014 | **Repo differs** | `docs/prior_art_v1.md` S7 says venues are "recorded, not decided". The ledger records the PI's planning-chat decision and cites S7 as the earlier position. No journal is named |
| D-015 | Confirmed; nothing to correct | the catalogue already uses Xu 2024, Brehm 2024, Esfahani 2026. A search of CLAUDE.md, README.md and docs/ found **no** occurrence of the wrong years, so no change was made |
| D-016 | Confirmed, with a precision | the repo holds **two** Wemyss 2025 records (V45 Physiol Meas; V46 EMBC "Pitfalls…"); both recorded, V46 the one bearing on Claim 3 |
| D-017 | Confirmed | commit message of `19d7aa9` vs the Phase 8.1 report |
| D-018 | Confirmed, with a precision | `__MACOSX/` tree and 194 `.DS_Store` files exist. The two "_95" files are AppleDouble files `__MACOSX/dataset anemia/{India,Italy}/._95`; outside `__MACOSX` there is no "_95"-extension file. Loaders already exclude all of it (section 6) |
| D-019 | Confirmed | `requirements.txt` has no mlconfound |
| D-020 | Confirmed, BLOCKED | no `.7z` or `.zip` under `data/raw/` |
| D-021 | Done | this phase |

## 3. Backfilled entries (D-022 to D-061)

D-022 Phase 2 mask-misalignment flag withdrawn · D-023 Phase 5 "size 0.19" overstated · D-024 Claim 3 test of record ·
D-025 γ_eff erratum · D-026 σ²_w direction dataset-dependent · D-027 Phase 9 validation claim retracted · D-028 ⛔ Girija
as tier-2 arm · D-029 ⛔ Girija EXCLUDED · D-030 ⛔ SEWA sole dataset · D-031 multi-dataset reframing · D-032 synthetic
frameworks first · D-033 joint (a, b) primary · D-034 chromatic freeze · D-035 masking mandatory · D-036 F1-F10
verdicts (grouped) · D-037 ⛔ Claim 1b placeholder · D-038 Claim 1b wording of record · D-039 ⛔ (in part) Phases 7-13
order · D-040 idea 5a scoped down · D-041 three invariance tiers · D-042 uncensored score of record · D-043 Phase 4
clipped estimates corrected · D-044 Garcia-Casal verified · D-045 Liao wording downgraded · D-046 ⏳ Liao supplement ·
D-047 ⏳ PI check of the further PDF · D-048 power ceiling · D-049 paired-image stress test · D-050 Kim 2019 narrowed ·
D-051 geography released · D-052 commitments adopted · D-053 ⏳ PI review of the precision-aware check · D-054 gate
tolerance to 4 SE · D-055 tissue-masked magnitudes, L* for melanin · D-056 parked questions · D-057 ⏳ outstanding
repairs · D-058 participant split, in-fold augmentation · D-059 Phase 8.1 repairs after registration · D-060
"after withdrawal" not shown · D-061 Phase 3 repair decisions.

**Unsourced — PI to confirm** (first appear in the Phase 8.3 prompt, no earlier repo source): fold-repeat Phase 4
dose-response; "stated-vs-implemented label definition" / "Girija label discrepancy"; "within-participant repeats as
noise floor" for Claim 3; the reproduction phase's "pre-stated AUROC tolerance gate"; the label "Deliverable phase 2".

Ledger by status (61 entries, counted from the headings): ✅ 47 · ⏳ 6 (D-005, D-012, D-046, D-047, D-053, D-057) ·
❌ 2 (D-010, D-011) · ⛔ 5 (D-028, D-029, D-030, D-037, D-039 in part) · 🔒 1 (D-020).

## 4. Corrections made (old → new)

- CLAUDE.md registry: "Current reality (2026-12-08): ONE dataset is included (Eyes-Defy)…" → dated 2026-12-09 line
  stating Girija's scoped label-free inclusion; the old line kept as *Earlier*.
- CLAUDE.md R1: "The IEEE DataPort set is the tier-2 external arm if its access resolves." → "Girija (IEEE DataPort)
  is SCOPED: label-free analysis only (D-007)", old sentence kept as *Earlier*; "passes the inclusion protocol" →
  "…for label-dependent analysis". **Also found:** R1's "If SEWA is refused, stop and re-plan with the author"
  conflicts with B10; left in place with a dated note that B10 governs.
- CLAUDE.md Related work: Wemyss 2025 (competing/adjacent, not read) and a "Contrary evidence" list (Rahat 2026)
  added before "Positioning, stated honestly"; the same in `docs/PROJECT_STATE.md` section 6.
- CLAUDE.md Phase 8 changelog: `tests/test_decomposition.py` "(12, …" → "(11 collected: 10 functions, one
  parametrised over 2 seeds; …)". All other recorded counts match: 81 (Phase 4), 100 (Phase 5), 112 (Phase 5b),
  chromatic 8, repairs 9, perturbations 25. Collected now: **172** (block_test 12, calibration 62, chromatic 8,
  decomposition 11, decomposition_generalised 7, hb_audit 3, perturbations 25, repairs 9, shift 19, synthetic 16).
- CLAUDE.md working protocol: "23 items since Amendment 1" → "24 items since Amendment 2 (A9)"; a ledger bullet
  added. `docs/PROJECT_STATE.md`: "(23 items)" → "(24 items; A9 added in Phase 8.3)", A9 bullet, header and section 8
  pointer to the checklist.
- `docs/dataset_inclusion_protocol_v1.md` B.1 R-ED5: dated correction line appended (flag withdrawn in Phase 3);
  original text unchanged.
- Docstrings: `features/structural.py` ("…papillary texture). To be implemented in Phase 3." → Claim 3 structural
  extractor, not implemented, sites conjunctiva/palm/nail bed, three tiers); `models/__init__.py` ("To be
  implemented from Phase 2." → Claim 3 models, not implemented); `data/__init__.py` ("(SEWA; CP-AnemiC was
  dropped…)" → Eyes-Defy and Girija current, CP-AnemiC dropped, SEWA pending).

## 5. Archive move

15 blocks, 45 lines: the 2026-12-05 reorder paragraph, 7 "Superseded NEXT" blocks, and 7 legacy or out-of-order
entries (Phase 2b, Structural phase, Phase 4 calibration, Phase 5, SEWA label-instrument decomposition, Synthesis,
Screening pipeline). Each original location has a pointer line "Moved to ARCHIVE (superseded by D-NNN), 2026-12-09".
**Verification:** each block was extracted from `git show HEAD:CLAUDE.md` and found exactly once in HEAD, exactly
once in the new CLAUDE.md, and only inside the ARCHIVE section (line endings normalised to the working tree's CRLF):
all 15 PASS.

## 6. Loader check (D-018)

Read-only. `scripts/phase3_repairs.py` and `scripts/phase4p_perturbation.py` read from `eyes_defy/dataset anemia/`
(never `__MACOSX/`) and iterate numeric participant folders only; photos are taken as `.jpg` not starting `._`
(`src/pallorshift/data/repairs.py`, the two scripts); masks via `mask_kind`, which accepts `.png` not starting `._`.
`.DS_Store` fails both suffix filters. The Phase 2 audit inventories every file deliberately and flags junk with
`is_junk`. **Already excluded; no follow-up entry needed; no loader code changed.**

## 7. Tests

`pytest -q`, before and after the edits: **171 passed, 1 xfailed** both times (172 collected). The xfail is the strict
`tests/test_decomposition_generalised.py::test_hard_cases_hold_by_construction` (line 42), as required. No change in
outcome.

## 8. Verification at close-out

- `git diff --stat`: only CLAUDE.md, `docs/` (PROJECT_COMMITMENTS, PROJECT_STATE, dataset_inclusion_protocol_v1, four
  new phase-report files) and the three docstring files. Nothing under `data/` or `results/`, and no computation module.
- Archive: 15/15 blocks verbatim (section 5).
- Every ledger Evidence anchor resolved to an existing line; the build script fails on any unresolved anchor.
- Pre-commit privacy guard runs on the commit.

## 9. Adherence

| Item | Status |
|---|---|
| A1 | n/a (no new result) |
| A2 | Limitations kept beside entries (D-010 dataset-scale vs beyond-scale; D-014 repo disagreement; D-018 precision) |
| A3 | Declared: roadmap blocks moved to the archive; three docstrings rewritten; venue recorded from the planning chat although S7 says undecided; R1/B10 conflict flagged rather than silently removed |
| A4 | No new claim. Wemyss recorded as unread |
| A5 | Failures carry ❌ in the ledger and checklist (D-010, D-011, Phase 8.1) |
| A6 | n/a |
| A7 | Declared: commit `19d7aa9` message (D-017); test count 12 → 11; protocol R-ED5 stale flag; PROJECT_STATE carried no ledger |
| A8 | No new analysis thread |
| A9 | Added and discharged: ledger, checklist and status board current before the commit |
| B1-B12 | No dataset touched; raw listed read-only; B3 respected (D-018: nothing deleted) |
| C1-C3 | Claims unchanged |
