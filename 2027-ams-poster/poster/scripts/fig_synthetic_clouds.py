"""Synthetic clouds drawn fresh each day vs clouds that persist and drift.

Uses the same generator as the package (mindthegap ``data.synthetic_cloud_cube``,
origin/main @ 4969cfb): Gaussian noise smoothed with
sigma = (time_sigma, blob_sigma, blob_sigma) and thresholded to the target
coverage. Re-implemented here (two lines) so the figure does not need
TensorFlow; the Gaussian smoothing is done in numpy (separable kernels,
reflected edges, as scipy's default) to avoid a scipy dependency. Parameters are the package defaults (options.py):
coverage 0.4, blob_sigma 6, time_sigma 2; the top row sets time_sigma 0, the
independent clouds that leaked in the talk's p. 10 experiment.

A schematic on a blank 120 x 120 grid, not a region: no scores come from it.
Each panel shows today's clouds (filled) with yesterday's outline (orange),
so the reader sees whether a pixel hidden today was visible yesterday.

Output: figures/fig_synthetic_clouds.png at print size (one poster column).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap

from poster_style import COLUMN_WIDTH_IN, DPI, apply_style

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "fig_synthetic_clouds.png"

NAVY = "#14294a"
CLOUD = "#a7b1bf"
PREV = "#E69F00"   # stage-2 color
N, DAYS = 120, 4
COVERAGE, BLOB_SIGMA = 0.4, 6.0


def gaussian_filter(a, sigma):
    """Separable Gaussian smoothing, truncate 4 sigma, 'reflect' edges (scipy-like)."""
    for axis, sg in enumerate(sigma):
        if sg <= 0:
            continue
        r = int(4 * sg + 0.5)
        x = np.arange(-r, r + 1)
        k = np.exp(-0.5 * (x / sg) ** 2)
        k /= k.sum()
        pad = [(0, 0)] * a.ndim
        pad[axis] = (r, r)
        a = np.apply_along_axis(lambda v: np.convolve(v, k, mode="valid"), axis,
                                np.pad(a, pad, mode="symmetric"))
    return a


def synthetic_cloud_cube(T, H, W, coverage, blob_sigma, time_sigma, rng):
    f = gaussian_filter(rng.standard_normal((T, H, W)), sigma=(time_sigma, blob_sigma, blob_sigma))
    return f > np.quantile(f, 1.0 - coverage)


def main():
    apply_style()
    rows = [
        ("Drawn fresh each day", 0.0),
        ("Persist and drift", 2.0),
    ]
    fig, axes = plt.subplots(2, DAYS, figsize=(COLUMN_WIDTH_IN, COLUMN_WIDTH_IN * 0.56),
                             constrained_layout=False)
    fig.subplots_adjust(left=0.075, right=0.995, top=0.86, bottom=0.02, wspace=0.06, hspace=0.18)
    for r, (label, ts) in enumerate(rows):
        # extra days on each end so the time smoothing has no edge effect
        cube = synthetic_cloud_cube(DAYS + 8, N, N, COVERAGE, BLOB_SIGMA, ts,
                                    np.random.default_rng(7))[4:4 + DAYS + 1]
        for d in range(DAYS):
            ax = axes[r, d]
            today, prev = cube[d + 1], cube[d]
            ax.imshow(np.where(today, 1.0, np.nan), cmap=ListedColormap([CLOUD]),
                      interpolation="nearest")
            ax.contour(prev.astype(float), levels=[0.5], colors=PREV, linewidths=2.2)
            ax.set_xticks([]); ax.set_yticks([])
            for s in ax.spines.values():
                s.set_color(NAVY); s.set_linewidth(1.2)
            if r == 0:
                ax.set_title(f"day {d + 1}", color=NAVY, fontsize=22)
        axes[r, 0].set_ylabel(label, color=NAVY, fontsize=22, fontweight="bold")
    fig.text(0.53, 0.965, "clouds today (gray) · yesterday's clouds (orange outline)",
             ha="center", va="center", color=NAVY, fontsize=20)
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
