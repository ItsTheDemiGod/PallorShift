# PallorShift repair log

**Phase 3, 2026-12-09.** Code: `src/pallorshift/data/repairs.py`. Run: `scripts/phase3_repairs.py` (8 workers).
Aggregate record: `logs/phase3_repairs_summary.json`, `results/tables/phase3_repair_summary.csv`,
`results/tables/phase3_repair_girija_fill_mask_validation.csv`. Tests: `tests/test_repairs.py`.

**Rules that hold for every entry.**
- `data/raw/` is never written. A (path, size, mtime) fingerprint of both dataset folders was asserted identical
  before and after the run.
- A repair **flags**; it never deletes. The repaired participant tables (`data/processed/eyes_defy_repaired_participants.csv`,
  `data/processed/girija_repaired_participants.csv`, git-ignored) keep every input row and add one boolean
  `excl_<repair>` column per decision, plus a `repair_reason` text. `repairs.analysis_set(table, [repairs])` applies
  chosen flags; `repairs.reverse(table)` returns the input table exactly (tested).
- Derived binary masks are new files in `data/interim/phase3_masks_eyes_defy/` (git-ignored). Deleting that folder
  and re-running the script reproduces them; the run is deterministic (seed 42; no randomness in any repair).
- **General reversal:** drop the `excl_*` column (or leave it out of `analysis_set`), or delete the derived files.

---

## Eyes-Defy-Anemia

### R-ED-a. Corrupt colour-profile (iCCP) chunks: decode ignoring the chunk CRC

| | |
|---|---|
| Problem | 187 of 644 mask PNGs carry an iCCP chunk with a bad CRC (byte-identical to the depositors' zip). Pillow refuses them in strict mode. |
| Decision | `decode_tolerant`: strict decode first; on failure, decode with ancillary-chunk CRC checks skipped. A PNG without its IEND chunk is still refused, so truncation is never tolerated. The profile is not applied (all inputs are treated as sRGB, plan v2 section 6). |
| Verification | Every one of the 644 mask files was compared with an independent OpenCV/libpng decode: **644/644 pixel-identical** at 8-bit RGBA. Three masks of one India participant are **16-bit PNGs**; they are compared at 8 bits (high byte), which is what Pillow returns. |
| Affected | 187 files (decoded); 0 participants excluded. |
| Reverse | Not needed (no information is changed); a strict decoder would simply reject the 187 files. |

### R-ED-b. Mask geometry: the "30 misaligned participants" are a metric artefact, and no mask is excluded

| | |
|---|---|
| Phase 2 finding | 30 participants had at least one mask whose pixels correlated with the photo at r < 0.9 (50 masks). |
| Diagnosis (Phase 3) | The 30 are exactly **Italy 2-31**. Their masks belong to a batch (Italy 1-31, 91 files) saved with the background **flattened to opaque white** instead of transparent. The Phase 2 metric included the cut-out's edge pixels, which are blended into that white background, and that alone dragged r below 0.9. On the interior eroded by 3 px, the same masks agree with the photo at r ≥ 0.990 (median 0.9999) at shift (0, 0), with gain 1.000. There is **no geometric misalignment**. |
| Decision | Tissue mask = non-background pixels of the depositor cut-out (alpha > 0; or, for the flattened batch, not exactly white or black), **eroded by 3 px** (`ERODE_PX`). Usable if the eroded-interior r ≥ 0.9 (plan v2 section 6) and the correlation-maximising integer shift within ±6 px is (0, 0). **Colour is always read from the photograph** (box-resampled to the mask's size), never from the cut-out pixels. |
| Outcome | 642 masks checked (218 palpebral, 212 forniceal, 212 combined): **all usable**, minimum r 0.985, all at shift (0, 0). **0 participants excluded.** |
| Two further defects found and handled | (1) The 16-bit masks of one India participant sit at a constant intensity offset from the photo (MAE ≈ 67 grey levels at r = 0.989): geometrically right, colour-wrong. A minimum-MAE shift search was fooled by the offset and was replaced by maximum correlation. Reading colour from the photo makes this defect harmless; **any pipeline that reads colour from the cut-out pixels inherits it**. (2) Two `(1)`-suffixed files are byte-identical copies of another mask of the same participant; the original is used and the copy recorded as redundant. Three misspelt names (`papebral`, `palplebral`) are mapped to their kind. |
| Affected | 50 masks of 30 participants re-measured; 0 excluded. |
| Reverse | Change `ERODE_PX`/`ALIGN_R` or delete `data/interim/phase3_masks_eyes_defy/` and re-run. |

**Batch finding carried forward (label-correlated; also reported by Islomova et al., Zenodo 10.5281/zenodo.24528767, post hoc).**
The flattened-white mask batch is also a recruitment batch:

| Italy subset | n with Hb | WHO anaemic | Prevalence | Age, median | Female |
|---|---|---|---|---|---|
| Italy 1-31 (white-background masks) | 31 | 21 | 67.7% | 70 | 18 |
| Italy 32-123 (transparent masks) | 91 | 2 | 2.2% | 45 | 22 |

Inside Italy, "anaemic" is almost the same thing as "in batch 1-31", and that batch also differs in age, sex mix,
capture days and mask file format. Recorded as `italy_batch` in the repaired table. Nothing is excluded for it, but
every Eyes-Defy analysis must (i) never read colour from cut-out pixels (mask format would leak the batch), and
(ii) report the India ↔ Italy pilot with the batch stated, plus a sensitivity analysis excluding Italy 1-31 (in
which Italy has only 2 anaemic participants and is therefore not analysable as a held-out set).

### R-ED-c. Missing haemoglobin

| | |
|---|---|
| Decision | The one participant (Italy) with no Hb value is flagged `excl_missing_hb`. Excluded from label-dependent analyses only; kept for label-free ones (image, mask and feature audits). |
| Affected | 1 participant. Label-dependent n = 217. |
| Reverse | Ignore the flag. |

---

## Girija et al. (EXCLUDED dataset; repaired only for the Phase 3 diagnostics)

### R-GI-a. Zero-byte files

| | |
|---|---|
| Decision | The 19 zero-byte conjunctiva files (15 participants) are dropped. A participant with no remaining usable conjunctiva image is flagged `excl_no_conjunctiva`. |
| Affected | 19 files; 4 participants lose their only conjunctiva images through this. With the 47 who were never supplied one, 51 participants have no usable conjunctiva image. |
| Reverse | Ignore the flag (the files carry no pixels, so nothing can be restored). |

### R-GI-b. Cross-participant byte-identical photographs: drop every involved ID

| | |
|---|---|
| Decision | Every participant ID that appears in a group of byte-identical readable photographs spanning more than one ID (any body site) is flagged `excl_cross_participant_duplicate`. **No attempt is made to decide which ID a shared photograph "really" belongs to; that information does not exist.** |
| Groups | 363 cross-participant groups. With Phase 2's near-uniform filter (Laplacian variance < 1) the count is 355 groups. **Both definitions give the same 72 IDs**, so the ID set does not depend on the filter. |
| Affected | 72 participants; 62 of them have a conjunctiva image (10 were already without one). |
| Resulting n | Conjunctiva analysis set: 1,428 → **1,366** participants. |
| Reverse | Ignore the flag. |

**Prevalence check (the CP-AnemiC lesson).** CP-AnemiC's deduplication moved prevalence by −16.8 points. Here:

| Label | All 1,479 | With conjunctiva, before dedup (1,428) | After dedup (1,366) | The 72 removed IDs |
|---|---|---|---|---|
| Hb < 12.0 | 11.22% | 11.55% | 11.86% | 4.2% |
| Hb < 12.5 | 14.81% | 15.20% | **15.59% (+0.39 pp)** | 5.6% |
| Hb < 13.0 | 19.34% | 19.89% | 20.20% | 11.1% |

The duplicated IDs are mostly non-anaemic, so removing them raises prevalence slightly, in the opposite direction to
CP-AnemiC and about 40 times smaller. **Deduplication does not bias Girija's case mix materially.** The 13.0 heap is
unchanged (69.7% after dedup).

### R-GI-c. Tissue mask from the black crop fill (mandatory before any Girija colour feature)

| | |
|---|---|
| Decision | Crop fill = pixels with max(R, G, B) ≤ 10 (`FILL_MAX`) that are 8-connected to the image border. Tissue = not fill, eroded by 2 px away from the fill (`FILL_ERODE_PX`, JPEG ringing). Dark tissue that does not touch the border is never called fill. |
| Fill fraction (2,845 images) | mean 45.9%, median 50.3%, IQR 37.5-58.3%, 5th-95th percentile 3.4-66.8%; 115 images have no fill. On the 1,366-participant analysis set (one image each): mean 47.0%, median 51.8%. |
| Validation, all 2,845 images (not only a sample) | (1) The fill captures a median 100% (mean 99.8%) of the exactly-black pixels. (2) 91% of fill pixels are exactly (0, 0, 0); the rest are JPEG-perturbed near-black. (3) **Threshold sensitivity:** moving FILL_MAX from 5 to 20 changes the fill fraction by a median 0.8 percentage points (95th percentile 1.2). (4) Near-black pixels left inside the tissue mask: median 0, maximum 4.3% of the tissue. (5) The fill's modal colour is exactly (0, 0, 0) in 99.7% of images. Table: `results/tables/phase3_repair_girija_fill_mask_validation.csv`. |
| Visual check | An overlay montage of 12 random images (fill in cyan) is at `results/figures_private/phase3_girija_fill_masks_seed42.png` (`contains_imagery=True`, git-ignored). **It was not viewed in the Claude session** (hard constraint 2); the author should inspect it. |
| Affected | 2,845 images; 0 excluded (every image yields ≥ 50 tissue pixels). |
| Reverse | Change `FILL_MAX`/`FILL_ERODE_PX` and re-run; the masks are recomputed on load, never stored. |

### R-GI-d. Labels recomputed from HbValue

| | |
|---|---|
| Decision | `y_hb_lt_12_0`, `y_hb_lt_12_5`, `y_hb_lt_13_0` = Hb < cutoff, computed from `HbValue`. The shipped class column and the class-named folders are never used as labels. |
| Check | Hb < 12.5 reproduces the shipped class for all 1,479 participants (as Phase 2 found); Hb < 12.0 gives the described 166. |
| Affected | All participants (new columns). |
| Reverse | Drop the three columns. |
