"""Lead figure for R11: the six large Willow d=29 events on the chip and their onset traces.
Run:  .venv/bin/python -m src.seismo.willow_figure   -> results/willow_lead_figure.png"""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from scipy.ndimage import uniform_filter1d
from . import figstyle as fs
from .willow_physics import bits

ROOT = os.path.join(os.path.dirname(__file__), "../..")
# Shared paper style (figstyle.py). Both bases are Willow events, so blue and violet; red is kept
# for 2022 hardware in the taxonomy figure.
C = {"X": fs.BLUE, "Z": fs.VIOLET}
INK, INK2, GRID = fs.INK, fs.GREY, fs.NEUTRAL
fs.use()


def _title(ax, t, x=-0.14):
    letter, _, rest = t.partition("  ")
    fs.label(ax, letter, x=x, y=1.03)
    ax.set_title(rest, loc="left", fontsize=8.5, color=INK, pad=6)


def _cov(B):
    from scipy.ndimage import uniform_filter1d as uf
    B = B.astype(float)
    r = B - uf(B, 31, axis=0, mode="nearest")
    n = len(B)
    return (r[:, :-1] * r[:, 1:]).sum() / n, (r[:-1] * r[1:]).sum() / n


def fig_c(c, big):
    """c: error-type fingerprint, real events vs frequency-shift simulation."""
    from .willow_physics import trace3
    sim = json.load(open(os.path.join(ROOT, "results/willow_deltaf.json")))["res"]
    for eps, col in ((0.0, fs.NEUTRAL), (0.1, "#D7B5D2")):
        rs = [r for r in sim if r["eps"] == eps and r["theta"] <= 1.0]
        c.scatter([r["d_space"] for r in rs], [r["d_time"] for r in rs], s=5, color=col, lw=0, zorder=1)
    for k, e in enumerate(big):
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz")); raw, idx = d["raw"], list(d["raw_idx"])
        B3, t0, _ = trace3(e, raw, idx)
        pk = e["shot"]
        b = np.mean([_cov(bits(raw[idx.index(s_)])) for s_ in (pk - 3, pk - 2)], 0)
        w = np.array(_cov(B3[t0:t0 + 300])) - b
        c.scatter([w[0]], [w[1]], s=30, color=C[e["block"][0]], ec="white", lw=0.8, zorder=3)
    bb = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85)
    c.text(0.05, 0.72, "measure-qubit dephasing", fontsize=6.5, color=INK2, va="center", bbox=bb)
    c.text(0.02, -0.38, "+10% data-qubit dephasing", fontsize=6.5, color="#9B4F96", va="center", bbox=bb)
    c.axvline(0, color=GRID, lw=0.6, zorder=0); c.axhline(0, color=GRID, lw=0.6, zorder=0)
    c.set_xlabel("$\\Delta$ space-like covariance", fontsize=7)
    c.set_ylabel("$\\Delta$ time-like covariance", fontsize=7)
    c.tick_params(labelsize=6.5)
    _title(c, "c  Error type: real (dots) vs simulated")


def fig_d(dd, big):
    """d: cross-fold test."""
    ph = {e["event"]: e for e in json.load(open(os.path.join(ROOT, "results/willow_physics.json")))["events"]}
    names = [f"{e['block']}:{e['shot']}" for e in big]
    x = np.arange(len(names)) + 1
    fold = [ph[n]["fold_exc"] for n in names]; far = [ph[n]["far_exc"] for n in names]
    dd.bar(x - 0.18, fold, 0.34, color=[C[n[0]] for n in names], edgecolor=fs.DARK, lw=0.5, label="physically near")
    dd.bar(x + 0.18, far, 0.34, color=fs.NEUTRAL, edgecolor=fs.DARK, lw=0.5, label="physically far")
    dd.set_xticks(x); dd.set_xlabel("event", fontsize=7)
    dd.set_ylabel("excess detections\nper round per check", fontsize=7)
    dd.tick_params(labelsize=6.5)
    dd.legend(fontsize=6.5, loc="upper right")
    _title(dd, "d  Cross-fold test")


def main():
    meta = json.load(open(os.path.join(ROOT, "data/willow_scan/index.json")))["meta"]
    order = np.array(json.loads(meta["qubit_order"]) if isinstance(meta["qubit_order"], str) else meta["qubit_order"], float)
    mq, dq = np.array(meta["meas_qubits"], float), np.array(meta["data_qubits"], float)
    unc = {e["event"]: e for e in json.load(open(os.path.join(ROOT, "results/willow_uncert.json")))["events"]}
    cal = {c["event"]: c for c in json.load(open(os.path.join(ROOT, "results/willow_calib.json")))["calibrated"]}
    for k_, u_ in unc.items():                  # calibrated 68% radius (coverage on injected events)
        u_["r68"] = cal[k_]["r68"]
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    big = sorted([e for e in ev["events"] if e["z_total"] >= 17], key=lambda e: -e["z_total"])
    fig = plt.figure(figsize=(7.1, 4.8))
    G = fig.add_gridspec(2, 2, width_ratios=[1, 1.55], height_ratios=[1.25, 1], wspace=0.28, hspace=0.42)
    # a: chip map, events numbered 1-6
    ax = fig.add_subplot(G[0, 0])
    ax.plot(order[:, 0], order[:, 1], color=GRID, lw=2, zorder=1)
    ax.scatter(dq[:, 0], dq[:, 1], s=6, facecolor="white", edgecolor=INK2, lw=0.5, zorder=2)
    ax.scatter(mq[:, 0], mq[:, 1], s=6, color=INK2, zorder=2)
    off = {1: (5, -9), 2: (5, -9), 3: (5, 2), 4: (5, 3), 5: (-10, 3), 6: (-10, 3)}
    for k, e in enumerate(big, 1):
        u = unc[f"{e['block']}:{e['shot']}"]
        col = C[e["block"][0]]
        loc = u["r68"] < 5                       # localized: calibrated 68% region smaller than ~half the chip
        if loc:
            ax.add_patch(Circle((u["x0"], u["y0"]), u["r68"], fill=False, ls="--", lw=0.8, ec=col, zorder=3))
        ax.scatter([u["x0"]], [u["y0"]], s=26, color=col if loc else "white", ec=col if not loc else "white",
                   lw=0.8 if loc else 1.2, zorder=4)
        ax.annotate(str(k), (u["x0"], u["y0"]), xytext=off[k], textcoords="offset points", fontsize=7, fontweight="bold",
                    color=col, zorder=5)
    ax.scatter([8.0], [7.5], marker="x", s=26, color=INK, lw=1.0, zorder=4)
    ax.set_aspect("equal"); ax.set_xlim(-1.5, 12); ax.set_ylim(-2.5, 11)
    ax.set_xlabel("chip x (qubit pitch)", fontsize=7); ax.set_ylabel("chip y (qubit pitch)", fontsize=7)
    ax.tick_params(labelsize=6.5)
    _title(ax, "a  Six hourly events on the chip")
    # b: traces, 2 x 3
    gb = G[0, 1].subgridspec(2, 3, wspace=0.12, hspace=0.45)
    for i, e in enumerate(big):
        a = fig.add_subplot(gb[i // 3, i % 3])
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz")); raw, idx = d["raw"], list(d["raw_idx"])
        pk = e["shot"]
        pre = np.concatenate([bits(raw[idx.index(s)]).sum(1) for s in range(pk - 3, pk - 1) if s in idx]).mean()
        for k in (-1, 0, 1):
            if pk + k in idx:
                tr = bits(raw[idx.index(pk + k)]).sum(1).astype(float)
                t = np.arange(len(tr)) + k * 1100
                a.plot(t, uniform_filter1d(tr, 25), color=C[e["block"][0]], lw=0.8)
        for k in (0, 1):
            a.axvspan(k * 1100 - 98, k * 1100, color="#EEEEEE", lw=0)
        a.axhline(pre, color=INK2, lw=0.6, ls=":")
        a.set_xlim(-600, 2100); a.set_ylim(0, 8.5)
        a.set_xticks([-1100 + 501, 501, 1100 + 501]); a.set_xticklabels(["$-$1", "0", "+1"])
        a.text(0.04, 0.95, f"{i + 1}", transform=a.transAxes, fontsize=7, fontweight="bold", color=C[e["block"][0]], va="top")
        a.tick_params(labelsize=6)
        if i % 3: a.set_yticklabels([])
        else: a.set_ylabel("detections/round", fontsize=6.5, labelpad=1)
        if i == 0: _title(a, "b  Three consecutive shots per event", x=-0.45)
        if i == 4: a.set_xlabel("shot relative to the event ($\\approx$1 ms each)", fontsize=6.5)
    fig_c(fig.add_subplot(G[1, 0]), big)
    fig_d(fig.add_subplot(G[1, 1]), big)
    out = os.path.join(ROOT, "results/willow_lead_figure.png")
    fs.save(fig, out[:-4])
    print(out)
    print("event key:", ", ".join(f"{k}={e['block']}" for k, e in enumerate(big, 1)))


if __name__ == "__main__":
    main()
