# Data flow: input, caching, and the global strips

A memory aid for Eli, traced 2026-12-17 from `~/mindthegap` `origin/troy-branch`
@ `6b8d7b7` (recipes, notebooks) and `origin/main` @ `4969cfb` (package). It is a
reading of the code, not of run logs.

## Short answer

- **The package itself never writes to disk unless asked.** `mtg.cache_locally(ds, path=None)`
  is a no-op by default; with a `path` it does `ds.to_zarr(path)` then `xr.open_zarr(path)`.
  Training batches are otherwise streamed lazily: xarray/Dask → xbatcher tiles →
  `tf.data.from_generator` (`model.py` `make_generator`).
- **On the SkyPilot GPU runs, caching is always on.** Each run writes the region to a local
  Zarr on the VM's disk first, then trains from that. The reason was the NASA S3 token:
  it expires after about 1 h, and streaming re-reads PACE chunks for the whole run, so
  multi-hour runs died with `icechunk ExpiredToken` (`recipes/train.py` comments).
- **On the hub notebooks, mostly streaming**, with two one-time local writes: nb7 caches the
  PACE Arabian Sea 3-day composites to `pace_arabsea_3day.zarr`; nb4 writes the standardized
  cube once (`SHARED_ZARR`) so all four pipelines read identical data.

## Flowchart

```mermaid
flowchart TD
  subgraph SRC["Sources (cloud)"]
    P["PACE OCI L3M CHL<br/>virtual Icechunk on source.coop<br/>→ bytes in NASA S3, us-west-2 only<br/>(earthaccess token, ~1 h)"]
    C["Copernicus Arabian Sea<br/>IO.zarr / 2015_3_ArabSea.zarr<br/>(GCS, public)"]
  end

  P --> DD["mtg.demo_data('pace', region, time)<br/>lazy xarray, nothing read yet"]
  C --> DDc["demo_data('io' …) / open_zarr<br/>lazy"]

  DD --> Q{"Where is it running?"}
  Q -->|"hub notebook (nb7)"| N7["resample to 3-day composites<br/>to_zarr → pace_arabsea_3day.zarr<br/>(local, one time)"]
  Q -->|"SkyPilot VM"| CL["cache_locally(rechunk time=1)<br/>to_zarr → local Zarr on VM disk<br/>(inside the 1 h token window)"]
  DDc --> PREP

  N7 --> PREP
  CL --> PREP["prepare_model_data<br/>log CHL, standardize (frozen stats),<br/>± lag-day channels, geo channels,<br/>synthetic clouds = training targets<br/>(still lazy)"]
  PREP --> XB["xbatcher tiles → tf.data generator<br/>streamed batch by batch"]
  XB --> GPU["U-Net fit on GPU"]
  GPU --> OUT["outputs/: model .keras + options.json + PNGs<br/>→ hf buckets sync to Troy's HF bucket"]
```

## How the region strips worked (the global model and the picture)

The whole-globe run (`train.py`, region −70…70 °N, all longitudes, one year) ran the
32 GB VM out of host RAM building the whole-globe channel cube, before training started.
So the global model was trained **one longitude strip at a time**:

```mermaid
flowchart TD
  CFG["region_config.py<br/>band −70…70° lat, 2024-03-01 → 2025-03-01<br/>8 strips × 45° lon, 4 prev + 4 next lag days"]
  CFG --> LOOP["region_train.py: 8 passes × 8 strips = 64 fits"]
  LOOP --> W["train_one_strip.py, in a fresh subprocess<br/>(a long-lived process leaked TF memory → OOM)"]
  W --> L["earthaccess login (new token per strip)<br/>demo_data('pace', strip box)"]
  L --> RC["cache_locally → region_cache.zarr (~0.2 GB)"]
  RC --> FIRST{"options.json exists?"}
  FIRST -->|"no: very first strip<br/>(strip 1, lon −180…−135)"| SEED["seed + FREEZE standardization,<br/>tile size, channels, split<br/>→ options.json"]
  FIRST -->|"yes"| LOAD["load frozen options.json<br/>+ running model .keras (weights + Adam)"]
  SEED --> FIT["fit 1 epoch on this strip"]
  LOAD --> FIT
  FIT --> SAVE["save pace_global_region.keras<br/>delete region_cache.zarr"]
  SAVE --> LOOP
  SAVE -.-> EV["eval_region.py (CPU, inference only)<br/>strips 1, 4, 7 × 3 dates<br/>each strip: cache → eval_strip.zarr → gap-fill → PNG → delete"]
```

- The model and the cross-strip state live on **disk**, not in memory: one running
  `pace_global_region.keras` plus a frozen `pace_global_region.options.json`.
- The picture on talk p. 13 (and p. 3) is an `eval_region.py` output,
  `eval_strip7_<date>.png`: strip 7 = lon 90…135 °E (Maritime Continent and Australia),
  observed vs gap-filled, plotted in **standardized** units (hence Troy's note to redraw
  in Chl). The code comment calls strip index 6 "45..90 (Indian/Arabian Sea)"; the
  arithmetic gives 90…135, which matches the map.
- Evaluation also goes strip by strip because a whole-globe gap-fill would rebuild the
  same cube that ran out of memory.

## Global model training schedule (confirmed by Troy, 2026-12-18)

Troy's description, checked against `region_train.py` and `train_one_strip.py`:

1. Read strip 1 from PACE (S3, through the virtual Icechunk store), cache it to a local
   Zarr, train **one epoch** on it, save the model, delete the cache.
2. Do the same for strip 2, then 3 and so on to strip 8, continuing from the saved model.
3. That is one pass over the globe. Start again at strip 1 (re-read and re-cached,
   since nothing is kept between strips) and repeat: **8 passes × 8 strips = 64
   one-strip epochs**, i.e. 8 epochs over the globe.

Details:

- **Split: 278 training days, 69 validation days (80/20, random), per strip** (Troy).
  The split is chosen once, on strip 1, and its dates are saved in `options.json`
  (`split.train_dates`, `split.val_dates`), so every strip uses the **same days**. The year
  has 366 days (2024-03-01 → 2025-03-01); 278 + 69 = 347, so 19 days are in neither set.
  Troy does not know why (2026-12-18). Guesses, not checked: the lag-window edges (4 days
  at each end have no full window) or the random sampler's minimum day spacing.
- No test set was defined, and the model was never compared with persistence, so for now
  it shows "it scales", not "it works better" (Troy's answer 7). **But a test period
  exists:** PACE has about two years of data and training used only the first year
  (2024-03-01 → 2025-03-01). Every day after that was never trained or validated on, so it
  can serve as a held-out test year (Troy, 2026-12-18). Scoring the model on it, against
  persistence, is possible but has not been done.
- Weights and the Adam optimizer state carry from strip to strip through
  `pace_global_region.keras`. If the compiled load fails, it falls back to weights only
  with a fresh optimizer (the code allows it; whether it happened is not known).
- No early stopping: all 64 fits run.
- Resumable: after each full pass the pass number is written and `outputs/` is copied to
  the Hugging Face bucket.
- Poster wording: "8 passes over the globe, one 45° strip at a time (64 one-strip epochs)",
  not "64 epochs".

## Things to check (not resolved)

- **Standardization and tile size come from strip 1 only** (the central Pacific),
  then are reused for all strips. Fine as an engineering shortcut, but worth knowing if
  someone asks why the global stats look the way they do.
- **Resolution.** `_load_pace` on `main` opens group `daily/0p1deg` (0.1°, ~11 km).
  Ledger row 10 says "global 4 km". The VMs pip-install `main` at launch, so the run used
  whatever `main` was in September; confirm with Troy or from `options.json`.
- **Seams.** Training is per strip, but prediction is also per strip, so "no seams" in a
  single-strip image says nothing about strip edges. A cross-strip map would be needed to
  show that.
- nb3 tried xbatcher's own batch cache (`cache=`), which errored on the hub; not used.
