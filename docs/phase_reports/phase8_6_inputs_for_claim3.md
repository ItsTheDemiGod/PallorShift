# Phase 8.6: inputs for the Claim 3 v2 registration (2026-12-10)

Yakimov audit, Girija donor-deferral label test, palm and eye exclusion manifests, Collings re-check, radiomics
robustness prior art. No feature was extracted and no model was trained in this phase.

## 1. Pre-specified rules (written 2026-12-10 BEFORE any Yakimov file was decoded or any Girija Hb value was tabulated in this phase; not changed after)

Already read when this section was written: the Yakimov paper (Europe PMC full text, section 2.1), the figshare
licence screenshot, the CDSCO FAQ (section 3), the `metadata.csv` header and first four rows (to see the column
format), and the file count (250 `.jpg` + 1 `.csv`). Known from earlier phases: Girija's Hb heap (71% exactly 13.0,
Phase 2) and the prevalence cliff between 13.0 and 13.1 (Phase 3 Exp. 3).

### 1.1 Yakimov resolution gate (the Phase 8.5 rule, unchanged)

- Unit: one bounding box. Each image has 3 nail boxes and 3 skin boxes (index, middle, ring finger).
- Box format as the paper states it (Data Records): `[top, left, bottom, right]` in image pixels. Short side =
  min(bottom − top, right − left), in native image pixels (no resampling). The short side is the same under the
  alternative reading `[left, top, right, bottom]`. Only the bounds check depends on the order, so both readings are
  checked against the image size and reported.
- A box is INVALID if it does not parse as four integers, has a non-positive height or width, or lies outside the
  image under the paper's reading. Invalid boxes are excluded from the gate and counted.
- Classification by the MEDIAN short side over all valid boxes, separately for (i) nail boxes and (ii) skin boxes:
  FEASIBLE ≥ 256 px; MARGINAL 128–255; INFEASIBLE < 128. Also reported: p10, the share below 128 px, and
  per-finger medians (descriptive).

### 1.2 Yakimov repeats and duplicates

- Repeat = a PATIENT_ID on more than one metadata row, or more than one image for a PATIENT_ID. MEASUREMENT_DATE
  hashes are tabulated as sessions (rows per hash). The paper says one image per patient was kept (best of 2–3), so
  the expected count is zero.
- Duplicates: SHA-256 byte-identical groups, and 64-bit dHash (`site_audit.dhash64`, grey image) near-duplicates at
  Hamming ≤ 5. As in Phase 8.5, B's hash is also compared mirrored. Pairs are counted within and across patients.
  Hash pairs are candidates, not confirmed duplicates.

### 1.3 Girija donor-deferral hypothesis H-DEF (Step 3)

Data: all 1,479 rows of `data/raw/girija/Dataset/Patient_Info.csv` (Hb as recorded). Groups: Hb < 12.5 (LOW) and
Hb ≥ 12.5 (HIGH). A value is a "whole number" if round(10·Hb) is divisible by 10.

- **P1:** the share of whole-number Hb values is higher in HIGH than in LOW. Reported with Wilson 95% CIs.
  Operationalised (my choice, declared here): P1 HOLDS if HIGH's Wilson lower bound exceeds LOW's Wilson upper bound.
- **P2:** the spike at exactly 13.0 lies entirely in HIGH. (Declared now: this holds by arithmetic, since 13.0 ≥ 12.5.
  It is non-diagnostic and is reported as a count only.)
- **P3:** LOW shows finer decimal resolution than HIGH, measured as distinct values per g/dL = number of distinct
  values / (max − min + 0.1) within the group. P3 HOLDS if LOW's figure is higher. Descriptive companion: distinct
  values per g/dL in the equal-width windows [10.5, 12.5) and [12.5, 14.5).
- **P4 (descriptive only):** counts in the five 0.1 g/dL bins just below 12.5 ([12.0, 12.5)) and the five just above
  ([12.5, 13.0)), excluding 13.0 itself.
- **Decision rule (the PI's, verbatim in substance):** H-DEF is SUPPORTED if P1, P2 and P3 all hold; otherwise NOT
  SUPPORTED. P4 is descriptive. Consequence (D-080): if SUPPORTED, the binary class may be used for a RELATIVE
  chromatic-vs-structural informativeness check on Girija palm and eye, with the limitation adjacent (B11); if NOT
  SUPPORTED, Girija stays label-free only.
- Declared limit, before computing: even if SUPPORTED, H-DEF is consistent with a deferral label but does not prove
  one. The rule tests the digit pattern, not the assay.

### 1.4 Girija palm and eye exclusion manifests (Step 4)

- Every palm image in a byte-identical (SHA-256) group shared across ≥ 2 participants is EXCLUDED, because true
  ownership cannot be determined.
- Within-participant byte duplicates: keep ONE copy (the first path in sorted order) and exclude the rest.
- Cross-participant dHash near-duplicates (Hamming ≤ 5, including mirrored, not byte-identical) are LISTED for PI
  review and NOT excluded.
- The same rule is applied to Girija eye (secondary site). Zero-byte or unreadable files are excluded and counted
  separately.
- Source: the Phase 8.5 per-image table (`data/processed/phase8_5_girija_images.csv`: SHA-256, dHash, readability),
  whose hashes equal Phase 2's (0 mismatches). Class is taken from the CSV (= the folder class at every site, D-077).
- Reported: images and participants removed and remaining, per site and class. Participant-level counts in
  `results/` are aggregates only.

---

Everything below was written after the computation.

**Run record.** HEAD at start `3d0ea90` (clean, in sync with origin). Script `scripts/phase8_6_audit.py` (about 25 s;
seed not used, nothing stochastic). Helpers: `src/pallorshift/data/yakimov.py` (new), `hb_audit.whole_number_share`,
`hb_audit.distinct_per_gdl` and `site_audit.exclusion_reason` (added). Tests: `tests/test_phase8_6.py` (3). The
(path, size, mtime) fingerprints of `data/raw/{yakimov,girija,eyes_defy,collings}` were asserted identical before
and after every run. Every Girija and Eyes-Defy file re-hashed against the Phase 2 manifests: **0 mismatches**. Each
manifest also lists one archive path (`ARCHIVE/Dataset.7z`, `ARCHIVE/dataset anemia.zip`) that was never in
`data/raw`: Phase 2 recorded the Downloads archives under that pseudo-path. Aggregates: `results/tables/phase8_6_*.csv`,
`logs/phase8_6_audit_summary.json`. Figures: `results/figures/phase8_6_yakimov_box_short_side`,
`phase8_6_girija_hb_split_12_5` (svg+pdf). Participant-level tables: `data/processed/phase8_6_yakimov_{images,boxes}.csv`
and `data/interim/phase8_6_*` (git-ignored). No image was displayed or described (hard constraint 2).
**The audit script was run five times.** Run 1 reported each archive pseudo-path as a hash mismatch, so absent files
and mismatches are now reported separately. Run 2 fixed that; run 3 added the Collings step. Run 4 suppressed per-bin Girija counts
below 10 (hard constraint 5). Run 5 recorded the decoded file format (section 2.3). No pre-specified rule or threshold
was changed, and no verdict changed between runs.

## 2. Yakimov et al. 2024 (Step 2)

### 2.1 Paper facts (Europe PMC full text of PMC11447208, fetched 2026-12-10; Nature's site and PMC returned a login / anti-bot page)

Yakimov B, Buiankin K, Denisenko G, Bardadin I, Shitova Y, Shirshin E, et al. *Sci Data* 2024;11:1070,
doi:10.1038/s41597-024-03895-9 (PMID 39358394). Article licence CC BY-NC-ND 4.0.
- **Device:** "a Logitech C615 USB-camera" mounted in a "~40 × 40 × 20 cm box made of aluminium composite material".
- **Illumination:** "white LED illuminator providing colour temperature of ~7300 K"; "exposure time, illumination
  conditions and image resolution fixed for all patients". White-reference stability: mean R, G, B within 3%, CCT
  "~7300 ± 170 K".
- **Format:** the paper says `photo/{PATIENT_ID}.jpg`; the deposit's files are PNG (section 2.3).
- **Patients:** 250 (128 M / 122 F), age 18-95, mean 56 ± 20; Fitzpatrick I-V by ITA (90/89/44/21/6), no type VI.
- **Hb:** venous (antecubital, Vacutainer), CBC on "a certified haematology analyzer" in an ISO 15189:2012 laboratory,
  "10–15 minutes after imaging"; g/L. Analyser model: not stated.
- **Exclusions and repeats:** "two to three photographs of each patient's hands were taken. After that, the most
  successful image was selected and placed it in the dataset to avoid redundancy." So repeats were taken but not
  deposited. No other exclusion criteria are stated. Inclusion: nails "without artificial coatings, damaging and
  discoloration".
- **Metadata:** MEASUREMENT_DATE is a "hashed string corresponding to the measurement date". Boxes are
  `[[top1, left1, bottom1, right1], …]`, with index 1 = index finger, 2 = middle, 3 = ring. Skin boxes are "intact skin
  without any visible pigmentation on the intermediate phalanx". Manual segmentation in ImageJ by one specialist,
  verified by two others.
- **Usage Notes:** an Elastic Net on 42 RGB percentile features from the middle finger, normalised to a white
  reference, after a KDE under-sampling to 100 balanced patients. RMSE 24 g/L (validation), 20 g/L (test). Sex and age
  are NOT in the deposit ("does not contain indirect patient identifiers such as age or gender", figshare page).
- **Data:** figshare collection doi:10.6084/m9.figshare.c.6760179 (paper ref. 29); dataset item
  doi:10.6084/m9.figshare.25867432 (licence page). Code: github.com/biophotonics-msu/photo-haemoglobin (not read).

### 2.2 Licence

**CC0** (figshare page, PI screenshot of 2026-12-10, transcribed in `docs/evidence/yakimov_figshare_licence_2026-12-10.md`;
PNG SHA-256 `abda0a97…b94f`, local only). Criterion 4 is MET. This closes the Phase 8.5 "figshare 403".

### 2.3 Inventory

251 image files (95,540,879 B) plus `metadata.csv`. **All 251 decode as PNG despite the `.jpg` extension** (the bytes
start with the PNG signature): lossless, so there is no JPEG pre-compression to account for, unlike Girija's nails
(q≈75). All 800 × 600 RGB, 0 zero-byte, 0 undecodable, **no EXIF** (0 tags), so no camera model is recorded in the
files (the paper names the C615). *B11:* EXIF absence means the capture device rests on the paper's statement alone.

### 2.4 Metadata and Hb

250 rows, 250 unique PATIENT_IDs (IDs 1-342, non-contiguous). 0 missing or malformed Hb. 0 malformed or
non-three-box lists. Hb is integer g/L (87 distinct values): 4.4-16.9 g/dL, median 13.15, IQR 11.83-14.60, mean
12.76 (SD 2.67). This matches the paper's Table 3 (minimum 44 / 48 g/L, maximum 169 g/L).

| Threshold (g/dL) | Below | Prevalence | Wilson 95% CI |
|---|---|---|---|
| < 12.0 | 69 / 250 | 27.6% | 22.4-33.4% |
| < 12.5 | 92 / 250 | 36.8% | 31.1-42.9% |
| < 13.0 | 118 / 250 | 47.2% | 41.1-53.4% |

*B11:* sex is absent, so the WHO sex-specific label (women < 12, men < 13) cannot be built. A single cutoff
misclassifies men with Hb 12.0-12.9 (direction: < 12 under-counts male anaemia; < 13 over-counts female anaemia;
size unknown without sex).

### 2.5 Reconciliation

One image file has no metadata row (an ID outside the 250). It is excluded from every analysis. 0 metadata rows lack
an image. All names follow `photo/<integer>.jpg`.

### 2.6 Repeats

**None.** No PATIENT_ID appears on more than one row, and each has one image. So Yakimov gives no same-tissue repeat
captures: the project still has none (D-075). The 20 MEASUREMENT_DATE hashes act as session labels (median 12.5
patients per hash, maximum 26; 8 hashes have < 10 patients). They are a possible capture-day stratum, though with
the fixed box little day-to-day drift is expected. Within-image structure: 3 nail boxes and 3 skin boxes per hand
(index, middle, ring). These are different tissues, so they give a between-finger floor, not a noise floor.

### 2.7 Duplicates

0 SHA-256 groups. dHash (Hamming ≤ 5, including mirrored) flags 2,795 cross-patient pairs out of 31,375 (8.9%). This
is expected and non-diagnostic: every image is the same fixed box and background, which dominates a whole-image 9×8
hash. No hash-based duplicate is asserted. *B11:* near-duplicates of the finger regions themselves were not tested
(no box-level hash). Direction: unknown, probably none, given 0 byte duplicates and the paper's one-image-per-patient
statement.

### 2.8 Resolution gate (rule of section 1.1, unchanged)

| Boxes | n | Invalid | Median short side | p10 | Share < 128 | Per finger (index / middle / ring) | Class |
|---|---|---|---|---|---|---|---|
| Nail | 750 | 0 | **48 px** | 39 | 100% | 46 / 50 / 47 | **INFEASIBLE** |
| Skin | 750 | 0 | **47 px** | 36 | 100% | 45 / 51 / 45.5 | **INFEASIBLE** |

Every box is valid under the paper's `[top, left, bottom, right]` reading. Under the alternative reading, 506 of 750
nail boxes and 17 of 750 skin boxes would also fit, so the stated order is the consistent one. The largest box is 76
px. The webcam images the whole hand at 800 × 600, so a nail plate is about 50 px across. *B11:* this is the native
capture, not a crop, so no other copy of the data can raise it.

### 2.9 Inclusion protocol Part A

| Criterion | Result |
|---|---|
| 1 blood Hb | MET: venous CBC, ISO 15189 lab, 10-15 min after imaging |
| 2 pallor-site image | MET: nail bed (and finger skin) |
| 3 participant IDs | MET: 250 unique PATIENT_IDs; one orphan image excluded |
| 4 live record, licence | MET: figshare, CC0 (section 2.2) |
| 5 ≥ 100 participants | MET: 250 |
| 6 documented acquisition | MET: box, webcam, LED, fixed exposure (section 2.1) |

Integrity audit (B1): clean (no duplicates, no repeats, no corrupt files, Hb plausible and consistent with the paper).

**Verdict: INCLUDED WITH RESTRICTIONS** (the second dataset to pass for label-dependent analysis).
- **R-Y1:** the resolution gate is INFEASIBLE for nail and skin boxes (median 48 / 47 px). Yakimov **cannot carry a
  structural feature family or a downsampling arm**, so it is not usable as a Claim 3 site (it answers D-079's
  "CANDIDATE labelled site": no). A chromatic-only use at these sites stays possible.
- **R-Y2:** no sex or age, so no WHO sex-specific label. A single cutoff is used and named.
- **R-Y3:** one fixed capture system (one webcam, fixed LED and exposure), so there is no within-dataset acquisition
  axis.
- **R-Y4:** different body site from Eyes-Defy (nail/finger vs conjunctiva). Any Eyes-Defy ↔ Yakimov transfer
  confounds site with dataset (the D-079 rule), so leave-one-dataset-out between them does not isolate acquisition
  shift.
- **R-Y5:** the orphan image is excluded; the deposit is PNG despite `.jpg` names.

## 3. Girija donor-deferral hypothesis H-DEF (Step 3)

**Source check.** CDSCO Blood Centre Division FAQs (PDF, 4 pages, PDF metadata dated 2021-07-14; fetched
2026-12-10, SHA-256 `132a7161…848a00f`), page 2, under "What are the mandatory screening tests to be performed during
medical examination prior to blood donation for a blood donor?", verbatim: "(v) Hb- >or =12.5g/dL". **The FAQ does
not mention copper sulphate or any screening method** (searched: "copper", "sulph", "screen"). The copper-sulphate
claim in the phase prompt is therefore NOT verified from this source and is not used.

Results (1,479 rows; LOW = Hb < 12.5, n = 219; HIGH = Hb ≥ 12.5, n = 1,260):

| | LOW | HIGH | Holds? |
|---|---|---|---|
| **P1** whole-number share (Wilson 95% CI) | 83/219 = 37.9% (31.7-44.5) | 1,141/1,260 = 90.6% (88.8-92.0) | **YES** (CIs disjoint) |
| **P2** values at exactly 13.0 | 0 | 1,050 | YES (by arithmetic, non-diagnostic) |
| **P3** distinct values per g/dL over the group's span | 36 values over 6.0-12.4 → 5.54 | 32 over 12.5-18.7 → 5.08 | **YES** (narrowly) |
| P4 (descriptive) counts in 12.0-12.4 vs 12.5-12.9 | 53 | 66 | no depletion as defined |

**Verdict: H-DEF SUPPORTED** (P1, P2 and P3 all hold, per the pre-specified rule).

Read with these qualifications, all reported at full weight (A5):
- **P3 is weak.** The pre-declared descriptive companion gives the same resolution on both sides: every 0.1 g/dL
  value is used in both [10.5, 12.5) and [12.5, 14.5) (10.0 values per g/dL each). P3 holds only through the
  span-based metric. The evidence for H-DEF rests mainly on P1.
- **P4 structure (descriptive):** the 66 values just above the cut are 53 at exactly 12.5 (the threshold itself) and
  < 10 at each of 12.6-12.9 (cells suppressed, hard constraint 5). Below the cut, 12.0 has 21, 12.2 has 13 and 12.3
  has 10. That is a second spike AT the eligibility threshold, with depletion immediately above it, which fits a
  threshold-coded value. It was not pre-specified as a test.
- **LOW is heaped too:** 37.9% whole numbers against about 10% expected for an evenly used tenths digit (tenths digit
  0 = 83 of 219). So values below the cut are not clean 0.1 g/dL measurements either.
- Two values carry two decimals (10.66 and 12.99). The 12.99 is why the 13.0 bin holds 1,051 while exactly 13.0 is
  1,050.
- **B11 / declared limit:** SUPPORTED means the digit pattern is consistent with a donor-deferral label (pass/fail at
  12.5 g/dL, with ≥ 12.5 values largely placeholders). It does not identify the assay. The class is still a donor-cut
  label, not WHO anaemia.

**Consequence (D-080):** the Girija binary class MAY be used for a RELATIVE chromatic-vs-structural informativeness
check on Girija palm and eye. The adjacent limitation must state that the label is a donor-deferral pass/fail at
12.5 g/dL, that most values ≥ 12.5 are placeholders, and that absolute discrimination is not interpretable as
anaemia screening. Continuous Girija Hb stays unusable.

## 4. Girija palm and eye exclusion manifests (Step 4; rule of section 1.4, unchanged)

Manifests: `data/interim/phase8_6_exclusion_manifest_girija_{palm,eye}.csv`. PI review lists:
`data/interim/phase8_6_near_duplicate_review_girija_{palm,eye}.csv` (git-ignored). Aggregates:
`results/tables/phase8_6_girija_exclusions.csv`.

| Site | Class | Images before | Cross-participant dup (excluded) | Within-participant copies | Unreadable | Images after | Participants before → after | Both sides after |
|---|---|---|---|---|---|---|---|---|
| Palm | Anaemia | 380 | 6 | 3 | 0 | 371 | 200 → 197 | 174 |
| Palm | Non-anaemia | 2,438 | 126 | 3 | 0 | 2,309 | 1,234 → 1,171 | 1,138 |
| **Palm** | **All** | **2,818** | **132** (53 groups) | **6** | **0** | **2,680** | **1,434 → 1,368** | **1,312** |
| Eye | Anaemia | 434 | 6 | 0 | 0 | 428 | 217 → 214 | 214 |
| Eye | Non-anaemia | 2,430 | 110 | 1 | 19 | 2,300 | 1,215 → 1,156 | 1,144 |
| **Eye** | **All** | **2,864** | **116** (50 groups) | **1** | **19** | **2,728** | **1,432 → 1,370** | **1,358** |

"Class" = the CSV class (Hb < 12.5 donor cut). Participants with both palm AND eye kept: 195 Anaemia / 1,131
Non-Anaemia (1,326).
- Cross-participant dHash candidates (not excluded; for PI review): **palm 14 pairs among 20 participants**; **eye
  9,770 pairs among 1,015 participants**. The eye figure is the Phase 8.5 fill-outline artefact (eye crops are about
  half black fill, which dominates a 64-bit hash). It is not a list a person can review pair by pair; reviewing it
  needs the fill-free shared-pixel control. Direction (B11): the hash count overstates eye duplication; magnitude
  unknown.
- *B11:* exclusion falls mostly on Non-anaemia (palm 63 of 66 participants lost). Anaemia prevalence among palm
  participants moves from 200/1,434 = 13.9% to 197/1,368 = 14.4% (+0.5 pp). The class is a donor cut, so this is not
  anaemia prevalence.

## 5. Collings et al. 2016 re-check (Step 5)

Harvard Dataverse doi:10.7910/DVN/L4MDKC, "Dataset for the detection of anaemia using conjunctival images" (Collings S,
University of Otago), version 2.0, published 2015-09-30, **licence CC0 1.0 (verified from the Dataverse API, 2026-12-10)**.
Two files, both tabular, about 57 KB in total: `Conjunctival pallor data.xlsx` (revised, "includes reproducibility
data and the length between photography and blood sampling") and `Detection of anaemia using conjunctival
images.xlsx`. **Downloaded** (under 100 MB) to `data/raw/collings/` (git-ignored), with the `.tab` exports. SHA-256
of the xlsx: `61bebab9…adff8`, `50fcbfa8…474ab`. **No images.**

Contents:
- **Participant characteristics:** 94 patients (unique study numbers), venous Hb (g/L), haematocrit, palpebral
  erythema index (EI) from a **Panasonic DMC-LX5** and from an **iPhone 5S**, forniceal EI (LX5 only), and hours
  between photograph and blood (median 6). **The palpebral EI is PAIRED per patient across the two devices: 94/94
  complete.**
- Excluded participants (13, with reasons, e.g. "Low quality photographs: Uneven lighting"); clinician assessments and
  consistency sheets.
- **Reproducibility sheet:** 3 volunteers × 3 lights (fluorescent, daylight, incandescent) × 5 repeats, palpebral EI
  (LX5) before and after colour-card standardisation. This is a within-person REAL lighting shift on a chromatic
  measure. It has n = 3 people, so no statistic is reported (hard constraint 5).

Aggregates (`results/tables/phase8_6_collings_summary.csv`, computed after the record was read; descriptive):
| | LX5 | iPhone 5S |
|---|---|---|
| Palpebral EI mean (SD) | 18.79 (3.69) | 30.74 (8.82) |
| Spearman with Hb | 0.55 | 0.60 |

Between devices, Spearman 0.75 and Wilcoxon p = 4e-17: a large level shift with partly preserved ranking. Hb < 110
g/L: 38/94; < 120 g/L: 58/94.

**Verdict: unchanged for the benchmark, EXCLUDED (criterion 2: no images).** No ⛔/✅ pair is needed.
**New role, proposed for the PI:** SUPPORTING tabular evidence for Claim 3's real-shift arm on the **chromatic side
only**: one published chromatic measure (EI) under a real device pair (n = 94) and a real lighting change (n = 3,
structure only). It cannot speak to structural features, and it must be labelled as published measurements, not this
project's own. *B11:* one chromatic summary, not the 191-feature family. The devices differ in more than colour
processing (optics, resolution, the authors' cropping), so the EI shift is a device-pipeline shift; direction for
Claim 3 is unknown.

## 6. Ledger consequences (recorded at close)

D-087 Yakimov INCLUDED WITH RESTRICTIONS, gate INFEASIBLE (not a Claim 3 site). D-088 no Yakimov repeats. D-089 H-DEF
SUPPORTED, so the D-080 conditional use applies. D-090 palm and eye manifests. D-091 Collings unchanged (EXCLUDED;
supporting chromatic tabular role proposed). D-092 prior art: no SAME QUESTION; narrowed novelty statement. D-093 ⏳ PI
to confirm the Claim 3 site list and label use, then the registration.

## 7. Radiomics-robustness prior art (Step 6; 12 searches, the cap)

Queries, in order:
1. web: `robustness colour features versus texture features clinical photographs illumination compression ICC radiomics`
2. web: `dermoscopy image feature stability color texture shape features under illumination and JPEG compression perturbation`
3. PubMed: `radiomics feature robustness colour photographs perturbation` (0 hits)
4. web: `wound image analysis color features robustness smartphone lighting texture features reproducibility`
5. PubMed: `fundus photograph feature reproducibility image quality compression resolution colour` (0 hits)
6. web: `10.1371/journal.pone.0335219 PET phantom radiomics shape entropy features robust matrix size`
7. web: `Mäenpää Pietikäinen "Classification with color and texture: jointly or separately" illumination changes`
8. web: `"Assessment of Influencing Factors and Robustness of Computable Image Texture Features in Digital Images"`
9. PubMed: `Zwanenburg image perturbation radiomics robustness Sci Rep 2019` (1 hit; metadata fetched: PMID 30679599)
10. web: `skin lesion smartphone photograph handcrafted color features versus texture shape features stability across devices lighting resolution`
11. web: `conjunctiva or nail image anemia vessel structural features robustness lighting camera device comparison color features`
12. web: `pathology whole slide image colour features vs texture features robustness stain variation JPEG compression resolution feature reproducibility`

| Hit | Compares | Verdict |
|---|---|---|
| Zwanenburg et al. 2019, Sci Rep 9:614, doi:10.1038/s41598-018-36938-4 (v2-V40) | CT feature robustness by perturbation chains (noise, translation, rotation, volume, contour) vs test-retest; ICC(1,1), robust if the CI lower bound ≥ 0.90 | ADJACENT (method of record) |
| PLoS One 2025, doi:10.1371/journal.pone.0335219 (V47) | PET phantom: shape and entropy most robust; matrix size most damaging | ADJACENT |
| Mäenpää & Pietikäinen 2004, Pattern Recognit 37:1629, doi:10.1016/j.patcog.2003.11.011 (V48) | colour + texture classification, static vs varying illumination (natural textures) | ADJACENT (closest) |
| Andrade, Gifford, Das 2025, Tomography 11:87, doi:10.3390/tomography11080087 (V49) | GLCM robustness to quantisation, offset, ROI (DBT) | NOT RELEVANT |
| Smartphone melanoma and wound papers; JPEG2000 pathology texture; arXiv 1508.01108 | use colour/texture, or test one family; not verified | NOT RELEVANT / not added |

**No SAME QUESTION hit, so no C1 trigger.** Narrowest accurate novelty statement for Claim 3, as far as searched: *no
published work found measures, on clinical photographs of a pallor site, the stability of chromatic against
structural features under both photometric and resolution/compression perturbations in a crossed design, beside each
family's discriminative signal.* Perturbation-based robustness testing (Zwanenburg 2019) and colour's sensitivity to
illumination change in natural textures (Mäenpää 2004) are prior art: cited, not claimed. Mäenpää anticipates the
photometric half of the crossover qualitatively, so the claim's novelty lies in the crossed design, the
resolution/compression arm, the clinical pallor site and the informativeness pairing, not in "colour is fragile to
lighting". *Residuals (A4):* IEEE Xplore, ACM, Scopus and WoS were not searched directly; V47-V49 were verified at
abstract level only.

## 8. A3 / A7 declarations

- **A3 (post hoc, declared):** the Collings aggregates (EI means, Spearman, Wilcoxon) were computed after the record
  was read and are descriptive. The P4 structure (the spike at 12.5 and its decomposition), the LOW-group heaping
  and the two-decimal values were noticed after computation and are descriptive. The decoded-format check (PNG) was
  added after the first run showed no JPEG tables. The H-DEF P1 operationalisation (disjoint Wilson CIs) and the P3
  metric were fixed in section 1.3 before computing.
- **A3 (prompt premises not verified):** the phase prompt states that donor screening "often uses a qualitative
  copper-sulphate drop test". The cited CDSCO FAQ does not say so, and nothing here rests on it. The prompt expected
  `photo/` to hold JPEG hand images; they are PNG.
- **A3 (deviation):** the Yakimov paper was read through the Europe PMC full-text API, not doi.org (Nature returned a
  login redirect, PMC an anti-bot page).
- **A7:** Phase 8.5 recorded Yakimov as "one hand photo each … webcam"; that stands. Its "licence NOT VERIFIED
  (figshare 403)" is now resolved (CC0). Phase 8.5 recorded Collings as "Dataverse page unreadable, CC0 not verified";
  the Dataverse API was readable this phase and CC0 is verified. Same verdict.

## 9. Adherence (PROJECT_COMMITMENTS)

- **A1:** prevalences and the H-DEF shares carry Wilson CIs; no underpowered null is claimed.
- **A2/B11:** each result in sections 2-5 has its limitation and direction beside it.
- **A3:** section 8. **A4:** Step 6, 12 searches, residuals named; no SAME QUESTION.
- **A5:** the INFEASIBLE Yakimov gate (which removes a planned site) and the weakness of P3 are reported at full
  weight.
- **A6:** n/a (no model). **A7:** section 8.
- **A8:** the Collings lighting sheet and the Girija near-duplicate lists are recorded, not pursued.
- **A9:** decisions D-079 to D-086 recorded at phase start; findings D-087 to D-092 and OPEN D-093 at close; D-007,
  D-016 and D-078 updated.
- **B1:** Yakimov integrity-audited before any use; no features or models.
- **B2/B3:** repairs flag, never delete. The manifests are flags; `data/raw` is unchanged (fingerprints and Phase 2
  hashes). The Collings download is new raw data, added and not modified.
- **B4:** outcomes untouched. **B5:** the exclusion rule was fixed before computing.
- **B6:** Girija's role is stated (label-free plus the conditional relative check).
- **B7/B8:** n/a this phase.
- **B9/B10/B12:** Yakimov's structural infeasibility is reported as such, not papered over with a limitation.
- **C1-C3:** Claim 3 wording unchanged; no SAME QUESTION, so no C1 discussion is triggered; one paper.
