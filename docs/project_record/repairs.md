<!-- CLAUDE.md section "Repairs". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Repairs (Phase 3; `src/pallorshift/data/repairs.py`; record `docs/repair_log.md`)

Repairs FLAG, never delete: repaired tables keep every row plus `excl_<repair>` columns and `repair_reason`;
`analysis_set(table, [repairs])` applies flags; `reverse(table)` restores the input exactly. data/raw is never written.
- `decode_tolerant(raw)` / `verify_decode(raw)` (vs OpenCV; 16-bit compared at 8 bits): 644/644 Eyes-Defy masks
  pixel-identical. `mask_kind(name)` tolerates the release's misspellings and `(1)` copies.
- `cutout_tissue(mask_img)` (alpha, or flattened white/black background; eroded `ERODE_PX` = 3), `photo_at(photo,
  size)`, `alignment(...)` (eroded-interior r; correlation-maximising shift ±6 px), `mask_usable` (r ≥ 0.9 at (0, 0)),
  `eyes_defy_folder_masks`, `load_eyes_defy_mask` (raises if missing). Masks: `data/interim/phase3_masks_eyes_defy/`.
- `cross_participant_duplicate_ids(images)`, `girija_labels(hb)` (12.0/12.5/13.0), `prevalence_curve(hb)`,
  `crop_fill(rgb)` (border-connected max(RGB) ≤ `FILL_MAX` = 10), `girija_tissue_mask(rgb)` (eroded 2 px),
  `fill_geometry(fill)`, `validate_fill_mask(rgb)`.
- **Decisions:** Eyes-Defy: 0 masks excluded (the Phase 2 "30 misaligned" were an edge-blending artefact of the
  Italy 1-31 white-background batch; eroded r ≥ 0.985 everywhere); 1 participant without Hb excluded from
  label-dependent analyses. Girija: 19 zero-byte files dropped; 72 IDs in cross-participant duplicate groups dropped
  (conjunctiva set 1,428 → 1,366; Hb < 12.5 prevalence 15.20% → 15.59%, +0.39 pp, unlike CP-AnemiC's −16.8).
- Processed tables (git-ignored): `eyes_defy_repaired_participants.csv`, `girija_repaired_participants.csv`,
  `phase3_eyes_defy_masks.csv`, `phase3_eyes_defy_chromatic_<kind>.csv`, `phase3_girija_conjunctiva_images.csv`.
