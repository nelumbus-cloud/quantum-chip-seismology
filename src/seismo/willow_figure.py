"""Lead figure for R11: the six large Willow d=29 events on the chip and their onset traces.
Run:  .venv/bin/python -m src.seismo.willow_figure   -> results/willow_lead_figure.png"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import uniform_filter1d
from .willow_physics import bits

ROOT = os.path.join(os.path.dirname(__file__), "../..")
C = {"X": "#257de0", "Z": "#f47230"}
INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False})


def main():
    meta = json.load(open(os.path.join(ROOT, "data/willow_scan/index.json")))["meta"]
    order = np.array(json.loads(meta["qubit_order"]) if isinstance(meta["qubit_order"], str) else meta["qubit_order"], float)
    mq, dq = np.array(meta["meas_qubits"], float), np.array(meta["data_qubits"], float)
    unc = {e["event"]: e for e in json.load(open(os.path.join(ROOT, "results/willow_uncert.json")))["events"]}
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    big = sorted([e for e in ev["events"] if e["z_total"] >= 17], key=lambda e: -e["z_total"])
    fig = plt.figure(figsize=(12, 5.6))
    gs = fig.add_gridspec(2, 5, width_ratios=[1.35, 0.12, 1, 1, 1], wspace=0.3, hspace=0.45)
    ax = fig.add_subplot(gs[:, 0])
    ax.plot(order[:, 0], order[:, 1], color=GRID, lw=2, zorder=1)
    ax.scatter(dq[:, 0], dq[:, 1], s=14, facecolor="white", edgecolor=INK2, lw=0.8, zorder=2, label="data qubit")
    ax.scatter(mq[:, 0], mq[:, 1], s=14, color=INK2, zorder=2, label="measure qubit (sensor)")
    for e in big:
        u = unc[f"{e['block']}:{e['shot']}"]
        col = C[e["block"][0]]
        ax.add_patch(Circle((u["x0"], u["y0"]), u["r68"], fill=False, ls="--", lw=1.2, ec=col, zorder=3))
        ax.scatter([u["x0"]], [u["y0"]], s=70, color=col, ec="white", lw=2, zorder=4)
        off = {"Z_90": (8, 6), "Z_11": (-34, -4), "X_16": (7, -10), "X_74": (-32, 4), "X_38": (6, -11), "X_46": (7, 2)}[e["block"]]
        ax.annotate(e["block"], (u["x0"], u["y0"]), xytext=off, textcoords="offset points", color=INK, fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), zorder=5)
    ax.scatter([8.0], [7.5], marker="x", s=60, color=INK, zorder=4)
    ax.annotate("recurrent\nsingle-qubit fault", (8.0, 7.5), xytext=(8, 4), textcoords="offset points", fontsize=7.5, color=INK2)
    for b in "XZ":
        ax.scatter([], [], s=60, color=C[b], label=f"event centre, {b}-basis run")
    ax.plot([], [], ls="--", color=INK2, label="68% region")
    ax.set_aspect("equal"); ax.set_xlim(-1.5, 12); ax.set_ylim(-2.5, 11)
    ax.set_xlabel("chip x (qubit pitch)"); ax.set_ylabel("chip y (qubit pitch)")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.14), ncol=2, fontsize=7, frameon=False)
    ax.set_title("a  Six hourly events,\n    located from syndromes alone", loc="left", fontsize=10, color=INK)
    for i, e in enumerate(big):
        a = fig.add_subplot(gs[i // 3, 2 + i % 3])
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz")); raw, idx = d["raw"], list(d["raw_idx"])
        pk = e["shot"]
        pre = np.concatenate([bits(raw[idx.index(s)]).sum(1) for s in range(pk - 3, pk - 1) if s in idx]).mean()
        for k in (-1, 0, 1):                       # previous, peak and next shot, each its own segment
            if pk + k in idx:
                tr = bits(raw[idx.index(pk + k)]).sum(1).astype(float)
                t = np.arange(len(tr)) + k * 1100     # shots drawn with a gap (inter-shot time unknown)
                a.plot(t, uniform_filter1d(tr, 25), color=C[e["block"][0]], lw=1.3)
        for k in (0, 1):
            a.axvspan(k * 1100 - 98, k * 1100, color="#f2f2f2", lw=0)
        a.axhline(pre, color=INK2, lw=1, ls=":")
        a.set_xlim(-600, 2100); a.set_ylim(0, 8.5)
        a.set_xticks([-1100 + 501, 501, 1100 + 501]); a.set_xticklabels(["prev", "peak", "next"])
        a.set_title(f"{e['block']}  ({e['z_total']:.0f}σ)", fontsize=8.5, loc="left", color=INK)
        if i % 3 == 0: a.set_ylabel("detections / round")
        if i == 4: a.set_xlabel("consecutive shots (1,002 rounds ≈ 1 ms each)")
    fig.text(0.40, 0.95, "b  Detections per round, three consecutive shots\n    (25-round mean; dotted: baseline; grey: between shots)", fontsize=10, color=INK)
    out = os.path.join(ROOT, "results/willow_lead_figure.png")
    fig.savefig(out, dpi=200, bbox_inches="tight", facecolor="white")
    print(out)


if __name__ == "__main__":
    main()
