# Agent instructions: mindthegap-talks

Edit `AGENTS.md`, not `CLAUDE.md`. `CLAUDE.md` holds only `@AGENTS.md`, so
Claude Code reads this file. Antigravity reads it directly.

Read `agent/handoff.md` first. It records what is in progress and where the
notes are.

## What this repo is

Talks and posters about the Mind the Gap project: gap-filling satellite
ocean-color (chlorophyll-a) with a self-supervised U-Net that trains directly
from cloud-hosted data. Eli Holmes (NOAA; UW) mentors the project; Troy Russo
and Kaira Nair were the 2026 Varanasi interns.

One folder per event:

| Folder | What |
|---|---|
| `2026-Summer/` | interns' end-of-summer talk (PDF exported from Google Slides; source not in the repo) |
| `2027-ams-poster/` | AMS 107th Annual Meeting poster, Jan 13 2027: `abstract.md`, `NOTES.md` (brief, evidence ledger, block plan, figure plan) |
| `2027-escience/` | UW eScience talk, Jan 21 2027. Same abstract as the AMS poster |
| `images/` | headshots for title slides and posters |

## Where the science lives

The work is **not** in this repo. It is in `~/mindthegap`
(github.com/SAFS-Varanasi-Internship/mindthegap, the same org as this repo):

- `main`: the `mindthegap` package, model bundles (`models/`), examples
  (`docs/examples/`) and SkyPilot recipes (`example-windows-setup/`).
- `origin/troy-branch`: most of the results, as notebooks `book/2…12-*.ipynb`
  and writeups `book/*_writeup.md`, `loss_fix_update.md` and `ablation_report.md`.
- GitHub issues #14 (patch strategies), #25 (multiscale loss, not run).

Read from that repo; do not edit it from a session started here without
asking (Eli's rule: work only in the repo you were started in).

## How to build a talk or poster

- Use the `science-talk` skill. Posters use the Typst poster format from
  `~/quarto-talk-template/poster` (`format: poster-typst`); talks use
  `talk-revealjs`.
- Each event folder keeps its own `NOTES.md` with an **evidence ledger**. Put
  no number, figure or claim on a slide or poster unless it is in the ledger
  with a source (notebook + commit). Claims marked `tentative` carry their
  caveat on the page. Claims marked `open` appear only as next steps.
- The intern writeups disagree with each other in places (different loss
  functions, regions and scoring). When they do, ask Eli which result is
  current rather than picking one.
- Figures: one `scripts/fig_*.py` per figure, drawn at print size. Slow
  computation goes in a separate script that writes to `data/`.
- This hub's memory cap is about 3.6 GB (`/sys/fs/cgroup/memory.max`), shared
  across sessions. Run small cases here; large training runs went to AWS GPUs via SkyPilot.

## Terms

- Chlorophyll-a: write "Chl *a*" in poster text (**proposed, not yet confirmed**), `CHL` for the variable.
- "Persistence" = the previous real observation at the same pixel, used as the baseline.
- "Synthetic clouds" = masks applied to observed pixels to make training and test targets.

## Repo rules

- Work on a branch and open a PR; never push to `main`.
- Commits with agent-written content end with
  `Co-Authored-By: Agent <agent@noreply.invalid>`.
- License CC0 (`LICENSE`), citation in `CITATION.cff`.
