"""Datacube chunking schematic for the Stage 1 lesson ("cloud-optimized data").

Style follows the layered-slice datacube look Eli liked (2026-12-17): a stack of
daily map slices, chunk grid drawn on each slice, one read highlighted.
- left: chunks of one day x a regional lat/lon tile (what the pipeline needs);
  reading one training patch pulls one small chunk;
- right: chunks that span the whole global lat/lon grid and several days;
  reading the same patch pulls the whole slab.

A schematic, not data: the map field is synthetic (smooth random blobs, a
made-up coastline and swath gaps). No numbers come from the project. Message
from Eli: chunk sizes need to be reasonable, not optimal; one day per chunk
matters, and chunks should not span global lat/lon.

Output: figures/fig_datacube.png at print size (one poster column).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.transforms as mtransforms
import numpy as np
from matplotlib.patches import Polygon

from poster_style import COLUMN_WIDTH_IN, DPI, apply_style

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "figures" / "fig_datacube.png"

NAVY = "#14294a"
GOOD = "#f39c12"   # orange highlight, reads on viridis
BAD = "#c0392b"

W, H = 4.0, 3.0          # slice size: lon, lat (data units before skew)
SKEW_X, SQUASH = 0.55, 0.42   # oblique view of the lat axis
GAP = 0.42               # vertical spacing between daily slices
NDAYS = 5
NX, NY = 4, 3            # regional tiles per day (left cube)


def slice_transform(ax, z):
    """(lon, lat) on slice z -> page coords; newest day (z=0) on top."""
    m = np.array([[1.0, SKEW_X, 0.0], [0.0, SQUASH, -z * GAP], [0, 0, 1]])
    return mtransforms.Affine2D(m) + ax.transData


def to_page(x, y, z):
    return x + SKEW_X * y, SQUASH * y - z * GAP


def make_fields(rng, n=200):
    yy, xx = np.mgrid[0:1:n * 1j, 0:W / H:int(n * W / H) * 1j]
    land = (xx - 0.25 * np.sin(6 * yy)) < 0.22 + 0.1 * yy  # made-up coastline on the west
    base = np.zeros_like(xx)
    for _ in range(14):
        cx, cy = rng.uniform(0, W / H), rng.uniform(0, 1)
        s = rng.uniform(0.08, 0.25)
        base += rng.uniform(-1, 1.4) * np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * s * s))
    base += 2.0 * np.exp(-((xx - 0.35) ** 2) / 0.02)  # coastal upwelling band
    days = []
    for d in range(NDAYS):
        f = base + 0.35 * np.sin(5 * xx + d) * np.cos(4 * yy - d)
        f = np.ma.masked_where(land, f)
        if d > 0:  # swath gaps on older days
            swath = np.sin((xx * 3 + yy * 1.2 + d * 0.7) * np.pi) > 0.35
            f = np.ma.masked_where(swath | land, f)
        days.append(f)
    return land, days


def draw_stack(ax, land, days, highlight):
    for z in range(NDAYS - 1, -1, -1):
        tr = slice_transform(ax, z)
        alpha = 1.0
        ax.add_patch(Polygon([(0, 0), (W, 0), (W, H), (0, H)], closed=True,
                             facecolor="white", edgecolor="none", transform=tr,
                             zorder=2 * (NDAYS - z)))
        ax.imshow(np.where(land, 1, np.nan), extent=[0, W, 0, H], origin="lower",
                  cmap="Greys", vmin=0, vmax=4, transform=tr, alpha=alpha,
                  interpolation="bilinear", zorder=2 * (NDAYS - z))
        ax.imshow(days[z], extent=[0, W, 0, H], origin="lower", cmap="viridis",
                  vmin=-1, vmax=2.5, transform=tr, alpha=alpha,
                  interpolation="bilinear", zorder=2 * (NDAYS - z))
        ax.add_patch(Polygon([(0, 0), (W, 0), (W, H), (0, H)], closed=True, fill=False,
                             edgecolor=NAVY, lw=1.5, transform=tr,
                             zorder=2 * (NDAYS - z) + 1))
        highlight(ax, z, tr)
    ax.set_xlim(-1.15, W + SKEW_X * H + 0.2)
    ax.set_ylim(-(NDAYS - 1) * GAP - 1.05, SQUASH * H + 0.15)
    ax.set_aspect("equal")
    ax.axis("off")
    kw = dict(color=NAVY, fontsize=20)
    x0, y0 = to_page(0, 0, NDAYS - 1)
    x1, y1 = to_page(0, 0, 0)
    ax.annotate("", xy=(x0 - 0.25, y0), xytext=(x1 - 0.25, y1),
                arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=2))
    ax.text(x1 - 0.35, (y0 + y1) / 2, "time\n(days)", ha="right", va="center", **kw)


def grid_lines(ax, z, tr, nx, ny, color="white", lw=1.3):
    zo = 2 * (NDAYS - z) + 1
    for a in range(1, nx):
        ax.plot([a * W / nx] * 2, [0, H], color=color, lw=lw, transform=tr, zorder=zo)
    for b in range(1, ny):
        ax.plot([0, W], [b * H / ny] * 2, color=color, lw=lw, transform=tr, zorder=zo)


def main():
    apply_style()
    rng = np.random.default_rng(3)
    land, days = make_fields(rng)
    fig, axes = plt.subplots(1, 2, figsize=(COLUMN_WIDTH_IN, COLUMN_WIDTH_IN * 0.42),
                             constrained_layout=False)
    fig.subplots_adjust(left=0.03, right=0.99, top=0.9, bottom=0.0, wspace=0.06)

    def good(ax, z, tr):
        grid_lines(ax, z, tr, NX, NY)
        if z == 0:
            i, j = 2, 1
            cw, ch = W / NX, H / NY
            ax.add_patch(Polygon([(i * cw, j * ch), ((i + 1) * cw, j * ch),
                                  ((i + 1) * cw, (j + 1) * ch), (i * cw, (j + 1) * ch)],
                                 closed=True, fill=False, edgecolor=GOOD, lw=5,
                                 transform=tr, zorder=100))

    def bad(ax, z, tr):
        if z == 0:  # one chunk = whole globe x 3 days: a slab through 3 slices
            for (x, y) in [(0, 0), (W, 0), (W, H), (0, H)]:
                (x0, y0), (x1, y1) = to_page(x, y, 0), to_page(x, y, 2)
                if (x, y) != (0, H):  # that edge is hidden behind the top slice
                    ax.plot([x0, x1], [y0, y1], color=BAD, lw=5, zorder=100)
            for zz in (0, 2):
                ax.add_patch(Polygon([(0, 0), (W, 0), (W, H), (0, H)], closed=True,
                                     fill=False, edgecolor=BAD, lw=5,
                                     transform=slice_transform(ax, zz), zorder=100))

    draw_stack(axes[0], land, days, good)
    draw_stack(axes[1], land, days, bad)
    axes[0].set_title("1 day × a regional tile", color=NAVY, fontsize=23, fontweight="bold")
    axes[1].set_title("Global lat/lon × many days", color=NAVY, fontsize=23, fontweight="bold")
    ybot = -(NDAYS - 1) * GAP - 0.12
    xc = (W + SKEW_X * H) / 2
    axes[0].text(xc, ybot, "a patch read\npulls one small chunk", ha="center", va="top",
                 color=GOOD, fontsize=20, fontweight="bold")
    axes[1].text(xc, ybot, "the same read\npulls the whole slab", ha="center", va="top",
                 color=BAD, fontsize=20, fontweight="bold")
    OUT.parent.mkdir(exist_ok=True)
    fig.savefig(OUT, dpi=DPI, facecolor="white")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
