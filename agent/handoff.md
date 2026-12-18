# Handoff: mindthegap-talks

Rolling session state. Lean on purpose: details live in each event's
`NOTES.md`. This is orientation, not a task list.

## State (2026-12-18)

- Branch `ams-poster-plan` (pushed; no PR yet). It is 2 commits behind `main`
  (main has merged its earlier commits); rebase or merge `main` before the PR.
- **AMS poster (Jan 13, 2027): sketch rendered** in design A (Nowak-style),
  `2027-ams-poster/poster/poster.pdf`, with low-res stand-in figures from the summer
  talk (red TEMP tags). Build: `cd 2027-ams-poster/poster && make venv && make`.
  The poster text has **not** been changed since Troy's answers.
- **Next session starts from `2027-ams-poster/figure-plan.md`**: which figures can be
  redrawn now (global before/after, tiling artifact, self-supervised panels), the venv
  they need (TensorFlow etc.; installs need Eli's OK), and an optional test-year
  scoring of the global model against persistence (needs Eli's go-ahead).
- Troy answered (2026-12-17/18): `2027-ams-poster/answers-troy.md` (verbatim, plus his
  "what's missing" list). Implications, the gap check against the poster, and Eli's
  persistence framing: `2027-ams-poster/NOTES.md`, sections just before "Open questions".
- How data flow, caching, the strip-by-strip global training, the SkyPilot run and Troy's
  public HF bucket work: `2027-ams-poster/data-flow.md`.
- eScience talk (Jan 21): abstract only. Reuse the poster's figures.

## Decisions Eli made

- (2026-12-17) Poster 42 in H × 68 in W, landscape, five columns, before/after in the left
  column (layout v4) (assumes a 4 × 6 ft AMS board; confirm on the 107th presenter page).
- (2026-12-17) Framing: **workflow first, evaluation brief.** Abstract item (4)
  "multiscale": present the scale diagnostics; multiscale loss (issue #25) under Next steps.
  Note: the gap-size result can't be used as is (unfair scoring; Troy offered a re-run).
- (2026-12-17) PACE Icechunk store; Eli stands at the poster; the summer talk is the
  content; title verbatim from the abstract; Kaira's split and training-data results in;
  DINCAE and multivariate out; design A (`eeholmes/executive-planner`
  `notes/talks/design-patterns.md`, read with `git show origin/main:…`).
- (2026-12-18) **Current results = after the hidden-pixel loss change** (Troy). Pre-change
  results (temporal leak, patch strategies) keep their comparisons, not their numbers.
- (2026-12-18) **Persistence is a floor, not a target**: the model must not lose to it;
  losing = degradation (regression to the mean, artifacts). Missing pixels often have no
  previous day. See `NOTES.md` "How to frame persistence".

## Waiting on

- **Kaira**: everything in `asks-troy-kaira.md` (split and training-data results, dataset,
  numbers, affiliation).
- **Troy** (after his meeting with Eli): leak JSONs + chart script, per-seed patch results,
  swath date, his before/after pick; gap-size re-run (blocked: he has no SkyPilot access yet).
- **Eli**: persistence definition (yesterday only vs last valid day; Troy's "maybe next
  day") and the conflict between Kaira's "all splits beat persistence" and Troy's Copernicus
  writeup; the After-map date; contact email, funding, AI-use statement.
- Ledger corrections not yet made: row 10 says "global 4 km" (it is 0.1°); row 1 source
  description; IO.zarr is Copernicus, not PACE (check captions).

## Pointers

- Results source: `~/mindthegap` `origin/troy-branch` @ `6b8d7b7`; package on `main` @ `4969cfb`.
  SkyPilot run log: `example-windows-setup/README.md` §6 on troy-branch.
- Troy's bucket (public): `https://huggingface.co/api/buckets/TroyRusso/varanasi/tree?recursive=true`.
- Shared models/caches on this hub: `/home/jovyan/shared-public/mindthegap/`.
- Poster template: `~/quarto-talk-template/poster`; template plans in eeholmes/quarto-talk-template issues #4, #5.
- Design notes: none yet. Add `docs/design/` when a decision outgrows a `NOTES.md`.
