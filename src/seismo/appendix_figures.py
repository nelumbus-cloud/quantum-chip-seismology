"""Appendix figures, drawn from results already on disk (no new computation).

  figA_precision (paper Fig. 6): Cramer-Rao bound vs background error rate, code distance and
                 array size (results/exp6_crb.json)
  figA_hardware  (paper Fig. 7): calibration of the position regions on real d=29 shots, and the
                 weaker d=29 events against the large ones (results/willow_calib.json, willow_weak.json)

Run:  .venv/bin/python -m src.seismo.appendix_figures
"""
from __future__ import annotations

import json
import os

import matplotlib.pyplot as plt
import numpy as np

from . import figstyle as fs

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RES = os.path.join(ROOT, "results")


def _load(name):
    """Load results/<name>."""
    return json.load(open(os.path.join(RES, name)))


def fig_precision():
    """Fig. 6: Cramer-Rao bound scaling."""
    d = _load("exp6_crb.json")
    fig = plt.figure(figsize=(fs.PAGE, 1.75))
    gs = fig.add_gridspec(1, 3, wspace=0.42)
    amps = [0.01, 0.02, 0.05, 0.1]
    shades = [fs.BLUE2, "#5a9be6", fs.BLUE, fs.BLUE_D]

    ax = fig.add_subplot(gs[0])
    p0 = [r["p0"] for r in d["A"]]
    for i, (a, c) in enumerate(zip(amps, shades)):
        y = [r["crb"][i] for r in d["A"]]
        ax.plot(p0, y, "o-", color=c, ms=3)
        ax.text(p0[-1] * 1.25, y[-1], f"{a:g}", color=c, va="center", fontsize=6.5)
    ax.text(p0[-1] * 1.25, 6.9, "amp", color=fs.GREY, va="center", fontsize=6.5)
    ax.set_xscale("log")
    ax.set_xlim(6e-5, 8e-3)
    ax.set_ylim(0, 7.2)
    ax.set_xlabel("physical error rate $p_0$")
    ax.set_ylabel("Cramér–Rao bound (spacings)")
    fs.label(ax, "a")

    ax = fig.add_subplot(gs[1])
    ds = [r["d"] for r in d["B"]]
    ax.plot(ds, [r["median"] for r in d["B"]], "o-", color=fs.BLUE, ms=3, label="median over patch")
    ax.plot(ds, [r["centre"] for r in d["B"]], "s-", color=fs.NEUTRAL, ms=3, label="patch center")
    ax.set_xticks(ds)
    ax.set_ylim(0, 2.8)
    ax.set_xlabel("code distance $d$")
    ax.set_ylabel("Cramér–Rao bound (spacings)")
    ax.legend(loc="upper right")
    fs.label(ax, "b")

    ax = fig.add_subplot(gs[2])
    n = [r["n"] for r in d["C"]]
    ax.plot(n, [r["median"] for r in d["C"]], "o-", color=fs.BLUE, ms=3, label="median")
    ax.plot(n, [r["p90"] for r in d["C"]], "s--", color=fs.NEUTRAL, ms=3, label="90th percentile")
    ax.set_yscale("log")
    ax.set_ylim(0.7, 40)
    ax.set_yticks([1, 2, 5, 10, 20])
    ax.set_yticklabels(["1", "2", "5", "10", "20"])
    ax.minorticks_off()
    ax.set_xticks(n)
    ax.set_xticklabels([f"{k}×{k}" for k in n])
    ax.set_xlabel("array of $d=7$ patches")
    ax.set_ylabel("Cramér–Rao bound (spacings)")
    ax.legend(loc="upper right")
    fs.label(ax, "c")
    fs.save(fig, os.path.join(RES, "figA_precision"))


def fig_hardware():
    """Fig. 7: calibration of the d=29 position regions and the weaker events."""
    cal = _load("willow_calib.json")
    weak = _load("willow_weak.json")
    fig = plt.figure(figsize=(fs.PAGE, 1.85))
    gs = fig.add_gridspec(1, 3, wspace=0.42, width_ratios=[1.15, 1, 1])

    # (a) coverage of the 68% regions, nominal vs calibrated, per injected-physics variant
    ax = fig.add_subplot(gs[0])
    variants = ["exact", "chi", "aniso", "wrap", "all"]
    names = ["exact", "response\nspread", "3:1\naniso.", "phase\nwrap", "all\nthree"]
    nom, calc = [], []
    for v in variants:
        rows = [r for r in cal["coverage"] if r["variant"] == v]
        nom.append(np.mean([r["in68"] for r in rows]))
        calc.append(np.mean([r["t"] <= cal["t68"] for r in rows]))
    x = np.arange(len(variants))
    ax.bar(x - 0.15, nom, 0.28, color=fs.NEUTRAL, label="nominal")
    ax.bar(x + 0.15, calc, 0.28, color=fs.BLUE, label="calibrated")
    ax.axhline(0.68, color=fs.INK, lw=0.6, ls=":")
    ax.text(4.45, 0.70, "68%", ha="right", va="bottom", fontsize=6.5)
    ax.set_xticks(x)
    ax.set_xticklabels(names, fontsize=6)
    ax.set_ylim(0, 1.05)
    ax.set_xlim(-0.55, 4.55)
    ax.set_ylabel("coverage of 68% region")
    ax.legend(loc="upper left", ncol=2, bbox_to_anchor=(0, 1.0))
    ax.set_ylim(0, 1.2)
    ax.set_yticks([0, 0.5, 1])
    fs.label(ax, "a")

    # (b) chip-plane test: excess of checks physically near vs far from the hottest check
    ax = fig.add_subplot(gs[1])
    for grp, kw in (("weak", dict(mfc="white", mec=fs.BLUE, label="weaker (8–15σ)")),
                    ("large", dict(mfc=fs.BLUE_D, mec=fs.BLUE_D, label="large (≥17σ)"))):
        pts = [(e["far"], e["fold"]) for e in weak[grp] if e["fold"] == e["fold"]]
        f, n = np.array(pts).T
        ax.plot(f, n, "o", ms=3.5, mew=0.8, ls="none", **kw)
    lim = (-0.02, 0.40)
    ax.plot(lim, lim, color=fs.GREY, lw=0.6, ls="--")
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.set_xlabel("excess, physically far")
    ax.set_ylabel("excess, physically near")
    ax.legend(loc="lower right", handletextpad=0.2)
    fs.label(ax, "b")

    # (c) hottest check of each event along the chain
    ax = fig.add_subplot(gs[2])
    bins = np.arange(-0.5, 28.5, 1)
    hw = [e["hot"] for e in weak["weak"]]
    hl = [e["hot"] for e in weak["large"]]
    ax.hist([hw, hl], bins=bins, stacked=True, color=["white", fs.BLUE_D], edgecolor=[fs.BLUE, fs.BLUE_D],
            linewidth=0.7, rwidth=0.75)
    ax.set_xlim(-1, 28)
    ax.set_ylim(0, 4.5)
    ax.set_yticks([0, 1, 2, 3, 4])
    ax.set_xlabel("hottest check (position along chain)")
    ax.set_ylabel("events")
    fs.label(ax, "c")
    fs.save(fig, os.path.join(RES, "figA_hardware"))


if __name__ == "__main__":
    fs.use()
    fig_precision()
    fig_hardware()
