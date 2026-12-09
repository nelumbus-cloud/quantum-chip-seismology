"""Shared figure style for the paper's figures:

  * drawn at final print size (single column 3.4 in, double column 7.0 in) and included at natural
    size, never rescaled, so 7 pt text and 0.6-1 pt lines print as 7 pt and 0.6-1 pt;
  * sans-serif text (Liberation Sans, metric-compatible with Arial/Helvetica), 6.5-7 pt;
  * thin black axes boxed on all four sides with inward ticks, no grid;
  * panel letter only, "(a)", top left; what a panel shows goes in the caption, not in a title;
  * color by role, the same role always the same color across panels and figures:
      our estimate / real events BLUE, baselines and context NEUTRAL grey, true impact ORANGE.
Output: vector PDF (included by the paper) and a PNG preview.
"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.transforms import ScaledTranslation  # noqa: E402

# Final widths (REVTeX two-column: \columnwidth = 246 pt, \textwidth = 510 pt).
COL, PAGE = 3.4, 7.0

# Palette: validated categorical pair (blue/orange, CVD-safe, >= 3:1 on white) plus neutrals.
BLUE, BLUE_D, BLUE2 = "#1f6fd1", "#0f4a96", "#8dbcf0"
ORANGE = "#e0601f"
TEAL, PURPLE = "#00a888", "#6a4ce2"
RED = VIOLET = ORANGE                       # aliases used by some figure scripts
GREEN, GREEN2 = "#008a17", "#7fc48a"
RED2, RED3 = "#f2b08f", "#fbe0d2"
NEUTRAL, GREY, DARK, INK = "#bdbdbd", "#5c5c5c", "#404040", "#000000"
AXIS = "#000000"

SANS = "Liberation Sans"
RC = {
    "font.family": "sans-serif", "font.sans-serif": [SANS, "Arial", "Helvetica", "DejaVu Sans"],
    "mathtext.fontset": "custom", "mathtext.rm": SANS, "mathtext.it": f"{SANS}:italic",
    "mathtext.bf": f"{SANS}:bold", "mathtext.sf": SANS, "axes.unicode_minus": True,
    "font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5,
    "legend.fontsize": 6.5, "legend.frameon": False, "legend.handlelength": 1.4, "legend.borderaxespad": 0.3,
    "axes.linewidth": 0.6, "axes.edgecolor": AXIS, "axes.labelcolor": INK, "text.color": INK,
    "axes.labelpad": 2.5, "axes.spines.right": True, "axes.spines.top": True,
    "xtick.color": AXIS, "ytick.color": AXIS, "xtick.labelcolor": INK, "ytick.labelcolor": INK,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
    "xtick.major.size": 2.5, "ytick.major.size": 2.5, "xtick.minor.size": 1.5, "ytick.minor.size": 1.5,
    "xtick.major.pad": 2.5, "ytick.major.pad": 2.5,
    "lines.linewidth": 1.0, "lines.markersize": 3.5, "lines.markeredgewidth": 0.6,
    "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
    "patch.linewidth": 0.5, "hatch.linewidth": 0.5, "errorbar.capsize": 1.5,
    "axes.grid": False, "savefig.dpi": 300, "pdf.fonttype": 42, "svg.fonttype": "none",
}


def use():
    """Apply the paper style to matplotlib."""
    plt.rcParams.update(RC)


def open_axes(ax):
    """For maps and panels without a data scale: no box, no ticks."""
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(top=False, right=False, bottom=False, left=False)


def label(ax, letter, dx=-24, dy=3):
    """Panel letter '(a)' at the top-left corner of the axes, dx/dy in points."""
    tr = ax.transAxes + ScaledTranslation(dx / 72, dy / 72, ax.figure.dpi_scale_trans)
    ax.text(0, 1, f"({letter})", transform=tr, fontsize=7.5, fontweight="bold", va="bottom", ha="left", color=INK)


def panel(ax, letter, title=None, dx=-24, dy=3):
    """Panel letter only; what the panel shows is in the caption. `title` is accepted and ignored."""
    label(ax, letter, dx, dy)


def fit_width(fig, target=None, pad=0.02):
    """Grow or shrink the canvas until the *cropped* figure is exactly `target` inches wide (default:
    the width it was created with, i.e. COL or PAGE), so the paper includes it at 100%."""
    target = target or fig._target_width
    for _ in range(6):
        fig.canvas.draw()
        w = fig.get_tightbbox(fig.canvas.get_renderer()).width + 2 * pad
        if abs(w - target) < 0.005:
            break
        fig.set_size_inches(fig.get_figwidth() + (target - w), fig.get_figheight())


# Record each figure's intended width when it is created, so save() can crop it to exactly that width.
_orig_figure = plt.figure


def _figure(*a, **k):
    fig = _orig_figure(*a, **k)
    fig._target_width = fig.get_figwidth()
    return fig


plt.figure = _figure


def save(fig, path_no_ext):
    """Write <path>.pdf (included in the paper) and <path>.png (preview) at final print size."""
    fit_width(fig)
    for ext in ("pdf", "png"):
        fig.savefig(f"{path_no_ext}.{ext}", bbox_inches="tight", pad_inches=0.02,
                    facecolor="white", dpi=300 if ext == "png" else None)
