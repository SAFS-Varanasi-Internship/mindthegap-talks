"""Shared sizes and matplotlib style for poster figures.

Figures are drawn at the size they are printed, so fonts given in points here
are the sizes a visitor sees on the poster. Poster body text is 32 pt.
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager

# Use the poster's bundled Roboto so figure text matches the poster text.
_FONTS = Path(__file__).resolve().parents[1] / "_extensions" / "poster" / "fonts"
for _f in _FONTS.glob("*.ttf"):
    font_manager.fontManager.addfont(str(_f))

# A 12-unit column of the 68 in poster (columns 16,12,12,12,12; 0.8 in gutters;
# 1 in side margins): (68 - 2 - 4*0.8) * 12/64 = 11.8 in. The 16-unit column is 15.7 in.
COLUMN_WIDTH_IN = 11.8
WIDE_COLUMN_WIDTH_IN = 15.7
DPI = 300


def apply_style():
    plt.rcParams.update(
        {
            "font.family": "Roboto",
            "font.size": 26,
            "axes.titlesize": 28,
            "axes.labelsize": 26,
            "xtick.labelsize": 22,
            "ytick.labelsize": 22,
            "legend.fontsize": 22,
            "axes.linewidth": 1.5,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "figure.constrained_layout.use": True,
        }
    )
