# Phase 1 report: CP-AnemiC ingestion and audit (2026-12-05)

> **Superseded (Phase 1b, 2026-12-05): CP-AnemiC has been DROPPED from this project.** See
> `phase1_cp_anemic_closeout.md` for the decision and full record. This report is kept as the original audit.

Script: `scripts/phase1_cp_anemic_audit.py` (read-only over raw; seed 42). Full numeric output:
`logs/phase1_audit_summary.json`. Raw inventory: `docs/phase_reports/phase1_raw_inventory.txt`.
I took a fingerprint of raw (sorted relative path, size and mtime of every file, then SHA-256) before and after the run;
both were `7b049bf5...ad36`, so raw was not modified.

## Headline

1. **The release contains 485 distinct images for 710 participant IDs.** 303 image files (43%) are byte-identical
   copies in 91 groups, and 13 more are pixel-identical copies saved with different bytes. Within no group do the
   IDs agree on Hb, age, sex and hospital. 90 of 91 groups carry different Hb values (median spread 2.1 g/dL, max
   7.1), 86 span more than one hospital (up to 8), and 59 mix boys and girls. The same photograph is attached to different
   children. Duplication is concentrated in the anaemic class (244 of 424 anaemic images vs 59 of 286 non-anaemic).
   **The image-to-Hb link is unreliable for at least 316 of 710 IDs.**
2. **The dataset has been withdrawn.** On Mendeley, both versions of DOI 10.17632/m53vz6b7fx are marked "removed,
   requested by author", and the public API returns HTTP 451 "dataset in moderation" (checked 2026-12-05).
3. **The images are pre-extracted conjunctival ROI crops with the background removed**, not eye photographs.
4. **Site information survives**: there is an explicit `HOSPITAL` column with the 10 hospitals.

Items 1 and 2 together call the use of CP-AnemiC as the external arm into question. That is the author's decision (see
"Decision needed").

## Task 2: dataset version

**It cannot be determined with confidence.** Evidence on disk:
- There is no version string, README or manifest. The archive holds one xlsx and two image folders.
- The newest file is the xlsx, with mtime 2022-11-08. Its internal properties say it was created 2022-11-08 by
  openpyxl and last modified by a named individual (name redacted). Image mtimes run from 2022-04-07 to 2022-07-14. Nothing is dated
  after 2022, which is consistent with v1 (published 2023-03-02). It does not rule out v2 (2026-09-10) if v2 repackaged
  the same files.
- Mendeley no longer shows the description or file list for either version, so the structures cannot be compared.

What would settle it: the date the user downloaded the archive (before 2026-09-10 means v1), the original zip's filename,
size or checksum, or an archived copy of either Mendeley version page with its file listing.

## Task 3: participant table (`data/processed/cp_anemic_participants.csv`)

- 710 rows and 710 unique IDs (format `Image_NNN`, numbered consecutively). Each ID has exactly one image file, and every image has a
  row.
- Anaemic (Hb < 11 derived) 424 / non-anaemic 286. This agrees **exactly** (0 disagreements) with the `REMARK` column
  and with the image folder. The `Severity` column agrees exactly with WHO cutoffs for 6 to 59 months (severe < 7,
  moderate 7 to 9.9, mild 10 to 10.9): 48 / 232 / 144 / 286.
- Male 404, female 306. Mean age 31.59 months. Hb ranges from 3.1 to 15.0 g/dL (mean 10.36). All of this matches the
  publication.
- Columns present: ID, Hb, Severity, age in months, sex, REMARK, hospital, city/town, municipality/district, region,
  country. Raw values are kept; site strings are whitespace-stripped in the derived columns.
- Issues (`data/processed/cp_anemic_issues.csv`, nothing imputed or dropped):
  - **90 children are aged 60 months**, outside the stated 6 to 59 month range.
  - **Ages are heaped**: 23 children are 6 to 11 months (monthly), and all other 687 are exactly 12, 24, 36, 48 or 60.
    Ages of 12 months and over were recorded in whole years, so age is an ordinal band, not a continuous variable.
  - Trailing whitespace makes duplicate spellings of one value: `"Komfo Anokye Teaching Hospital "` (134 rows),
    `"Kumasi "` (177), `"Kintampo Municipality "` (60).
  - 25 Hb values have 2 decimals and 685 have 1, which suggests mixed instruments or transcription. The Hb measurement
    method is not recorded in the sheet.
  - No missing values, no non-numeric entries, no duplicate IDs.

## Task 4: image properties (`data/processed/cp_anemic_image_properties.csv`)

- 710 PNG files, all RGBA. Size ranges from 79 to 513 px wide and 33 to 273 px tall, with median 228 x 88 and mean
  0.026 MP. There are **452 distinct resolutions**, so the crops were not resized to a common size; each is a tight
  bounding box. The aspect ratio has a median of 2.6, which is elongated like an eyelid.
- File size: mean 11,496 B, median 9,541 B, min 3,020 B, max 60,216 B.
- **EXIF: 0 of 710.** No camera make or model, exposure, ISO, white balance, flash, focal length or capture time.
- **ICC profile: 0 of 710.** Every file carries only the PNG chunks `dpi`, `gamma` and `sRGB`, which is uniform
  export metadata.
- The capture-time and device proxies this project hoped for do not exist in this release. The source says all images
  came from Samsung Galaxy Tab A7 tablets, which can't be verified per image.

## Task 5: site and hospital identifiers (decision-critical)

- **Explicit columns exist**: `HOSPITAL` (10 values), `CITY/TOWN` (8), `MUNICIPALITY/DISTRICT` (8), `REGION` (4: Ashanti,
  Bono, Bono-East, Upper East). Counts per hospital: Komfo Anokye Teaching 134, Ahmadiyya Muslim 128, Sunyani Municipal
  100, Bolgatanga Regional 95, Nkawie-Toase Government 86, Kintampo Municipal 60, Manhyia District 43, Ejusu Government
  41, SDA 15, Holy Family 8 (table: `results/tables/phase1_cp_anemic_sites.csv`). Anaemia prevalence varies by
  hospital, from 48% at Komfo Anokye to 87% at SDA (among hospitals with n >= 10; statistics for Holy Family,
  n=8, are suppressed under the small-cell rule).
- Filenames follow `Image_NNN.png` (NNN = 001 to 710), split only by the label folder. The ID order is shuffled with
  respect to hospital: there are 621 hospital runs in ID order against a random-permutation mean of 615, and every
  hospital spans nearly the whole ID range. There is no batch, sequence or operator code.
- File mtimes (2022-04-07 to 2022-07-14) do not separate sites. Every hospital spans the whole range, and only 2 of 33
  dates contain a single hospital. July mtimes come after collection ended in June, so these are processing or export
  times, not capture times.
- Directory names encode only the label. There are no tablet or operator identifiers.

**Verdict: yes, participants can be grouped by collection site directly from the `HOSPITAL` column.** No inference is
needed. Caveats: two hospitals are tiny (SDA 15, Holy Family 8), so a held-out fold for them is too small to estimate
calibration; region (4 levels) or pooled small sites may be a better unit. **More importantly, the duplication
finding means the hospital label is contradictory in 86 of the 91 duplicate groups**, because the same image is assigned
to several hospitals. Leave-one-hospital-out on the raw release would leak identical images across folds.

## Task 6: full images or ROI crops (decision-critical)

**Verdict: every image is a pre-extracted, background-removed conjunctival ROI crop.**
- 100% of images have a transparent alpha region, covering 52% to 92% of pixels (mean 73%). Transparent pixels are
  exactly RGB (0,0,0): the zero-pixel fraction equals the transparent fraction in every image. This is a segmentation
  mask applied over a bounding-box crop, which gives non-rectangular content inside a rectangular frame.
- Of the frame border pixels, 74% to 99% (mean 93%) are masked, so the tissue does not touch the frame edge. Saturated
  white is essentially absent (max 0.05% of pixels).
- 0.0047 to 0.136 MP per image, against the 12 MP capture described in the source, and 452 resolutions: tight crops of
  the segmented region.
- There is one representation per ID; no raw full-eye photographs are included.

Montage: `results/figures_private/phase1_cp_anemic_montage_seed42.png` (12 random images, seed 42, magenta behind
transparent pixels, private and untracked). Per the CLAUDE.md rule, I did not open or view it. Its content is
characterised above by the measurements alone. **The author should view it locally to confirm.**

**Consequence for Claim 3:** scleral structure, surrounding context and anything that needs the eyelid margin or full eye
are not available in this arm. Vessel geometry inside the masked region may still be measurable, but the crops are small
(median 228 x 88 px), which limits vessel-scale features. Mask-boundary shape is an artefact of the source authors'
segmentation, not anatomy, and must not be used as a structural feature.

## Task 7: duplicates and near-duplicates

- SHA-256: 498 distinct files out of 710, in 91 duplicate groups (sizes: 39 pairs, 25 triples, up to 2 groups of 10).
  The decoded-pixel hash gives 485 distinct images. Group lists are in `logs/phase1_audit_summary.json`; pairs are in
  `data/processed/cp_anemic_near_duplicates.csv`.
- dHash (numpy, 9x8 greyscale, 64 bits) over all 251,695 pairs: Hamming min 0, p1 7, p5 11, median 25, max 46
  (`results/figures/phase1_cp_anemic_hamming_and_resolution.svg`). **6,677 pairs fall under 10 bits, but that threshold
  is not meaningful here**: about 73% of every image is the identical black mask, so the hash mostly encodes mask shape.
  Of these pairs, 494 are byte-identical. A further 274 non-identical pairs are at 3 bits or fewer (78 at 0), and only
  83 of them share a resolution. Those 274 are candidates for a second kind of duplication (re-cropped or re-encoded
  copies) that this hash cannot confirm or rule out.
- The 2,635-per-site augmented images described in the source are **not** in this release; there are no rotated
  copies at scale. The duplication found is a different problem: one image reused across IDs whose metadata differs.

## Decision needed (author)

1. Whether CP-AnemiC remains usable at all, given that the authors withdrew it and 43% or more of the image-label links are
   duplicated across different children. Options: (a) drop it as the external arm; (b) keep only the 485 or fewer IDs
   whose image is unique (still unverifiable, and it would shift the label balance); (c) contact the dataset authors.
   Use and citation of a withdrawn dataset in a publication must be cleared regardless.
2. Whether to visually review, privately, the 274 low-dHash non-identical pairs. Any review should mask-normalise
   first.

The split protocol (participant-first, augmentation inside training folds only) is not designed yet. It depends on
decision 1.
