# Data flow: input, caching, and the global strips

A memory aid for Eli, traced 2026-12-17 from `~/mindthegap` `origin/troy-branch`
@ `6b8d7b7` (recipes, notebooks) and `origin/main` @ `4969cfb` (package). It is a
reading of the code, plus (2026-12-18) Troy's answers, the `example-windows-setup/README.md`
run log and the files in his public Hugging Face bucket.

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
  CL --> PREP["prepare_model_data<br/>log CHL, optional standardization<br/>(off in the global run),<br/>± lag-day channels, geo channels,<br/>synthetic clouds = training targets<br/>(still lazy)"]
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
  FIRST -->|"no: very first strip<br/>(strip 1, lon −180…−135)"| SEED["seed + FREEZE tile size, channels,<br/>split, (standardization: off)<br/>→ options.json"]
  FIRST -->|"yes"| LOAD["load frozen options.json<br/>+ running model .keras (weights + Adam)"]
  SEED --> FIT["fit 1 epoch on this strip"]
  LOAD --> FIT
  FIT --> SAVE["save pace_global_region.keras<br/>delete region_cache.zarr"]
  SAVE --> LOOP
  SAVE -.-> EV["eval_region.py (inference only, but on an A10G:<br/>the pixi env is CUDA-only)<br/>strips 1, 4, 7 × 3 dates<br/>each strip: cache → eval_strip.zarr → gap-fill → PNG → delete"]
```

- The model and the cross-strip state live on **disk**, not in memory: one running
  `pace_global_region.keras` plus a frozen `pace_global_region.options.json`.
- The picture on talk p. 13 (and p. 3) is an `eval_region.py` output,
  `eval_strip7_<date>.png`: strip 7 = lon 90…135 °E (Maritime Continent and Australia),
  observed vs gap-filled, date 2024-09-04 (`eval_strip7_2024-09-04.png` in the bucket).
  Troy called the units "standardized", but the run applied no standardization, so the
  colour scale is ln(Chl), mg m⁻³ (see "What the bucket shows"). Redraw in Chl. The code comment calls strip index 6 "45..90 (Indian/Arabian Sea)"; the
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
  Troy did not know why; `options.json` mostly explains it: the data start 2024-03-05
  (the first 4 days lack a full lag window), `split.n_days` is 348 (so about 14 more days
  are absent from the data, not checked whether these are PACE outages), and 0.8 × 348 =
  278.4 rounds down, losing one more.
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

## How the global run was launched (SkyPilot)

Source: `~/mindthegap/example-windows-setup/` on `troy-branch` (README section 6 is the run
log; `pixi.toml` holds the tasks; `recipes/*.yaml` the SkyPilot jobs).

```mermaid
flowchart TD
  LAP["Troy's laptop, pixi env 'default' (sky CLI)<br/>pixi run remote-region-train<br/>= sky jobs launch recipes/region_train.yaml --env-file .env"]
  ENV[".env: HF_TOKEN, HF_BUCKET,<br/>EARTHDATA_USERNAME/PASSWORD,<br/>SKYPILOT_API_* (CloudBank SkyPilot server)"]
  ENV --> LAP
  LAP --> VM["SkyPilot managed job: AWS us-west-2,<br/>1 × A10G, 32+ GB RAM, on-demand, autostop"]
  VM --> SET["setup: install pixi → pixi install -e runtime<br/>→ pip install mindthegap from GitHub main (as of launch)"]
  SET --> RUN["run: pixi run -e runtime region-train-workflow<br/>= region-train (region_train.py, 8 × 8 strip fits)<br/>→ sync-outputs (hf buckets sync outputs → bucket)"]
  RUN --> B["HF bucket TroyRusso/varanasi/outputs/<br/>pace_global_region.keras / .options.json / .pass"]
  B --> EV["pixi run remote-eval-region → eval_region.yaml (A10G)<br/>→ eval_strip*.png → bucket"]
```

Runs recorded in the README:

| Job | What | Machine | Time | Result |
|---|---|---|---|---|
| 306 | Indo-Pacific, streamed from S3 | T4 | crashed at 1h04 | `ExpiredToken`; the reason caching was added |
| 307 | Indo-Pacific `[-45, 30, 20, 180]`, cached | A10G | 5h12m, 50 epochs (6 tiles of 128 × 1600, 192 steps/epoch, ~7.4 min/epoch) | succeeded; model later overwritten by the Sep 4 test |
| — | Whole globe in one go (`train.py`) | L40S | — | host RAM ran out building the channel cube, before training |
| **322** | **Global, region by region** | **A10G** | **~4h20m, all 8 passes** | **succeeded: the model in the bucket** |
| 324 | Per-strip evaluation images | A10G | — | the 9 `eval_strip*.png` |

- README: "checked visually only; gap-fill skill against persistence was not measured", and
  "Nothing has been run since" (Sep 2026).
- **Why the token expires:** the package fetches the NASA S3 credential once
  (`earthaccess.get_s3_credentials`) and hands it to Icechunk as fixed values, so it is never
  renewed. Caching works around that. Whether streaming would be fast enough with a
  renewing token "was never measured" (README). A candidate lesson or next step.
- `eval_region.py` says it runs on CPU, but the pixi `runtime` env is CUDA-only and will not
  install without a GPU, so job 324 used an A10G. Redrawing on this hub would use the hub's
  Python, not pixi.
- Launching needs a sign-in to the CloudBank SkyPilot server, which now requires GitHub and
  does not yet include Troy (his note, 2026-12-17).

## What the bucket shows (checked 2026-12-18)

`hf://buckets/TroyRusso/varanasi` is **public** (51 files, ~120 MB, last change 2026-09-09).
It is a bucket, not a model repo: there are no Hugging Face model repos under Troy or the org.
Listing: `https://huggingface.co/api/buckets/TroyRusso/varanasi/tree?recursive=true`; files
download from `https://huggingface.co/buckets/TroyRusso/varanasi/resolve/outputs/<file>`.

| Files | What |
|---|---|
| `pace_global_region.keras` (26 MB), `.options.json`, `.pass` (= `8`) | the global model, Sep 9, all 8 passes done |
| `eval_strip{1,4,7}_{2024-05-03,2024-09-04,2025-01-05}.png` | the 9 strip images; the talk picture is strip 7, 2024-09-04 |
| `gapfill_2024-03-15` … `gapfill_2025-02-15` (12, Sep 3) | the finished Indo-Pacific model's 12 monthly images (Troy: still good) |
| six `gapfill_*` from Sep 4 (03-09, 05-08, 07-08, 09-02, 10-31, 12-27) | overwritten by the 3-epoch test, as Troy said |
| `pace-unet-bundle/` (model, options, metrics, README), `pace_checkpoint.*`, `region_model.keras` (Sep 4) | the 3-epoch Indo-Pacific test (`epochs_run: 3`, val fake-cloud MAE 0.221). **The one published bundle is this test, not a model to cite.** The finished Indo-Pacific model is gone. |

From `pace_global_region.options.json`:

- **Grid 0.1° (~11 km)**: bounds −69.95 … 69.95 °N, strip 1 −179.95 … −135.25 °E
  (1400 rows × ~450 columns per strip). Not 4 km.
- **No standardization**: every mean 0, std 1, `applied: False`; `std_target: False`. The
  only transform is the natural log. Model inputs/outputs and the strip images are ln(Chl);
  `exp` gives mg m⁻³.
- Tiles 1400 × 152 px (full strip height), overlap 16, batch 8, lr 0.001, Adam.
- Loss `mse`, target `full_target` (see "Things to check").
- Synthetic clouds: `synthetic_bank`, 40% coverage, `cloud_blob_sigma` 6, `cloud_time_sigma` 2.
- 18 input channels: observed CHL, ±4 lag days, day of year (sin, cos), x/y/z position, four
  flags (estimate, unavailable, observed, land).
- Split: 278 train / 69 val dates listed in full; data 2024-03-05 → 2025-03-01; seed 2111857177.

Since the bucket is public, the global model can be pulled to this hub (us-west-2, so PACE
reads work) to redraw the strips in Chl or to score the untouched second year against
persistence, strip by strip. Not done yet.

## Things to check (not resolved)

- **Tile size and split come from strip 1 only** (the central Pacific), then are reused
  for all strips. (Standardization would have too, but it was off.)
- **Resolution: settled, 0.1° (~11 km).** Ledger row 10 in `NOTES.md` still says "global
  4 km" and needs correcting.
- **Loss.** `options.json` says `fit.loss: mse` on `full_target`, which looks like the old
  full-field loss rather than the hidden-pixel loss; not confirmed in the code.
- **Which ~14 days are absent** from the 2024-03-05 → 2025-03-01 PACE record.
- **Seams.** Training is per strip, but prediction is also per strip, so "no seams" in a
  single-strip image says nothing about strip edges. A cross-strip map would be needed to
  show that.
- nb3 tried xbatcher's own batch cache (`cache=`), which errored on the hub; not used.
