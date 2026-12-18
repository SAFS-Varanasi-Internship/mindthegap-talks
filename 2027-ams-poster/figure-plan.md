# Figure plan: what we can redraw now (2026-12-18)

Supersedes the "Data needed" column of `NOTES.md` §5/§5a where they differ. Written after
finding Troy's public Hugging Face bucket and the shared models on this hub. Nothing below
has been run yet. Rules unchanged: one `poster/scripts/fig_*.py` per figure at print size
(300 dpi); slow work in `poster/scripts/compute_*.py` writing to `poster/data/`; every
number in the ledger.

## What changed

- **The global model is public**: `pace_global_region.keras` + `.options.json` in
  `hf://buckets/TroyRusso/varanasi/outputs/` (download URLs in `data-flow.md`). No wait on Troy.
- **This hub is in us-west-2**, so PACE reads from NASA S3 work here; `~/.netrc` exists for
  the Earthdata login (not opened).
- **Troy's tile-sweep models and inputs are on this hub** in
  `/home/jovyan/shared-public/mindthegap/`: `models/copoman176x240_{88,112,128,whole}px_bs12.keras`
  (also `copart…`, `artUP_…`, `tilesweep_…`), `cache/copoman176x240.npz` (the Oman input),
  `flags/copoman176x240_*.json`; plotting code nb11 cells 13 and 19. CPU inference on
  176 × 240 frames is trivial.
- The global model's grid is **0.1°** and its values are **ln(Chl)**, not standardized
  (`data-flow.md`). `exp` gives mg m⁻³.

## Environment (needs Eli's OK to install)

The hub's Python has xarray, icechunk 2.3.1, earthaccess 0.19 and cartopy, but **no
TensorFlow, Keras, xbatcher or mindthegap**. Plan: a venv from `$NB_PYTHON_PREFIX/bin/python`
with what the training VMs used (`example-windows-setup/pixi.lock`): `tensorflow-cpu` 2.21
(Keras 3.15), `xbatcher` 0.4, and `mindthegap` from GitHub at `main` `4969cfb` (2026-09-03,
the code the Sep 9 global run installed; bundle metadata says version 0.2.1). Add these to
`poster/requirements.txt` (or a separate `requirements-models.txt`, since rendering does not
need them) and test in a clean venv. Memory cap 3.9 GB, 4 CPUs: work one strip at a time.

## Figure by figure

| Poster spot | Figure | Plan | Needs | Status |
|---|---|---|---|---|
| Top left, Before | **Global PACE Chl *a*, one day**: swaths + clouds | Read one day of `chlor_a` (0.1°, −70…70°) from the PACE Icechunk store; plot ln or log10 Chl, land grey, gaps white; Robinson or plate carrée | store + Earthdata; no model | **doable now** (no TF needed) |
| Top left, After | **Same day, filled by the global model** | For each of the 8 strips: `demo_data('pace', strip, ±4 days around the date)` → `prepare_model_data(mode='gapfill')` with the frozen `options.json` → `gapfill_std` → `exp` → stitch. Same projection/colour scale as Before. Pick a date in the **second, untouched year** (after 2025-03-01) so it is a true out-of-sample fill; say so in the caption. | venv + global model | doable; check seams at strip edges (if visible, rerun with strips offset by 22.5° and blend, or show honestly) |
| Stage 1 | Datacube | `fig_datacube.py` | — | **done** |
| How it learns | U-Net schematic (stand-in p05) | redraw natively, no logo | none | to do |
| Self-supervised | Observed + flags, PACE Arabian Sea (stand-in p40) | read one PACE day (2025-11-10, 31–5°N 42–80°E) from the store; make synthetic clouds with `mindthegap` (`synthetic_cloud_cube`, the nb7 settings); colour real gaps / synthetic / observed as in the text | venv (mindthegap) + store | doable |
| Stage 2 | Synthetic clouds | `fig_synthetic_clouds.py` | — | **done** |
| Stage 2 (optional) | Temporal leak: 21% vs 4% | bars need the four nb7 JSONs (Troy, "on the Hub"; not yet found). Fallback: state the two percentages in text (ledger row 5) | Troy | waiting |
| Stage 2 | Kaira: split schemes + errors on 2021–22 | schemes diagram: redraw natively. Error curves: recomputable on CPU from her saved models, indices and `ds_std_fast.zarr` (`/home/jovyan/allusers/kai-2d110/mindthegap/book/`, see `asks-troy-kaira.md`), **after** her persistence scoring is settled | Eli/Kaira on persistence; venv (TF) | blocked on the persistence question |
| Stage 2 | Kaira: how much training data (p. 15) | no surviving code or output for the 1/3/5/7-year figure; would need a re-run (GPU) or cut to a text statement | Kaira | likely cut or text only |
| Stage 3 | **Tiling artifact**, Oman, 88/112/128/whole px (stand-in p37) | port nb11 cell 19: load `cache/copoman176x240.npz`, run the four `copoman…` models, plot fills for the same two days; confirm the region/resolution from the flags JSON before writing the caption ("Copernicus 4 km") | venv (TF) + shared files | **doable now** |
| Stage 4 | Global training (stand-ins p03/p13 strips) | Replace the two standardized strip images: either (a) a strip-layout diagram (8 × 45° strips × 8 passes, one cached at a time) since the After map already shows the result, or (b) the same strips redrawn in Chl from the After run. Recommend (a) | none / After run | to decide |
| Package & gap-fill | Code block | — | — | done |
| Not solved yet | (text) | reword per "How to frame persistence" in `NOTES.md` | Eli on persistence questions | to do |
| Header | QR | `qr_code.py` | — | done |

## Optional new evidence (ask Eli first)

**Score the global model on the untouched second year, against persistence.** Strip by strip,
for a sample of test-year days: hide observed pixels with the same synthetic clouds the model
trained with (`mode='test'`), predict, and report (1) U-Net vs persistence on pixels where
yesterday exists (the floor test), (2) U-Net alone where yesterday is missing. Same pixels for
both methods (the fix Troy named for the gap-size run). CPU only; time one strip-day first to
size it. This would turn the global block from "it scales" into a scored result, or show where
it falls below persistence. It is new analysis, so it needs a ledger row and Eli's go-ahead.

## Order of work (suggested)

1. Venv + clean-install test (needs OK for the installs).
2. Before map (no TF) and pick the After date with Eli.
3. After map (global model), check the seams.
4. Tiling-artifact figure from the shared files.
5. Self-supervised panels, U-Net schematic, strip-layout diagram.
6. Kaira's figures when her results arrive; leak bars if Troy's JSONs turn up.
7. Optional: test-year scoring.
