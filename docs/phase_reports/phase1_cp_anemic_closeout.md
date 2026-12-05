# CP-AnemiC close-out report (Phase 1b, 2026-12-05)

## Decision: CP-AnemiC has been DROPPED from PallorShift

On 2026-12-05 the author decided to drop CP-AnemiC (Mendeley Data, DOI 10.17632/m53vz6b7fx) as the project's external
validation arm. It will not be used for modelling or validation, and it will not be cited as a data source in any
publication from this project. There are three reasons:

1. **The depositors withdrew it.** On Mendeley, version 1 and version 2 both show "This version is unavailable - the
   dataset has been removed. The reason given for this removal was: Requested by author." The public API returns HTTP
   451, "dataset in moderation". No further reason is given. A project cannot be published on a withdrawn dataset, and
   since the reason is unknown, consent or ethics grounds cannot be ruled out for photographs of children aged 6 to 59
   months.
2. **The link between image and haemoglobin is broken.** The 710 participant records have only 485 distinct images. 303
   files (43%) are byte-for-byte duplicates in 91 groups, and 13 more have the same pixels saved differently. Within
   every group, the IDs that share an image disagree on Hb, age, sex or hospital. In 86 groups they come from different
   hospitals, up to 8 of them. The image-to-Hb link is therefore unreliable for at least 316 IDs. Duplicates concentrate
   in the anaemic class: 244 of 424 anaemic images against 59 of 286 non-anaemic.
3. **The format rules out this project's questions.** The images are tight conjunctival crops with the background
   removed, not eye photographs. All are RGBA PNGs, on average 73% transparent, with median size 228 x 88 px across 452
   distinct sizes. The mask outline comes from the original authors' own segmentation, so it is an artefact of their
   algorithm, not anatomy. Structural or morphological features that need the whole eye, the sclera, the eyelid margin
   or resolvable vessel geometry cannot be measured. No image carries EXIF or a colour profile, so there is no proxy
   for device, capture time, white balance or exposure.

An independent third party has already published a data-integrity duplicate audit of this dataset that reaches the same
conclusions. **Verified by the author (2026-12-05):** the audit exists, it analysed version 1 obtained on or before
28 May 2026, it publishes per-file SHA-256 digests, and it withholds per-child clinical metadata because the withdrawal
reason is unknown. (This project's own SHA-256 manifest could be compared against those published digests. That
comparison has not been run.) The integrity finding is therefore not a
novel contribution available to this project.

**Status of the local copy:** the raw files stay on disk, untracked, at `data/raw/CP-AnemiC dataset/` as the evidence
base for this decision. They must not be redistributed or used for modelling.

## Ingestion provenance

| Item | Value |
|---|---|
| Source | Mendeley Data, DOI 10.17632/m53vz6b7fx; v1 published 2023-03-02, v2 published 2026-09-10 |
| Current status | Both versions withdrawn ("Requested by author"); API returns 451 "in moderation" (checked 2026-12-05) |
| Version on disk | **Not determinable with certainty.** No version string, README or manifest. All file dates are 2022 (images 2022-04-07 to 2022-07-14; xlsx 2022-11-08). That is consistent with v1, but v2 could have repackaged the same files. |
| Obtained | During the author's earlier HemoSight project, from Mendeley Data while the record was live, under the licence shown at that time. **The exact download date is not recorded.** (Confirmed by the author, Phase 4.) |
| Copied into this project | `data/raw/` on 2026-12-05 at 17:37 local time (folder creation time) |
| Withdrawal | Both versions were later withdrawn by the depositors; the only reason given is "Requested by author". The dataset remains dropped and uncitable. |
| Local path | `data/raw/CP-AnemiC dataset/` (`config.CP_ANEMIC_RAW`): 711 files, 8,209,308 bytes |
| Contents | `Anemia_Data_Collection_Sheet.xlsx` (1 sheet, 710 rows x 11 columns), `Anemic/` 424 PNG, `Non-anemic/` 286 PNG |
| xlsx SHA-256 | `5c5e22714fe1c1cf85843dbe779fe3ff9fe7db524c8feecca8b98b85cd40eea9` |
| SHA-256 manifest | 711 lines in `sha256sum` format, sorted by path, kept **untracked** at `data/interim/cp_anemic_sha256_manifest.txt`. It pairs a hash with each participant's filename, so it stays out of git. SHA-256 of the manifest file: `b7607bfec05e4e633879ad2a97e0875e716c76e031214f9f3f3ea3d0731d06f5` |
| Immutability | A fingerprint of raw (path, size, mtime) was identical before and after every Phase 1 and 1b run |

## Metadata structure (no data rows)

Columns and pandas 3.1.2 dtypes: `IMAGE_ID` str, `HB_LEVEL` float64, `Severity` str, `Age(Months)` int64, `GENDER` str,
`REMARK` str, `HOSPITAL` str, `CITY/TOWN` str, `MUNICIPALITY/DISTRICT` str, `REGION` str, `COUNTRY` str. There are 710
rows, 710 unique IDs, no missing values and no non-numeric entries. Each ID maps to exactly one image file.
The Hb measurement method is not recorded.

## Haemoglobin and label audit

The full cohort is all 710 records. The **deduplicated** subset keeps only IDs whose decoded pixels are shared with no
other ID: 398 IDs, after removing 312 IDs in 87 shared-pixel groups. Statistics are suppressed for any stratum under 10
participants; none of the strata below falls under that limit.

| Metric | Full (n=710) | Deduplicated (n=398) |
|---|---|---|
| Hb mean (SD), g/dL | 10.36 (2.26) | 10.96 (2.09) |
| Hb median [IQR] | 10.30 [8.90 to 12.10], IQR 3.20 | 11.30 [9.70 to 12.50], IQR 2.80 |
| Hb min / max | 3.1 / 15.0 | 3.1 / 15.0 |
| Anaemic at Hb < 11 / non-anaemic | 424 / 286 | 171 / 227 |
| Prevalence | 59.7% | 43.0% |
| Severity (severe / moderate / mild / none) | 48 / 232 / 144 / 286 | 17 / 97 / 57 / 227 |
| Male / female | 404 / 306 | 234 / 164 |
| Mean age (months); n recorded at 60 months | 31.59; 90 | 31.94; 53 |
| Hospitals represented | 10 | 10 |
| Derived label = REMARK; = folder | 710; 710 | 398; 398 |
| Within 0.5 g/dL of 11 (below / above / total) | 51 / 43 / 94 (13.2%) | 20 / 35 / 55 (13.8%) |

**Against the publication:** the derived Hb < 11 labels reproduce the published 424 anaemic and 286 non-anaemic
exactly. They agree with the distributed `REMARK` label and with folder placement for all 710 records, and `Severity`
matches WHO cutoffs for 6 to 59 months exactly. The labelling was internally consistent. What failed is the attachment
of images to those labels.

**Hb by sex and age band** (full table, including sex x age cells: `results/tables/phase1b_cp_anemic_hb_by_sex_ageband.csv`):

| Stratum | Full: n, mean Hb, prevalence | Deduplicated: n, mean Hb, prevalence |
|---|---|---|
| Female | 306, 10.50, 56.9% | 164, 11.22, 37.8% |
| Male | 404, 10.25, 61.9% | 234, 10.77, 46.6% |
| Age 6-23 months | 203, 9.97, 68.5% | 114, 10.19, 57.9% |
| Age 24-41 | 291, 10.17, 62.2% | 155, 11.08, 40.6% |
| Age 42-59 | 126, 10.89, 50.0% | 76, 11.36, 34.2% |
| Recorded 60 months (outside 6-59) | 90, 11.10, 45.6% | 53, 11.64, 30.2% |

Age is heaped. 23 children are recorded monthly between 6 and 11 months; every other age is exactly 12, 24, 36, 48 or
60. In practice the bands are therefore {6 to 12, 24}, {36}, {48} and {60}, not continuous ranges.

**Near the threshold (relevant to Claim 2):** 94 of 710 records (13.2%) lie within 0.5 g/dL of 11 g/dL: 51 just below
(labelled anaemic) and 43 just above. The Locks et al. 2024 comparison reported capillary HemoCue running about 0.5
g/dL below venous, and SEWA's capillary MAE is about 0.52 g/dL. On that evidence, an instrument difference alone could
flip the label for roughly one record in eight in a cohort with this Hb distribution.

**Granularity:** Hb is recorded to 0.1 g/dL. 685 values have one decimal, 25 have two (a mix of recording sources or
transcription), and there are 128 distinct values. There is **no heaping on 0.5 or whole numbers**: 12.7% of one-decimal
values end in .0 and 9.8% in .5, against 10% expected. The tenths digit is not uniform (chi-square 34.7, df 9,
p = 7e-5), but the excess sits on .9, .0 and .1 (88, 87, 87) with deficits on .4 and .8 (42, 48). That is mild clustering
around whole numbers, not rounding to a coarser step, and this test is only approximate because the Hb density is not
flat across a 1 g/dL span. The precision floor from recording is ±0.05 g/dL, which is negligible next to the
instrument error discussed above.

## Deduplication bias

Keeping only IDs with an unshared image would have removed 312 of 710 records (44%):
- anaemic retained: **171 of 424 (40%)**
- non-anaemic retained: **227 of 286 (79%)**
- prevalence: **59.7% to 43.0% (−16.8 percentage points)**; median Hb rises from 10.3 to 11.3 g/dL
- severe-anaemia cases: 48 to 17 (65% lost)
- girls are affected more than boys: female prevalence falls by 19.1 pp, male by 15.3 pp

The salvageable remnant would have been a different population from the published cohort. It is skewed towards
non-anaemic children, and most of the severe cases are gone. Any model validated on it would have been validated on a
case mix that matches neither the publication nor the clinical target. This is why deduplication could not rescue the
dataset.

## Image audit (aggregate)

Tables: `results/tables/phase1b_cp_anemic_image_property_summary.csv` and `phase1_cp_anemic_resolutions.csv` (binned).
- 710 PNG files, all RGBA, with 452 distinct resolutions. Width ranges from 79 to 513 px and height from 33 to 273 px
  (median 228 x 88); mean 0.026 MP, against the 12 MP capture described in the source.
- File size: mean 11,496 B, median 9,541 B, range 3,020 to 60,216 B.
- Transparent fraction ranges from 0.52 to 0.92 (mean 0.73). Transparent pixels are exactly RGB (0,0,0), and 74% to 99% of
  border pixels are masked. Saturated white is effectively absent.
- EXIF: 0 of 710. ICC profile: 0 of 710. Only uniform `dpi`, `gamma` and `sRGB` PNG chunks are present.
- File modification times run from 2022-04-07 to 2022-07-14, and every hospital spans the whole range. The July dates
  fall after collection ended in June, so these are processing times, not capture times.

## Duplicate audit (aggregate)

Table: `results/tables/phase1b_cp_anemic_duplicate_group_sizes.csv`.
- **File-level (SHA-256):** 498 distinct files. There are 91 groups covering 303 IDs; group sizes are 2 (39 groups),
  3 (25), 4 (9), 5 (7), 6 (5), 7 (3), 8 (1) and 10 (2).
- **Pixel-level:** 485 distinct images, in 87 shared-pixel groups covering 312 IDs. Some byte-distinct files decode to
  identical pixels, which merges groups.
- **Metadata agreement within groups:** none of the 91 groups has consistent Hb, age, sex and hospital. 90 have different
  Hb (median within-group range 2.1 g/dL, max 7.1), 86 span different hospitals, 59 mix sexes, and 1 mixes anaemic and
  non-anaemic labels.
- **dHash (64-bit, implemented in numpy):** pairwise Hamming distances have median 25, 5th percentile 11 and minimum 0
  over 251,695 pairs. A threshold of 10 bits flags 6,677 pairs, but it does not discriminate here, because the shared
  black mask dominates the hash. 274 non-identical pairs at 3 bits or fewer were never confirmed or excluded; the dataset
  was dropped before that mattered.
- The 2,635-per-site augmented set described in the source is not part of the release.

## What this dataset would have been good for

The design was sound. The `HOSPITAL` column survived into the public release with all 10 hospitals, alongside
town/city (8), municipality/district (8) and region (4: Ashanti, Bono, Bono-East, Upper East). Site grouping, and
therefore a leave-one-hospital-out protocol, would have been directly possible without any inference. The exceptions
are two small hospitals (n=15 and n=8) that would have needed pooling. Labels were internally consistent, and the
published counts were reproduced exactly. **The dataset failed on integrity and format, not on design.** Its failure
supports this project's emphasis on auditing before modelling, but it contributes no data to the project.

## Outputs of Phase 1 and 1b

- Tracked (aggregate only): `docs/phase_reports/phase1_report.md`, `phase1_raw_inventory.txt` (structure only),
  this file; `results/tables/phase1_*.csv`, `phase1b_*.csv`; `results/figures/phase1_cp_anemic_hamming_and_resolution`
  and `phase1b_cp_anemic_hb_hist` (.svg and .pdf); `logs/phase1_audit_summary.json`, `logs/phase1b_hb_audit_summary.json`.
- Untracked: `data/processed/cp_anemic_*.csv` (participant-level), `data/interim/cp_anemic_sha256_manifest.txt`,
  `results/figures_private/phase1_cp_anemic_montage_seed42.png`.
- Code: `scripts/phase1_cp_anemic_audit.py`, `scripts/phase1b_cp_anemic_hb_audit.py`, `src/pallorshift/data/hb_audit.py`
  (reusable for SEWA), `tests/test_hb_audit.py`.
