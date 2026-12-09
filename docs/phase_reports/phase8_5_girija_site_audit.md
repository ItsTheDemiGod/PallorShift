# Phase 8.5: Girija site audit, resolution gate for Claim 3, dataset leads (2026-12-10)

## 1. Pre-specified resolution gate (written 2026-12-10 BEFORE any image was decoded in this phase; not changed after)

Purpose: decide which body sites have enough pixels for a structural feature family AND a downsampling arm (the
resolution/compression shift family of the redesigned Claim 3, D-068).

**Measure.** For each image, the short side, in pixels, of the tissue region:
- **Girija (all three sites):** the bounding box of the non-fill pixels, where fill is the Phase 2/3 rule
  `repairs.crop_fill` (max(R, G, B) <= 10 AND 8-connected to the image border). Short side = min(height, width) of
  that box. An image with no fill gives the full image. Zero-byte or undecodable files are excluded and counted.
- **Eyes-Defy conjunctiva:** the bounding box of the combined palpebral+forniceal repaired mask
  (`data/interim/phase3_masks_eyes_defy/<id>_forniceal_palpebral.png`). Masks are stored at about 800×1067 while the
  photo is 2988×3984, so two figures are reported: (a) **primary, native photo pixels** = mask-box short side × (photo
  long side / mask long side), because a structural extractor can read the native photo; (b) mask-scale pixels (the
  scale the Phase 3 colour pipeline actually reads). Participants without a usable combined mask are counted and
  excluded.

**Classification by the MEDIAN tissue short side per site:**
- FEASIBLE: >= 256 px (leaves 4× headroom for the downsampling arm, down to >= 64 px)
- MARGINAL: 128-255 px
- INFEASIBLE: < 128 px

Also reported per site: the 10th percentile and the share of images below 128 px. Sites: Girija eye (left/right
conjunctiva crops), Girija palm (left/right), Girija nail bed (1-10), Eyes-Defy conjunctiva. **The gate output is a
RECOMMENDATION; the final site choice for Claim 3 is a PI decision** (recorded as an OPEN ledger entry).

**Also pre-specified (repeats test, Step 3.8).** Whether two images of one participant at one site (left vs right; nail
i vs nail j) are crops of one photograph or separate captures. No EXIF exists (Phase 2), so evidence is:
1. byte-identical files (SHA-256) and 64-bit difference-hash near-duplicates (Hamming <= 5; the hash of B also
   compared mirrored, for left/right);
2. **shared-pixel test:** four 24×24 grey patches of A, centred at 25%/75% of the height and width of A's tissue box,
   each template-matched into B (OpenCV `TM_CCOEFF_NORMED`). A pair is a SHARED-PIXEL hit if any patch with SD >= 8
   grey levels matches with normalised correlation >= 0.98 AND mean absolute difference <= 4 grey levels at the best
   location. Images with a tissue short side < 48 px are not tested (counted). Exact-duplicate pairs are reported
   separately, not as hits. A hit means the two files share pixels, i.e. come from one photograph; NO hit does not
   prove separate captures (non-overlapping crops of one photograph share no pixels);
3. identical width × height within the pair, against the same rate between random pairs of different participants.

A true **same-tissue repeat** is two captures of the same eye, palm or finger. Left vs right and finger i vs finger j
are different tissues by definition; they give a between-side / between-finger floor, not a same-tissue noise floor.

---

Everything below was written after the computation.

**Run record.** HEAD at start `b2a26f0` (pushed in Step 0; it was 1 commit ahead of origin). Scripts:
`scripts/phase8_5_girija_site_audit.py` (pre-specified audit, about 2 min, 8 workers) and
`scripts/phase8_5_posthoc_controls.py` (declared post hoc, S5). Module `src/pallorshift/data/site_audit.py`; tests
`tests/test_site_audit.py` (5). Seed 42. `data/raw/girija` (path, size, mtime) fingerprint asserted identical before
and after; every file's SHA-256 and every readable image's width and height equal the Phase 2 per-image table (0
mismatches out of 18,481), so this audit is on the same bytes Phase 2 audited. Aggregate tables:
`results/tables/phase8_5_*.csv`; figure `results/figures/phase8_5_resolution_gate.{svg,pdf}`; per-image and per-pair
tables in `data/processed/phase8_5_*.csv` (git-ignored). No image was displayed or described (hard constraint 2); no
contact sheet was written (Step 3.10 is optional, and a sheet could not be looked at in this session anyway).
**Role (B6):** Girija is used here only as audit evidence and for label-free questions. The class column was read for
the 3.4 consistency check only.

## 2. Inventory and naming (3.1, 3.2)

**Naming rule:** `Dataset/<Eye|Palm|Nail Beds>/<Anemia|Non_Anemia>/<sub>/P<n>.jpg`, where `<sub>` is
`left_crop`/`right_crop` (eye, Anemia), `left_conjunctiva`/`right_conjunctiva` (eye, Non_Anemia), `Left Palm`/`Right
Palm`, or `1`-`10` (nail index). `P<n>` is the participant: file names are zero-padded to 3 digits (`P008`), the CSV
`id` the same, so the integer is the key. **All 18,481 images fit the rule; 0 exceptions.** Extensions: 18,481 `.jpg`
+ 1 CSV. The nail index is a folder number only: which finger or hand it denotes is not documented anywhere in the
release.

| Site | Files | Participants (any file) | Zero-byte | Corrupt (undecodable, non-empty) | Exact-duplicate groups (cross-participant) | Participants in cross-participant groups |
|---|---|---|---|---|---|---|
| Eye (L+R) | 2,864 | 1,432 | 19 | 0 | 51 (50) | 58 |
| Palm (L+R) | 2,818 | 1,434 | 0 | 0 | 59 (53) | 67 |
| Nail bed (1-10) | 12,799 | 1,362 | 0 | 0 | 269 (260) | 63 |
| All | 18,481 | 1,479 | 19 | 0 | 379 (363); 0 groups span two sites | 72 |

Per-folder counts: `phase8_5_inventory.csv`. All of this reproduces Phase 2 (379 groups, 885 files, 363 cross-participant,
72 participants, 19 zero-byte); nothing new except the per-site participant counts.
*Limitation (B11):* duplicate groups include near-uniform images (Phase 2 counted 355 "genuine" groups after removing
them); direction of any effect on later analyses: none here, the counts are descriptive.

## 3. Participant reconciliation (3.3)

| Quantity | Value |
|---|---|
| CSV rows / unique IDs | 1,479 / 1,479 |
| ID range; gaps | 1-1,482; gaps at 422, 502, 503 |
| Image IDs not in the CSV / CSV IDs with no image | 0 / 0 |
| Eye (any file / readable) | 1,432 / 1,428 (4 participants have only zero-byte eye files) |
| Palm / nail | 1,434 / 1,362 |
| Eye ∩ palm ∩ nail (readable) | **1,320** |
| Eye ∩ palm / eye ∩ nail / palm ∩ nail | 1,384 / 1,358 / 1,323 |
| Hb < 12 / Hb ≥ 12 / Hb < 12.5 / class "Anemia" | 166 / 1,313 / 219 / 219 |

**The three stated figures.**
- **1,485 (abstract) vs 1,479 (CSV): 6 participants are absent from the release.** Only 1,482 IDs were ever allocated
  (max ID 1,482), and 3 of those are gaps; so 3 of the 6 are the gap IDs (422, 502, 503), and the other 3 have no ID
  in the release at all (they would be IDs above 1,482, or IDs never issued). Which participants they were cannot be
  determined.
- **1,484 (166 + 1,318, the abstract's class counts) vs 1,479: the 166 anaemic match exactly** (Hb < 12 in the CSV is
  166), so **all 5 missing participants are non-anaemic** under the abstract's definition (1,318 − 1,313 = 5).
- **1,485 vs 1,484:** an arithmetic error in the abstract itself (166 + 1,318 = 1,484); not resolvable from the files.
- Every image belongs to a CSV row and every CSV row has at least one image. Same conclusion as Phase 2, now with the
  per-site breakdown.

## 4. Label consistency (3.4)

| Site | Images | Participants | Folder class = CSV class (images) | Participants with mixed class folders within the site | Folder class = (Hb < 12.5) | Folder class = (Hb < 12.0) |
|---|---|---|---|---|---|---|
| Eye | 2,864 | 1,432 | 2,864 (100%) | 0 | 1,432 (100%) | 1,380 (52 disagree) |
| Palm | 2,818 | 1,434 | 2,818 (100%) | 0 | 1,434 (100%) | 1,383 (51 disagree) |
| Nail bed | 12,799 | 1,362 | 12,799 (100%) | 0 | 1,362 (100%) | 1,320 (42 disagree) |
| All | 18,481 | 1,479 | 18,481 (100%) | 0 between sites | 1,479 (100%) | 1,426 (53 disagree) |

**Finding: the implemented class is exactly Hb < 12.5 g/dL at every site** (max "Anemia" Hb 12.4, min "Non-Anemia"
12.5; 1,479/1,479 agree), **confirming the Phase 2 / Phase 8.3 finding.** No participant's class differs between sites.
The record's stated definition is "WHO definition Hb < 12 g/dL" (D-062): **53 participants with Hb 12.0-12.4 are
labelled "Anemia" in the folders and CSV but are not anaemic under the stated rule.** Under the stated rule the class
counts (166 / 1,313) match the abstract's 166; the release's own class column does not. This is a Claim 2
definition-axis item (stated vs implemented label), now sourced (see the "Unsourced" list).
*Limitation (B11):* consistency is checked against the CSV's Hb, which is itself heaped (71% exactly 13.0; Phase 2);
nothing here verifies the Hb values. Direction: none on the agreement counts.

## 5. Pixel properties, fill and crop shape (3.5, 3.6)

| Site | Width p10 / median / p90 | Height p10 / median / p90 | Bytes median | JPEG quality (IJG est.) | EXIF present | Fill fraction median (p90) |
|---|---|---|---|---|---|---|
| Eye | 319 / 504 / 723 | 175 / 273 / 365 | 21,448 | 95.0 (all) | 0 of 2,845 | 0.50 (0.64) |
| Palm | 855 / 1,145 / 1,625 | 936 / 1,304 / 1,717 | 326,322 | 95.0 (all) | 0 of 2,818 | 0.0 (≈0) |
| Nail bed | 95 / 138 / 199 | 101 / 146 / 199 | 2,450 | 74.8 (all) | 0 of 12,799 | 0.0 (0.0) |

Full distributions (min, p10, median, p90, max): `phase8_5_image_properties.csv`. Every site has a single
quantisation table set (one encoder setting per site): eyes and palms q95, nails q75. **The nails were already
recompressed at about q75**: for the redesigned Claim 3 (D-068), the nail images already carry a compression shift
before any is applied.

**Fill and crop shape by class** (descriptive single-property AUROC for the "Anemia" folder, participant-cluster
bootstrap 95% CI, B = 1,000; CIs are post hoc, S5; `phase8_5_fill_by_class.csv`, `phase8_5_posthoc_shape_auroc_ci.csv`):

| Site | Fill fraction | Width | Height | Aspect | Bytes |
|---|---|---|---|---|---|
| Eye | 0.564 [0.533, 0.595] | **0.618 [0.582, 0.652]** | 0.583 [0.546, 0.621] | 0.559 [0.531, 0.587] | 0.593 [0.555, 0.631] |
| Palm | 0.495 [0.478, 0.512] | 0.510 [0.472, 0.550] | 0.545 [0.506, 0.584] | 0.478 [0.442, 0.514] | 0.510 [0.469, 0.551] |
| Nail bed | 0.499 [0.498, 0.500] | 0.505 [0.468, 0.542] | 0.536 [0.499, 0.573] | 0.466 [0.423, 0.511] | 0.489 [0.455, 0.526] |

- **Palms and nails carry no crop fill:** 10% of palm images and 0.2-0.4% of nail images contain ANY border-connected
  near-black pixel, at a mean fraction of about 1e-4 and 1e-5. The Phase 2/3 fill artefact (fill hugging the tissue,
  fill-only AUROC 0.654 on the eye) **does not exist at these two sites**; fill-only AUROC is 0.50 at both.
- **Crop shape barely carries class at palm and nail:** palm height 0.545 (CI just excludes 0.5), nail height 0.536
  and aspect 0.466 (CIs touch 0.5). The eye reproduces Phase 2 (width 0.62).
- *Limitation (B11):* "class" here is the donor cut (Hb < 12.5), not anaemia; these are descriptive, not models. The
  small palm-height effect could pass into any structural feature that depends on image or hand size; direction: it
  would inflate discrimination of size-dependent features, by a small amount.

## 6. Duplicates (3.7)

- **Exact (SHA-256):** as in section 2; 16 groups are within one participant only (left = right eye, finger = finger,
  left = right palm); **no exact group spans two body sites.**
- **dHash near-duplicates (64-bit, Hamming ≤ 5; no image was near-uniform by the grey SD < 3 rule):** 31,656 pairs, of
  which 30,422 are between participants and NOT byte-identical (nail-nail 25,915; eye-eye 4,309; nail-palm 154;
  eye-nail 32; palm-palm 12) and 391 within participants (nail-nail 388; eye-eye 2; nail-palm 1).
  **These are hash candidates, not confirmed duplicates.** A 64-bit hash cannot separate small, smooth nail crops, or
  eye crops whose hash is dominated by the black-fill outline (the shared-pixel test of section 7 has a between-
  participant best correlation of about 0.90 on nails). Phase 2's confirmed figures (dihedral dHash plus thumbnail
  r ≥ 0.95: 166 POSSIBLE cross-participant pairs, none confirmed) stand. `phase8_5_near_duplicates.csv`.
- *Limitation (B11):* hash-only near-duplicate counts overstate duplication; direction: upward, magnitude unknown.

## 7. Are the repeats real repeats? (3.8)

**Pre-specified result** (`phase8_5_repeats.csv`):

| Site, pair | Pairs | Byte-identical | dHash ≤ 5 (not identical) | Same width × height (vs random other-participant pairs) | Shared-pixel test: tested / hits (participants) |
|---|---|---|---|---|---|
| Eye, left vs right | 1,417 | 1 | 8 | 1.6% (0.08%) | 1,227 / **168** (168) |
| Palm, left vs right | 1,384 | 6 | 0 | 0.0% (0.005%) | 453 / 0 |
| Nail, finger i vs j | 55,313 | 9 | 417 | 0.03% (0.01%) | 42,878 / **121** (92) |

**Declared post hoc control (S5)**, because the pre-specified test had no between-participant baseline, and eye patches
at 25%/75% of the fill-free box often straddle a black-fill edge. Same test on pairs from DIFFERENT participants, and a
fill-free variant (patches with any pixel ≤ 10 skipped); nails on a random sample of 20,000 pairs each way
(`phase8_5_posthoc_shared_pixel_controls.csv`):

| Site | Pre-specified hit rate: within / between participants | Fill-free hit rate: within / between |
|---|---|---|
| Eye | 13.7% (168/1,227) / **9.6% (118/1,227)** | **0/708 / 0/708** |
| Palm | 0.4% (2/455) / 0% (0/455) | 0.4% (2/455) / 0% (0/455) |
| Nail | 0.36% (57/15,680) / 0.006% (1/15,680) | 0.36% / 0.006% |

**Findings.**
1. **No site has true same-tissue repeat captures.** Each participant has at most one file per eye, per palm and per
   nail folder. The 16 within-participant exact groups are copies of one file filed under two sides or two fingers,
   not second captures. So Girija offers **no same-tissue noise floor** at any site, only a between-side (eye, palm)
   or between-finger (nail) floor.
2. **Eye left vs right: the pre-specified shared-pixel result is an artefact and is withdrawn as evidence** (A5/A7): it
   fires almost as often between participants (9.6%) as within (13.7%), and never once patches touching the fill are
   excluded. With fill-free patches there is no evidence that left and right crops share pixels. Same-size pairs are
   20× more common within participants than between (1.6% vs 0.08%), which says the two crops went through the same
   cropping step, not that they come from one photograph. **Separate captures or two crops of one photograph: not
   determinable** (the two conjunctivae need not overlap in a shared photo).
3. **Palm left vs right:** 2 participants' left and right palm files share pixels (0 between participants); 6 more are
   byte-identical copies. For the rest: not determinable; only 455 of 1,384 pairs could be tested (palm-centre patches
   are mostly too smooth, SD < 8).
4. **Nails: in a minority, different nail files are crops of one photograph.** Shared pixels occur 57× more often
   within than between participants (0.36% vs 0.006% of pairs) and in **92 of 1,352 participants (6.8%)** on the full
   pre-specified run. So for at least those 92 participants several "finger" images come from one hand photograph
   (overlapping crops). For the other 93%: not determinable (non-overlapping crops of one photograph share no pixels).
   The folder index 1-10 is not documented as a finger identity.
- **Consequence for D-068 element (4)** (real shifts: "within-participant repeats in Girija"): Girija cannot supply a
  same-tissue repeat-capture shift. Left-vs-right and finger-vs-finger comparisons mix anatomy with (possibly) capture,
  and for at least 6.8% of nail participants the "repeat" shares the capture entirely. This is reported as a finding
  for the Claim 3 v2 registration, not as a judgement.
- *Limitations (B11):* no EXIF exists, so capture identity is never observable directly; the test only detects
  OVERLAPPING crops (direction: under-detects shared photographs, magnitude unknown); its 0.98 / 4-grey-level
  thresholds were fixed before the run but the fill-free variant and the controls were not (A3).

## 8. Resolution gate (3.9) — the pre-specified rule of section 1 applied unchanged

| Site | Scale | n | Median tissue short side (px) | p10 | Share < 128 px | **Classification** |
|---|---|---|---|---|---|---|
| Girija eye (L+R) | native | 2,845 | 273 | 175 | 5.3% | **FEASIBLE** |
| Girija palm (L+R) | native | 2,818 | 1,061 | 823 | 0% | **FEASIBLE** |
| Girija nail bed (1-10) | native | 12,799 | 127 | 89 | 50.9% | **INFEASIBLE** (1 px below the MARGINAL bound) |
| Eyes-Defy conjunctiva (palpebral+forniceal) | native photo (primary) | 212 | 1,329 | 1,024 | 0% | **FEASIBLE** |
| Eyes-Defy conjunctiva | mask scale (secondary) | 212 | 356 | 274 | 0% | FEASIBLE |

Figure: `results/figures/phase8_5_resolution_gate.svg` (histograms, 128/256 lines, median). Eyes-Defy: 6 of 218
participants have no combined mask (the documented "forniceal not visible" cases) and are excluded.

**Limitations, adjacent (B11):**
- **Girija eye: the box overstates the tissue.** The fill-free bounding box spans the crop (median fill fraction 0.50,
  so half the box is black fill around a conjunctival strip). A post hoc thickness measure (tissue pixels / box width;
  S5) has median **130 px** (p10 99; 47% < 128), which would read **MARGINAL**. The pre-specified classification stays
  FEASIBLE as registered; the thickness figure is the better guide to how much tissue a structural feature sees.
  Direction of the limitation: the gate overstates eye feasibility.
- **Nails** sit on the INFEASIBLE/MARGINAL boundary (127 vs 128) and were also already JPEG-compressed at q75, so the
  resolution/compression arm has little headroom on two counts.
- **Eyes-Defy** native resolution assumes a structural extractor reads the native photo; the Phase 3 colour pipeline
  reads at mask scale (356 px), which is also FEASIBLE.
- Pixel counts are not physical resolution: Girija has no scale reference, and Eyes-Defy was captured through a
  magnifier (Phase 2), so pixels per millimetre differ between datasets by an unknown factor.

**RECOMMENDATION (the site choice is the PI's; OPEN entry D-078):** Claim 3 is feasible at **Girija palm** and
**Eyes-Defy conjunctiva**, and marginally at **Girija eye** (feasible by the registered box rule, marginal by tissue
thickness). **Girija nail bed is not recommended** (INFEASIBLE, pre-compressed, and with no labelled nail data the
informativeness check cannot be done there). One design consequence for the PI: the D-068 informativeness check runs
on Eyes-Defy, which has only conjunctiva. **Palm features would have no labelled informativeness check on any
included dataset** (Girija's label is excluded; Yakimov 2024 has nail and finger skin, not palm).

## 9. Dataset leads (Step 4) — 12 searches of the 15 allowed (11 web, 1 PubMed)

Queries, in order (WebSearch unless marked):
1. `fingernail images dataset hemoglobin anemia 250 images smartphone public dataset`
2. `Kaggle conjunctiva anemia dataset Bangladesh three hospitals 104 images`
3. `Collings 2015 Harvard Dataverse anemia conjunctiva pallor smartphone`
4. `"Dataset of human skin and fingernails images for non-invasive haemoglobin level assessment" Scientific Data 2024`
5. `fingernail images clinical hemoglobin 27% anemic dataset nail bed smartphone Hb < 12`
6. `kaggle anemia conjunctiva images Bangladesh hospital dataset hemoglobin`
7. `ImageHB dataset conjunctiva palm tongue nailbed paediatric hemoglobin Database 2024`
8. `dataset same person skin photographed multiple smartphones lighting conditions repeated captures colour constancy public`
9. `multi-device smartphone conjunctiva or fingernail images same subjects different phones lighting dataset hemoglobin`
10. PubMed: `10.1038/s41597-024-03895-9` (then PMC full text PMC11447208, read)
11. `"conjunctiva" anemia dataset kaggle Bangladesh Dhaka hospitals images hemoglobin csv` (extended)
12. `dataverse.harvard.edu L4MDKC conjunctiva erythema index haemoglobin Collings files`

(Not counted as searches: the PMID→PMCID conversion and PMC full-text retrieval for 10, and pages read by fetch:
ImageHB, arXiv 2512.21988 and 2604.22964, the Kaggle API record. Nature, figshare (HTTP 403) and Harvard Dataverse (empty
HTTP 202) could not be read.)

Verdicts (Part A; detail and the updated flow in protocol B.5):
- **(i) the ~250-fingernail set = Yakimov et al. 2024, *Sci Data*, doi:10.1038/s41597-024-03895-9** (figshare
  doi:10.6084/m9.figshare.c.6760179): 250 patients, venous CBC Hb in an ISO 15189 lab, Hb < 120 g/L in 69 (27.6%),
  one hand photo each from a webcam in a closed LED box, Moscow. **CANDIDATE**: criteria 1, 2, 3, 5, 6 met at record
  level; **criterion 4 (licence) NOT VERIFIED** (figshare 403). Not downloaded; needs the licence read and a B1 audit.
  It is the only located labelled dataset at a site other than conjunctiva. No same-tissue repeats (2-3 photos taken,
  best one deposited).
- **(ii) Kaggle Bangladesh = `nahiyan1402/anemiadataset`:** the release is one 4.4 KB CSV of RGB pixel percentages; no
  images; licence "Unknown"; Hb method not stated. **EXCLUDED** (criteria 2, 4, 6).
- **(iii) Collings et al. (PLoS ONE 2016; Dataverse doi:10.7910/DVN/L4MDKC):** per the paper's data statement, Hb,
  erythema index, reproducibility and clinician values: tabular, no images. **EXCLUDED** (criterion 2); file list and
  CC0 NOT VERIFIED (page unreadable).
- **New, (b) same-site repeat captures:** none found at a pallor site. The closest is the Korean Skin Condition
  Measurement set (AI Hub: 965 subjects' facial skin on DSLR, tablet and phone): no Hb (criterion 1), restricted
  access, identifiable faces. **EXCLUDED** from the benchmark; recorded as a possible label-free Claim 3 resource only
  by PI decision (A8). **ImageHB** (Panjab University / PGIMER; 4,430 paediatric subjects, conjunctiva, palm, tongue,
  nail; lab Hb): **PENDING (on request)**; no licence, no DOI, internally inconsistent page.
- *Limitation:* 11 web searches plus one PubMed lookup; Kaggle, figshare and Dataverse are poorly
  indexed or blocked to automated fetch. A dataset missed here is possible.

## 10. A3 / A7 declarations

- **A3 (post hoc, declared):** the between-participant control, the fill-free patch variant, the cluster-bootstrap
  CIs and the eye thickness measure (section S5 = `scripts/phase8_5_posthoc_controls.py`) were added after the
  pre-specified run. They change the interpretation of the eye repeats result (withdrawn) and qualify the eye gate;
  they change no pre-specified classification. `site_audit.shared_pixel_hit` gained an optional `exclude_dark`
  argument (default off = the registered test).
- **A3 (ledger):** the PI's description of the earlier Claim 3 design (label-free photometric stability) differs from
  the formal test of record on file (D-024, the label-dependent `d_slope_departure`); D-068 records both and supersedes
  D-024 as instructed.
- **A3 (script bug, fixed before any result was used):** the first audit run stopped at the near-duplicate step (64-bit
  hashes stored as floats); hashes are now kept as hex strings and the whole audit was re-run.
- **A7:** Phase 8.3 and its addendum treated the Girija archive as never characterised. The Phase 2 report (section A)
  had recorded it: `Dataset.7z`, 1,068,173,272 B (= 1018.69 MiB, the size the live record lists), SHA-256
  `1bb13480…68d2`. This does not change D-072 (the archive is gone, contents never listed), but the size match is
  evidence that our copy is the file the record listed.

## 11. Adherence (PROJECT_COMMITMENTS)

- **A1:** descriptive audit counts need no power; the shape AUROCs carry 95% CIs; nothing is claimed from an
  underpowered null.
- **A2/B11:** each result in sections 2-9 has its limitation and direction beside it.
- **A3:** declared in section 10. **A4:** no new claim written; Yakimov 2024 and ImageHB are datasets, not prior art
  for a claim. **A5:** the withdrawn eye shared-pixel result and the INFEASIBLE nail gate are reported at full weight.
  **A6:** n/a. **A7:** section 10.
- **A8:** the AI Hub skin set is recorded, not pursued. **A9:** decisions D-068 to D-073 recorded at phase start;
  findings D-074 to D-077 and OPEN D-078 at close; D-002, D-020 and D-024 superseded; D-012, D-063 and D-067 updated.
- **B1:** this phase IS the B1 audit of Girija palm and nail; no features, models or analyses were run on them.
  **B2/B3:** no repair made; `data/raw` unchanged (fingerprint and Phase 2 hashes). **B4:** outcome untouched.
  **B5:** no selection. **B6:** Girija's role stated as audit / label-free. **B7:** crop-shape class signal quantified
  (palm height 0.545). **B8:** fill measured at all sites. **B9/B10/B12:** the unanswerable repeats question ("separate
  capture or same photograph") is reported as not determinable for most pairs, not answered with a limitation.
- **C1-C3:** Claim 3 wording unchanged; the test redesign is the PI's (D-068, under C1); one paper (D-070).
