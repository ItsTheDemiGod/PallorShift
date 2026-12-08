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

## Part B. Screening outcome (added after the Phase 2 audit)

(To be completed after the audit. Part A above is not edited.)
