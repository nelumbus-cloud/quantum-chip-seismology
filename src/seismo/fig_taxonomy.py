"""Figure: one event taxonomy across two processor generations (Tables 1-2 as a picture).

  a  How many checks an event lights, per dataset and patch size (strong events, scan z > 8).
  b  Class composition per dataset (z > 5; Willow d=29 from taxonomy.py).
  c  A 2022 burst on a d=5 patch: per-check excess z on the patch layout.
  d  A Willow event on a d=5 patch: one data qubit's checks.
  e  Where the Willow single-qubit faults sit on the 105-qubit chip (all patches pooled).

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
CCOL = {"extended": fs.BLUE, "two-fault": fs.TEAL, "measure": "#D7B5D2", "data": fs.VIOLET, "unresolved": fs.NEUTRAL}
ZCMAP = LinearSegmentedColormap.from_list("z", ["#FFFFFF", "#DCE7F3", fs.BLUE2, fs.BLUE, "#08254A"])


def panel_a(ax, e22, e24):
    groups = [("2022", 3, e22), ("2022", 5, e22), ("2022", 25, e22), ("Willow", 3, e24), ("Willow", 5, e24),
              ("Willow", 7, e24)]
    rng = np.random.default_rng(0)
    for i, (gen, d, ev) in enumerate(groups):
        v = np.array([e["frac_sig"] for e in ev if e["distance"] == d and e["zscan"] >= 8]) * 100
        col = fs.RED if gen == "2022" else fs.BLUE
        x = i + (i >= 3) * 0.6
        ax.scatter(x + rng.uniform(-0.18, 0.18, len(v)), v + rng.uniform(-1.2, 1.2, len(v)), s=9, color=col,
                   alpha=0.55, lw=0, zorder=2)
        ax.plot([x - 0.3, x + 0.3], [np.median(v)] * 2, color=fs.INK, lw=2, zorder=3, solid_capstyle="butt")
        ax.text(x, -14, f"d={d}", ha="center", va="top", fontsize=7.5, color=fs.DARK)
        ax.text(x, -24, f"n={len(v)}", ha="center", va="top", fontsize=6.5, color=fs.GREY)
    ax.text(1, 108, "2022 (no gap eng.)", ha="center", va="bottom", fontsize=7.5, color=fs.RED, fontweight="bold")
    ax.text(4.6, 108, "Willow (gap-eng.)", ha="center", va="bottom", fontsize=7.5, color=fs.BLUE, fontweight="bold")
    ax.set_xticks([])
    ax.set_xlim(-0.6, 5.2 + 0.6)
    ax.set_ylim(0, 118)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_ylabel("checks raised per event (%)")
    ax.spines["bottom"].set_visible(False)


def panel_b(ax, e22, e24, d29):
    rows = [("2022\nsurface + rep.", Counter(e["cls"] for e in e22 if e["zscan"] >= 5)),
            ("Willow 105Q\nsurface", Counter(e["cls"] for e in e24 if e["zscan"] >= 5)),
            ("Willow d=29\nrepetition", Counter("extended" if r["cls"] == "chip-wide" else r["cls"] for r in d29))]
    d3_two = sum(1 for e in e22 if e["zscan"] >= 5 and e["distance"] == 3 and e["cls"] == "two-fault")
    for i, (name, c) in enumerate(rows):
        n = sum(c.values())
        left = 0.0
        for k in CLS:
            w = c.get(k, 0) / n
            if w == 0:
                continue
            hatch = None
            if i == 0 and k == "two-fault":      # 2022 d=3: footprint and two faults not separable
                wd3 = d3_two / n
                ax.barh(i, wd3, left=left, color="white", edgecolor=CCOL[k], hatch="////", lw=0.8, height=0.62)
                ax.barh(i, w - wd3, left=left + wd3, color=CCOL[k], edgecolor="white", lw=0.8, height=0.62)
            else:
                ax.barh(i, w, left=left, color=CCOL[k], edgecolor="white", lw=0.8, height=0.62, hatch=hatch)
            if w > 0.07:
                hatched = i == 0 and k == "two-fault"
                ax.text(left + w / 2, i, f"{c[k]}", ha="center", va="center", fontsize=7,
                        color=fs.INK if hatched or k in ("measure", "unresolved") else "white",
                        bbox=dict(facecolor="white", edgecolor="none", pad=1.0) if hatched else None)
            left += w
        ax.text(1.02, i, f"n={n}", va="center", fontsize=7, color=fs.GREY)
    ax.set_yticks(range(len(rows)), [r[0] for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.5, 1], ["0", "50", "100%"])
    ax.set_xlabel("share of events")
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    hs = [plt.Rectangle((0, 0), 1, 1, color=CCOL[k]) for k in CLS]
    hs.append(plt.Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=CCOL["two-fault"], hatch="////", lw=0.8))
    labs = ["extended (impact-like)", "two faults", "measure-qubit fault", "data-qubit fault", "unresolved",
            "d=3: impact or two faults"]
    ax.legend(hs, labs, ncol=2, loc="upper center", bbox_to_anchor=(0.42, -0.28), fontsize=6.8, handlelength=1.2,
              columnspacing=1.0, labelspacing=0.35)


def patch_map(ax, e, title, mark=None):
    S = np.array(e["sites"])
    z = np.clip(np.array(e["z"]), 0, 14)
    # Google coordinates: rotate 45 degrees so the patch sits square on the page
    X, Y = (S[:, 1] - S[:, 0]) / np.sqrt(2), -(S[:, 1] + S[:, 0]) / np.sqrt(2)
    sc = ax.scatter(X, Y, c=z, cmap=ZCMAP, vmin=0, vmax=14, s=95, marker="D", edgecolor=fs.GREY, lw=0.5, zorder=2)
    if mark is not None:
        mx, my = (mark[1] - mark[0]) / np.sqrt(2), -(mark[1] + mark[0]) / np.sqrt(2)
        ax.scatter([mx], [my], marker="o", s=60, facecolor="none", edgecolor=fs.RED, lw=1.6, zorder=3)
        ax.annotate("faulty data qubit", (mx, my), xytext=(-48, -22), textcoords="offset points", fontsize=6.5,
                    ha="center", color=fs.RED, arrowprops=dict(arrowstyle="-", color=fs.RED, lw=0.8))
    ax.set_aspect("equal")
    ax.margins(0.12)
    ax.axis("off")
    ax.set_title(title, fontsize=8, loc="left", color=fs.INK, pad=8)
    return sc


def chip_map(ax, e24):
    dq, mq = set(), set()
    for m in glob.glob(os.path.join(ROOT, "data/google_willow105/*/*/*/*/metadata.json")):
        j = json.load(open(m))
        dq |= {tuple(q) for q in j["data_qubit_coords"]}
        mq |= {tuple(q) for q in j["meas_qubit_coords"]}
    rot = lambda p: ((p[1] - p[0]) / np.sqrt(2), -(p[1] + p[0]) / np.sqrt(2))
    D, M = np.array([rot(p) for p in dq]), np.array([rot(p) for p in mq])
    ax.scatter(D[:, 0], D[:, 1], s=7, facecolor="white", edgecolor=fs.NEUTRAL, lw=0.7, zorder=1)
    ax.scatter(M[:, 0], M[:, 1], s=7, color=fs.NEUTRAL, lw=0, zorder=1)
    cnt = Counter((e["cls"], tuple(e["qubit"])) for e in e24 if e["zscan"] >= 5 and e["cls"] in ("measure", "data"))
    for (k, q), n in cnt.items():
        x, y = rot(q)
        ax.scatter([x], [y], s=4 + 2.2 * n, color=CCOL[k], alpha=0.85, edgecolor="white", lw=0.6, zorder=3)
    top = sorted(cnt.items(), key=lambda kv: -kv[1])[:4]
    offs = [(-30, 34), (40, 22), (-42, -30), (40, -26)]
    for ((k, q), n), off in zip(sorted(top, key=lambda kv: -rot(kv[0][1])[1]), offs):
        x, y = rot(q)
        ax.annotate(f"{k} ({q[0]:g},{q[1]:g}): {n}", (x, y), xytext=off, textcoords="offset points", fontsize=6.3,
                    color=fs.INK, ha="center", va="center",
                    arrowprops=dict(arrowstyle="-", color=fs.GREY, lw=0.6, shrinkA=1, shrinkB=3))
    for n in (10, 50, 100):
        ax.scatter([], [], s=4 + 2.2 * n, color=fs.GREY, alpha=0.6, label=f"{n}")
    ax.scatter([], [], s=30, color=CCOL["measure"], label="measure qubit")
    ax.scatter([], [], s=30, color=CCOL["data"], label="data qubit")
    ax.legend(title="events per qubit", loc="center left", fontsize=6.3, title_fontsize=6.3, labelspacing=0.9,
              borderpad=0.2, handletextpad=0.5, bbox_to_anchor=(1.0, 0.45))
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("Willow: where the single-qubit\nfaults sit (105-qubit chip)", fontsize=8, loc="left", color=fs.INK, pad=8)


def main():
    fs.use()
    e22 = json.load(open(R("real_2022_events.json")))["events"]
    e24 = json.load(open(R("real_willow105_events.json")))["events"]
    d29 = json.load(open(R("taxonomy_willow_d29.json")))["events"]
    fig = plt.figure(figsize=(7.1, 6.2))
    gs = fig.add_gridspec(2, 6, height_ratios=[1, 1.1], hspace=0.95, wspace=0.9)
    a = fig.add_subplot(gs[0, :3]); b = fig.add_subplot(gs[0, 3:])
    c = fig.add_subplot(gs[1, :2]); d = fig.add_subplot(gs[1, 2:4]); e = fig.add_subplot(gs[1, 4:])
    panel_a(a, e22, e24)
    panel_b(b, e22, e24, d29)
    ex22 = max((x for x in e22 if x["distance"] == 5 and x["cls"] == "extended"), key=lambda x: x["zscan"])
    ex24 = max((x for x in e24 if x["distance"] == 5 and x["cls"] == "data"), key=lambda x: x["zscan"])
    sc = patch_map(c, ex22, f"2022 d=5: burst\n({ex22['n_sig']}/{ex22['n_checks']} checks raised)")
    patch_map(d, ex24, f"Willow d=5: one data qubit\n({ex24['n_sig']}/{ex24['n_checks']} checks raised)",
              mark=ex24["qubit"])
    cb = fig.colorbar(sc, ax=[c, d], orientation="horizontal", fraction=0.05, pad=0.02, aspect=30, shrink=0.7)
    cb.set_label("per-check excess (z, empirical null)", fontsize=7)
    cb.ax.tick_params(labelsize=6.5)
    cb.outline.set_linewidth(0.6)
    chip_map(e, e24)
    for ax, k, x, y in ((a, "a", -0.2, 1.1), (b, "b", -0.42, 1.02), (c, "c", -0.06, 1.13), (d, "d", -0.06, 1.13),
                        (e, "e", -0.06, 1.13)):
        fs.label(ax, k, x=x, y=y)
    fs.save(fig, R("fig5_taxonomy"))
    print("wrote", R("fig5_taxonomy.pdf"), R("fig5_taxonomy.png"))


if __name__ == "__main__":
    main()
