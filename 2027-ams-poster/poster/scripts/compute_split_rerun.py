"""Clean re-run of Kaira's split comparison (talk p. 14) with the current package.

Question: does the way the training years are split into train / validation
(contiguous, calendar-month blocks, random days) change how well the model fills
gaps in later years nobody trained on?

Design (see ../../kaira-split-figure.md, "Clean re-run"):

- Data: Copernicus Chl, Arabian Sea 5-31 N, 42-80 E, 0.25 deg (the dataset of
  Kaira's original run). Pool = 2015-2016; test = 2021-2022 (never seen).
- Inputs and clouds: mindthegap defaults, the same as the rest of the poster:
  log Chl, 1 lag day each side, synthetic clouds from the packaged bank
  (coverage 0.4, blob sigma 6 px, time sigma 2: clouds that persist).
- Loss: hidden pixels only (``fakecloud_mse``), the "after the loss change"
  setup Troy's current results use. The package's ``fit_model`` default
  (``masked_mse``, observed + hidden pixels) is NOT used; see LOSS below.
- Splits get the same number of training and validation days, so differences come
  from *which* days, not how many. Contiguous and blocked splits keep a 10-day buffer
  between training and validation days; random days has none (the leaky case).
- Several seeds per split (model init, clouds, and the random/blocked draws).
- Scoring on 2021-2022 with ONE fixed test cloud draw shared by every model.
  Per day, on hidden pixels where yesterday's observation exists: U-Net MAE and
  persistence MAE on the same pixels (Eli, 2026-12-18: persistence is a floor,
  scored only where it can predict). Separately: U-Net MAE where yesterday is
  missing. Units: natural-log Chl (std_target is off).

Runs on a GPU machine with mindthegap (main @ 4969cfb or later), TensorFlow and
access to the data (``--dataset io-shared-public`` on the JupyterHub, or
``indian-ocean`` for the public GCS copy). ``--smoke`` runs a tiny version
(few days, 1 epoch, 1 seed) to check the plumbing, on CPU if need be.

Writes, under data/split_rerun/ (or --out):
  {split}_s{seed}/model.keras, options.json, history.json, test_daily.csv
  test_daily_all.csv   one row per (split, seed, day)
  summary.csv          one row per (split, seed): means over test days
  run.json             the configuration and package version
"""

import argparse
import copy
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

REGION = [5.0, 31.0, 42.0, 80.0]          # lat_min, lat_max, lon_min, lon_max
POOL = ("2015-01-01", "2016-12-31")       # the two years the splits divide
TEST = ("2021-01-01", "2022-12-31")       # unseen years
N_LAGS = 1                                # yesterday + tomorrow as inputs
N_TRAIN = 400                             # training days, every split
N_VAL = 100                               # validation days, every split
BUFFER = 10                               # days kept out between train and val
SEEDS = [0, 1, 2]
TEST_CLOUD_SEED = 20210101                # one test cloud draw for all models
MIN_PIXELS = 50                           # skip test days with fewer hidden pixels
LOSS = "hidden"                           # "hidden" (fakecloud_mse) or "package" (masked_mse)
SPLITS = ("contiguous", "blocked", "random_days")


# ---------------------------------------------------------------- splits

def make_split(name, dates, seed, n_train=N_TRAIN, n_val=N_VAL, buffer=BUFFER):
    """Return (train_dates, val_dates) as sorted ISO strings.

    contiguous:  validation = the last n_val days of the pool; training = the
                 n_train days ending `buffer` days before it.
    blocked:     calendar months shuffled; 4 months hold the validation days
                 (n_val drawn from them); training days are drawn from the other
                 months, minus `buffer` days either side of each validation month.
    random_days: every day shuffled; first n_val validate, next n_train train.
    """
    dates = pd.DatetimeIndex(dates)
    n = len(dates)
    rng = np.random.default_rng(seed)
    idx = np.arange(n)
    if name == "contiguous":
        va = idx[n - n_val:]
        tr = idx[n - n_val - buffer - n_train:n - n_val - buffer]
    elif name == "blocked":
        month = dates.year * 100 + dates.month
        months = np.unique(month)
        rng.shuffle(months)
        va_pool = idx[np.isin(month, months[:4])]
        near = np.unique(np.concatenate([va_pool + k for k in range(-buffer, buffer + 1)]))
        tr_pool = np.setdiff1d(idx[~np.isin(month, months[:4])], near)
        if len(tr_pool) < n_train or len(va_pool) < n_val:
            raise ValueError(f"blocked split too small: {len(tr_pool)} train, {len(va_pool)} val")
        va = rng.choice(va_pool, n_val, replace=False)
        tr = rng.choice(tr_pool, n_train, replace=False)
    elif name == "random_days":
        perm = rng.permutation(n)
        va, tr = perm[:n_val], perm[n_val:n_val + n_train]
    else:
        raise ValueError(name)
    iso = lambda ii: [str(d.date()) for d in dates[np.sort(ii)]]
    return iso(tr), iso(va)


# ---------------------------------------------------------------- scoring

def frames(ds_std, names):
    """Stack variables into (time, lat, lon, channel) float32 with NaN -> 0."""
    return np.stack(
        [np.nan_to_num(ds_std[v].values.astype("float32"), nan=0.0) for v in names], axis=-1
    )


def build_test(mtg, ds_test, options):
    """Model inputs + scoring arrays for the test years, one fixed cloud draw."""
    opts = copy.deepcopy(options)
    opts.data.cloud_seed = TEST_CLOUD_SEED
    ds_t = mtg.prepare_model_data(ds_test, opts, mode="test").load()
    ds_t = ds_t.sel(time=slice(*TEST))
    return {
        "dates": pd.to_datetime(ds_t.time.values),
        "X": frames(ds_t, opts.data.input_names),
        "truth": ds_t["full_target"].values.astype("float32"),
        "hidden": ds_t["estimate_flag"].values.astype(bool),
        "yesterday": ds_t["observed_target_m1"].values.astype("float32"),  # NaN where missing
        "input_names": list(opts.data.input_names),
    }


def score(pred, test):
    """Per-day MAE table (see module docstring)."""
    truth, hidden, yday = test["truth"], test["hidden"], test["yesterday"]
    has_y = hidden & np.isfinite(yday)
    no_y = hidden & ~np.isfinite(yday)
    rows = []
    for d, date in enumerate(test["dates"]):
        m1, m0 = has_y[d], no_y[d]
        row = {"date": date.date(), "n_hidden": int(hidden[d].sum()),
               "n_with_yesterday": int(m1.sum()), "n_without_yesterday": int(m0.sum())}
        if m1.sum() >= MIN_PIXELS:
            row["unet_mae"] = float(np.abs(pred[d][m1] - truth[d][m1]).mean())
            row["persistence_mae"] = float(np.abs(yday[d][m1] - truth[d][m1]).mean())
        if m0.sum() >= MIN_PIXELS:
            row["unet_mae_no_yesterday"] = float(np.abs(pred[d][m0] - truth[d][m0]).mean())
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- one fit

def fit_one(mtg, ds_pool, names, split, seed, out, epochs):
    from mindthegap.losses import fakecloud_mae, fakecloud_mse, masked_mse
    import tensorflow as tf

    options = mtg.set_up(seed=seed, verbose=False)
    options.set_up_data_options(
        ds_pool, target=names[0], missing_flag=names[1], land_flag=names[2],
        log_target=True, n_temporal_lags=N_LAGS,
    )  # cloud defaults: synthetic_bank, coverage 0.4, blob 6, time 2
    tr, va = make_split(split, ds_pool.time.sel(time=slice(*POOL)).values, seed)
    options.split.method = "manual"
    options.split.train_dates, options.split.val_dates = tr, va
    mtg.set_up_gridder_options(ds_pool, options, apply=True)
    if epochs is not None:
        options.fit.epochs = epochs

    ds_std = mtg.prepare_model_data(ds_pool, options, mode="train")
    train_ds, val_ds, train_steps, val_steps = mtg.make_generator(ds_std, options)
    model = mtg.UNet((None, None, len(options.data.input_names)), verbose=False)
    # LOSS: compile here so the loss is explicit. "hidden" scores only the
    # synthetic-cloud pixels (Troy's current setup); fit_model would otherwise
    # compile masked_mse (observed + hidden). recompile=False keeps this choice.
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=options.fit.learning_rate),
        loss=fakecloud_mse if LOSS == "hidden" else masked_mse,
        metrics=[fakecloud_mse, fakecloud_mae],
        jit_compile=False,
    )
    history = mtg.fit_model(
        model, train_ds, options, validation_data=val_ds,
        steps_per_epoch=train_steps, validation_steps=val_steps, recompile=False,
    )
    out.mkdir(parents=True, exist_ok=True)
    model.save(out / "model.keras")
    (out / "options.json").write_text(json.dumps(options.to_dict(), indent=2, default=str))
    (out / "history.json").write_text(json.dumps(
        {k: [float(x) for x in v] for k, v in history.history.items()}, indent=2))
    return model, options


# ---------------------------------------------------------------- main

def main():
    global N_TRAIN, N_VAL, SEEDS, TEST
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dataset", default="io-shared-public",
                    choices=["io-shared-public", "indian-ocean"])
    ap.add_argument("--out", type=Path, default=ROOT / "data" / "split_rerun")
    ap.add_argument("--smoke", action="store_true", help="tiny run to test the plumbing")
    ap.add_argument("--splits", nargs="+", default=list(SPLITS), choices=SPLITS)
    args = ap.parse_args()

    import mindthegap as mtg

    epochs = None
    if args.smoke:
        N_TRAIN, N_VAL, SEEDS, epochs = 40, 10, [0], 1
        TEST = ("2021-01-01", "2021-01-20")
        args.out = args.out.with_name(args.out.name + "_smoke")
    args.out.mkdir(parents=True, exist_ok=True)

    pad = pd.Timedelta(days=N_LAGS + 1)  # lag days either side of each window
    window = lambda a, b: slice(str((pd.Timestamp(a) - pad).date()), str((pd.Timestamp(b) + pad).date()))
    ds_pool, *names = mtg.demo_data(args.dataset, region=REGION, time_slice=window(*POOL))
    ds_test, *_ = mtg.demo_data(args.dataset, region=REGION, time_slice=window(*TEST), verbose=False)
    ds_pool, ds_test = ds_pool.load(), ds_test.load()  # small: ~2 years x 104 x 152

    (args.out / "run.json").write_text(json.dumps({
        "mindthegap_version": mtg.__version__, "dataset": args.dataset, "region": REGION,
        "pool": POOL, "test": TEST, "n_lags": N_LAGS, "n_train": N_TRAIN, "n_val": N_VAL,
        "buffer": BUFFER, "seeds": SEEDS, "test_cloud_seed": TEST_CLOUD_SEED,
        "loss": LOSS, "min_pixels": MIN_PIXELS, "smoke": args.smoke,
    }, indent=2))

    test, tables = None, []
    for split in args.splits:
        for seed in SEEDS:
            out = args.out / f"{split}_s{seed}"
            print(f"=== {split}, seed {seed} ===", flush=True)
            model, options = fit_one(mtg, ds_pool, names, split, seed, out, epochs)
            if test is None:  # the same test inputs and clouds for every model
                test = build_test(mtg, ds_test, options)
            assert list(options.data.input_names) == test["input_names"]
            pred = model.predict(test["X"], batch_size=8, verbose=0)[..., 0]
            table = score(pred, test).assign(split=split, seed=seed)
            table.to_csv(out / "test_daily.csv", index=False)
            tables.append(table)

    daily = pd.concat(tables, ignore_index=True)
    daily.to_csv(args.out / "test_daily_all.csv", index=False)
    cols = ["unet_mae", "persistence_mae", "unet_mae_no_yesterday"]
    summary = daily.groupby(["split", "seed"])[cols].mean().reset_index()
    summary.to_csv(args.out / "summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
