<!-- CLAUDE.md section "Working protocol". -->
<!-- Moved verbatim from CLAUDE.md at tag claude-md-pre-split on 2026-12-10. -->
<!-- PI decision 2026-12-10 (CLAUDE.md exceeded the context limit); ledger entry D-102. -->

## Working protocol

- The project is built phase by phase in Claude Code, one phase per session.
- Each Claude Code session is cleared between phases, so every phase prompt is self-contained and CLAUDE.md is the only
  carried context.
- CLAUDE.md must be updated at the end of every phase with what was done, what was found, what changed, and anything that
  invalidates an earlier assumption. Phase reports go in `docs/phase_reports/`.
- Keep a dated changelog section at the bottom of CLAUDE.md.
- **Decision ledger (A9, from 2026-12-09, Phase 8.3):** at the start of each phase add its decisions to the DECISION
  LEDGER (top of this file) as ⏳/🔄; at its end update their statuses, tick the PHASE CHECKLIST and update the STATUS
  BOARD, then commit. Follow the LEDGER PROTOCOL; never delete or silently edit an entry.
- **Every phase produces a research result (D-071, 2026-12-10):** no standalone record phases; ledger and record
  updates are done inside research phases.
- **Session start (from 2026-12-09, Phase 8.2):** read `docs/PROJECT_STATE.md` after this file. It is the self-contained handoff, and every phase updates it.
- **Citations:** check the local catalogue of the eleven foundational papers (and the verified lists in the prior-art docs) BEFORE any web search. A citation found in neither is not used.
- **Standing commitments (from 2026-12-09):** `docs/PROJECT_COMMITMENTS.md` (A1-A9 research conduct, B1-B12 dataset correctness, C1-C3 scope; 24 items since Amendment 2 (A9), 2026-12-09; 23 after Amendment 1). **Every phase report must end with an adherence section** that checks each commitment and declares any breach with its resolution; the phase also appends an entry to the commitments document's adherence log. A phase that breaches a commitment without declaring it is defective.
- Random seed 42 everywhere. Record library versions for anything that affects numerical results.
- Git: remote `origin` = `https://github.com/ItsTheDemiGod/PallorShift.git` (added Phase 0.1 at the author's request).
  Everything pushed there is effectively public and permanent: the pre-commit guard must be installed before committing.
