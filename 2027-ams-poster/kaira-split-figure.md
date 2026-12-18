# Kaira's split figure (talk p. 14): exactly what was done, and how to redo it

Reconstructed 2026-12-18 from `/home/jovyan/allusers/kai-2d110/backup/2-U_Net-Streaming_Version.ipynb`
(cells 34, 44–50), her `runs/` files, `ds_std_fast.zarr`, and mindthegap history
(`create_zarr.py` @ `6f10d1f`, 2026-07-14, the code that built her channels). Items marked
**(data)** were checked against her saved arrays, not just read from code.

## What the figure claims

Talk p. 14: three ways of splitting the same two years into train / validation / test give
models that, scored on two later years nobody trained on (2021–22), perform about the same;
random days slightly best. All three sit below the persistence line.

## What was actually done

**Data.** Copernicus/CMEMS Chl, Arabian Sea 31–5°N, 42–80°E, cropped to 104 × 152
(`/home/jovyan/shared-public/mindthegap/data/IO_rechunked.zarr`). Target = log Chl of the L3
(observed) field, standardized with stats from 2015–2017.

**Inputs: 9 channels, Chl only** (the split models dropped wind, SST and air temperature):
`sin_time, cos_time, masked_CHL, prev_day_CHL, next_day-CHL, land_flag, real_cloud_flag,
valid_CHL_flag, fake_cloud_flag`; NaN → 0 everywhere.

**Synthetic clouds.** The real cloud mask from **10 days later**, punched into today's
observations (`create_zarr.py` @ `6f10d1f`: `day_shift_flag` = cloud flag rolled by 10 days).
`fake_cloud_flag` = ocean pixels that are neither real cloud nor still visible **(data:
always inside clear ocean; 11–27% of ocean on the days checked)**. Because the fake mask comes
from a different day, it is unrelated to yesterday's clouds, so yesterday is usually visible
under today's fake cloud: the "independent clouds" case Troy showed leaks (ledger row 5).

**Neighbour days.** `prev_day_CHL` / `next_day-CHL` = the observed Chl on t−1 / t+1 (real gaps
only, no fake clouds) **(data: equal wherever both exist)**.

**Model and loss.** The notebook's own `UNet`, `loss='mse'` on the **whole field** (target with
real gaps set to 0), Adam, batch 8, ≤ 50 epochs, EarlyStopping(patience 10, restore best).
This is the pre-loss-change setup. One seed.

**Splits** (2015-01-01 → 2016-12-30, 730 days, from `X_all[:730]`, cell 34; indices saved in
`runs/*_idx.npz`):

| Split | Train / val / test days | Rule |
|---|---|---|
| contiguous | 510 / 100 / 100 | days 0–509 / 520–619 / 630–729 (10-day gaps) |
| blocked | 389 / 123 / 118 | 24 calendar-month blocks shuffled (seed 42): 16 train, 4 val, 4 test; training days within ±10 days of any val/test block removed |
| random days | 510 / 110 / 110 | all 730 days shuffled (seed 42) |

(The within-2015–16 test days are not used in the figure.)

**Scoring on 2021–22** (cells 47–50): `X_new.npy` = the same build for 2021-01-01 → 2022-12-31
(730 days) **(data: identical to `ds_std_fast.zarr`)**. Per day: MAE between prediction and
truth on fake-cloud pixels (days with ≥ 50 such pixels). Top panel: daily MAE; bottom: 15-day
rolling mean. Units: standardized log Chl.

**Persistence as drawn:** `prev_day_CHL` with NaN → 0 (the mean), scored on **all** fake-cloud
pixels, so where yesterday is missing persistence is charged with predicting the mean. Its
2021–22 value was unstable in the notebook (0.675 in one cell, 0.367 in another). **Eli
(2026-12-18): score persistence Troy's way**: only on hidden pixels where yesterday exists,
with the U-Net on the same pixels.

## Caveats to carry on the poster

- One seed per split; training sets differ in size (blocked has 389 days vs 510).
- Old cloud method (10-day-shifted mask, temporally independent) and full-field loss:
  pre-loss-change, so its numbers must not sit next to Troy's current ones.
- Standardized units; not comparable with the PACE numbers.

## How to redo it

**A. Re-score her saved models (recommended for the poster).** CPU only, minutes:
load `runs/{contiguous,blocked,random_days}.keras` (input 104 × 152 × 9), feed 2021–22 from
`ds_std_fast.zarr` (channel order above; stored order is alphabetical, so reorder), then per
day compute U-Net and persistence MAE on fake-cloud pixels **where `prev_day_CHL` is not NaN**,
and separately U-Net MAE where it is NaN. Plot daily + 15-day rolling, persistence grey. Shows
what she found, with a fair baseline, using the exact models from the talk.

**B. Clean re-run with current mindthegap (optional).** `demo_data` on the same region →
`prepare_model_data` with the current synthetic-cloud bank (time-correlated clouds),
`n_temporal_lags=1`, hidden-pixel loss → three splits (`split_mode="random"`; contiguous and
blocked through `"manual"` or explicit `train_dates`/`val_dates`) with equal training sizes and
several seeds → score 2021–22 as in A. Answers the question with current methods, but it is
new work: 3 splits × seeds × ≤ 50 epochs needs a GPU (SkyPilot) or a long CPU run.

## Clean re-run (Eli, 2026-12-18): chosen over re-scoring

Eli wants the comparison redone from scratch with the poster's own methods, fitting new
models on her GPU. Script: `poster/scripts/compute_split_rerun.py` (writes
`poster/data/split_rerun/`; model files are git-ignored). The figure script comes after
the results.

What it keeps from Kaira: the question, the data (Copernicus Arabian Sea, 0.25°), the
2015–16 pool, the three split types, the unseen test years 2021–22.

What it changes, and why:

| Choice | Kaira (Jul 2026) | Re-run | Why |
|---|---|---|---|
| Synthetic clouds | real mask from 10 days later (independent of yesterday) | package bank: 40%, σ 6 px, time σ 2 (persist) | same clouds as the rest of the poster; avoids the leak |
| Loss | MSE on the whole field | hidden pixels only (`fakecloud_mse`) | Troy's current setup; the package's `fit_model` default (`masked_mse`, observed + hidden) is overridden explicitly |
| Inputs | 9 channels incl. old flags | package channels, log Chl, ±1 lag day, no weather | current pipeline; matches PACE (Chl only) |
| Train / val size | 510 / 510 / 389 train | 400 train, 100 val for every split | differences come from *which* days, not how many |
| Seeds | 1 | 3 per split (9 fits) | seed noise was ~5% elsewhere (ledger row 2) |
| Test clouds | baked per day | one fixed draw shared by all models | every model scored on the same pixels |
| Persistence | yesterday or the mean, all hidden pixels | only hidden pixels where yesterday exists; U-Net on the same pixels; U-Net separately where yesterday is missing | Eli's rule (persistence is a floor) |
| Units | standardized log Chl | natural-log Chl | `std_target` off, as in the global model |

Split rules: contiguous = last 100 days validate, the 400 days ending 10 days earlier
train; blocked = 4 shuffled calendar months hold validation (100 days drawn), training
drawn from the other months minus ±10 days around them; random days = shuffle, no buffer.

Status: written against `main` @ `4969cfb`, **not yet run** (this hub has no TensorFlow).
Run `python compute_split_rerun.py --smoke` first, then the full run.
