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

# Palette: validated categorical pair (blue/orange, CVD-safe, >= 3:1 on white) plus neutrals.
#   BLUE    our method / key result / X-basis runs       ORANGE  truth, contrast, Z-basis runs
#   TEAL, PURPLE  third and fourth categorical slots     NEUTRAL baselines and comparisons
BLUE, BLUE_D, BLUE2 = "#257de0", "#0f4a96", "#84b9f3"
ORANGE = "#e0601f"
TEAL, PURPLE = "#00a888", "#6a4ce2"
RED = VIOLET = ORANGE                       # legacy names: truth/contrast and Z-basis are orange
GREEN, GREEN2 = "#008a17", "#7fc48a"
RED2, RED3 = "#f2b08f", "#fbe0d2"
NEUTRAL, GREY, DARK, INK = "#c9c9c9", "#666666", "#4d4d4d", "#191919"
AXIS = "#b5b5b5"

RC = {
    "font.family": "serif", "font.serif": [], "axes.unicode_minus": False, "axes.formatter.use_mathtext": True,
    "pgf.texsystem": "pdflatex", "pgf.rcfonts": False,
    "pgf.preamble": r"\usepackage{lmodern}\usepackage[T1]{fontenc}\usepackage{amsmath}",
    "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5,
    "legend.fontsize": 7.5, "legend.frameon": False,
    "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": 0.8,
    "axes.edgecolor": AXIS, "axes.labelcolor": INK, "text.color": INK,
    "xtick.color": AXIS, "ytick.color": AXIS, "xtick.labelcolor": GREY, "ytick.labelcolor": GREY,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "xtick.major.size": 3, "ytick.major.size": 3, "xtick.direction": "out", "ytick.direction": "out",
    "lines.linewidth": 1.5, "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round", "axes.grid": False, "savefig.dpi": 300, "pdf.fonttype": 42, "svg.fonttype": "none",
}


def use():
    plt.rcParams.update(RC)


def label(ax, letter, x=-0.12, y=1.04):
    """Panel letter '(a)' in the text font, at the size of the panel titles (Physical Review style)."""
    ax.text(x, y, f"({letter})", transform=ax.transAxes, fontsize=8.5, va="bottom", ha="left", color=INK)


def panel(ax, letter, title, pad=5):
    """'(a) Title' as one left-aligned heading above the panel."""
    ax.set_title(f"({letter}) {title}", loc="left", fontsize=8.5, color=INK, pad=pad)


def save(fig, path_no_ext):
    for ext in ("pgf", "pdf", "png"):
        fig.savefig(f"{path_no_ext}.{ext}", backend="pgf", bbox_inches="tight", pad_inches=0.03,
                    facecolor="white", dpi=300 if ext == "png" else None)
