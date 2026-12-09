"""Paper Fig. 4: correlated events on two processor generations.

  a  share of a patch's checks elevated per event (strong events, scan z > 8), by generation and patch size;
  b  Willow single-qubit faults pooled onto the 105-qubit chip, with the four recurring qubits labeled.
Class counts are in the paper's Table III.

Inputs: results/real_2022_events.json, results/real_willow105_events.json,
        data/google_willow105/*/metadata.json (chip layout).
Run:  .venv-seismo/bin/python -m src.seismo.fig_taxonomy
Out:  results/fig5_taxonomy.{pdf,png}   (file name kept from an earlier figure order; it is Fig. 4)
"""
from __future__ import annotations

import glob
import json
import os
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt

from . import figstyle as fs
from .real_google2022 import ROOT

R = lambda f: os.path.join(ROOT, "results", f)
CLS = ["extended", "two-fault", "measure", "data", "unresolved"]
NAME = {"extended": "impact-like", "two-fault": "two faults", "measure": "measure qubit", "data": "data qubit",
        "unresolved": "unresolved"}
CCOL = {"extended": fs.BLUE, "two-fault": fs.PURPLE, "measure": fs.TEAL, "data": fs.PURPLE, "unresolved": fs.NEUTRAL}
rot = lambda r, c: ((c - r) / np.sqrt(2), -(c + r) / np.sqrt(2))     # Google (row, col) -> square-on layout


def panel_a(ax, e22, e24):
    """Panel a: checks elevated per event, by generation and distance (dots: events; bars: medians)."""
    groups = [("2022", 3, e22), ("2022", 5, e22), ("2022", 25, e22), ("Willow", 3, e24), ("Willow", 5, e24),
              ("Willow", 7, e24)]
    rng = np.random.default_rng(0)
    xs = [0, 1, 2, 3.6, 4.6, 5.6]
    for x, (gen, d, ev) in zip(xs, groups):
        v = np.array([e["frac_sig"] for e in ev if e["distance"] == d and e["zscan"] >= 8]) * 100
        col = fs.GREY if gen == "2022" else fs.BLUE
        ax.scatter(x + rng.uniform(-0.17, 0.17, len(v)), v, s=6, color=col, alpha=0.45, lw=0, zorder=2)
        ax.plot([x - 0.28, x + 0.28], [np.median(v)] * 2, color=col, lw=2.2, zorder=3, solid_capstyle="butt")
    ax.set_xticks(xs, [f"d={g[1]}" for g in groups])
    ax.tick_params(axis="x", length=0)
    ax.text(1, 108, "2022", ha="center", color=fs.GREY, fontsize=7.5)
    ax.text(4.6, 108, "Willow", ha="center", color=fs.GREY, fontsize=7.5)
    ax.set_xlim(-0.6, 6.2)
    ax.set_ylim(0, 120)
    ax.set_yticks([0, 50, 100])
    ax.set_ylabel("checks elevated (%)")
    ax.spines["bottom"].set_visible(False)


def chip_map(ax, e24):
    """Panel b: single-qubit faults on the Willow chip, dot area proportional to the number of events."""
    dq, mq = set(), set()
    for m in glob.glob(os.path.join(ROOT, "data/google_willow105/*/*/*/*/metadata.json")):
        j = json.load(open(m))
        dq |= {tuple(q) for q in j["data_qubit_coords"]}
        mq |= {tuple(q) for q in j["meas_qubit_coords"]}
    if dq:                                       # save the layout, so the figure can be drawn without the raw data
        json.dump({"data": sorted(dq), "meas": sorted(mq)}, open(R("willow105_qubits.json"), "w"))
    else:
        j = json.load(open(R("willow105_qubits.json")))
        dq, mq = set(map(tuple, j["data"])), set(map(tuple, j["meas"]))
    D, M = np.array([rot(*p) for p in dq]), np.array([rot(*p) for p in mq])
    ax.scatter(D[:, 0], D[:, 1], s=4, color="#DDDDDD", lw=0, zorder=1)
    ax.scatter(M[:, 0], M[:, 1], s=4, color="#DDDDDD", lw=0, zorder=1)
    cnt = Counter((e["cls"], tuple(e["qubit"])) for e in e24 if e["zscan"] >= 5 and e["cls"] in ("measure", "data"))
    for (k, q), n in sorted(cnt.items(), key=lambda kv: kv[1]):
        x, y = rot(*q)
        ax.scatter([x], [y], s=3 + 1.6 * n, color=CCOL[k], alpha=0.9, edgecolor="white", lw=0.5, zorder=3)
    top = sorted(cnt.items(), key=lambda kv: -kv[1])[:4]
    off = {(6, 6): (16, 20), (6, 7): (14, -16), (8, 5): (-38, -14), (10, 9): (14, -4)}   # clear of the dots
    for (k, q), n in top:
        q = tuple(int(v) for v in q)
        x, y = rot(*q)
        ax.annotate(f"({q[0]},{q[1]})", (x, y), xytext=off.get(q, (8, 6)), textcoords="offset points",
                    fontsize=6.5, color=fs.INK, zorder=4,
                    arrowprops=dict(arrowstyle="-", color=fs.INK, lw=0.5, shrinkA=1, shrinkB=4))
    hs = [plt.Line2D([], [], ls="", marker="o", ms=5, color=CCOL[k]) for k in ("measure", "data")]
    leg = ax.legend(hs, [NAME["measure"], NAME["data"]], ncol=2, loc="upper center", bbox_to_anchor=(0.5, 0.0),
                    fontsize=7, handletextpad=0.2, borderaxespad=0.1, frameon=False)
    ax.add_artist(leg)
    ks = [plt.scatter([], [], s=3 + 1.6 * n, facecolor="none", edgecolor=fs.GREY, lw=0.6) for n in (10, 50, 100)]
    ax.legend(ks, ["10", "50", "100 events"], loc="lower right", bbox_to_anchor=(1.16, -0.02), fontsize=6.5,
              labelspacing=0.9, handletextpad=0.6, borderaxespad=0.1, frameon=False)
    ax.set_aspect("equal")
    ax.margins(0.05)
    ax.axis("off")


def main():
    fs.use()
    e22 = json.load(open(R("real_2022_events.json")))["events"]
    e24 = json.load(open(R("real_willow105_events.json")))["events"]
    fig = plt.figure(figsize=(fs.PAGE, 2.4))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.45, 1], wspace=0.12)
    a, b = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
    panel_a(a, e22, e24)
    chip_map(b, e24)
    for ax, k, t in ((a, "a", "Checks elevated per event"), (b, "b", "Willow faults on the chip")):
        fs.panel(ax, k, t)
    fs.save(fig, R("fig5_taxonomy"))
    print("wrote", R("fig5_taxonomy.pdf"))


if __name__ == "__main__":
    main()
