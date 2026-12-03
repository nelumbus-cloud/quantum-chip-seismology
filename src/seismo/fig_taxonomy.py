"""Figure: one event taxonomy across two processor generations (Tables 1-2 as a picture).

  a  Share of a patch's checks raised per event (strong events, scan z > 8), by generation and patch size.
  b  Class composition per dataset (z > 5; Willow d=29 from taxonomy.py).
  c  A 2022 burst on a d=5 patch (per-check excess z on the patch layout).
  d  A Willow data-qubit fault on a d=5 patch.
  e  Willow single-qubit faults pooled onto the 105-qubit chip.
Kept deliberately sparse: counts, sample sizes and class definitions live in the caption.

Inputs: results/real_2022_events.json, results/real_willow105_events.json,
        results/taxonomy_willow_d29.json, data/google_willow105/*/metadata.json (chip layout).
Run:  .venv-seismo/bin/python -m src.seismo.fig_taxonomy
Out:  results/fig5_taxonomy.{pdf,png}
"""
from __future__ import annotations

import glob
import json
import os
from collections import Counter

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from . import figstyle as fs
from .real_google2022 import ROOT

R = lambda f: os.path.join(ROOT, "results", f)
CLS = ["extended", "two-fault", "measure", "data", "unresolved"]
NAME = {"extended": "impact-like", "two-fault": "two faults", "measure": "measure qubit", "data": "data qubit",
        "unresolved": "unresolved"}
CCOL = {"extended": fs.BLUE, "two-fault": fs.TEAL, "measure": "#D7B5D2", "data": fs.VIOLET, "unresolved": fs.NEUTRAL}
ZCMAP = LinearSegmentedColormap.from_list("z", ["#FFFFFF", "#DCE7F3", fs.BLUE2, fs.BLUE, "#08254A"])
rot = lambda r, c: ((c - r) / np.sqrt(2), -(c + r) / np.sqrt(2))     # Google (row, col) -> square-on layout


def panel_a(ax, e22, e24):
    groups = [("2022", 3, e22), ("2022", 5, e22), ("2022", 25, e22), ("Willow", 3, e24), ("Willow", 5, e24),
              ("Willow", 7, e24)]
    rng = np.random.default_rng(0)
    xs = [0, 1, 2, 3.6, 4.6, 5.6]
    for x, (gen, d, ev) in zip(xs, groups):
        v = np.array([e["frac_sig"] for e in ev if e["distance"] == d and e["zscan"] >= 8]) * 100
        col = fs.RED if gen == "2022" else fs.BLUE
        ax.scatter(x + rng.uniform(-0.17, 0.17, len(v)), v, s=6, color=col, alpha=0.45, lw=0, zorder=2)
        ax.plot([x - 0.28, x + 0.28], [np.median(v)] * 2, color=col, lw=2.2, zorder=3, solid_capstyle="butt")
    ax.set_xticks(xs, [f"d={g[1]}" for g in groups])
    ax.tick_params(axis="x", length=0)
    ax.text(1, 112, "2022", ha="center", color=fs.RED, fontweight="bold", fontsize=8)
    ax.text(4.6, 112, "Willow", ha="center", color=fs.BLUE, fontweight="bold", fontsize=8)
    ax.set_xlim(-0.6, 6.2)
    ax.set_ylim(0, 118)
    ax.set_yticks([0, 50, 100])
    ax.set_ylabel("checks raised (%)")
    ax.spines["bottom"].set_visible(False)


def panel_b(ax, e22, e24, d29):
    rows = [("2022", Counter(e["cls"] for e in e22 if e["zscan"] >= 5)),
            ("Willow 105Q", Counter(e["cls"] for e in e24 if e["zscan"] >= 5)),
            ("Willow d=29", Counter("extended" if r["cls"] == "chip-wide" else r["cls"] for r in d29))]
    d3_two = sum(1 for e in e22 if e["zscan"] >= 5 and e["distance"] == 3 and e["cls"] == "two-fault")
    for i, (name, c) in enumerate(rows):
        n = sum(c.values())
        left = 0.0
        for k in CLS:
            w = c.get(k, 0) / n
            if w == 0:
                continue
            if i == 0 and k == "two-fault":      # 2022 d=3: impact and two faults not separable
                wd3 = d3_two / n
                ax.barh(i, wd3, left=left, color="white", edgecolor=CCOL[k], hatch="////", lw=0.6, height=0.6)
                ax.barh(i, w - wd3, left=left + wd3, color=CCOL[k], lw=0, height=0.6)
            else:
                ax.barh(i, w, left=left, color=CCOL[k], edgecolor="white", lw=0.8, height=0.6)
            left += w
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.5, 1], ["0", "50", "100%"])
    ax.set_xlabel("share of events")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=CCOL[k]) for k in CLS[:4]]
    ax.legend(hs, [NAME[k] for k in CLS[:4]], ncol=4, loc="lower right", bbox_to_anchor=(1.0, 1.0),
              fontsize=6.3, handlelength=0.8, handletextpad=0.3, columnspacing=0.7, borderaxespad=0.2)


def patch_map(ax, e, title, mark=None):
    S = np.array(e["sites"])
    z = np.clip(np.array(e["z"]), 0, 14)
    X, Y = rot(S[:, 0], S[:, 1])
    sc = ax.scatter(X, Y, c=z, cmap=ZCMAP, vmin=0, vmax=14, s=70, marker="D", edgecolor="#B0B0B0", lw=0.4, zorder=2)
    if mark is not None:
        mx, my = rot(*mark)
        ax.scatter([mx], [my], marker="o", s=45, facecolor="none", edgecolor=fs.RED, lw=1.4, zorder=3)
    ax.set_aspect("equal")
    ax.margins(0.1)
    ax.axis("off")
    ax.set_title("     " + title, fontsize=8, loc="left", color=fs.INK, pad=4)
    return sc


def chip_map(ax, e24):
    dq, mq = set(), set()
    for m in glob.glob(os.path.join(ROOT, "data/google_willow105/*/*/*/*/metadata.json")):
        j = json.load(open(m))
        dq |= {tuple(q) for q in j["data_qubit_coords"]}
        mq |= {tuple(q) for q in j["meas_qubit_coords"]}
    D, M = np.array([rot(*p) for p in dq]), np.array([rot(*p) for p in mq])
    ax.scatter(D[:, 0], D[:, 1], s=4, color="#DDDDDD", lw=0, zorder=1)
    ax.scatter(M[:, 0], M[:, 1], s=4, color="#DDDDDD", lw=0, zorder=1)
    cnt = Counter((e["cls"], tuple(e["qubit"])) for e in e24 if e["zscan"] >= 5 and e["cls"] in ("measure", "data"))
    for (k, q), n in sorted(cnt.items(), key=lambda kv: kv[1]):
        x, y = rot(*q)
        ax.scatter([x], [y], s=3 + 1.6 * n, color=CCOL[k], alpha=0.9, edgecolor="white", lw=0.5, zorder=3)
    ax.set_aspect("equal")
    ax.margins(0.05)
    ax.axis("off")
    ax.set_title("     Willow faults on the chip", fontsize=8, loc="left", color=fs.INK, pad=4)


def main():
    fs.use()
    e22 = json.load(open(R("real_2022_events.json")))["events"]
    e24 = json.load(open(R("real_willow105_events.json")))["events"]
    d29 = json.load(open(R("taxonomy_willow_d29.json")))["events"]
    fig = plt.figure(figsize=(7.1, 4.6))
    gs = fig.add_gridspec(2, 6, height_ratios=[1, 1.15], hspace=0.55, wspace=0.6)
    a = fig.add_subplot(gs[0, :3]); b = fig.add_subplot(gs[0, 3:])
    c = fig.add_subplot(gs[1, :2]); d = fig.add_subplot(gs[1, 2:4]); e = fig.add_subplot(gs[1, 4:])
    panel_a(a, e22, e24)
    panel_b(b, e22, e24, d29)
    ex22 = max((x for x in e22 if x["distance"] == 5 and x["cls"] == "extended"), key=lambda x: x["zscan"])
    ex24 = max((x for x in e24 if x["distance"] == 5 and x["cls"] == "data"), key=lambda x: x["zscan"])
    sc = patch_map(c, ex22, "2022 burst")
    patch_map(d, ex24, "Willow data-qubit fault", mark=ex24["qubit"])
    cax = d.inset_axes([0.62, -0.02, 0.36, 0.035])
    cb = fig.colorbar(sc, cax=cax, orientation="horizontal", ticks=[0, 7, 14])
    cb.ax.tick_params(labelsize=6, length=2, pad=1)
    cb.outline.set_visible(False)
    cb.set_label("excess (z)", fontsize=6, labelpad=1)
    chip_map(e, e24)
    for ax, k, x, y in ((a, "a", -0.16, 1.06), (b, "b", -0.27, 1.06), (c, "c", -0.04, 1.04), (d, "d", -0.04, 1.04),
                        (e, "e", -0.04, 1.04)):
        fs.label(ax, k, x=x, y=y)
    fs.save(fig, R("fig5_taxonomy"))
    print("wrote", R("fig5_taxonomy.pdf"))


if __name__ == "__main__":
    main()
