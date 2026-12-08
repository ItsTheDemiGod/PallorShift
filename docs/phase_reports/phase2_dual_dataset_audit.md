# Phase 2 report: dual-dataset audit (Eyes-Defy-Anemia, Girija et al.), 2026-12-08

**Scripts:** `scripts/phase2_dual_dataset_audit.py` (audit, harmonisation measurement, participant tables, splits) and
`scripts/phase2_power_real_sizes.py` (Task 5, synthetic). **Seed:** 42. **Workers:** 8.
**Aggregate outputs:** `results/tables/phase2_*.csv`, `logs/phase2_audit_summary.json`.
**Private outputs (git-ignored):** manifests in `data/interim/`; per-image, per-participant, issues, near-duplicate,
mask, combined and split tables in `data/processed/`; montages in `results/figures_private/`.
**Raw data:** `data/raw/` was read only. A (path, size, mtime) fingerprint of both dataset folders was asserted
identical before and after the run.
**Pre-registration:** `docs/dataset_inclusion_protocol_v1.md` Part A was committed (`7a00aeb`, 22:20) before the audit
first touched the data (22:26).

---

## THE TWO DECISIVE VERDICTS

### 1. Girija "participant metadata" is three columns, and there are no prediction columns

`Dataset/Patient_Info.csv` has exactly **`id` (str), `HbValue` (float64), `Class(Anemia/ Non-Anemia)` (str)**,
1,479 rows. **No age, no sex, no device, no session, no capture conditions, no skin tone.** No other metadata file
exists in the extracted release (18,481 JPEG + this CSV; the 7z itself could not be listed on this machine, so its
contents were not compared file by file). **There is no within-dataset shift axis.** The only internal
partitions are body site and left/right/finger view, which are not shift axes. At most, Girija would be one held-out
site with no internal strata. And **no "automated screening predictions" exist anywhere in the files**, so there is
nothing to flag as a model input and no third-party system whose calibration could be assessed.

### 2. Image reality

| | Eyes-Defy-Anemia | Girija et al. |
|---|---|---|
| Eye images | **Intact photographs.** 218 JPEG, 3984×2988 (one rotated), Samsung Galaxy S6 (SM-G920F Italy, SM-G920I India), full EXIF. No transparency, no black fill (0.0%), saturated pixels < 0.1%. Sclera, iris, eyelids, conjunctiva in frame (from the depositors' description and the full-frame geometry; images not viewed). | **Pre-cropped conjunctival regions.** Median 504×273 px, 1,520 distinct sizes in 2,845 decodable images, **42% exactly-black fill** on average (no alpha; the black is the crop background). No EXIF. Surrounding anatomy is not present. |
| Other sites | none | Palm: whole-palm photos, median 1145×1304, no fill. Nail beds: tiny crops, median 138×146 px, JPEG quality ~75, Laplacian variance ~1.4 (very low sharpness); 1,746 of 12,799 near-uniform. |
| Masks | 3 kinds (palpebral, forniceal, palpebral+forniceal), PNG RGBA cut-outs of the photo pixels | none |

Montages of 12 random images per dataset were saved with `contains_imagery=True`
(`results/figures_private/phase2_montage_<ds>_seed42.png`). **They were not viewed in this session**, because CLAUDE.md
hard constraint 2 forbids displaying or describing individual images in a Claude session. The verdicts above rest on the
per-image aggregates (dimensions, fill fractions, sharpness, EXIF). The author can confirm visually from the private
montages.

---

## A. Provenance and licence

| | Eyes-Defy-Anemia | Girija et al. |
|---|---|---|
| Record | ieee-dataport.org/documents/eyes-defy-anemia | DOI 10.21227/n7km-nr64 → "Dataset: Non-invasive anemia screening using conjunctiva, palm and nail bed images" |
| Status (2026-12-08) | **Live**, no withdrawal notice. Created 2022-01-31, last updated 2025-09-10. | **Not verifiable.** HTTP 403 to an automated fetch; "Access denied: You are not authorized to access this page" in a normal browser. |
| Licence | Creative Commons Attribution (CC BY 4.0). Permits non-commercial research and publication with attribution. Files require an IEEE DataPort subscription. | **Unknown** (page not readable). |
| Citation | G. Dimauro, R. Maglietta, T. Bai, S. Kasiviswanathan, "Eyes-defy-anemia", IEEE Dataport, January 31, 2022, doi:10.21227/t5s2-4j73. The depositors also ask for citation of Dimauro et al. 2020 (Appl. Sci. 10:4804, doi:10.3390/app10144804) and Dimauro & Simone 2020 (Electronics 9:997, doi:10.3390/electronics9060997). | Girija, Kaur, Sekhar, IEEE DataPort, doi:10.21227/n7km-nr64 (as supplied by the author; not confirmed from the record). |
| Ethics | "Declaration of Helsinki" only. | Institutional approval and consent, per the user-supplied description; not in the files. |
| Downloaded | 2026-12-08 (author) | 2026-12-08 (author) |
| Local path | `data/raw/eyes_defy/` (contains `dataset anemia/` and a `__MACOSX/` resource-fork tree) | `data/raw/girija/` (contains `Dataset/`) |
| Archive (in the author's Downloads folder, not in the project) | `dataset anemia.zip`, 666,942,236 B, SHA-256 `033703ccfc09414a5844978695756ebd34cd35e0ec2ea13660edb23806262c04` | `Dataset.7z`, 1,068,173,272 B, SHA-256 `1bb134807e588eecad931fb8529e49473ef0ac27099e828bb48ba2ceca8068d2` |
| Manifest (untracked) | `data/interim/phase2_sha256_manifest_eyes_defy.csv`, 2,321 rows; SHA-256 of the manifest `7756e85b1b110ddba5c57e317827f2ca712907f548d7366e91e54a19a9dd66df` | `data/interim/phase2_sha256_manifest_girija.csv`, 18,483 rows; SHA-256 `51775cd337f1dc826ea1be27d1367797920a6cefc2b130e64ad0ee26c1a28c43` |

## B. Inventory (structure only)

**Eyes-Defy:** 2,320 files, 685,839,831 bytes. Excluding macOS metadata (1,455 `__MACOSX/._*` and `.DS_Store` files):
218 JPEG photos, 644 PNG (216 palpebral, 212 forniceal, 211 palpebral+forniceal masks and 5 misnamed mask files,
2 of which are exact copies of another mask of the same participant), 2 xlsx, 1 docx. Layout:
`dataset anemia/{India/<1..95>, Italy/<1..123>}/`, one photo plus up to three masks per folder. Directory table:
`results/tables/phase2_inventory_eyes_defy.csv`.

| File | Columns (dtype) | Rows |
|---|---|---|
| `India/India.xlsx` (sheet `Foglio1`) | `Number` int64, `Hgb` float64, `Gender` str (F/M), `Age` int64, `Note` float64 (all empty) | 95 |
| `Italy/Italy.xlsx` (sheet `Foglio1`) | `Number` int64, `Hgb` object (15 decimal commas, 1 placeholder `_`), `Gender` str, `Age` int64, `Note` str, `Unnamed: 5` (empty), `Unnamed: 6` (one cell "ELIMINATO"), `Unnamed: 7` (one blank-string cell), `Unnamed: 8` (30 annotator-attribution cells containing a personal name; not reproduced) | 123 |
| `Dataset anemia.docx` | dataset description (read; summarised in A and I) | n/a |

**Girija:** 18,482 files, 1,104,146,386 bytes. 18,481 JPEG and 1 CSV. Layout: `Dataset/Eye/{Anemia/{left_crop,right_crop},
Non_Anemia/{left_conjunctiva,right_conjunctiva}}`, `Dataset/Palm/{Anemia,Non_Anemia}/{Left Palm,Right Palm}`,
`Dataset/Nail Beds/{Anemia,Non_Anemia}/<1..10>`. Filenames are `P<n>.jpg` = the participant ID. Counts per folder:
`results/tables/phase2_inventory_girija.csv`. `Patient_Info.csv`: `id` str, `HbValue` float64,
`Class(Anemia/ Non-Anemia)` str; 1,479 rows, 1,479 unique IDs. Every image filename maps to a CSV ID, every ID has at
least one image, and folder class equals CSV class for every image.

## C. Girija participant metadata: see Decisive Verdict 1

## D. Girija "automated screening predictions": not present

No column, file or folder holds predictions. The only label-like fields are `HbValue` and the class column, plus the
class-named folders. **Flag: the `Anemia`/`Non_Anemia` folder names and the class column are labels and must never be
model inputs; the eye sub-folder naming differs by class (`*_crop` vs `*_conjunctiva`).** File-level technical
properties predict the class weakly: AUROC 0.62 for conjunctiva crop width, 0.60 for sharpness and 0.62 for nail
blockiness (`label_auroc_of_technical_property_by_site` in the summary JSON). So the two classes were processed
slightly differently, which is a shortcut hazard for any model trained on them.

## E. Image reality (table: `results/tables/phase2_image_reality_<ds>.csv`)

| | Eyes-Defy photos | Girija conjunctiva | Girija palm | Girija nail bed |
|---|---|---|---|---|
| n decodable | 218 | 2,845 (+19 zero-byte files) | 2,818 | 12,799 |
| Distinct resolutions | 2 (one rotated) | 1,520 | 2,727 | 8,816 |
| Median size | 3984×2988 | 504×273 | 1145×1304 | 138×146 |
| Mode, bit depth, alpha | RGB 8-bit, none | RGB 8-bit, none | RGB 8-bit, none | RGB 8-bit, none |
| Exactly black (mean per image) | 0.0% | **42%** (crop fill) | 0.0% | 0.0% |
| Exactly saturated (all channels 255) | < 0.1% | < 0.1% | < 0.1% | < 0.1% |
| Transparent | 0 | 0 | 0 | 0 |
| JPEG quality (IJG estimate) | 95.5 | 95.0 | 95.0 | 74.8 |
| Chroma subsampling | 4:2:2 | 4:2:0 | 4:2:0 | 4:2:0 |
| ICC profile | none | none | none | none |
| EXIF | full (218) | none | none | none |
| Sharpness (median Laplacian var. at 512 px width) | 65 | 168 (upsampled small crops; crop edges dominate) | 41 | 1.4 |

## F. Masks

**Eyes-Defy:** palpebral 216 participants (+ the misnamed copies: 221 files), forniceal 212, palpebral+forniceal 211.
210 participants have all three; 6 (Italy, as documented) have palpebral only. Format: PNG, 800×1067 RGBA cut-outs of
the photo pixels (one palpebral mask is 2988×3984). 184 masks and 3 misnamed files carry a corrupt ancillary `iCCP`
chunk (bad CRC; byte-identical to the original zip, so a depositor-side defect): Pillow refuses them in strict mode,
and they decode cleanly once ancillary CRCs are ignored (OpenCV decodes all 187). Pixel data intact (IEND present).
91 masks use an opaque white or black background instead of transparency.

| Mask | Area, fraction of image: median [IQR] (range) | Alignment with the photo (pixel correlation inside the mask), median; n < 0.9 |
|---|---|---|
| Palpebral | 0.051 [0.040-0.064] (0.017-0.239) | 0.999; 30 |
| Forniceal | 0.076 [0.057-0.102] (0.010-0.233) | 0.999; 15 |
| Palpebral + forniceal | 0.133 [0.109-0.162] (0.049-0.270) | 1.000; 5 |

The control (same mask on a photo displaced by 40 px) gives a median absolute error of about 24 grey levels against 0.37
aligned. So the masks are true pixel-for-pixel cut-outs for about 86% of participants. 30 participants have at least
one mask that does not align.

**Girija:** no masks of any kind.

## G. Images per participant (`results/tables/phase2_images_per_participant_<ds>.csv`)

- **Eyes-Defy:** exactly 1 photo per participant (one eye). Grouping by participant = grouping by image.
- **Girija:** conjunctiva 2 per participant (left and right) for 1,417, 1 for 11, 0 for 51. Palm 2 for 1,384, 1 for 50,
  0 for 45. Nail beds: 10 for 1,027, 9 for 185, 8 for 53, fewer for the rest, 0 for 117. Up to 14 images per person,
  so any image-level split would leak heavily.

## H. Duplicates (exact SHA-256; 64-bit dHash over the 8 dihedral transforms, Hamming ≤ 6, confirmed by 32×32 thumbnail r ≥ 0.95)

**Eyes-Defy:** 2 exact-duplicate groups (4 files), both a misnamed mask copy within one participant. **No
cross-participant exact duplicates. 0 confirmed near-duplicate photo pairs** (111 hash candidates, none confirmed).

**Girija:**
- **379 exact-duplicate groups (885 files). 363 groups span different participant IDs** (311 pairs, 34 triples, and
  up to 8 IDs per group). After removing near-uniform images, **355 groups of genuine photographs link 72 participants**:
  conjunctiva 50 groups, palm 53, nail bed 252. **41 groups conflict on Hb, and 25 on the supplied Anemia/Non-Anemia
  class.** The ID gap within a group has median 25 (a batch offset, not adjacent-ID mislabelling; 28 groups are adjacent IDs).
- 16 exact pairs within one participant (left = right eye 7, finger 1 = finger 2 9).
- Near-duplicates beyond exact copies: 166 confirmed cross-participant pairs of non-degenerate images that are not
  byte-identical (161 nail bed, 5 conjunctiva). All sit at r 0.95-0.97, so they are reported as POSSIBLE, not
  confirmed. Tiny nail crops are self-similar.
- 19 conjunctiva files are zero bytes (15 participants).

**CP-AnemiC's fatal defect recurs in Girija** (smaller in scale: 72 of 1,479 participants, against 316 of 710).

## I. EXIF and acquisition

**Eyes-Defy:** all photos are Samsung Galaxy S6 (SM-G920F, 123 Italy; SM-G920I, 95 India), focal length 4.3 mm,
EXIF white-balance flag 1 (manual) on every photo, flash off. Exposure 1/50-1/11 s; ISO 50-200 (mostly 160). Captured
2019 (Italy, 12 distinct days) and 2020 (India, 22 days). Masks were saved from GIMP 2.10.x. **Acquisition through a
magnifying attachment with its own white LED and ambient light excluded**, at a fixed distance. This is non-standard
hardware: it fixes lighting and distance, so the covariate shifts Claim 3 is about are engineered out. Any transfer to
an ordinary smartphone capture changes hardware, lighting and magnification at once.

**Girija:** no EXIF in any image (stripped). No device, timestamp, exposure or white balance. No acquisition record in
the files.

## J. Label audit (aggregate)

| | Eyes-Defy (n = 217 with Hb) | Girija (n = 1,479) |
|---|---|---|
| Hb mean (SD) | 12.80 (2.36) | 12.84 (0.90) |
| Median [IQR] | 13.2 [11.0-14.9], IQR 3.9 | **13.0 [13.0-13.0], IQR 0.0** |
| Range | 7.0-17.4 | 6.0-18.7 |
| Recording resolution | 0.1 g/dL; tenths digit uniform (χ² p = 0.92); 10.6% whole numbers; 8 two-decimal values | **82.8% whole numbers**; 1,050 (71%) exactly 13.0, 70 exactly 14.0; 70 distinct values; χ² p ≈ 0 |
| Sex | 132 M / 86 F | not recorded |
| Prevalence, WHO sex-specific (F < 12, M < 13) | **91 / 217 = 41.9%** | **not computable** (no sex) |
| Prevalence, Hb < 12 (all) | 76 = 35.0% | 166 = 11.2% |
| Prevalence, Hb < 13 (all) | 102 = 47.0% | 286 = 19.3% |
| Supplied label | none | "Anemia" 219 / "Non-Anemia" 1,260; rule is **Hb < 12.5** exactly (max Anemia 12.4, min Non-Anemia 12.5). Against Hb < 12: 53 disagree (all "Anemia" with Hb 12.0-12.4). |
| Within 0.5 g/dL of the applicable cutoff | WHO: 30 (13.8%; 14 below, 16 above) | at 12.0: 142 (9.6%); at 13.0: 1,138 (77%; driven by the 13.0 heap) |

**By cohort (Eyes-Defy):** India n = 95, Hb 11.47 (2.08), WHO prevalence **71.6%**, age median 31. Italy n = 122 with
Hb, 13.83 (2.04), WHO prevalence **18.9%**, age median 48. Sex × age-band cells: `phase2_label_by_sex_age_eyes_defy.csv`
(cells < 10 suppressed).

**Girija's 1,484 vs 1,485 discrepancy, resolved against the files.** The description is internally inconsistent
(166 + 1,318 = 1,484 ≠ 1,485), and **the files contain neither number: 1,479 participants**. 166 have Hb < 12 (the
described anaemic count, which matches) and 1,313 have Hb ≥ 12 (5 fewer than the described 1,318). So 5 or 6
participants are absent from the release, and the description's 166 uses a 12 g/dL cut while the release's class column
uses 12.5 (219). IDs run from 1 to 1,482 with 3 gaps, so 1,482 IDs were allocated: still not 1,485. Which participants
are missing cannot be determined; no image lacks a CSV row.

## K. Population character

- **Eyes-Defy:** hospital patients, ages 19-88 (median 40; India median 31, Italy median 48). Two countries, two capture
  years, two phone variants. Anaemia prevalence 72% (India) and 19% (Italy). Wide Hb range (SD 2.4).
- **Girija:** blood-donation camp at an educational institution. Donors are healthy volunteers screened for donation
  (Indian eligibility: age 18-65, Hb ≥ 12.5). Age and sex are not recorded. Hb is concentrated on one recorded value.
  "Anaemic" here means "deferred at donor screening".
- **They are different populations, measured differently, for a different purpose.** Patients vs donors; prevalence
  42% vs 11-15%; Hb SD 2.4 vs 0.9; continuous laboratory Hb vs an apparently heaped screening value; intact
  magnifier-and-LED photos vs stripped, cropped images. In any transfer between them, population, label definition,
  label instrument, device, lighting, crop and body-site framing all change at once.

## Task 3. Cross-dataset harmonisation (threat-to-validity)

**1. Common body site:** conjunctiva only (Eyes-Defy has no palm or nail images). **Common denominator: palpebral
conjunctiva, one image per participant** (Girija would offer left and right).

**2. Technical properties** (table E above). The differences that matter:

| Property | Eyes-Defy | Girija conjunctiva |
|---|---|---|
| Framing | whole eye, 12 MP | pre-cropped region, ~0.14 MP, 42% black fill |
| Resolution | 3984×2988, constant | ~500×270, 1,520 distinct sizes |
| JPEG | q 95.5, 4:2:2 | q 95.0, 4:2:0 |
| Bit depth / colour space / profile | 8-bit sRGB-assumed, no ICC | 8-bit sRGB-assumed, no ICC |
| Capture | magnifier + own white LED, manual WB, fixed distance | unknown; no EXIF |
| Compression artefacts (blockiness ratio, 1 = none) | 1.18 | 1.09 |

**3. What can bias colour statistics, and by how much.** Measured on 60 random conjunctiva images per dataset
(`results/tables/phase2_harmonisation_recompression.csv`): re-encoding each image at the other dataset's JPEG quality and
subsampling, resampling it to the other's median size, or both, changed whole-image mean R, G, B, r-chromaticity and
CIELAB L*a*b* by **at most 0.04 between-image SD** (median absolute change; the largest is L* under resampling of
Eyes-Defy). **File encoding is not a material source of colour bias here.** The material sources are:
- **Crop fill.** 42% exactly-black pixels in Girija crops. Any colour statistic not restricted to the tissue mask would
  be dominated by the fill fraction, which itself differs by class (mean fill 0.451 in "Anemia" vs 0.418 in "Non-Anemia"
  crops). This is a direct label leak through colour.
- **Illumination and white balance.** The Eyes-Defy LED and manual WB versus Girija's unknown capture. Not quantifiable
  without a colour reference in the images. Expected to dominate chromatic shift. This is the Claim 3 mechanism, but it
  is confounded with everything else.
- **Scale and magnification.** About 60× fewer pixels per conjunctiva in Girija. This mostly threatens STRUCTURAL
  features (vessel and texture measures depend on pixel scale), so the cross-dataset shift is not only chromatic.
- **Region definition.** Eyes-Defy masks are expert hand segmentations; Girija crops are someone else's automated or
  manual crop of unknown rule.

**4. Proposed standardised preprocessing (not implemented):**
1. Decode to 8-bit sRGB (assume sRGB when no ICC profile is present; record that assumption).
2. Apply EXIF orientation, then strip all metadata.
3. Restrict to a tissue mask: the dataset's own palpebral mask when it aligns (r ≥ 0.9), otherwise one segmentation
   model applied identically to every dataset. Exclude exactly-black, exactly-white and clipped pixels.
4. Resample the masked region so its pixel scale is comparable: a fixed number of pixels across the conjunctival
   height, chosen from the smallest dataset (Girija-scale crops, about 250 px), applied to all.
5. Colour features from the masked pixels only, in CIELAB (D65), plus illumination-invariant ratios
   (r-chromaticity, a*/L*). No per-image white balancing in the primary pipeline (it would remove signal along with
   shift).
6. One image per participant (left eye where there is a choice; right if the left is missing).

**Sensitivity analyses needed:** (i) with and without resampling to the common scale; (ii) Gray-World and
white-patch (sclera) colour constancy versus none; (iii) depositor masks versus the common segmentation model; (iv) the
other eye; (v) JPEG re-encoding of all datasets to q75 4:2:0, to show encoding does not move results; (vi) excluding
participants whose masks fail alignment.

## Task 4. Participant tables and splits (git-ignored)

- `data/processed/eyes_defy_participants.csv` (218 rows), `girija_participants.csv` (1,479 rows): one row per
  participant with Hb, sex, age, cohort, supplied label, image counts per site, mask availability, and labels
  `y_hb_lt_12`, `y_hb_lt_13` and `y_who_sex_specific` (NaN where sex is unknown). Nothing imputed, nothing dropped.
- Issues lists `data/processed/<ds>_issues.csv`.
  - Eyes-Defy: 15 decimal-comma Hb entries, 1 missing Hb, 37 notes (6 "forniceal conjunctiva not visible",
    30 "forniceal still to be segmented" in Italian, 1 "Hgb not available"), 31 unlabelled-column annotations
    (1 "ELIMINATO", 30 annotator attributions).
  - Girija: 53 "Anemia" with Hb ≥ 12.0, 2 two-decimal Hb values, missing sites (51 no conjunctiva, 45 no palm, 117 no
    nail bed), 15 participants with zero-byte conjunctiva files.
- `data/processed/combined_participants.csv`: 1,645 rows (Eyes-Defy 217, Girija 1,428 with Hb and a conjunctiva image),
  in the Phase 5 harness shape: `stratum` (= `dataset`, the stratum_col for leave-one-dataset-out), `y_gold` (label_col;
  Hb < 12, the only label definable in both), `participant_id` (group_col, unique), `fold`. Feature columns are added in
  the feature phases. Schema asserted in code against `shift.evaluate_regimes` and `shift.block_robustness_test`; the
  harness was not run.
- `data/processed/splits/<ds>_folds.csv`: 5 folds by participant, stratified on Hb < 12, seed 42. Eyes-Defy
  44/44/43/43/43 participants (15-16 cases each); Girija 285-286 (33 cases each). **Girija's folds ignore the
  cross-participant duplicate groups. Girija is excluded, but if it is ever re-screened its splits must merge each
  duplicate group into one split unit.**
- **Augmentation may only ever be applied within a training fold, after the split, never before** (recorded in
  `docs/analysis_plan_v2.md`).

## Task 5. Power at the real sizes

Synthetic cohorts at the REAL sizes and prevalences (`scripts/phase2_power_real_sizes.py`). Claim 3 uses the Phase 5b
test of record (`d_slope_departure`, both blocks refitted on bootstrap resamples, target resampled, B = 200, 500
replicates per cell, as in Phase 5b). The training stratum is the OTHER dataset (or cohort) at its own size and
prevalence. Label: Hb < 12 for dataset-level cells (the only label definable in both); WHO sex-specific for the
India/Italy cells. Tables: `results/tables/phase2_power_claim3*.csv`, `phase2_power_claim3_mde*.csv`,
`phase2_power_claim1*.csv` (suffix `_eyes_defy_cohorts` for the within-Eyes-Defy cells). Wilson 95% CIs.

**Claim 3 (two-model block comparison):**

| Held out (n, prevalence) | Trained on (n) | Null B false-positive rate | Power, chromatic slope 0.5 | Power, slope 0.7 | Power, slope 0.85 | Minimum detectable slope at 80% / at 70% power |
|---|---|---|---|---|---|---|
| Eyes-Defy (217, 0.350) | Girija (1,428) | 0.016 (0.008-0.031) | 0.422 | **0.080** (0.059-0.107) | 0.012 | 0.32 / 0.38 (both extrapolated) |
| Girija (1,428, 0.116) | Eyes-Defy (217) | 0.006 (0.002-0.017) | 0.684 | **0.268** (0.231-0.308) | 0.012 | 0.47 (extrapolated) / 0.51 (interpolated) |
| India (95, 0.716) | Italy (122) | 0.002 (0.000-0.011) | 0.110 | **0.014** | 0.000 | < 0.2 (extrapolation meaningless) |
| Italy (122, 0.189) | India (95) | 0.002 (0.000-0.011) | 0.118 | **0.006** | 0.002 | < 0.2 (extrapolation meaningless) |

- **Size under Null B is at or below nominal everywhere** (0.002-0.016). The test is conservative at these small
  training sizes, consistent with Phase 5b (0.018-0.020 at 1,000 training rows).
- **No held-out set is adequately powered for Claim 3.** The pre-registered rule (power ≥ 0.70 at slope 0.7) is missed
  by a wide margin in every configuration (best: 0.268). Slope 0.85 is undetectable (≤ 0.012).
- **The earlier 1,900-at-prevalence-0.3 figure does not transfer.** Girija held out (1,428 at 0.116) reaches only
  0.268 at slope 0.7, not about 0.75. That is partly the lower prevalence and mostly the TRAINING side: Phase 5b assumed
  4,000 training rows, and here the other dataset has 217. With Eyes-Defy held out, training is 1,428 but the target is
  only 217.
- **Verdict: neither dataset, and neither Eyes-Defy cohort, can support Claim 3 as a held-out set.** Under the plan,
  Claim 3 is NOT TESTED in any current configuration; its point estimates would be descriptive only. The contingency
  contribution (minimum detectable effect, required size) applies.

**Claim 1 (single-model calibration slope departure; Wald CI of b excludes 1):**

| Held out (n, prevalence) | Slope 0.6 | 0.7 | 0.8 | 0.85 | 0.9 |
|---|---|---|---|---|---|
| Eyes-Defy (217, 0.350) | 0.944 | 0.732 | 0.384 | 0.220 | 0.106 |
| Girija (1,428, 0.116) | 1.000 | 0.988 | 0.814 | 0.528 | 0.244 |
| India (95, 0.716) | 0.686 | 0.378 | 0.152 | 0.106 | 0.038 |
| Italy (122, 0.189) | 0.676 | 0.384 | 0.218 | 0.138 | 0.078 |

Claim 1 is the cheap question, as expected. A 1,428-participant held-out set would detect slope 0.8 with 81% power.
Eyes-Defy as a held-out set is powered for slope 0.6 (0.94) and near-powered for 0.7 (0.73), i.e. "powered only for
large effects" under the v1 analysability rule. Its India and Italy cohorts are underpowered for any slope above 0.6.
The intercept (prior) component, which Phase 5 showed dominates screening harm, is far easier to detect than the slope;
the India ↔ Italy prevalence gap (72% vs 19%) alone predicts an intercept shift of about 2.4 logits.

## Changes to the research plan

1. **Only one dataset is included.** The multi-dataset benchmark cannot run leave-one-dataset-out until a second
   dataset passes screening (SEWA, NiADA, or a re-screened Girija).
2. **Eyes-Defy has a within-dataset site split** (India 95 / Italy 122: country, year, phone variant, prevalence 72%
   vs 19%). That is the only transfer experiment available now. It is very small.
3. **The Girija label is a donor-eligibility cut (12.5 g/dL)**, which is itself a Claim 2 finding: dataset labels
   called "anaemia" can be operational screening decisions with a different threshold.
4. **The harmonised cross-dataset label must be sex-agnostic** whenever a dataset lacks sex (Hb < 12), which is not
   WHO anaemia for men. With only Eyes-Defy included, the WHO sex-specific label is primary.
5. **Eyes-Defy's controlled capture** means a Claim 3 result there would say little about lighting and device
   robustness.
