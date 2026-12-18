# AMS 2027 poster: plan and notes

Status (2026-12-17): **sketch rendered with stand-in figures**, `poster/poster.pdf` (one page, 68 × 42 in).
Text drafted from the ledger. Stand-in figures cut from the summer talk PDF live in `poster/figures/temp/` and are marked by a red TEMP tag on the poster; F6 is still a gray placeholder. Build with
`cd poster && make venv && make` (`make poster` renders only).

Decisions (Eli, 2026-12-17):
- Print size **42 in H × 68 in W, landscape, 4 columns** (a 4 × 6 ft board assumed; confirm on the 107th presenter page).
- Abstract item (4): **option b**. Present the scale diagnostics (tile/cloud ratio, error vs gap size) as the multiscale evaluation; the multiscale loss (#25) goes under Next steps.
- Design **A** (Eli, 2026-12-17): the Nowak et al. HClimRep-Ocean AGU26 poster, from her
  design notes (`eeholmes/executive-planner` `notes/talks/design-patterns.md`): a navy title bar of at most 10%
  of the height with three headline numbers; all-caps kicker plus a claim heading; a vertical flow ending in
  a solid blue result box; a bottom band of "Not solved yet / Next / Code". Implemented in this
  folder's fork of the template extension (`poster/_extensions/poster/`), not in quarto-talk-template.
- Pipeline figure (F3) = the mindthegap README mermaid flow, redrawn as native Typst stages with
  a "why this step is hard" note beside each. Eli: it shows why the pipeline pieces are hard.
  **Stage 7, Evaluate, is drawn dashed / "in progress"**: Eli said the bottom of the README flow (evaluation) is not done.
- **Header = title, authors, affiliations and a QR code to the mindthegap repo, nothing else**
  (Eli, 2026-12-17: "doesn't need to be wordy like the example poster"). No kicker, subtitle or
  headline numbers. The template still supports `subtitle`/`poster-kicker`/`poster-stats`, but they are unused.
- **Title = the abstract title, verbatim** (Eli: "don't change that"). The title-candidates list below
  is obsolete.
- **Include Kaira's split comparison and training-data results** (talk pp. 14–15; Eli: "important").
  They have their own column (Training design). **Leave out DINCAE and the multivariate U-Net.**
- Framing: **workflow first, evaluation brief.** Most of the area goes to the pipeline, the lessons and deployment. The persistence comparison gets one compact block with its caveats.

## 1. Brief

| | |
|---|---|
| Meeting | AMS 107th Annual Meeting, Denver, CO |
| Session | Poster, Wed Jan 13 2027, 3:00–4:30 PM, Hall A, Colorado Convention Center |
| Program page | https://ams.confex.com/ams/107ANNUAL/meetingapp.cgi/Paper/497283 |
| Board | The 106th meeting used 4 ft H × 6 ft W (1.2 × 1.8 m), landscape, Velcro; AMS says sizes vary by meeting and orientation cannot be changed. The 107th page was not found. Proposed print: **42 in H × 68 in W**, 4 columns (~15.5 in each), 32 pt body. |
| Remote option | AMS uses a "Virtual Poster Slam" (slides/PDF on Zoom) for remote presenters only. Not planned. |
| Authors | Troy Russo (UW Stats & Math), Kaira Nair (UW AMATH), Elizabeth Eli Holmes, PhD (NOAA; UW SAFS). Order set by Eli 2026-12-17; the submitted abstract lists Holmes first. |
| Who stands at it | Eli |
| Audience | AMS AI / satellite / ocean sessions: comfortable with remote sensing and ML vocabulary, not with this codebase. |
| Same abstract | also the UW eScience talk on Jan 21 (`../2027-escience/`). Build the figures once and use them for both. |

**The one sentence the reader should leave with (draft):** You can train a
gap-filling U-Net directly from cloud-hosted, larger-than-memory ocean-color
data, using the data's own observations as the answer key, and ship it as a
reusable bundle. Judged honestly against persistence, its value is in filling
large gaps, not scattered daily ones.

## 2. Sources read

| Source | Where | Notes |
|---|---|---|
| Abstract | `2027-ams-poster/abstract.md` | the promise: 4 items |
| Summer talk | `2026-Summer/Varanasi Internship Presentation Summer 2026 (1).pdf` (47 pp, text via pdftotext) | intern talk; headline numbers |
| Package + bundle | `~/mindthegap` `main` @ `4969cfb` | `mindthegap/` (data, training, model_bundle, cloud_bank), `docs/examples/1–3`, `models/io-shared-public-unet-bundle/`, `example-windows-setup/` (SkyPilot) |
| Intern results | `~/mindthegap` `origin/troy-branch` @ `6b8d7b7` (2026-12-10) | `book/2…12-*.ipynb`; writeups `book/tiling_artifact_writeup.md`, `global_pipeline_writeup.md`, `pace_gapfill_writeup.md`, `loss_fix_update.md`, `ablation_report.md`, `copernicus_writeup.md` |
| Issues | `#14` patch strategies (5-seed results), `#25` multiscale loss (open, no runs), `#24` bottleneck, `#59` multiple targets | |
| PRs | `#61` Kaira multi-target (merged 2026-08-21) | source for the multivariate numbers, not yet traced to a notebook |

Notebook cell numbers are not yet recorded for each claim; do that while
porting figures.

## 3. Evidence ledger

MAE values are held-out synthetic-cloud MAE in log Chl-a unless stated.
"Persistence" = previous real observation at that pixel.

| # | Claim | Evidence | Source | Status |
|---|---|---|---|---|
| 1 | Lazy patch generation (xarray + Dask + xbatcher) keeps memory flat; streaming, non-streaming, patch and whole-domain training give per-day error within ~1% | 20 days × 4 pipelines vs Copernicus; summer talk "Result 1" | troy-branch `book/2-U_Net-Streaming_Version`, `4-Model_Comparison` | settled (cells to trace) |
| 2 | Spatially rechunked store is byte-identical; model differences are seed noise (~5%), paired t-test p ≈ 0.98 | m1 0.2050±0.0106 vs m3 0.2051±0.0087, 5 seeds | `book/3-U_Net-Spatial_Chunked`, `6-Spatial_Seed_Robustness` | settled |
| 3 | Patch-sampling strategy ranking depends on region and loss: random best on the old region (0.206 vs 0.23–0.26, 5 seeds); grids best after moving to a cleaner region with masked loss (0.273/0.279 vs random 0.311) | two 5-seed tables that disagree | issue #14; `book/5-Spatial_Chunk_Strategies` | tentative; show only as "depends on coverage", or cut |
| 4 | Tiling artifact is set by the tile-to-cloud ratio: gone at tile ≈ 10× cloud σ (128 px for σ = 12), same pixel threshold at 25 km (IO) and 4 km (Copernicus) | visual panels; error flat across tile sizes | `book/11-Tile_Size_Sweep`, `tiling_artifact_writeup.md` | settled (qualitative threshold) |
| 5 | Independent synthetic clouds leak information through the neighbor-day channels: those channels cut error 21% with independent clouds, 4% with temporally persistent clouds | ablation | `book/7-PACE_Starter`, `pace_gapfill_writeup.md` | settled |
| 6 | Against persistence on daily data the U-Net ties or loses overall: Arabian Sea 0.205 vs 0.196; coast 0.40 vs 0.32; wins open water with the seasonal channel 0.180 vs 0.191; wins on 3-day composites (~0.15 vs 0.19) | single runs per config | `loss_fix_update.md`, `ablation_report.md`, `book/8-Feature_Ablation` | tentative; **caveat must be on the poster** |
| 7 | U-Net error grows with gap size (0.12 → 0.32 for σ 4 → 20 px); persistence flat (~0.195); nearest-neighbor matches or beats the U-Net at every size | quick per-size runs, noisy | `loss_fix_update.md` | tentative. This is the evidence behind the abstract's "challenge of recovering broader spatial structure" |
| 8 | The U-Net fills the ~16% of held-out pixels with no previous-day value (where persistence cannot predict) at ~0.20 | one run | `loss_fix_update.md` | tentative |
| 9 | Per-frame vs per-pixel averaging reverses the verdict (0.227 vs 0.309 per frame; 0.311 vs 0.223 pooled, 9-day composites) | table | `copernicus_writeup.md`, `book/9-Copernicus_Plankton` | settled; a useful methods warning |
| 10 | Global 4 km model, trained region by region on AWS GPUs (SkyPilot), fills coherently with no seams or date-line break | maps only, **no score** | `book/12-Global_Pipeline`, `global_pipeline_writeup.md`, `example-windows-setup/recipes/region_train.*` | tentative (visual only) |
| 11 | Trained model saved as a bundle (`model.keras`, `options.json`, `make_dataset.py`, `metrics.json`, model card); `load_model_bundle` + `prepare_model_data(mode="gapfill")` reproduce inputs; loadable from Hugging Face | code + example | `main`: `mindthegap/model_bundle.py`, `docs/examples/3-Gapfill.ipynb`, `models/io-shared-public-unet-bundle/` | settled (code). **[check]** is a bundle actually published on HF (Eli thinks not; asking Troy 2026-12-18), and can it fill a full record? |
| 12 | Reads cloud-hosted Zarr and Icechunk, including virtual stores | `mindthegap/data.py`, `options.py` mention Icechunk | `main` | settled for PACE: Eli confirmed the work uses the PACE Icechunk store (2026-12-17); note which notebooks/figures read it |
| 13 | A joint multivariate model helps sparse groups (DIATO 0.298 joint vs 0.383 separate) but hurts CHL (0.226 vs 0.181) | summer talk table | PR #61; not traced | tentative; the Copernicus writeup says the functional-type variables are too sparse in 1997–2002. **Dropped (Eli, 2026-12-17).** |
| 14 | Model reproduces small- to medium-scale features and seasonal patterns | example maps; seasonal channel helps only where seasonality is strong (Arabian Sea) | `ablation_report.md`, summer talk maps | tentative (qualitative) |
| 15 | Multiscale approaches improve spatial fidelity (abstract item 4) | **none: issue #25 open, not run** | | **open** |

### Abstract vs evidence

- **Item (4), multiscale approaches, has no results.** Options: (a) run the
  issue #25 multiscale loss before Jan 13 (about 4 weeks; needs GPU time and
  a scored comparison); (b) present the scale diagnostics we do have (rows 4,
  5, 7: the tile/cloud ratio and the gap-size curve) as the "multiscale
  evaluation", with the multiscale loss as next steps; (c) put it only in Next
  steps. **Decided: (b).**
- "Reproduce small- to medium-scale features and seasonal patterns" is
  supported only qualitatively (row 14). The poster should say "in example
  maps".
- The abstract does not mention persistence. The results do (rows 6–8), and
  they qualify how good the model is. The poster should show them with their
  caveats.

## 4. Story: main message and block plan

> **Current layout (sketch, 2026-12-17):** four columns of widths 14 : 22 : 15 : 15, then a bottom band.
> Col 1: Why it matters; global strips (F1/F8, talk pp. 3, 13); How it learns (cloud masks, p. 39;
> four-panel day, p. 40). Col 2: pipeline stages + deploy snippet. Col 3: Lesson 1 temporal leak
> (p. 10), Lesson 2 tiling (p. 37), Scale F6 (placeholder). Col 4: Training design (split
> schemes + errors, p. 14; training years, p. 15). Body text 28 pt.
>
> The block table below is the pre-design plan. The skeleton in `poster/poster.qmd` follows
> design A: three columns of widths 15 : 25 : 26, plus a bottom band. Left: Why it matters, F1,
> How it learns + F2. Middle: pipeline stages 1–7 + result box + a 4-line deploy snippet (real
> API: `load_model_bundle`, `prepare_model_data(mode="gapfill")`, `gapfill_std(time=…)`).
> Right: Lesson 1 (F5), Lesson 2 (F4), Scale (F6) | Toward global (F8). Bottom band: Not solved yet
> (the brief comparison with persistence) · Next · Code & refs.

**Title candidates** (obsolete: the abstract title is used verbatim):

1. *Training an ocean-color gap-filling U-Net directly from cloud-hosted data: scalable to the globe, and honest about where it helps*
2. *A self-supervised U-Net fills ocean-color gaps from cloud-hosted data; its value is in large gaps that persistence cannot reach*

**Main message:** The workflow trains a U-Net directly from cloud-hosted,
larger-than-memory ocean-color data, using synthetic clouds on real
observations as the answer key, and packages the model for reuse on any date
range. Synthetic-cloud evaluation must use temporally persistent clouds and
must compare against persistence. Judged that way, the model's value is in
filling large gaps.

Layout: landscape, 4 columns, reading down then across. Budget: ~700 words of
body text, 6–7 figures.

| Col | Block | Content (≤120 words each) | Figure | Ledger | Source / new work |
|---|---|---|---|---|---|
| 1 | **Key Points** (.highlight) | (1) trains from cloud-hosted Zarr/Icechunk without downloading, memory flat; (2) synthetic clouds turn the dataset into its own training and test set, but they must persist in time or the score is inflated; (3) trained models ship as a reusable bundle that fills one date, a subset or the full record; the main limit is broad structure in large gaps | none | 1, 5, 6–8, 11 | text |
| 1 | Why gap-fill ocean color | daily chl maps mostly empty (clouds, PACE orbital swaths) | F1 observed vs filled day | 14 | port from summer talk map / `3-Gapfill` |
| 1 | Self-supervised training | hide observed pixels, predict, score only there; input channels; U-Net chosen for spatial context | F2 schematic: observed → +synthetic clouds → U-Net → error at hidden pixels | none | new diagram |
| 2 | Cloud-native workflow | Zarr/Icechunk → xarray/Dask → xbatcher patches → GPU (Hub or SkyPilot/AWS) → bundle → `gapfill` dates or record | F3 pipeline diagram | 1, 10, 11, 12 | new diagram (Typst/mermaid or matplotlib) |
| 2 | Scaling checks | streaming = in-memory within 1%; rechunk lossless (p ≈ 0.98, 5 seeds); GPU and RAM ceilings | small table | 1, 2 | from notebooks |
| 2 | Deploy: the model bundle | what is in it; 3 lines of code to fill a date range; HF | code snippet + file tree | 11 | `docs/examples/3-Gapfill` |
| 3 | Lesson 1: tile ≥ 10× cloud size | the seam artifact and the ratio rule, same at 25 km and 4 km | F4 fills by tile size (Oman, 4 km) | 4 | `book/11`; port plot |
| 3 | Lesson 2: clouds must persist in time | the 21% → 4% leak | F5 bars | 5 | `book/7` |
| 3 | Scale diagnostics (abstract item 4, if option b) | error vs synthetic gap size, U-Net vs persistence vs nearest-neighbor | F6 line chart | 7 | `loss_fix_update.md` numbers; **re-run with seeds preferred** |
| 4 | How good is it? (brief, ≤80 words) | one small table: daily overall ~tie, open water win, coast loss, 3-day composites win; single runs; per-pixel scoring | F7 small table (or compact bars) | 6, 8, 9 | `book/8`, ablation; single runs, so caveated |
| 4 | Toward global | 4 km global fill trained region by region, no seams; no score yet | F8 global map | 10 | `book/12` / SkyPilot eval recipe |
| 4 | Next steps | multiscale loss (#25); climatology baseline on gap interiors; PACE swath flag; multivariate PFTs on post-2014 data | none | 13, 15 | text |
| 4 | References · Code (QR) · Acknowledgements | Varanasi internship, eScience, hubs | QR → repo | | |

Column breaks after: "Self-supervised training", "Deploy", "Scale diagnostics".

If space runs short, cut in this order: scaling-checks table → F5 (keep one
sentence) → F8.

## Layout v3 (Eli's feedback, 2026-12-17)

- **Centerpiece = before/after of the swathy PACE day** (talk "The gaps are orbital swaths" map):
  the before is a PACE L3 day; the after is the same day filled by Troy's global model (he has it).
  Stand-in: talk p. 36 (Rrs 502, not chl-a), redraw both from the PACE Icechunk store with one color scale.
  Location: **left column** (Eli chose layout A of four mock-ups, 2026-12-17; the mock-ups were deleted).
- **Cut "Error grows with gap size" (F6).** The abstract's item 4 is now covered only by the tiling lesson (tile ≥ 10× cloud).
- "The satellite's own pixels are the answer key" became **"An autoencoder learns to fill what is hidden"**
  (talk p. 22 text; U-Net diagram stand-in p. 5). The horizontal cloud-mask strip (p. 39) is gone; the four-panel day (p. 40) stays.
- Pipeline stages renamed: **2 = Data splitting & synthetic clouds**, **3 = Batch generation**. Each stage now
  has **one big-picture line**; details moved to the lessons.
- **Lessons are tied to stages** by a colored, numbered badge (Okabe-Ito colors per stage) and a kicker
  "STAGE n · …": 1 store the data the way you read it; 2 data leakage (defined), split, training data;
  3 tiles ≥ 10× cloud (+ streaming ~1%); 4 train the globe one region at a time (global strips moved here);
  5 bundle → filled record (code).
- Not solved / Next / Code & refs moved from a bottom band into the columns.

## Layout v4 (Eli's feedback, 2026-12-17)

Five columns (widths 16,12,12,12,12), read left to right:

1. Why it matters · Before · After (placeholder) · Code & references
2. Autoencoder · Hide observed pixels, score only there (four-panel)
3. Pipeline (7 stages) · Not solved yet · Next
4. Stage 1 cloud-optimized datacube · Stage 2 data leakage · Stage 2 train/val/test split
5. Stage 2 training data · Stage 3 tiles · Stage 4 train the globe · Stage 5 bundle → filled record

- **Stage 1 lesson is now "A cloud-optimized datacube"** (was "store the data the way you read it").
  Message from Eli: chunks need to be reasonable, not optimal; **one day per chunk** matters, and chunks
  should cover regional tiles, **not the global lat/lon grid**.
- **NASA token expiry is left out**: that was a bug on our side, not a lesson.
- `scripts/fig_datacube.py` draws the datacube as a schematic (synthetic field, no project data), in the
  layered-slice style of an image Eli liked (a note.com blog header, not reusable: someone else's art and
  only 1240 px). Left: 1 day × regional tile, one chunk highlighted; right: one chunk = global × 3 days.
- Split-errors figure is the rolling-mean panel only (bottom 52 % of talk p. 14 image), `figures/temp/p14_split_errors_rolling.png`.

## Layout v5 (Eli's feedback, 2026-12-17)

1. Why it matters · Before · After · Code & references
2. Autoencoder · **Self-supervised training** · Stage 2 how much training data
3. Pipeline · Not solved yet · Next
4. Stage 1 datacube · Stage 2 fake clouds must move like real clouds
5. Stage 2 split · Stage 3 tiles · Stage 4 train the globe · Stage 5 bundle → filled record

- The self-supervised line moved out of the autoencoder block into the block below, renamed
  **"Self-supervised training"** (was "Hide observed pixels, predict them, score only there").
  Only the top two panels of talk p. 40 are kept (observed, flags). Text in Eli's words: **Training**:
  synthetic clouds (green, flag 1) are pixels with known truth that the model trains on; yellow (flag 2)
  is the pattern it learns from; real gaps (clouds, swaths) are ignored. **Prediction**: synthetic clouds
  removed, the model predicts every pixel. (Whether the loss scores only the green pixels or the full field
  is still the open troy-branch vs main question; the text avoids saying "only".)
- Cut "PACE L3 in Icechunk is already chunked this way; we rechunked Copernicus to match".
- New figure `scripts/fig_synthetic_clouds.py`: the package's generator (`data.synthetic_cloud_cube`,
  main @ 4969cfb; defaults coverage 0.4, blob_sigma 6, time_sigma 2) on a blank grid, time_sigma 0 vs 2,
  four days, yesterday's clouds outlined. Schematic: no scores. Smoothing re-implemented in numpy because
  auto mode blocked adding scipy to the poster venv.

## Layout v6 (Eli, 2026-12-17)

- **Stage blocks run in order**: col 3 pipeline → stage 1 datacube; col 4 stage 2 (fake clouds, split,
  training data); col 5 stages 3, 4, 5, then Not solved yet and Next (no room left under the pipeline).
- Synthetic-cloud figure is one row: Random (day 1, day 2) · Autocorrelated (day 1, day 2); no outlines.
- Fake-clouds block: the leak bar chart (21% → 4%) and its notes are **off the poster** (ledger row stays
  settled; usable at the board). New text: leakage appears when the previous and next day are predictors as
  well as the current day; those days matter because swath gaps move greatly from day to day. Caption in
  Eli's words (random clouds → yesterday saw today's hidden pixels; slow clouds → hidden both days).

## 5a. The summer talk is the poster's content (Eli, 2026-12-17)

Eli: the 2026-Summer talk (`../2026-Summer/Varanasi Internship Presentation Summer 2026 (1).pdf`,
47 pages: pp. 1–19 the talk, p. 20 "new slides after this", pp. 21–47 extra slides) **is the content
the poster will show**. **Drop the multivariate U-Net** (pp. 16, 43–47) and ledger row 13.
The figures were made by Troy and Kaira. The PDF was exported from Google Slides. Troy's own deck
is `final_notebooks/Sept14_Troy_slides_v3.pptx` on `origin/troy-branch`; it holds the same
images at the same low resolution.

### Inventory of the talk's figures (read page by page, 2026-12-17)

"Code" = where the plotting code is (all on `~/mindthegap` `origin/troy-branch` @ `6b8d7b7` unless noted).
Every notebook there has **cleared outputs** (except nb5 and nb11), and most read local caches
(`pace_arabsea_3day.zarr`, memmaps) or retrain models. **This hub has no GPU** (no `nvidia-smi`)
and a ~3.6 GB memory cap, so retraining here is not an option. Every image embedded in the PDF is
≤ ~2000 px wide, which at poster size (a 15 in column at 300 dpi = 4500 px) prints at ≤ ~130 dpi.

| p. | Figure | Code | Data needed to redraw | Use on poster |
|---|---|---|---|---|
| 2 | cloudy day → U-Net → gap-free map (Arabian Sea thumbnails) | none found (slide drawing) | one observed/filled pair | yes → F1 / header art; redraw |
| 3 | PACE observed vs U-Net fill, Indian Ocean 2024-04-15; global strip 1 (Pacific) 2024-09-04 | `example-windows-setup/recipes/eval_region.py` (strips); `gapfill_graphs.py` / `train.py` ("Gap-filled entire region") | Troy's global model + `options.json` in his HF bucket; NASA Earthdata login; CPU inference is enough | **yes, F1 + F8** |
| 4 | CNN: map → zoomed patch → 3×3 filter → feature map | none found | any chl day | maybe (explainer); cut first |
| 5 | U-Net for chl gap-filling diagram (encoder/decoder maps) | none (drawn, has a NOAA logo) | — | yes as a redrawn schematic, F2 |
| 6 | U-Net vs DINCAE architecture diagram | none (drawn) | — | probably not (DINCAE not in abstract) **[ask]** |
| 7 | RAM limit: whole cube crashes vs one tile streams | none (drawn) | none | yes, small, in pipeline stage 3; redraw in Typst |
| 8 | Indian Ocean tile grid: dot = trained tile, × = dropped | nb8 `8-Feature_Ablation.ipynb` cell 11 (also nb9) | land/ocean mask of the 600×696 region (cheap) | maybe, pipeline stage 2 |
| 9, 39 | PACE Rrs 502 global day (swaths); observed / real PACE gaps 52% / shape-filtered 13% / synthetic 40% | Rrs map: not found; masks: nb7 `7-PACE_Starter.ipynb` cell 23 (shape-filtered) and `mindthegap/selfsup.py` | one PACE L3 day (Icechunk) — cheap | **yes, F2 "why synthetic clouds"** |
| 10, 42 | temporal leak bars: prev/next helps 21% (independent) vs 4% (correlated), persistence dashed | experiment in nb7 cells 34–38 (writes `pace_ac/*.json`); **bar-chart code not found** | the 4 JSON results (U-Net, persistence per config) — **ask Troy**; else re-run 4 trainings (GPU) | **yes, F5** (just 4 numbers + persistence) |
| 11, 12, 37 | tiling artifact: fills at 88/112/128/160 px/whole, Oman 4 km, 2 days | nb11 `11-Tile_Size_Sweep.ipynb` cells 8, 13, 19 (`copoman_fills.png`; outputs saved in the notebook) | predictions per tile size (retrain = GPU) — **ask Troy** for `copoman_fills.png` at higher dpi or the prediction arrays | **yes, F4** |
| 13 | global strip 7 (Indonesia/Australia) observed vs filled 2024-09-04 | `eval_region.py` | as p. 3 | **yes, F8** |
| 14 | split schemes (random days / contiguous / blocked) + daily error on unseen years 2021–22 | **not in the repo** (Kaira's) | Kaira's results | **[ask Eli]** include? |
| 15 | how much training data helps: 15-day rolling MAE, 1/3/5/7 yr and 250–1000 d | **not in the repo** (Kaira's) | Kaira's results | **[ask Eli]** include? |
| 23 | four-panel day: observed / flags / U-Net prediction / observed − predicted (IO, 2019-01-01) | nb5 `5-Spatial_Chunk_Strategies.ipynb` cell ~16 (outputs saved) | IO.zarr (public GCS) + a trained model | yes → F2 alternative |
| 24 | U-Net + Ronneberger et al. 2015 Fig. 1 | — | — | **do not reuse the paper figure**; cite it and draw our own |
| 26 | loss curves, organised vs random split | not traced | — | no |
| 32 | 20 days × 5 methods map grid (pipeline sound, ~1%) | nb4 `4-Model_Comparison.ipynb` (outputs saved); `20vis.png` (1136×3556) on troy-branch | — | maybe small; the ~1% headline number comes from here |
| 34 | patch strategy bars, 5 seeds (grids 0.273/0.279 vs random 0.311) | nb6 `6-Spatial_Seed_Robustness.ipynb` cell 10 (outputs cleared) | per-seed results — ask Troy | maybe (ledger row 3: tentative) |
| 35 | chunk coverage maps, old vs new region | nb5 cell 4 | IO.zarr mask (cheap) | no |
| 40 | PACE four-panel day 2025-11-10 (observed / flags / prediction / difference) | nb7 cell 33 | PACE cache + trained model | maybe |
| 41 | prediction-error maps, days × strategies | nb5 cell 17 | — | no |
| 16, 43–47 | multivariate | — | — | **dropped (Eli)** |

### What this changes

- Drawn schematics (pp. 2, 5, 7, the cloud-mask strip on p. 9) are best redrawn natively in
  Typst or matplotlib at print size; no data is needed except one PACE day for the masks.
- Map figures (pp. 3, 11–13) need **model outputs we do not have**: Troy's global model and
  options (in his HF bucket, used by `eval_region.py`) and the nb11 tile-size predictions.
- Bar charts (pp. 10, 34) need only a handful of numbers, but the source JSONs are not in the
  repo; the numbers in the slides are the only record.
- Kaira's split and training-data results (pp. 14–15) have no code in the repo.

## 5. Figure plan (pre-inventory; superseded where 5a differs)

Draw at print size: one column ≈ 15.5 in (if 4 columns on 68 in), 300 dpi,
labels 22–28 pt. One `scripts/fig_*.py` each. Slow steps go in `scripts/compute_*.py`, which write `data/`.

| Fig | Reader should see | Data | From | Script | Status |
|---|---|---|---|---|---|
| F1 | one day: observed (mostly white) → filled | bundle + IO/Copernicus day | `docs/examples/3-Gapfill` | `fig_observed_filled.py` | to do; needs a model run (bundle exists) |
| F2 | how synthetic clouds make the answer key | one real day + synthetic mask | `mindthegap.cloud_bank` / synthetic clouds | `fig_selfsupervised.py` | to do |
| F3 | data → patches → GPU → bundle → fills | none | | diagram | to do |
| F4 | seams appear below 10× cloud σ | 4 km Oman fills at 88/112/128/whole | `book/11-Tile_Size_Sweep` | `fig_tiling.py` | port; check whether model outputs are cached or need retraining |
| F5 | neighbor-day benefit collapses with persistent clouds | 2 × 2 numbers | `book/7` | `fig_leak.py` | port (numbers only) |
| F6 | U-Net degrades with gap size; persistence flat | 4 sizes × 3 methods | `loss_fix_update.md` runs | `fig_gapsize.py` | numbers exist but are noisy single runs; locate notebook |
| F7 | where the model beats persistence | ablation table | `book/8`, `ablation_report.md` | `fig_vs_persistence.py` | port |
| F8 | coherent global 4 km fill | global composite | `book/12` / `recipes/eval_region.py` (AWS) | `fig_global.py` | needs outputs from the AWS runs; ask Troy where they are |
| QR | repo link | | | `qr_code.py` | template |

## 6. Spoken walkthroughs (to write after the draft)

- 1 minute: problem → self-supervised trick → runs from the cloud and ships as a bundle → honest result.
- 3 minutes: add the two lessons (tile ratio, temporal leak) and the persistence comparison.

## Rendering gotchas

- On this hub Typst matches system Roboto **Condensed** files under the family "Roboto". The
  Makefile sets `TYPST_IGNORE_SYSTEM_FONTS=true`, so the bundled Roboto is used; check with
  `pdffonts poster.pdf`. The template's own example poster has the same bug (not fixed there).

## Troy's answers (2026-12-17): implications

Verbatim answers: `answers-troy.md`. Nothing in the ledger or poster has been
changed yet; these are the consequences to act on.

- **Current results = hidden-pixel loss** (open question 3 answered). Row 6
  ("Not solved yet", 0.205 vs 0.196) stands. Rows 3 and 5 predate the loss
  change: their comparisons hold, but their numbers must not sit next to row 6's
  as if on one scale. Mark each block's loss on the poster or in the ledger.
- **Row 7 (error vs gap size) cannot go on as is.** Persistence was scored only
  where yesterday exists, the U-Net on all hidden pixels (~16% harder). This was
  the evidence behind abstract item (4) under decision (b). Either Troy re-runs it
  with seeds on matched pixels (needs SkyPilot, which he cannot reach yet), or
  item (4) rests on rows 4 and 5 (tile/cloud ratio, temporal leak) alone.
- **Row 1 traced:** nb4 cell 21, MAE 0.785 / 0.776 / 0.786 / 0.783 (spread
  1.3%), Arabian Sea, test year 2019, one seed, batch sizes differ. Supports
  "the four pipelines give the same model", not "the model is good". The ledger's
  "20 days × 4 pipelines vs Copernicus" needs reconciling with this.
- **Row 10 (global/large-region):** never compared with persistence: "it scales"
  only, as the ledger already says.
- **Row 5 details:** synthetic clouds ~6 px across; pre-loss-change; one seed.
- **IO.zarr is Copernicus Arabian Sea, not PACE.** Check every ledger row,
  inventory entry and poster caption that says "IO" or "PACE" (row 4 names IO and
  Copernicus as if distinct; row 12 should list which results read PACE Icechunk).
- **This hub is in us-west-2** (checked 2026-12-17), so the global strips (F8)
  and the swath figure can be redrawn here on CPU once the model files arrive.
  Redraw in Chl units, not standardized values.
- **Tile-size models are on this hub** (`/home/jovyan/shared-public/mindthegap/models/`,
  46 files, e.g. `artUP_{88,112,128,160,whole}px_bs12.keras`), so F4 could be
  redrawn here without waiting, if the matching data and options are clear.
- **Sep 4 overwrite:** the Indo-Pacific model in Troy's bucket and six of its
  images are now a 3-epoch test. Use only the 12 monthly Indo-Pacific images.
- Still open: HF bundle (Troy says "storage bucket"; not clear it is Hugging
  Face), per-seed files, leak result files + chart script, swath date, his
  before/after pick. Kaira's list and Eli's list are unanswered.

## Troy's follow-up (2026-12-18): what the poster is missing

Verbatim: `answers-troy.md`, "Follow-up". Checked against `poster/poster.qmd`; the poster
has not been changed.

| Troy's point | On the poster now | Gap |
|---|---|---|
| Tiling artifacts were a big piece | Stage-3 block "Tiles at least 10× the cloud size", seam figure | Covered, but the block never says *artifact* or why it matters |
| Why tile: GPU and RAM, and that causes the artifacts | Stage 3 "one batch in memory"; stage 4 "a GPU holds ~1000 px" | The cause → effect chain (memory forces tiles → tiles leave seams → fix by tile/cloud ratio) is not stated in one place |
| Tried overlapping, random and regular tiles; the tile/cloud ratio was the key | Not mentioned (ledger row 3 is tentative and pre-loss-change) | One qualitative sentence would do; no numbers needed |
| Cloud size loosely based on real clouds; temporal autocorrelation mattered but made training with prev/next days harder | Stage-2 leakage block, schematic figure | The 21% → 4% leak result (ledger row 5) is not on the poster. Ask what "motivated by real clouds" means (measured or eyeballed?); the settings are σ ≈ 6 px, coverage 40% |
| Persistence = previous day's value at the pixel; maybe next day (check). Hard or impossible to beat; often matched | "Not solved yet": persistence = yesterday's value; "roughly tied … ahead in open water and on 3-day composites" | See below |
| Global fit: daily data, 4 days before and 4 after | Global block says neither | Add "daily, ±4 days" (confirmed in `options.json`, `n_temporal_lags: 4`) |

Persistence needs checking before the poster states it:

- **Definition.** Troy and `ablation_report.md` say *yesterday's* observed pixel. `AGENTS.md`
  says "the previous real observation at the same pixel" (the last valid day, however far
  back). These differ; the gap-size problem (ledger row 7: persistence scored only where
  yesterday exists) shows the yesterday-only version was used. Fix `AGENTS.md` once Eli
  confirms. Troy's "might have used next day" needs checking in the code: a next-day
  persistence would be a different and easier baseline.
- **Tone.** Troy: "hard, or impossible, to beat … often able to meet". The poster's "ahead in
  open water" rests on one run (0.180 vs 0.191), and the 3-day result is against a weaker,
  3-day-old baseline (`ablation_report.md`). Troy's framing argues for softer wording.
- **Conflict with Kaira's block.** The split figure's caption says "all splits beat
  persistence"; `copernicus_writeup.md` says the U-Net does not beat persistence on that
  dataset when scored per pixel. Different datasets, losses or scoring, probably; ask Eli
  which holds before both appear on one poster.

## How to frame persistence (Eli, 2026-12-18)

- In real gap-filling, a missing pixel often has **no previous day**, because clouds tend
  to stay put. Persistence cannot predict there at all.
- Beating persistence is good, but it is not the bar: the model already takes previous
  days as inputs. The bar is **not losing to persistence**. Losing means the model is
  making prediction *worse* than what it was given (regression toward the mean, or
  introduced artifacts).
- So on the poster: persistence is a **floor**, a sanity check, not the target. Where the
  model falls below it (the coast: it smooths sharp blooms toward the mean, ledger row 6)
  is a real failure and belongs in "Not solved yet". Where persistence has no value to offer
  (~16% of held-out pixels in `loss_fix_update.md`, ledger row 8, tentative), the model's
  fill is the only one available.
- Consequence for the "Tone" item in the follow-up section above: "matches persistence
  overall, falls below it on the coast" is the honest headline; "ahead in open water" is a
  side note.

## Open questions

Items 3 and 4 are for Eli's talk with Troy on 2026-12-18. Poster visual design is undecided: Eli posted design ideas during AGU (Dec 7–11); location to be confirmed.


1. Confirm the board size once the 107th presenter page is posted.
2. Title choice. With workflow-first framing, title 1 fits better.
3. Source of truth: troy-branch notebooks (Dec 10) for results and `main` for the package. Are any troy-branch results superseded by later work on `main` (for example the full-target MSE loss in the global writeup versus the held-out masked loss in `loss_fix_update.md`)?
4. Can Troy and Kaira supply cached outputs (F4, F8, multivariate), or should we re-run on the hub (check `cat /sys/fs/cgroup/memory.max`)?
5. To confirm on the poster: the contact email in the footer, funding/acknowledgements, and
   whether to add an AI-use statement (Eli liked Ilhan's).
6. The "~1%" (pipeline stage 3 text) rests on ledger row 1, whose notebook cells are not yet traced.
