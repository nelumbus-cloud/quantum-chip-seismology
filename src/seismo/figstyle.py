"""Shared figure style for the paper.

Design ideas follow the "scientific-figure-making" notes of github.com/ChenLiu-1996/figures4papers
(ideas only, no code copied; that repo is CC BY-NC 4.0):
  * minimalist and high-contrast: no top/right spines, no grid, frameless legends, direct labels;
  * colour by ROLE, the same role always the same colour across panels and figures:
      key result / newer hardware   BLUE      #0F4D92 (secondary #3775BA)
      contrast / older hardware     RED       #B64342 (light #E9A6A1, #F6CFCB)
      improvement / positive        GREEN     #8BCF8B (light #AADCA9)
      context / background          NEUTRAL   #CFCECE, greys #767676 #4D4D4D #272727
  * consistent font sizes and line widths across panels.
Output: figures are typeset by LaTeX through matplotlib's PGF backend, in the paper's font (Latin
Modern), and saved as .pgf (PGF/TikZ code included by the paper), a PDF made the same way, and a PNG
preview.
Their presets (font 16, axes linewidth 2.5) are for very large canvases; here they are scaled to a
7-inch two-column page so that text is ~8-9 pt at print size.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

BLUE, BLUE2 = "#0F4D92", "#3775BA"
RED, RED2, RED3 = "#B64342", "#E9A6A1", "#F6CFCB"
GREEN, GREEN2 = "#8BCF8B", "#AADCA9"
TEAL, VIOLET = "#42949E", "#9A4D8E"
NEUTRAL, GREY, DARK, INK = "#CFCECE", "#767676", "#4D4D4D", "#272727"

RC = {
    "font.family": "serif", "font.serif": [], "axes.unicode_minus": False,
    "pgf.texsystem": "pdflatex", "pgf.rcfonts": False,
    "pgf.preamble": r"\usepackage{lmodern}\usepackage[T1]{fontenc}\usepackage{amsmath}",
    "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5, "legend.frameon": False,
    "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": 1.0,
    "axes.edgecolor": DARK, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": DARK, "ytick.color": DARK, "xtick.major.width": 1.0, "ytick.major.width": 1.0,
    "xtick.major.size": 3, "ytick.major.size": 3, "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": 1.8, "axes.grid": False, "savefig.dpi": 300, "pdf.fonttype": 42, "svg.fonttype": "none",
}


def use():
    plt.rcParams.update(RC)


def label(ax, letter, x=-0.12, y=1.04):
    """Bold panel letter at the top-left corner, outside the axes."""
    ax.text(x, y, letter, transform=ax.transAxes, fontsize=11, fontweight="bold", va="bottom", ha="left", color=INK)


def save(fig, path_no_ext):
    for ext in ("pgf", "pdf", "png"):
        fig.savefig(f"{path_no_ext}.{ext}", backend="pgf", bbox_inches="tight", pad_inches=0.03,
                    facecolor="white", dpi=300 if ext == "png" else None)
