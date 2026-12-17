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
One row: Random (day 1, day 2) then Autocorrelated (day 1, day 2), same seed.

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
CLOUD = "#5b6b82"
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
    fig, axes = plt.subplots(1, 4, figsize=(COLUMN_WIDTH_IN, COLUMN_WIDTH_IN * 0.34),
                             constrained_layout=False)
    fig.subplots_adjust(left=0.005, right=0.995, top=0.72, bottom=0.02, wspace=0.06)
    for g, (label, ts) in enumerate([("Random", 0.0), ("Autocorrelated", 2.0)]):
        # extra days on each end so the time smoothing has no edge effect
        cube = synthetic_cloud_cube(10, N, N, COVERAGE, BLOB_SIGMA, ts,
                                    np.random.default_rng(7))[4:6]
        for d in range(2):
            ax = axes[2 * g + d]
            # wider gap between the two pairs than within a pair
            w, gap_in, gap_out = 0.218, 0.012, 0.06
            x0 = 0.01 + g * (2 * w + gap_in + gap_out) + d * (w + gap_in)
            ax.set_position([x0, 0.02, w, 0.70])
            ax.imshow(np.where(cube[d], 1.0, np.nan), cmap=ListedColormap([CLOUD]),
                      interpolation="nearest")
            ax.set_xticks([]); ax.set_yticks([])
            for sp in ax.spines.values():
                sp.set_visible(True); sp.set_color(NAVY); sp.set_linewidth(1.5)
            ax.set_title(f"Day {d + 1}", color=NAVY, fontsize=22)
        l, r = axes[2 * g].get_position(), axes[2 * g + 1].get_position()
        fig.text((l.x0 + r.x1) / 2, 0.93, label, ha="center", va="center",
                 color=NAVY, fontsize=24, fontweight="bold")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
