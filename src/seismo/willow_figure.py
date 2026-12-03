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


def fig_c_d(fig, gs, big):
    """c: error-type fingerprint, real events vs frequency-shift simulation; d: cross-fold test."""
    from .willow_physics import trace3
    c = fig.add_subplot(gs[2, 0])
    sim = json.load(open(os.path.join(ROOT, "results/willow_deltaf.json")))["res"]
    for eps, col, lab in ((0.0, fs.NEUTRAL, "simulated, measure-qubit dephasing only"),
                          (0.1, "#D7B5D2", "simulated, + 10% data-qubit dephasing")):
        rs = [r for r in sim if r["eps"] == eps and r["theta"] <= 1.0]
        c.scatter([r["d_space"] for r in rs], [r["d_time"] for r in rs], s=6, color=col, lw=0, label=lab, zorder=1)
    for e in big:
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz")); raw, idx = d["raw"], list(d["raw_idx"])
        B3, t0, _ = trace3(e, raw, idx)
        pk = e["shot"]
        b = np.mean([_cov(bits(raw[idx.index(s_)])) for s_ in (pk - 3, pk - 2)], 0)
        w = np.array(_cov(B3[t0:t0 + 300])) - b
        c.scatter([w[0]], [w[1]], s=34, color=C[e["block"][0]], ec="white", lw=1.0, zorder=3)
    for b_ in "XZ":
        c.scatter([], [], s=30, color=C[b_], ec="white", label=f"real event, {b_}-basis run")
    c.axvline(0, color=GRID, lw=0.8, zorder=0); c.axhline(0, color=GRID, lw=0.8, zorder=0)
    c.set_xlabel("Δ space-like covariance\n(data-qubit errors)", fontsize=7)
    c.set_ylabel("Δ time-like covariance\n(measurement errors)", fontsize=7)
    c.tick_params(labelsize=6.5)
    c.legend(fontsize=6, loc="upper center", bbox_to_anchor=(0.5, -0.36), ncol=1, markerscale=1.3, handletextpad=0.2)
    _title(c, "c  Real vs simulated", x=-0.3)
    dd = fig.add_subplot(gs[2, 2:])
    ph = {e["event"]: e for e in json.load(open(os.path.join(ROOT, "results/willow_physics.json")))["events"]}
    names = [f"{e['block']}:{e['shot']}" for e in big]
    x = np.arange(len(names))
    fold = [ph[n]["fold_exc"] for n in names]; far = [ph[n]["far_exc"] for n in names]
    dd.bar(x - 0.18, fold, 0.34, color=[C[n[0]] for n in names], edgecolor=fs.DARK, lw=0.6,
           label="far along the chain, physically near")
    dd.bar(x + 0.18, far, 0.34, color=fs.NEUTRAL, edgecolor=fs.DARK, lw=0.6, label="far along the chain, physically far")
    for xi, f_, a_ in zip(x, fold, far):
        dd.annotate(f"×{f_ / a_:.1f}", (xi - 0.18, f_), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=6.5)
    dd.set_xticks(x); dd.set_xticklabels([n.split(":")[0] for n in names])
    dd.set_ylabel("excess detections\nper round per check", fontsize=7)
    dd.tick_params(labelsize=6.5)
    dd.legend(fontsize=6.5)
    _title(dd, "d  Cross-fold test: the events live in the chip plane", x=-0.12)


def main():
    meta = json.load(open(os.path.join(ROOT, "data/willow_scan/index.json")))["meta"]
    order = np.array(json.loads(meta["qubit_order"]) if isinstance(meta["qubit_order"], str) else meta["qubit_order"], float)
    mq, dq = np.array(meta["meas_qubits"], float), np.array(meta["data_qubits"], float)
    unc = {e["event"]: e for e in json.load(open(os.path.join(ROOT, "results/willow_uncert.json")))["events"]}
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    big = sorted([e for e in ev["events"] if e["z_total"] >= 17], key=lambda e: -e["z_total"])
    fig = plt.figure(figsize=(7.1, 7.6))
    gs = fig.add_gridspec(3, 5, width_ratios=[1.35, 0.3, 1, 1, 1], height_ratios=[1, 1, 1.15], wspace=0.35, hspace=0.75)
    ax = fig.add_subplot(gs[:2, 0])
    ax.plot(order[:, 0], order[:, 1], color=GRID, lw=2, zorder=1)
    ax.scatter(dq[:, 0], dq[:, 1], s=7, facecolor="white", edgecolor=INK2, lw=0.6, zorder=2, label="data qubit")
    ax.scatter(mq[:, 0], mq[:, 1], s=7, color=INK2, zorder=2, label="measure qubit (sensor)")
    for e in big:
        u = unc[f"{e['block']}:{e['shot']}"]
        col = C[e["block"][0]]
        ax.add_patch(Circle((u["x0"], u["y0"]), u["r68"], fill=False, ls="--", lw=0.9, ec=col, zorder=3))
        ax.scatter([u["x0"]], [u["y0"]], s=36, color=col, ec="white", lw=1.2, zorder=4)
        off = {"Z_90": (8, 6), "Z_11": (-34, -4), "X_16": (7, -10), "X_74": (-32, 4), "X_38": (6, -11), "X_46": (7, 2)}[e["block"]]
        ax.annotate(e["block"], (u["x0"], u["y0"]), xytext=off, textcoords="offset points", color=INK, fontsize=6.5,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85), zorder=5)
    ax.scatter([8.0], [7.5], marker="x", s=36, color=INK, lw=1.2, zorder=4)
    ax.annotate("recurrent fault", (8.0, 7.5), xytext=(11.8, 10.2), textcoords="data", ha="right", fontsize=6.3, color=INK2,
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
    for b in "XZ":
        ax.scatter([], [], s=36, color=C[b], label=f"event centre, {b}-basis run")
    ax.plot([], [], ls="--", color=INK2, label="68% region")
    ax.set_aspect("equal"); ax.set_xlim(-1.5, 12); ax.set_ylim(-2.5, 11)
    ax.set_xlabel("chip x (qubit pitch)", fontsize=7); ax.set_ylabel("chip y (qubit pitch)", fontsize=7)
    ax.tick_params(labelsize=6.5)
    ax.legend(loc="upper center", bbox_to_anchor=(0.45, -0.27), ncol=1, fontsize=6, handletextpad=0.3, columnspacing=0.8)
    _title(ax, "a  Six hourly events", x=-0.16)
    for i, e in enumerate(big):
        a = fig.add_subplot(gs[i // 3, 2 + i % 3])
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz")); raw, idx = d["raw"], list(d["raw_idx"])
        pk = e["shot"]
        pre = np.concatenate([bits(raw[idx.index(s)]).sum(1) for s in range(pk - 3, pk - 1) if s in idx]).mean()
        for k in (-1, 0, 1):                       # previous, peak and next shot, each its own segment
            if pk + k in idx:
                tr = bits(raw[idx.index(pk + k)]).sum(1).astype(float)
                t = np.arange(len(tr)) + k * 1100     # shots drawn with a gap (inter-shot time unknown)
                a.plot(t, uniform_filter1d(tr, 25), color=C[e["block"][0]], lw=1.1)
        for k in (0, 1):
            a.axvspan(k * 1100 - 98, k * 1100, color="#EEEEEE", lw=0)
        a.axhline(pre, color=INK2, lw=0.8, ls=":")
        a.set_xlim(-600, 2100); a.set_ylim(0, 8.5)
        a.set_xticks([-1100 + 501, 501, 1100 + 501]); a.set_xticklabels(["prev", "peak", "next"])
        a.set_title(f"{e['block']}  ({e['z_total']:.0f}σ)", fontsize=7, loc="left", color=INK, pad=3)
        a.tick_params(labelsize=6.5)
        if i % 3 == 0: a.set_ylabel("detections / round", fontsize=7)
        if i == 4: a.set_xlabel("consecutive shots (1,002 rounds ≈ 1 ms each)", fontsize=7)
    fig_c_d(fig, gs, big)
    p0 = fig.axes[1].get_position()
    fig.text(p0.x0 - 0.06, p0.y1 + 0.035, "b", fontsize=11, fontweight="bold", color=INK, va="bottom")
    fig.text(p0.x0 - 0.03, p0.y1 + 0.035, "Detections per round, three consecutive shots "
             "(25-round mean; dotted: baseline; grey: between shots)", fontsize=7, color=INK, va="bottom")
    out = os.path.join(ROOT, "results/willow_lead_figure.png")
    fs.save(fig, out[:-4])
    print(out)


if __name__ == "__main__":
    main()
