<!-- CLAUDE.md section "Datasets". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Datasets

### Dataset registry (updated 2026-12-09, Phase 8.2). Inclusion protocol: `docs/dataset_inclusion_protocol_v1.md` (exclusion log: Part B.4)

**Why the exclusion log matters:** the manuscript will claim that usable public data in this field is scarce. The
evidence for that claim is a log of every candidate evaluated, each with its specific reason. Independent corroboration:
Ramos-Soto et al. 2025 (Sci Rep 15:44142, doi:10.1038/s41598-025-32343-w; full text read via PMC12717107) state in
print that "no additional publicly available conjunctiva-sclera datasets with clinical hemoglobin ground truth
currently exist". Cite it in the limitations section.

| Dataset | Status | Key facts |
|---|---|---|
| Eyes-Defy-Anemia (IEEE DataPort, doi:10.21227/t5s2-4j73, CC BY 4.0) | **INCLUDED WITH RESTRICTIONS** (R-ED1-5) | 218 participants (217 with lab Hb), one intact 12 MP eye photo each (Samsung S6 + magnifier + own LED), 3 hand masks; India 95 / Italy 123; WHO prevalence 41.9% (India 71.6%, Italy 18.9%); ages 19-88. Local `data/raw/eyes_defy/`. **Phase 3:** all 642 masks usable after repair; Italy 1-31 is a white-background mask batch AND an anaemia-rich recruitment batch (67.7% vs 2.2% in Italy 32-123). |
| Girija, Kaur, Sekhar (IEEE DataPort, doi:10.21227/n7km-nr64) | **SCOPED (from 2026-12-09):** EXCLUDED for label-dependent analysis (Hb heap; criterion 1), INCLUDED for label-free analysis under B6 | **Licence now VERIFIED: Creative Commons Attribution, read by the PI from the live DataPort record (2026-12-09).** Evidence: PI screenshot `docs/evidence/girija_dataport_2026-12-09.png.png` (local only; PNG is git-ignored and blocked by the guard) and record snapshot in D-062 (stated: 1,485 participants, WHO Hb < 12, "automated screening predictions"; all three conflict with the disk audit; to settle in Phase 8.5, D-063). That closes the Phase 2 criterion-4 gap ("Access denied"). The deposit holds conjunctiva, both palms and up to 10 nail-bed images per participant. **Phase 8.5 audited palm and nail (B1 done):** palm 2,818 images / 1,434 participants, median 1145×1304, q95, no crop fill, 0 corrupt, 53 cross-participant exact-duplicate groups; nail 12,799 / 1,362, median 138×146, q≈75 (pre-compressed), no fill, 0 corrupt, 260 cross-participant groups; all three sites 1,320 participants; class = Hb < 12.5 at every site (D-077); no same-tissue repeats, some nail files are crops of one photograph (D-075); resolution gate palm FEASIBLE, eye FEASIBLE/marginal, nail INFEASIBLE (D-074). Defects (unchanged): 1,479 rows (not 1,485); metadata = id, Hb, class only; 71% of Hb exactly 13.0; class = Hb < 12.5 donor cut; 72 participants share byte-identical photos (25 groups with conflicting class; duplicates found in all three sites); conjunctiva = pre-cropped regions, no EXIF. Local `data/raw/girija/` untracked. |
| CP-AnemiC (Mendeley, doi:10.17632/m53vz6b7fx) | **EXCLUDED / DROPPED** (2026-12-05) | see below; still used in 2025 publications (see the CP-AnemiC section) |
| SEWA Rural (Hugging Face, gated) | **PENDING** | requested 2026-12-05; maintainers emailed 2026-12-08. Protocol: medRxiv 10.1101/2025.04.10.25325591 |
| NiADA (NRS Medical College, Cureus 2025) | **PENDING** (release not established) | 2,476 participants reported |
| Blood_Dataset / Blood_Dataset(HH) (IEEE DataPort, doi:10.21227/gxve-m143, 10.21227/v2xc-4626) | **DECLINED** (2026-12-09) | Fingertip PPG video, n = 108. Wrong modality: a temporal signal sharing no feature space with the pipeline, serving none of the three claims, and smaller than Eyes-Defy. PI caution: the same author has a third entry with NO files uploaded, so confirm file presence before relying on any entry. *2026-12-10 (D-073):* that third entry is titled "bbb"; its page reports no files uploaded. The PI's independent DataPort survey found no anaemia dataset beyond Girija, Eyes-Defy, this one and Sabir. |
| Sabir et al., Fingertip Video Dataset (IEEE Access 2024) | **DECLINED** (2026-12-09) | PPG. Hb range 4.3-12.4 g/dL against a WHO cutoff of 12.0, so prevalence is above roughly 90%: not a screening population, and calibration cannot be meaningfully assessed with almost no non-anaemic range. |
| Yakimov et al. 2024, skin and fingernails (Sci Data 11:1070, doi:10.1038/s41597-024-03895-9; figshare doi:10.6084/m9.figshare.c.6760179 / item 10.6084/m9.figshare.25867432) (= the former "250-fingernail" lead) | **INCLUDED WITH RESTRICTIONS** (Phase 8.6, D-087; licence CC0; R-Y1-5: gate INFEASIBLE, nail 48 / skin 47 px, so NOT a Claim 3 site; no sex/age; fixed capture; site differs from Eyes-Defy). *Earlier (Phase 8.5):* CANDIDATE, licence NOT VERIFIED, figshare 403 | 250 patients, one hand photo each (webcam in a closed LED box), venous CBC Hb; Hb < 120 g/L 69/250 = 27.6%; Moscow. Passes criteria 1, 2, 3, 5, 6 at record level. Not downloaded; needs licence + B1 audit. Protocol B.5 |
| Collings et al. 2016 (PLoS ONE), Harvard Dataverse doi:10.7910/DVN/L4MDKC | **EXCLUDED** (Phase 8.5; criterion 2; re-checked Phase 8.6, D-091: CC0 verified, 94 patients with PAIRED LX5/iPhone palpebral erythema index + venous Hb, no images; proposed SUPPORTING chromatic tabular evidence, PI to confirm; local `data/raw/collings/`) | tabular only per the paper's data statement (Hb, erythema index, reproducibility, clinician values); Dataverse page unreadable, CC0 not verified. Protocol B.5 |
| Kaggle nahiyan1402/anemiadataset (104 conjunctiva images, three Bangladeshi hospitals) | **EXCLUDED** (Phase 8.5; criteria 2, 4, 6) | release is one 4.4 KB CSV of RGB pixel percentages, no images; licence "Unknown"; Hb method not stated. Protocol B.5 |
| ImageHB (Panjab University / PGIMER, bdtd.github.io/ImageHB) | **PENDING (on request)** (Phase 8.5) | 4,430 paediatric subjects, 27,259 images: conjunctiva, palm, tongue, nail bed; lab Hb; no licence, no DOI, low-reliability page. Protocol B.5 |
| Korean Skin Condition Measurement (AI Hub) | **EXCLUDED** (criterion 1, no Hb) | same 965 subjects on DSLR, tablet, phone (facial skin); restricted access; label-free Claim 3 use only by PI decision. Protocol B.5 |
| Asare palm/nail; Peru multimodal; PPG-only sets; Kaggle aggregations; AnaDetect | EXCLUDED at record level | reasons in the protocol, Part A.2 |

Provenance of the 2026-12-09 entries: the Girija licence and site content, both declines and all three leads were
supplied by the PI from their own screening. This phase did not re-fetch those records; the DOIs are as the PI gave
them.

*2026-12-10 (Phase 8.6):* TWO datasets now pass for label-dependent analysis: Eyes-Defy (conjunctiva) and Yakimov
(nail/finger skin, D-087). They differ in body site, so transfer between them confounds site with dataset. Girija's
binary class is allowed for a relative informativeness check only (D-080, D-089).
**Current reality (2026-12-09, Phase 8.3; D-007):** ONE dataset is included for label-dependent analysis (Eyes-Defy),
so leave-one-dataset-out cannot yet run. Girija is SCOPED: included for label-free analysis only (B6), excluded
from every label-dependent analysis. The interim transfer experiment is India ↔ Italy inside Eyes-Defy (tiny). Phase 2
record: `docs/phase_reports/phase2_dual_dataset_audit.md`.
*Earlier (2026-12-08):* "ONE dataset is included (Eyes-Defy), so leave-one-dataset-out cannot yet run; the interim
transfer experiment is India ↔ Italy inside Eyes-Defy (tiny)."

### PENDING: SEWA Rural anaemia survey (access requested 2026-12-05; maintainers emailed 2026-12-08)

- Hugging Face: `sewa-rural-care/anemia-survey-dataset`. SEWA Rural hospital, Jhagadia, Bharuch district, rural tribal
  Gujarat, India.
- About 5,869 capture rows covering about 5,782 people, including 1,681 pregnant women and 711 with severe anaemia.
- Licence CC BY-NC 4.0 with a stricter Data Use Policy that governs.
- Gated: requires a Hugging Face account, approved access request, and read token (`HF_TOKEN` in `.env`, see
  `.env.example`).
- Stored as roughly 734 Parquet shards of about 8 participants each.
- Four image modalities per person: conjunctiva (lower eyelid), tongue, fingernails with fingers open, fingernails with
  fingers closed. Each image has an accompanying Camera2 settings record of 131 parameters.
- Also about 900 PPG JPEG frames per participant at 30 fps over about 30 seconds (roughly 650 GB in total; **excluded unless
  needed**).

Key columns known so far:

```
patient_uuid
image_conjunctiva, image_tongue, image_fingernails_open, image_fingernails_closed
camera_meta_conjunctiva, camera_meta_tongue, camera_meta_fingernails_open, camera_meta_fingernails_closed
survey_age, survey_gender, survey_pregnancy_status
survey_device_modal            (one of three Samsung phones: A14, A05, S24)
survey_light_intensity
survey_skin_tone_l, survey_skin_tone_b   (measured CIE L* and b*)
survey_nail_polish_or_henna
survey_eye / tongue / nail examination findings  (clinician pallor assessment)
survey_hemocue_venus_blood, survey_hemocue_capillary_blood
survey_data_collection_place
cbc_* (9 columns), incl. cbc_hgb_g_dl = ground-truth venous Hb from a Sysmex XN-550 analyser
hemoglobin_category            (normal / mild / moderate / severe, ADULT cutoffs only)
ppg_frame_count, ppg_frame_metadata
```

Known data quality issues to handle:

- 5,869 rows cover 5,782 people. Repeat field captures carry `_INDOOR_n` or `_OUTDOOR_n` suffixes; 29 people appear 3 or 4
  times. **Group by the ID before the suffix.** These repeats are valuable: they give within-person lighting shift.
- 516 rows (429 people) have no `survey_data_collection_place`; these are the field-representative group and their repeat
  captures include only the conjunctiva photo.
- 7 rows unusable: 4 lack lab Hb, 2 lack survey data, 1 has survey columns shifted by one position.
- Numeric columns are stored as strings in most shards and as numbers in 2 shards. Parse with `pd.to_numeric`.
- `hemoglobin_category` uses adult cutoffs only. Applying correct WHO cutoffs relabels 1,834 rows, 1,681 of them pregnant
  women, and trimester is not recorded. Anaemia labels for children must be recomputed from `cbc_hgb_g_dl` using WHO
  age-specific cutoffs.
- Reported capillary HemoCue MAE against lab Hb is about 0.52 g/dL.
- The dataset is large and will be processed **shard by shard, never loaded whole**, because available RAM varies by machine.

### DROPPED 2026-12-05: CP-AnemiC (Ghana; Mendeley DOI 10.17632/m53vz6b7fx)

**Not part of this project.** It was dropped after the Phase 1 audit, for three reasons:
1. **Withdrawn by its depositors.** Both Mendeley versions are marked "removed, requested by author" (the API returns
   451 "in moderation"). No reason is given, so consent or ethics grounds cannot be ruled out for photographs of
   children.
2. **The image-to-Hb link is broken.** There are only 485 distinct images for 710 IDs. 303 files are byte-identical in
   91 groups and 13 more are pixel-identical, and the IDs sharing an image disagree on Hb, age, sex or hospital. That
   makes 316 or more IDs unreliable. Deduplicating would drop prevalence from 59.7% to 43.0%, which is a biased remnant.
3. **The format is unusable.** The images are background-removed conjunctival crops (median 228x88 px) whose mask
   outline is the source authors' segmentation artefact. They carry no EXIF and no ICC profile, so there is no device,
   capture or exposure proxy and the structural features are not measurable.

Provenance: obtained during the author's earlier HemoSight project from Mendeley Data while the record was live
(under the licence shown at that time; exact download date not recorded); copied into `data/raw/` on 2026-12-05 at
17:37; both versions later withdrawn by the depositors ("Requested by author"). An independent third-party duplicate
audit (of v1, obtained on or before 2026-05-28; it publishes per-file SHA-256 digests and withholds per-child metadata) has
been **verified by the author** to exist and to agree, so the integrity finding is not novel to this project.

The raw files stay on disk, **untracked**, at `data/raw/CP-AnemiC dataset/` (`config.CP_ANEMIC_RAW`) only as the
evidence base for this decision. They **must not be redistributed, must not be used for modelling, and must not be cited
as a data source in any publication from this project.** Full record: `docs/phase_reports/phase1_cp_anemic_closeout.md`
(audit detail: `phase1_report.md`). Lesson carried forward: the dataset's HOSPITAL column made site grouping directly
possible, so it failed on integrity and format, not on design. Audit before modelling, always.

**Still being published on (recorded 2026-12-09, Phase 8.2; a Claim 2 contribution that needs no new data).** The
dataset has been withdrawn (the Mendeley v2 page, fetched 2026-12-09, reads "Version 2 of the dataset has been removed",
reason "Requested by author"). Its contamination is documented: 303 of 710 files are byte-identical, and deduplication
moves prevalence from 59.7% to 43.0%. Papers still use it as a public benchmark:
- Cruz Romero SA, Lugo Beauchamp WE. Performance analysis of post-training quantization for CNN-based conjunctival
  pallor anemia detection. arXiv:2507.15151 (2025; accepted at ISICN 2025). The abstract says it uses "the CP-AnemiC
  dataset, which includes 710 images", with augmentation and cross-validation.
- Fuentes-Beingolea JH, et al. Illumination-robust conjunctival image preprocessing for accurate segmentation and
  anemia detection using deep learning. *iJOE* 2025;21(07):106-124. doi:10.3991/ijoe.v21i07.54439. Tested "on the
  CP-AnemiC (Ghana) and Eyes-defy-anemia (India) datasets".
Neither abstract mentions duplicates or withdrawal; only the abstract and landing pages were read. **Limit (A2):** both
papers are from 2025 and the withdrawal date is not recorded, so "used AFTER withdrawal" is NOT shown. What is shown is
continued use as a benchmark without any integrity caveat. Before the manuscript says "after withdrawal", date the
withdrawal and search for 2026 uses.

### The former "tier-2 fallback" (Girija et al., IEEE DataPort): audited and EXCLUDED 2026-12-08

See the registry above and the protocol Part B. It must not be used for modelling and must not be cited as a data
source unless re-screened (conditions in protocol B.2). Its splits, if ever used, must merge cross-participant duplicate
groups into one split unit.
**Superseded in part 2026-12-09 (Phase 8.2; protocol B.4):** the status is now SCOPED. Girija stays EXCLUDED for any
label-dependent analysis (the Hb heap; criterion 1 not repairable under B4). It is INCLUDED for label-free analysis
under B6, for example within-image feature stability and structural-feature invariance for Claim 3. The licence is
verified as CC BY, which closes criterion 4. Where Girija is used, it is cited as a data source, with its role stated
as label-free.
