<!-- CLAUDE.md section "Why this is novel". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Why this is novel

A 2026 systematic review of 58 machine-learning studies on non-invasive anaemia diagnosis (Ghahroudi et al., *Health
Science Reports*) found that roughly 46% carry high risk of bias in the analysis domain, that only a limited subset
performed external validation, and that calibration is essentially never evaluated. It names device variation, lighting,
camera quality, imaging angle and skin tone as the open confounds. Every reviewed study reduces its images to colour
features.

*Phase 8.2 check against the local PDF (`hsr2.73219`):* 58 records were included (abstract, p4). The PROBAST tallies on
p16 add up to 61 papers (28 low, 30 high, 3 unclear overall; analysis domain 31 low / 2 unclear / 28 high). The "46%"
on p21 is 28/61, i.e. high risk of bias IN THE ANALYSIS DOMAIN, "primarily stemmed from the absence of optimism
adjustment". This 58-vs-61 inconsistency is in the source. The calibration statement is on p20: "calibration not being
efficiently utilized".

The one large well-run study that does report calibration (Liao et al. 2026, *BioData Mining*, chest X-ray based anaemia
detection in Taiwan, n=305,793) recalibrates post hoc. *Phase 6 correction (A7):* the earlier wording "separately on
each validation set, so it never tests whether calibration transfers" is NOT supported by the main text (methods are in
an unread supplement); whether the recaliber was fitted on the external set is unconfirmed.
*Phase 8.2:* Liao IS available locally (`s13040-026-00588-4.pdf`, BioData Min 2026;19:74,
doi:10.1186/s13040-026-00588-4), so its main text is now verified from the PDF. p10 reads: "The global calibration of
the model was further evaluated and optimized across the independent testing cohorts. Following post-hoc
recalibration...", with curves in Supplementary Figure 1 and methods "in the Supplementary material". The wording is
compatible with recalibration fitted on the testing cohorts but does not establish it. **OUTSTANDING: the supplement
(Supplementary Material 1) has not been read.**
*Phase 8.3 addendum (D-065, D-066):* the claim is PARTIALLY SUPPORTED by the main text. Calibration was recalibrated
post hoc and "evaluated and optimized across the independent testing cohorts"; only post-recalibration Brier (0.06306
internal, 0.06326 external) and scaled Brier (0.21283, 0.22516) are reported, and no pre-recalibration calibration.
What data the recalibration was fitted on, and whether each set got its own fit, is in the unread supplement (D-046).
Its "external" set is another branch of the same hospital system at near-identical prevalence (8.8% vs 9.0%), so it
does not test prior shift. Liao is paper 12 in the catalogue (out of domain) and supports Claim 1 (D-066).
