# PallorShift dataset inclusion protocol, version 1

**Date written and committed:** 2026-12-08.
**Author:** Demian Sharwin Xaxa.
**Status:** pre-registration. **This protocol was written and committed on 8 December 2026, BEFORE the Phase 2
audit of the Eyes-Defy-Anemia and Girija et al. datasets was run.** At the time of writing, no file inside
`data/raw/eyes_defy/` or `data/raw/girija/` had been opened, listed or hashed by the project. The criteria below are
therefore not shaped by what that audit finds. The screening outcome is recorded in a separate section (Part B), added
after the audit; the criteria text in Part A is not to be edited after this commit.

**Context.** PallorShift was redesigned on 2026-12-08 as a multi-dataset transportability benchmark for image-based
anaemia screening, with calibration as the primary endpoint: train on one dataset, test on another, across every
dataset that meets the criteria below. Leave-one-dataset-out uses the Phase 5 leave-one-stratum-out harness with the
dataset identifier as the stratum column.

---

## Part A. Criteria (fixed; do not edit after the 2026-12-08 commit)

### A.1 Inclusion criteria (verbatim)

1. Per-participant haemoglobin measured FROM BLOOD, by a laboratory haematology analyser or a point-of-care device
   applied to a blood sample. A haemoglobin value produced by another non-invasive estimator does not qualify.
2. At least one image of a recognised pallor assessment site (conjunctiva, palm, nail bed, tongue, lip mucosa, sclera).
3. Participant-level identifiers present, so splits can be grouped by participant and image-level leakage avoided.
4. A live, citable repository record with a licence permitting non-commercial academic research.
5. At least 100 participants, the minimum at which a calibration curve can be fitted at all.
6. A documented acquisition procedure.

A dataset must meet all six to be INCLUDED. A dataset that meets all six but has a defect limiting some uses (for
example, a body site absent, or a variable that must never be a model input) is INCLUDED WITH RESTRICTIONS, and the
restrictions are named. Every dataset that passes screening also receives a Phase 1-style integrity audit (provenance,
inventory, image reality, duplicates including cross-participant duplicates, label audit) before any use; an integrity
failure found there excludes it under the criterion it breaks.

### A.2 Exclusion log as it stands on 2026-12-08 (before the Phase 2 audit)

| Dataset | Decision | Criteria failed | Reason |
|---|---|---|---|
| CP-AnemiC (Mendeley, DOI 10.17632/m53vz6b7fx) | EXCLUDED | 3, 4 | Record withdrawn by its depositors, both versions, reason given only as "requested by author". 303 of 710 files are exact byte-for-byte duplicates across 91 groups with conflicting participant metadata, including across different hospitals. Images are background-removed crops averaging 73% transparent. Full record: `docs/phase_reports/phase1_cp_anemic_closeout.md`. |
| Asare et al. palpable-palm and fingernail datasets (Mendeley, same group as CP-AnemiC) | EXCLUDED pending verification | 3, 4 (presumed) | Same provenance concerns as CP-AnemiC. Not downloaded. Would need the full integrity audit before reconsideration. |
| Peru multimodal dataset (909 fingertip videos, palm videos, nail photographs; Universidad Nacional de San Martin) | EXCLUDED | 1 | Haemoglobin ground truth is a Masimo Rad-67 device, itself a non-invasive estimator. |
| PPG-only datasets: Abuzairi et al. (68 subjects); the triple-wavelength Indonesian dataset | EXCLUDED | 2 (both); 5 (Abuzairi) | No pallor-site images. The Abuzairi set also has fewer than 100 participants. |
| Unsourced Kaggle aggregations assembled from web image searches | EXCLUDED | 1, 3, 6 | No blood-measured per-participant Hb, no participant identifiers, no acquisition procedure. |
| AnaDetect (Data in Brief; tabular haematological parameters, Bangladesh) | EXCLUDED from the main benchmark | 2 | No images. Flagged as a possible SECONDARY analysis: MCV and MCH permit a microcytic-versus-normocytic distinction relevant to Claim 2's concept-shift (aetiology mix) component. |

### A.3 Pending, not yet screened (2026-12-08)

| Dataset | Status |
|---|---|
| SEWA Rural anaemia survey (Hugging Face `sewa-rural-care/anemia-survey-dataset`, gated) | Access requested 5 December 2026; still under review. A direct email was sent to the maintainers on 8 December 2026. Pursued in parallel; the project no longer depends on it. |
| NiADA / NRS Medical College, Kolkata (Cureus 2025) | 2,476 participants aged 2-90, venous blood drawn immediately after image capture, Hb on an automated analyser. Whether the dataset was publicly released is not yet established. To be screened. |

### A.4 Awaiting audit on 2026-12-08 (downloaded by the author from IEEE DataPort on 8 December 2026)

| Dataset | Record |
|---|---|
| Eyes-Defy-Anemia | ieee-dataport.org/documents/eyes-defy-anemia |
| Girija, Kaur and Sekhar, multimodal anaemia dataset | IEEE DataPort, DOI 10.21227/n7km-nr64 (published 19 August 2026) |

These are screened against Part A in the Phase 2 audit. Their outcome is recorded in Part B only.

### A.5 PRISMA-style flow (state on 2026-12-08, before the audit)

```
Datasets identified (literature, repositories, the project's earlier work)          n = 12
  CP-AnemiC; Asare palm; Asare fingernail; Peru multimodal; Abuzairi PPG;
  Indonesian triple-wavelength PPG; Kaggle aggregations (counted as one);
  AnaDetect; SEWA Rural; NiADA; Eyes-Defy-Anemia; Girija et al.
        |
        +--> Not yet screened (access pending / release unknown)                    n = 2
        |      SEWA Rural (gated, access pending); NiADA (release not established)
        |
Records screened against criteria 1-6                                                n = 10
        |
        +--> Excluded with reasons                                                   n = 8
        |      criterion 1: Peru (Rad-67), Kaggle aggregations
        |      criterion 2: Abuzairi, Indonesian PPG, AnaDetect (secondary only)
        |      criterion 3/4: CP-AnemiC; Asare palm; Asare fingernail (pending verification)
        |      criterion 5: Abuzairi (also)
        |      criterion 6: Kaggle aggregations (also)
        |
Passed record-level screening; full integrity audit required                         n = 2
  Eyes-Defy-Anemia; Girija et al.   --> outcome in Part B
```

---

## Part B. Screening outcome (added after the Phase 2 audit, 2026-12-08)

Part A above is unchanged from commit `7a00aeb` (2026-12-08 22:20 local). The audit (`scripts/phase2_dual_dataset_audit.py`)
ran after that commit; its first file access is at 22:26 the same evening (manifest timestamps). Full evidence:
`docs/phase_reports/phase2_dual_dataset_audit.md`.

### B.1 Eyes-Defy-Anemia: INCLUDED WITH RESTRICTIONS

| Criterion | Result | Evidence |
|---|---|---|
| 1. Blood Hb, per participant | MET | Laboratory Hb in the xlsx files ("measured in the laboratory"). The analyser is not named in the record (restriction R-ED1). 217 of 218 participants have a value. |
| 2. Pallor-site image | MET | One intact eye photograph per participant (conjunctiva, sclera, iris visible). |
| 3. Participant identifiers | MET | One folder per participant, matching the `Number` field. No cross-participant exact duplicates; no confirmed near-duplicates. |
| 4. Live, citable record, non-commercial research licence | MET | IEEE DataPort, DOI 10.21227/t5s2-4j73, live (checked 2026-12-08), Creative Commons Attribution (CC BY 4.0). Download requires an IEEE DataPort subscription. |
| 5. ≥ 100 participants | MET | 218 (217 with Hb). |
| 6. Documented acquisition | MET | Samsung Galaxy S6 with a magnifying attachment that standardises lighting (white LED) and excludes ambient light; fixed distance; described in the linked papers. |

Restrictions:
- **R-ED1** Hb analyser not named. Treated as a laboratory venous value, as the depositors state; recorded as an
  instrument unknown for Claim 2.
- **R-ED2** One participant (Italy) has no Hb. Excluded from every label-dependent analysis, kept in the inventory.
- **R-ED3** The magnifier/LED acquisition is non-standard. It removes the lighting and ambient-light variation that
  Claim 3 is about, so Eyes-Defy is a *controlled-capture* dataset. Any transfer from or to it confounds capture
  hardware with everything else.
- **R-ED4** Size. 217 labelled participants (India 95, Italy 122). This is far below the Claim 3 power rule (Task 5), so
  Eyes-Defy cannot be a Claim 3 held-out set. Claim 1 is powered only for large effects.
- **R-ED5** Masks: 30 of 218 participants have at least one mask that does not align with the photo pixel-for-pixel
  (correlation < 0.9). Masks are a convenience; structural features must not depend on them without re-checking
  alignment.
  *Correction (2026-12-09, Phase 8.3; CLAUDE.md D-022):* this flag was withdrawn in Phase 3. The 30 "misaligned" masks
  were an edge-blending artefact of the Italy 1-31 white-background batch in the check itself; eroded r >= 0.985
  everywhere, 0 masks excluded (`docs/repair_log.md`). The text above is kept as written.

### B.2 Girija, Kaur and Sekhar (IEEE DataPort, DOI 10.21227/n7km-nr64): EXCLUDED

| Criterion | Result | Evidence |
|---|---|---|
| 1. Blood Hb, per participant | **NOT MET (as verified)** | 1,050 of 1,479 participants (71%; 83% of the "Non-Anemia" class) have Hb of exactly 13.0 g/dL, and 82.8% of all values are whole numbers. Lab analysers report to 0.1 g/dL. The supplied class is a 12.5 g/dL donor-eligibility cut (max "Anemia" 12.4, min "Non-Anemia" 12.5), not a WHO anaemia definition. These features are what a donor-screening pass/fail result written as a placeholder value would look like, not per-participant measured haemoglobin. The instrument is not stated in the files. |
| 2. Pallor-site image | MET | Conjunctiva, palm, nail-bed images. |
| 3. Participant identifiers | **NOT MET (integrity)** | IDs are present, but 355 groups of byte-identical, non-degenerate photographs are shared across 72 different participant IDs, in all three body sites (conjunctiva 50 groups). 41 groups conflict on Hb and 25 on the supplied class. The image-to-participant link is broken for those participants, as it was for CP-AnemiC. 19 conjunctiva files are zero bytes. |
| 4. Live, citable record, licence | **NOT VERIFIED** | The DOI resolves to "Dataset: Non-invasive anemia screening using conjunctiva, palm and nail bed images". The landing page returned HTTP 403 to an automated fetch and "Access denied" in a normal browser (2026-12-08); the licence could not be read. |
| 5. ≥ 100 participants | MET | 1,479 rows in `Patient_Info.csv` (not the 1,485 stated). |
| 6. Documented acquisition | NOT MET in the files | No device, lighting or operator information in the files; no EXIF in any of the 18,462 decodable images. The description supplied with the download request is the only account. |

**Decision: EXCLUDED** under criteria 1 and 3 (and 4 unverified). Same rule that excluded CP-AnemiC. The data stay
on disk, untracked, as audit evidence; no modelling.

**Re-screening conditions** (all three needed): (a) the record is publicly viewable and its licence permits
non-commercial research and publication; (b) the depositors state how Hb was measured and explain the 13.0 g/dL heap;
(c) the cross-participant duplicates are explained or corrected. If re-screened, every participant in a duplicate
group must be dropped or the groups merged into one split unit, and the "Anemia"/"Non-Anemia" folders must never be
used as labels (the naming differs by class: `*_crop` vs `*_conjunctiva`).

### B.3 Updated PRISMA-style flow (2026-12-08, after the audit)

```
Datasets identified                                                                   n = 12
        |
        +--> Not yet screened (SEWA Rural: access pending; NiADA: release unknown)      n = 2
        |
Records screened against criteria 1-6                                                  n = 10
        |
        +--> Excluded at record level (Part A.2)                                         n = 8
        |
Full integrity audit (Phase 2)                                                         n = 2
        |
        +--> Excluded after audit: Girija et al. (criteria 1, 3; 4 unverified)            n = 1
        |
INCLUDED                                                                                n = 1
  Eyes-Defy-Anemia (with restrictions R-ED1 to R-ED5)
```

**Consequence:** with one included dataset, leave-one-DATASET-out cannot run yet. See `docs/analysis_plan_v2.md`.

### B.4 Registry update and exclusion log (added 2026-12-09, Phase 8.2; Part A unchanged)

**Why this log exists.** The manuscript will claim that usable public data for image-based anaemia screening is scarce.
This log is the evidence: every candidate evaluated, each with an identifier, its contents, a verdict and a specific
reason. Independent corroboration: Ramos-Soto et al., *Sci Rep* 2025;15:44142 (doi:10.1038/s41598-025-32343-w) state
that "no additional publicly available conjunctiva-sclera datasets with clinical hemoglobin ground truth currently
exist".

**Girija, Kaur and Sekhar (doi:10.21227/n7km-nr64): status changed from EXCLUDED to SCOPED.**
- Criterion 4 is now MET. The PI read the live DataPort record on 2026-12-09: Creative Commons Attribution. That
  closes the Phase 2 "Access denied" gap.
- Criterion 1 is still NOT MET, and that cannot be repaired (B2, B4): the Hb heap and the donor-cut class. So Girija is
  EXCLUDED from every label-dependent analysis.
- Under B6 it is INCLUDED for label-free analysis (feature stability, structural invariance), with the role stated
  each time.
- Criterion 3 integrity: cross-participant duplicate groups are merged or dropped for any use.
- Content: conjunctiva, both palms and up to 10 nail-bed images per participant. **Only the conjunctiva images have
  been audited;** palm and nail images need the Phase 2 audit (B1) before use (Phase 8.5).

| Dataset | Identifier | Contains | Verdict | Specific reason |
|---|---|---|---|---|
| Eyes-Defy-Anemia | doi:10.21227/t5s2-4j73 | 218 eye photos (217 with lab Hb), India 95 / Italy 123, 3 hand masks | INCLUDED WITH RESTRICTIONS | B.1 (R-ED1-5) |
| Girija, Kaur, Sekhar | doi:10.21227/n7km-nr64 | 1,479 participants; conjunctiva, both palms, up to 10 nail beds; Hb + class | SCOPED: label-free only (B6) | Hb heap (71% exactly 13.0) and donor-cut class fail criterion 1; licence CC BY verified |
| CP-AnemiC | doi:10.17632/m53vz6b7fx | 710 IDs, conjunctival crops, Ghana | EXCLUDED | withdrawn; 303 byte-identical files with conflicting metadata (A.2) |
| Blood_Dataset / Blood_Dataset(HH) | doi:10.21227/gxve-m143; doi:10.21227/v2xc-4626 | fingertip PPG video, n = 108 | DECLINED | wrong modality (temporal signal, no shared feature space); serves none of the three claims; smaller than Eyes-Defy. The same author has a third entry with no files uploaded: confirm file presence before any reliance |
| Sabir et al., Fingertip Video Dataset | IEEE Access 2024 | fingertip PPG video | DECLINED | Hb range 4.3-12.4 g/dL vs WHO cutoff 12.0 puts prevalence above ~90%: not a screening population; calibration not meaningfully assessable |
| 250-fingernail-image set | (identifier to be recorded) | 250 fingernail images, clinical Hb, ~27% anaemic | LEAD, UNVERIFIED | screen in Phase 8.5 |
| Collings 2015 | Harvard Dataverse, CC0 | possibly tabular colour measurements, not images | LEAD, UNVERIFIED | screen in Phase 8.5 (criterion 2 at risk) |
| Bangladesh conjunctiva set | Kaggle | 104 conjunctiva images, three hospitals | LEAD, UNVERIFIED | release may be CSV only; screen in Phase 8.5 (criterion 5 at risk: < 100 participants if 1 image each is not confirmed) |
| SEWA Rural | Hugging Face (gated); protocol medRxiv 10.1101/2025.04.10.25325591 | ~5,782 people, 4 sites, 3 phones, paired Hb instruments | PENDING | access requested 2026-12-05 |
| NiADA | Cureus 2025 | 2,476 participants reported | PENDING | release not established |
| Asare palm/nail; Peru multimodal; Abuzairi and Indonesian PPG; Kaggle aggregations; AnaDetect | see A.2 | | EXCLUDED at record level | A.2 |

Provenance: the Girija licence and site content, both DECLINED entries and the three leads were supplied by the PI from
their own screening on 2026-12-09. Phase 8.2 did not re-fetch them, and the DOIs are recorded as given.

**PRISMA-style flow (2026-12-09)**

```
Datasets identified                                                                   n = 17
  (12 of 2026-12-08 + Blood_Dataset(HH) [counted as one] + Sabir + 3 leads)
        |
        +--> Not yet screened: SEWA (access pending), NiADA (release unknown),
        |    3 leads (Phase 8.5)                                                         n = 5
        |
Records screened                                                                        n = 12
        |
        +--> Excluded/declined at record level (A.2 + Blood_Dataset(HH), Sabir)          n = 10
        |
Full integrity audit                                                                    n = 2
        |
        +--> INCLUDED WITH RESTRICTIONS: Eyes-Defy                                       n = 1
        +--> SCOPED (label-free only, B6): Girija                                        n = 1
```

### B.5 Phase 8.5 screening of the leads and new candidates (added 2026-12-10; Part A unchanged)

Searches (12 of a 15-search budget: 11 web, 1 PubMed; full query list in `docs/phase_reports/phase8_5_girija_site_audit.md` section 7).
Record pages were read on 2026-12-10 where they loaded; "not verified" means the live record could not be read.

| Dataset | Identifier | Contains | Part A result | Verdict |
|---|---|---|---|---|
| **Yakimov et al. 2024, skin and fingernails** (= the "250-fingernail" lead) | Sci Data 2024, doi:10.1038/s41597-024-03895-9 (full text read via PMC11447208); data figshare doi:10.6084/m9.figshare.c.6760179 | 250 patients (128 M / 122 F, age 18-95), ONE hand photo each (best of 2-3 kept; repeats not deposited), Logitech C615 webcam in a closed box, white LED ~7300 K, fixed exposure/WB; nail and skin bounding boxes in `metadata.csv`; Moscow (City Clinical Hospital No. 67) | 1 MET (venous CBC, ISO 15189 lab, 10-15 min after imaging); 2 MET (nail bed); 3 MET (PATIENT_ID); 4 **NOT VERIFIED** (figshare returned HTTP 403; licence not read; consent to open publication stated); 5 MET (250); 6 MET | **CANDIDATE: passes record-level screening on 1, 2, 3, 5, 6; licence unverified.** Hb < 120 g/L in 69/250 = 27.6% (sex-agnostic; matches the lead's "~27%"). Not downloaded. Needs the licence read and a full integrity audit (B1) before any use. No same-tissue repeats. Fixed capture: like Eyes-Defy, lighting shift is engineered out |
| Collings et al. (PLoS ONE 2016;11:e0153286) | Harvard Dataverse doi:10.7910/DVN/L4MDKC | per the paper's data statement: "haemoglobin results, erythema index values, reproducibility data, and clinician consistency values" | 2 NOT MET (no images deposited, per the paper; the Dataverse page returned an empty HTTP 202, so the file list and CC0 licence are NOT VERIFIED) | **EXCLUDED** (criterion 2). Its "reproducibility data" are repeat-image erythema-index values (tabular), not images |
| Kaggle "Eye Images Dataset (Anemia Prediction)" (= the Bangladesh lead) | kaggle.com/datasets/nahiyan1402/anemiadataset (Kaggle API metadata read) | "104 eye conjunctiva images ... from three Medical College Hospital in Bangladesh"; the release is ONE CSV of red/green/blue pixel percentages (4,445 bytes, no image files) | 1 NOT VERIFIED (Hb method not stated); 2 NOT MET (no images released); 4 NOT MET (licence "Unknown"); 6 NOT MET | **EXCLUDED** (criteria 2, 4, 6) |
| ImageHB (Panjab University / PGIMER Chandigarh) | bdtd.github.io/ImageHB (no DOI, no paper citation on the page) | "27,259 labelled clinical images of conjunctiva, palm, tongue, and nailbed regions collected from 4,430 paediatric subjects"; lab Hb listed; masks for a subset | 1 NOT VERIFIED (analyser not stated); 3 not verifiable; 4 NOT MET as published (no licence; full data apparently on request; only a sample folder linked); 6 NOT MET (no device/lighting stated) | **PENDING (access by request)**. Page internally inconsistent (7 samples/patient vs 27,259/4,430 ≈ 6.2) and carries an unrelated heading: low-reliability source. Large and multi-site, so worth a PI request |
| Korean Skin Condition Measurement dataset (AI Hub; used in arXiv 2512.21988) | aihub.or.kr (not read directly) | 965 Korean subjects, facial skin captured by DSLR, tablet and smartphone (13,936 images): SAME subjects on three devices | 1 NOT MET (no Hb) | **EXCLUDED from the benchmark** (criterion 1). Step 4b candidate for a label-free same-site multi-device check only, but restricted access (registration and data-use agreement) and identifiable facial images; not pursued without a PI decision (A8) |

No dataset was found in which the same conjunctiva, palm or nail bed of the same person is photographed repeatedly
across phones, lighting or distance AND released as images. SEWA (PENDING) remains the only known source of
within-person repeat captures at a pallor site.

PRISMA-style flow update (2026-12-10): identified n = 19 (17 of 2026-12-09 + ImageHB + the AI Hub skin set; the three
leads are now identified records: Yakimov 2024, Collings 2016, Kaggle nahiyan1402). Of the three leads, one CANDIDATE
(Yakimov, licence unverified), two EXCLUDED (Collings: 2; Kaggle: 2, 4, 6). New: ImageHB PENDING (on request); AI Hub
skin EXCLUDED (1). The PI's independent IEEE DataPort survey (2026-12-10) found no anaemia dataset beyond the four in
this log (Girija, Eyes-Defy, Blood_Dataset(HH), Sabir): corroborates scarcity (D-073).

### B.6 Phase 8.6 audit and re-check (added 2026-12-10; Part A unchanged)

Detail: `docs/phase_reports/phase8_6_inputs_for_claim3.md` §2 (Yakimov), §5 (Collings).

| Dataset | Identifier | Part A result | Verdict |
|---|---|---|---|
| **Yakimov et al. 2024** | Sci Data 11:1070, doi:10.1038/s41597-024-03895-9; figshare item doi:10.6084/m9.figshare.25867432 (collection c.6760179) | 1-6 all MET; licence **CC0** (figshare page, PI screenshot 2026-12-10). Integrity audit (B1): 250 unique IDs, one orphan image excluded, 0 byte duplicates, 0 corrupt, no repeat captures, no EXIF, files are PNG despite `.jpg` names | **INCLUDED WITH RESTRICTIONS** (CANDIDATE → INCLUDED). R-Y1: resolution gate INFEASIBLE for nail (median 48 px) and skin (47 px) boxes, so no structural family or downsampling arm (not a Claim 3 site); R-Y2: no sex or age, so no WHO sex-specific label; R-Y3: one fixed capture system; R-Y4: body site differs from Eyes-Defy, so transfer between them confounds site with dataset; R-Y5: orphan image excluded |
| Collings et al. 2016 | Harvard Dataverse doi:10.7910/DVN/L4MDKC | 2 NOT MET (re-checked: two xlsx files, no images); licence **CC0 1.0** now verified (Dataverse API) | **EXCLUDED (unchanged).** Holds paired per-patient palpebral erythema index from a Panasonic DMC-LX5 and an iPhone 5S (n = 94) with venous Hb, and a 3-volunteer × 3-lighting repeat sheet. Proposed for the PI as supporting published tabular evidence (chromatic only) for Claim 3's real-shift arm |

PRISMA-style flow update (2026-12-10): identified n = 19 (unchanged). Full integrity audit n = 3 (Eyes-Defy, Girija,
Yakimov). INCLUDED WITH RESTRICTIONS n = 2 (Eyes-Defy, Yakimov). SCOPED n = 1 (Girija). Requested and awaiting
reply: ImageHB, and Hong et al. 2025 multi-device data (not a public release; CLAUDE.md D-083).
