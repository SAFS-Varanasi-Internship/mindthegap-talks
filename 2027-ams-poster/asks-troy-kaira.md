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

Checked 2026-12-18: **none of her split or training-data work is on GitHub.**
`SAFS-Varanasi-Internship/kaira-repo-summer2026` is empty (no commits). Her only commits
anywhere in the org are the multi-target package code merged in mindthegap PR #61
(Aug 20–21). `Summer-2026` holds only the talk PDF, proposal and abstract; her personal
account `kai-110` has no related repo; no notebooks in `/home/jovyan/shared-public/mindthegap`.
So item 1 below also means: please push the notebooks (and results) somewhere we can read.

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
