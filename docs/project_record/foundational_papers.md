<!-- CLAUDE.md section "Foundational papers: the eleven". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Foundational papers: the eleven (catalogue added 2026-12-09, Phase 8.2)

The PI built the project on these eleven papers, uploaded at its start. Local copies are at
`<user Downloads>/Anemia Super 11/` (outside the repo; never commit them), plus annotated duplicates of ten in its
`Anemia/` subfolder. Every citation below was read from the PDF's own first pages (journal line and DOI), not from the
web. The file names carry online-first years; where the issue year differs, the issue year is given.
**This catalogue protects against fabricated citations.** A paper that is neither here nor verified in
`docs/prior_art_v1.md` / `docs/prior_art_v2_decomposition.md` / `docs/source_verification_v1.md` is not cited.

| # | Citation (verified from local PDF) | Role in this project |
|---|---|---|
| 1 | Kato S, Chagi K, Takagi Y, Hidaka M, Inoue S, Sekiguchi M, Adachi N, Sato K, Kawai H, Kato M. Machine/deep learning-assisted hemoglobin level prediction using palpebral conjunctival images. *Br J Haematol.* 2024;205:1590-1598. doi:10.1111/bjh.19621 | conjunctival image model (screening literature) |
| 2 | Xu L, Chen Y, Lu S, Zhong K, Li Y, Yi B. A self-supervised causal feature reinforcement learning method for non-invasive hemoglobin prediction. *IET Image Process.* 2024;18:22-33 (accepted 2023). doi:10.1049/ipr2.12930 | Hb-from-image model (screening literature) |
| 3 | Riazi Esfahani P, Nguyen TB, Reddy A, Yong A, Ward J, Tak N, Farasat V, Rezaei K, Gill E, Sridhar J. Advancing anemia detection with deep neural networks: a comparative analysis of training strategies using conjunctival images (correspondence). *Am J Hematol.* 2026;101:361-364 (accepted Nov 2025). doi:10.1002/ajh.70143 | full-eye vs inner-eyelid training (screening literature) |
| 4 | Asare JW, Appiahene P, Donkoh ET, Dimauro G. Iron deficiency anemia detection using machine learning models: a comparative study of fingernails, palm and conjunctiva of the eye images. *Eng Rep.* 2023;5:e12667. doi:10.1002/eng2.12667 | three body sites (the CP-AnemiC / Asare palm-nail group) |
| 5 | Garcia-Casal MN, Dary O, Jefferds ME, Pasricha S-R. Diagnosing anemia: challenges selecting methods, addressing underlying causes, and implementing actions at the public health level. *Ann NY Acad Sci.* 2023;1524:37-50. doi:10.1111/nyas.14996 | Claim 2: WHO cutoff history, HemoCue error, survey gaps |
| 6 | Brehm R, South A, George EC. Use of point-of-care haemoglobin tests to diagnose childhood anaemia in low- and middle-income countries: a systematic review. *Trop Med Int Health.* 2024;29:73-87 (online 2023). doi:10.1111/tmi.13957 | Claim 2: point-of-care label instruments |
| 7 | Locks LM, Bhaise S, Dhurde V, Gugel A, Lauer J, Shah M, Goghari A, Hibberd PL, Patel A. The prevalence of anemia during pregnancy and its correlates vary by trimester and hemoglobin assessment method in Eastern Maharashtra, India. *Matern Child Nutr.* 2024;20:e13684. doi:10.1111/mcn.13684 | Claim 2: capillary vs venous prevalence swing |
| 8 | Vinkenoog M, van Leeuwen M, Janssen MP. Explainable haemoglobin deferral predictions using machine learning models: interpretation and consequences for the blood supply. *Vox Sang.* 2022;117:1262-1270. doi:10.1111/vox.13350 | Hb prediction outside imaging (deferral) |
| 9 | Vinkenoog M, Toivonen J, Brits T, de Clippel D, Compernolle V, Karki S, Welvaert M, Meulenbeld A, van den Hurk K, van Rosmalen J, Lesaffre E, Arvas M, Janssen M. An international comparison of haemoglobin deferral prediction models for blood banking. *Vox Sang.* 2023;118:430-439. doi:10.1111/vox.13426 | cross-country transport of Hb models |
| 10 | Meulenbeld A, Toivonen J, Vinkenoog M, Brits T, Swanevelder R, de Clippel D, Compernolle V, Karki S, Welvaert M, van den Hurk K, van Rosmalen J, Lesaffre E, Janssen M, Arvas M. Predicting haemoglobin deferral using machine learning models: can we use the same prediction model across countries? *Vox Sang.* 2024;119:758-763. doi:10.1111/vox.13643 | cross-country transport (short report) |
| 11 | Ghahroudi MH, Mohammadzadeh N, Ghadiri Bidhendi H. Applications of machine learning in noninvasive anemia diagnosis: a systematic review based on Cross-Industry Standard Process for Data Mining. *Health Sci Rep.* 2026;9:e73219. doi:10.1002/hsr2.73219 | field review: calibration unused, analysis-domain bias |

**Additional paper (added 2026-12-09, Phase 8.3 addendum; D-064, D-066).** Out of domain (chest X-ray, not
photo-based): not part of the 26-study photo-based audit.

| # | Citation (verified from local PDF) | Role in this project |
|---|---|---|
| 12 | Liao H-C, Tsai D-J, Chang S-Y, Lin C, Lin S-H, Fang W-H. Chest-X-ray based deep feature-driven framework for anemia detection insights from a large hospital cohort. *BioData Min.* 2026;19:74. doi:10.1186/s13040-026-00588-4 (licence CC BY-NC-ND 4.0, p1) | supporting evidence for Claim 1 (calibration shown only after recalibration on the evaluation cohorts; prevalence-conditional net benefit; PPV collapse at stable AUROC); Hb ≤ 10 g/dL cutoff (Claim 2 definition axis) |

All eleven verified from the local PDF (11/11). Content claims checked against the PDFs this phase: Garcia-Casal (1968
expert group, five studies, predominantly Caucasian, p2; venous HemoCue CI width < 3 g/L, capillary >= 12 g/L, device
bias up to 4 g/L, p6; survey gap median 16 pp, range 1-31, BRINDA vs DHS, p7), Locks (n = 200; 51.1% vs 37.5%, p1, p2,
p5), Ghahroudi (above). **Desai et al. 2026 is NOT among the eleven** (searched by text in all eleven and in Liao: zero
hits).

**A7 correction (Garcia-Casal).** Phase 6 (`prior_art_v1.md` U4) and Phase 7.1 (`source_verification_v1.md`, v1-U4)
marked Garcia-Casal 2023 UNVERIFIED, because PubMed and Crossref searches did not find it. The paper had been on the
PI's disk all along as one of the eleven. Both phases searched the web and never checked the local foundational PDFs,
and that was the error. Garcia-Casal is now VERIFIED from the local PDF, and so are the U5 HemoCue and survey figures,
which come from the same paper. Rule from now on: **check the local catalogue before the web.**

**Other local PDFs (not among the eleven), recorded so they are not mistaken for sources:** Liao 2026 (now paper 12
above, out of domain);
Haggenmüller et al. 2023 *Commun Med* (doi:10.1038/s43856-023-00267-z; Sanguina fingernail app, Bihar); Chen et al.
2018 *Med Biol Eng Comput* (doi:10.1007/s11517-018-1927-8; retinal OCT); a 2014 *J Am Geriatr Soc* item (Hammer,
doi:10.1111/jgs.12623); Desai S et al., SEWA Rural **protocol**, medRxiv 10.1101/2025.04.10.25325591 (posted 10 Apr
2025; a protocol with no results). There is also a 23-page "Anemia Screening Literature Analysis" document dated
8 Dec 2026. It is NOT a primary source: it states that its summaries come "from abstracts or publisher pages", and it is
where the Desai figures appear (see the Desai entry). Only the first two are relevant here; none was read in full this
phase.

Hong et al. (see "Related work") is an exception to "colour only": it uses grayscale texture radiomics. Whether it is
among the review's 58 studies is not recorded here.
