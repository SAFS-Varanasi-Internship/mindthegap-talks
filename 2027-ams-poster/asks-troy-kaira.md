# What to ask Troy and Kaira (AMS poster)

For Eli's conversations starting 2026-12-18. The poster prints at 42 × 68 in, so
each figure must be redrawn at 300 dpi; the images in the summer talk PDF are
≤ ~2000 px wide (≤ ~130 dpi at poster size) and serve only as stand-ins.
The hub the poster is built on has no GPU, so we cannot retrain models here;
we need saved results or model files. Page numbers refer to
`2026-Summer/Varanasi Internship Presentation Summer 2026 (1).pdf`.
Details per figure: `NOTES.md`, section 5a.

Everything below was checked against `~/mindthegap` `origin/troy-branch` @ `6b8d7b7`
(2026-12-10), the newest push on GitHub as of 2026-12-17.

## Troy

Answered 2026-12-17: `answers-troy.md`; implications in `NOTES.md`.

1. **Anything newer than Dec 10?** Eli heard he added more; nothing past `6b8d7b7`
   is on GitHub. Is there unpushed work, or results kept somewhere else?
2. **Global model** (talk pp. 3 and 13: the global strips, observed vs filled).
   Can he share the model checkpoint `pace_global_region.keras` and
   `pace_global_region.options.json` from his Hugging Face bucket (`HF_BUCKET` in
   `example-windows-setup/recipes/eval_region.py`)? With them we can redraw the
   strips on a CPU at print resolution. Which dates and strips does he consider the best examples?
3. **Tiling artifact** (pp. 11, 12, 37; nb11 `11-Tile_Size_Sweep.ipynb`). The saved
   predictions per tile size (88/112/128/160 px/whole) for the Oman 4 km days, or
   `copoman_fills.png` re-saved at ≥ 300 dpi.
4. **Temporal leak** (pp. 10, 42). The four result files `pace_ac/nd{0,1}_ts{0,1.5}.json`
   from nb7 cells 36–38, and the script that drew the bar chart (it is not in the repo).
   Confirm the setup on the poster: PACE Arabian Sea, 3-day composites, 40% synthetic
   coverage, `time_sigma` 1.5, one seed.
5. **Patch strategies, 5 seeds** (p. 34; nb6 `6-Spatial_Seed_Robustness.ipynb`, outputs
   cleared). The per-seed results behind 0.273 / 0.279 / 0.308 / 0.311 / 0.316.
6. **"Pipeline is sound" ~1%** (p. 32; nb4 `4-Model_Comparison.ipynb`). This is one of the
   poster's three headline numbers. Which cell or table gives "per-day error agrees within ~1%"?
7. **Which results are current?** The writeups after the talk (`loss_fix_update.md`,
   `ablation_report.md`, `global_pipeline_writeup.md`) change the loss (hidden pixels
   only vs full field) and report the U-Net roughly tied with persistence on daily
   data. The poster's "Not solved yet" box uses those numbers: are they the ones to show?
8. **Error vs gap size** (`loss_fix_update.md`: U-Net 0.12 → 0.32 as the synthetic cloud σ
   goes 4 → 20 px; persistence flat at ~0.195; nearest neighbor). The poster uses this
   as the "scale" result (abstract item 4). Where is the code, and would he re-run it with seeds?
9. **PACE swath vs cloud masks** (pp. 9, 39: observed / real gaps 52% / shape-filtered 13% /
   synthetic 40%). Date and region, so we can redraw it from the PACE Icechunk store.
10. **A picture of the thing:** is there a good single-day before/after he likes for the
    top-left "why it matters" figure?
11. OK to list him as Troy Russo, UW Departments of Statistics and Mathematics (as in the abstract)?

## Kaira

Checked 2026-12-18: **none of her split or training-data work is on GitHub**
(`kaira-repo-summer2026` is empty; her only org commits are the multi-target code in
mindthegap PR #61). **It is on the hub**, in her home folder
`/home/jovyan/allusers/kai-2d110/` (Eli pointed there). Read-only findings below; nothing
there was changed or copied.

**Where:** `backup/2-U_Net-Streaming_Version.ipynb` (Aug 20; the copy in
`mindthegap/book/` is the same notebook), run files in `mindthegap/book/runs/`
(`{contiguous,blocked,random_days}.keras`, `*_idx.npz` train/val/test indices,
`*_hist.pkl`, `results.pkl`; plus three `contiguous_val{end,mid,first}` variants), a
pre-built standardized cube `mindthegap/book/ds_std_fast.zarr`, and a write-up outline
`mindthegap/book/untitled.md`. She ran it against an editable install of her own
`~/mindthegap` checkout (July API: `build_standardized_lazy`, `prev_day_CHL`), which has
uncommitted edits to `data.py` and `viz.py`.

**Answers to items 1–3 from the notebook:**

- **Dataset and region:** Copernicus/CMEMS ocean-colour Chl, Arabian Sea 31–5°N, 42–80°E,
  104 × 152, log Chl, standardized; `IO_rechunked.zarr` (shared-public). Predictors include
  wind, SST and air temperature as well as Chl and prev/next-day Chl. Scored as fake-cloud
  MAE (hidden pixels only) in **standardized units**, so not comparable with Troy's numbers.
- **Split comparison** (2 years, 2015–16, 730 days; her methods cell, each scheme scored on
  its own test days): contiguous U-Net 0.221 vs persistence 0.367; blocked 0.267 vs 0.462;
  random days 0.205 vs 0.449 (she calls random days "deliberately the leakage ceiling").
  The 2021–22 "unseen years" curves (talk p. 14) come from cells 44–50; their outputs are
  cleared, but the saved models and indices make them recomputable on CPU.
- **Training data** (talk p. 15): the code has since changed. Cell 12 now sweeps
  1500/2000/2500 days from a 7-year span and ended in an error; cell 18 sweeps 500–3500 days
  from a 10-year pool and printed only 500 d 0.226, 1000 d 0.216, 1500 d 0.207. **The 1/3/5/7-year
  figure on p. 15 has no surviving code or output**; only the design can be inferred.

**`ds_std_fast.zarr` is the one data file needed (checked 2026-12-18).** It holds 2010–2022
(4748 days, 917 MB, 13 channels + `CHL`), written in cell 21 from the same
`build_standardized_lazy(ds_cropped, …, 2015, 3, standardize_chl=True)` call. Compared
value by value, it is **identical** (max difference 0.0, fake-cloud flags included) to the
arrays the split models were actually trained and scored on: `X_all.npy`/`y_all.npy`
(2015–2019; the splits use the first 730 days, 2015-01-01 → 2016-12-30) and
`X_new.npy`/`y_new.npy` (2021–22). The day-count sweeps (cells 14–24) read the Zarr directly.

- Channel order the models expect (the build order, **not** the Zarr's stored alphabetical
  order): `u_wind, v_wind, sst, air_temp, sin_time, cos_time, masked_CHL, prev_day_CHL,
  next_day-CHL, land_flag, real_cloud_flag, valid_CHL_flag, fake_cloud_flag`; NaN → 0.
- The three split models (`runs/{contiguous,blocked,random_days}.keras`, Jul 28) are
  **Chl-only: 9 channels**, i.e. the list above without the first four (`X2[..., 4:]`).
  The `contiguous_val{end,mid,first}` models (Jul 22) take all 13.
- So reproducing p. 14 needs: the Zarr + those three models + `runs/*_idx.npz`, and
  persistence scored Troy's way (Eli, 2026-12-18: only where yesterday exists, U-Net on the
  same pixels).

**Problems to raise with Kaira and Eli before any of this goes on the poster:**

1. **Persistence is scored differently from Troy's.** Inputs go through `np.nan_to_num`, so
   where yesterday is missing, `prev_day_CHL` is 0 (the mean, in standardized units), and
   persistence is scored on *all* hidden pixels. So her "persistence" is yesterday where it
   exists and the long-term mean elsewhere. Troy's gap-size run did the opposite (persistence
   only where yesterday exists). This likely explains "all splits beat persistence" vs Troy's
   "hard to beat". (Read from the code; not re-run.)
2. **Her 2021–22 persistence number is unstable.** Cell 48 printed 0.675; cell 51 printed
   0.367 with her own comment "<-- must NOT be 0.367", and cell 53 recomputed 0.3670 on
   arrays she confirmed were different. Unresolved in the notebook.
3. **Pre-loss-change, old pipeline**, single seed, and the split schemes test on different
   days (only 5 test days are shared by all three; cell 56).

1. **Train/val/test split comparison** (p. 14: random days vs contiguous vs blocked,
   daily error on unseen years 2021–2022). Where are the notebook and results? Nothing is
   in the repo (her merged PR #61 touched only package code).
2. **How much training data helps** (p. 15: 1/3/5/7 years, 250–1000 days, 15-day rolling MAE).
   Same question: notebook, data source, and results.
3. For both: which dataset and region (IO.zarr? Copernicus?), and the main numbers to
   quote (for example, the error reduction from 1 to 3 years).
4. OK to list her as Kaira Nair, UW Applied and Computational Mathematical Sciences (as in the abstract)?

(The multivariate U-Net, pp. 16 and 43–47, and DINCAE, p. 6, are **not** on the poster; Eli, 2026-12-17.)

## Eli to decide

- (Decided: Kaira's pp. 14–15 **are** on the poster.)
- Contact email for the footer; funding and acknowledgements; an AI-use statement?
