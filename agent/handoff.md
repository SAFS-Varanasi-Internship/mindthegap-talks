# Handoff: mindthegap-talks

Rolling session state. Lean on purpose: details live in each event's
`NOTES.md`. This is orientation, not a task list.

## State (2026-12-17)

- Branch `ams-poster-plan`: added `AGENTS.md`, `CLAUDE.md`, this handoff and
  `2027-ams-poster/NOTES.md`. No PR yet.
- **AMS poster (Jan 13, 2027): sketch rendered** in design A (Nowak-style),
  `2027-ams-poster/poster/poster.pdf`, with low-res stand-in figures from the summer
  talk (red TEMP tags). Questions for the interns: `2027-ams-poster/asks-troy-kaira.md`. `2027-ams-poster/NOTES.md` has the brief, the ledger, the
  figure plan, the design decisions and the open questions. Build: `cd 2027-ams-poster/poster && make venv && make`.
- eScience talk (Jan 21): abstract only. Reuse the poster's figures.

## Decisions Eli made (2026-12-17)

- Poster 42 in H × 68 in W, landscape, five columns with the before/after in the left
  column (layout v4, `2027-ams-poster/NOTES.md`) (assumes a 4 × 6 ft AMS
  board like the 106th meeting's; confirm on the 107th presenter page).
- Framing: **workflow first, evaluation brief.** The comparison with
  persistence gets one compact block, with its caveats.
- Abstract item (4), "multiscale approaches": present the scale diagnostics
  (tile/cloud ratio, error vs gap size). The multiscale loss (mindthegap issue
  #25, not run) goes under Next steps.
- The work uses the **PACE Icechunk** store (Eli confirmed).
- Eli stands at the poster.
- The summer talk (`2026-Summer/`) is the poster's content. The title is the abstract's, verbatim.
  Kaira's split and training-data results are in; DINCAE and the multivariate U-Net are out.
- Design A, from Eli's notes `eeholmes/executive-planner` `notes/talks/design-patterns.md`
  (the local checkout was behind; read it with `git show origin/main:…`).
- The pipeline figure follows the mindthegap README mermaid, with a "why it's hard" note per
  stage; Evaluate is shown as not done.

## Waiting on Eli (her talk with Troy, 2026-12-18)

- Whether later work on `main` supersedes any troy-branch results (e.g. full-field MSE vs hidden-pixel-only loss).
- Saved model outputs for F4 (tiling artifact) and F8 (global map) from the AWS runs.
- Whether a model bundle is published on Hugging Face (Eli thinks not).
- Contact email, funding and acknowledgements, and an AI-use statement for the poster.

## Pointers

- Results source: `~/mindthegap` `origin/troy-branch` @ `6b8d7b7`; package on `main` @ `4969cfb`.
- Poster template: `~/quarto-talk-template/poster`; template plans in eeholmes/quarto-talk-template issues #4, #5.
- Design notes: none yet. Add `docs/design/` when a decision outgrows a `NOTES.md`.
