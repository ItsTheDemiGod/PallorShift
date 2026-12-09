"""Claim 3 structural and morphological feature extractor. NOT YET IMPLEMENTED (stub; no feature logic).

Sites: conjunctiva, palm and nail bed (tongue dropped, CLAUDE.md decision D-006). Candidate features: vessel density and
tortuosity, nail curvature (koilonychia proxy), palmar crease and scleral structure. Every feature's invariance tier is
pre-specified before anything is computed (CLAUDE.md, Claim 3 "Invariance stratification"):
- Tier 1: order-based topological features on a single unsmoothed, unresampled channel, and purely geometric mask
  features; invariant to strictly increasing per-channel maps.
- Tier 2: persistence-valued features and normalised/ratio representations; invariant only to a sub-group of maps.
- Tier 3: grayscale intensity texture and anything after a colour-weighted channel combination; not invariant.
"""
