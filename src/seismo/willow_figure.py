"""Paper Fig. 5: the six large Willow d=29 events on the chip, their onset traces and fingerprints.

Inputs: results/willow_events.json, willow_uncert.json, willow_calib.json, willow_physics.json,
        willow_deltaf.json and the raw shots in data/willow_scan.
Run:  .venv/bin/python -m src.seismo.willow_figure   -> results/willow_lead_figure.{pdf,png},
      results/willow_figure.{txt,json} (the numbers of panel c, including the lag-2 covariance)"""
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
# Shared paper style (figstyle.py).
C = {"X": fs.BLUE, "Z": fs.BLUE}          # one role color: the real events
INK, INK2, GRID = fs.INK, fs.GREY, fs.NEUTRAL
fs.use()


def _title(ax, t, x=-0.14):
    """Panel letter from a title of the form 'a  text'."""
    letter, _, rest = t.partition("  ")
    fs.panel(ax, letter, rest)


def _cov(B):
    """Detrended space-like, time-like (lag 1) and lag-2 covariances of a window, summed over the chain
    per cycle (space and time as in willow_deltaf.covs)."""
    from scipy.ndimage import uniform_filter1d as uf
    B = B.astype(float)
    r = B - uf(B, 31, axis=0, mode="nearest")
    n = len(B)
    return (r[:, :-1] * r[:, 1:]).sum() / n, (r[:-1] * r[1:]).sum() / n, (r[:-2] * r[2:]).sum() / n


def fig_c(c, big):
    """c: error-type fingerprint, real events vs frequency-shift simulation."""
    from .willow_physics import trace3
    sim = json.load(open(os.path.join(ROOT, "results/willow_deltaf.json")))["res"]
    for eps, col in ((0.0, "#d6d6d6"), (0.1, "#9fd9c9")):
        rs = [r for r in sim if r["eps"] == eps and r["theta"] <= 1.0]
        c.scatter([r["d_space"] for r in rs], [r["d_time"] for r in rs], s=3, color=col, lw=0, zorder=1)
    rows = []
    for k, e in enumerate(big):
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz")); raw, idx = d["raw"], list(d["raw_idx"])
        B3, t0, _ = trace3(e, raw, idx)
        pk = e["shot"]
        b = np.mean([_cov(bits(raw[idx.index(s_)])) for s_ in (pk - 3, pk - 2)], 0)
        w = np.array(_cov(B3[t0:t0 + 300])) - b
        rows.append(dict(event=f"{e['block']}:{e['shot']}", null_space=float(b[0]), null_time=float(b[1]),
                         null_lag2=float(b[2]), d_space=float(w[0]), d_time=float(w[1]), d_lag2=float(w[2]),
                         time_ratio=float((b[1] + w[1]) / b[1])))
        c.scatter([w[0]], [w[1]], s=18, color=C[e["block"][0]], ec="white", lw=0.5, zorder=3,
                  marker="o" if e["block"][0] == "X" else "s")
    # numbers behind panel c and the error-type claims of Sec. IV E (time-like rise, no space-like or lag-2 excess)
    json.dump(dict(window_cycles=300, null="mean of shots -3 and -2", events=rows),
              open(os.path.join(ROOT, "results/willow_figure.json"), "w"), indent=1)
    lines = ["Fig. 5c numbers: detrended covariances per cycle summed over the chain, 300 cycles after onset, minus null shots",
             f"{'event':>12} {'d_space':>8} {'d_time':>8} {'d_lag2':>8} {'time/null':>9}"]
    lines += [f"{r['event']:>12} {r['d_space']:+8.3f} {r['d_time']:+8.3f} {r['d_lag2']:+8.3f} {r['time_ratio']:9.2f}" for r in rows]
    open(os.path.join(ROOT, "results/willow_figure.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    bb = dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85)
    c.text(0.05, 0.72, "measure-qubit dephasing", fontsize=6, color=INK2, va="center", bbox=bb)
    c.text(0.02, -0.38, "+10% data-qubit dephasing", fontsize=6, color=INK2, va="center", bbox=bb)
    c.axvline(0, color=GRID, lw=0.5, zorder=0); c.axhline(0, color=GRID, lw=0.5, zorder=0)
    c.set_xlabel("Δ space-like covariance")
    c.set_ylabel("Δ time-like covariance")
    _title(c, "c  Error type")


def fig_d(dd, big):
    """d: cross-fold test."""
    ph = {e["event"]: e for e in json.load(open(os.path.join(ROOT, "results/willow_physics.json")))["events"]}
    names = [f"{e['block']}:{e['shot']}" for e in big]
    x = np.arange(len(names)) + 1
    fold = [ph[n]["fold_exc"] for n in names]; far = [ph[n]["far_exc"] for n in names]
    dd.bar(x - 0.15, fold, 0.26, color=[C[n[0]] for n in names], lw=0, label="physically near")
    dd.bar(x + 0.15, far, 0.26, color=fs.NEUTRAL, lw=0, label="physically far")
    dd.set_xticks(x); dd.set_xlabel("event"); dd.tick_params(axis="x", which="both", top=False, bottom=False)
    dd.set_ylabel("excess detections\nper cycle per check")
    dd.legend(loc="upper right")
    _title(dd, "d  Chip plane vs chain")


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
    fig = plt.figure(figsize=(fs.PAGE, 4.4))
    G = fig.add_gridspec(2, 2, width_ratios=[1, 1.55], height_ratios=[1.25, 1], wspace=0.3, hspace=0.38)
    # a: chip map, events numbered 1-6
    ax = fig.add_subplot(G[0, 0])
    ax.plot(order[:, 0], order[:, 1], color=GRID, lw=1.2, zorder=1)
    ax.scatter(dq[:, 0], dq[:, 1], s=4, facecolor="white", edgecolor=INK2, lw=0.4, zorder=2)
    ax.scatter(mq[:, 0], mq[:, 1], s=4, color=INK2, lw=0, zorder=2)
    off = {1: (5, -9), 2: (5, -9), 3: (5, -10), 4: (5, 3), 5: (-10, 3), 6: (-10, 3)}
    for k, e in enumerate(big, 1):
        u = unc[f"{e['block']}:{e['shot']}"]
        col = C[e["block"][0]]
        loc = u["r68"] < 5                       # localized: calibrated 68% region smaller than ~half the chip
        if loc:
            ax.add_patch(Circle((u["x0"], u["y0"]), u["r68"], fill=False, ls="--", lw=0.6, ec=col, zorder=3))
        ax.scatter([u["x0"]], [u["y0"]], s=16, color=col if loc else "white", ec=col if not loc else "white",
                   lw=0.8 if loc else 1.2, zorder=4)
        ax.annotate(str(k), (u["x0"], u["y0"]), xytext=off[k], textcoords="offset points", fontsize=6.5,
                    color=INK, zorder=5, bbox=dict(fc="white", ec="none", pad=0.4, alpha=0.85))
    ax.set_aspect("equal"); ax.set_xlim(-1, 12); ax.set_ylim(-0.8, 11); ax.set_xticks([0, 5, 10]); ax.set_yticks([0, 5, 10])
    ax.set_xlabel("chip x (qubit spacings)"); ax.set_ylabel("chip y (qubit spacings)")
    _title(ax, "a  Fitted positions")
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
                a.plot(t, uniform_filter1d(tr, 25), color=C[e["block"][0]], lw=0.6)
        for k in (0, 1):
            a.axvspan(k * 1100 - 98, k * 1100, color="#e4e4e4", lw=0)
        a.axhline(pre, color=INK, lw=0.5, ls=":")
        a.set_xlim(-600, 2100); a.set_ylim(0, 8.5)
        a.set_xticks([-1100 + 501, 501, 1100 + 501]); a.set_xticklabels(["$-$1", "0", "+1"])
        a.text(0.97, 0.95, f"{i + 1}  ({e['block'][0]})", transform=a.transAxes, fontsize=6.5, color=INK, va="top", ha="right")
        a.tick_params(labelsize=6)
        if i % 3: a.set_yticklabels([])
        if i == 3:
            a.set_ylabel("detection events per cycle, whole chain"); a.yaxis.set_label_coords(-0.2, 1.12)
        if i == 0: fs.panel(a, "b", dx=-26)
        if i == 4: a.set_xlabel("shot relative to the event (≈1 ms each)")
    fig_c(fig.add_subplot(G[1, 0]), big)
    fig_d(fig.add_subplot(G[1, 1]), big)
    out = os.path.join(ROOT, "results/willow_lead_figure.png")
    fs.save(fig, out[:-4])
    print(out)
    print("event key:", ", ".join(f"{k}={e['block']}" for k, e in enumerate(big, 1)))


if __name__ == "__main__":
    main()
