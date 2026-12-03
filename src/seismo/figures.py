"""Paper figures 2 (accuracy vs bound, array scaling) and 3 (robustness to unmodelled physics).
Reads only results/*.json|txt. Run:  .venv/bin/python -m src.seismo.figures"""
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.join(os.path.dirname(__file__), "../..")
R = lambda f: os.path.join(ROOT, "results", f)
S1, S2, S3 = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True})


def title(ax, t):
    ax.set_title(t, loc="left", fontsize=10, color=INK)


def fig2():
    rows = json.load(open(R("exp13_sandwich.json")))["rows"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(10, 3.8), gridspec_kw=dict(width_ratios=[1.4, 1]))
    names = [r["name"].replace(" (middle)", "\n(middle)") for r in rows]
    y = np.arange(len(rows))[::-1]
    for key, col, lab, mk in (("naive", INK2, "independent-detector CRB", "|"), ("sandwich", S1, "sandwich (Godambe) bound", "D"),
                              ("rmse", S2, "achieved RMSE", "o")):
        a.scatter([r[key] for r in rows], y, color=col, marker=mk, s=50 if mk != "|" else 120, zorder=3, label=lab)
    for yy, r in zip(y, rows):
        a.plot([r["sandwich"], r["rmse"]], [yy, yy], color=GRID, lw=3, zorder=1)
    a.set_yticks(y); a.set_yticklabels(names); a.set_xlabel("RMS position error (qubit spacings)")
    a.set_xlim(0, 3); a.legend(loc="lower right", fontsize=7.5, frameon=False)
    title(a, "a  Achieved error vs bounds, per impact position")
    txt = open(R("exp5_array.txt")).read()
    reg = {m.group(1): tuple(map(float, m.groups()[1:])) for m in re.finditer(
        r"^\s*(patch|gap|margin)\s+\d+\s+\|\s+([\d.]+)\s+([\d.]+)\s+[\d.]+\s+\|\s+([\d.]+)\s+([\d.]+)", txt, re.M)}
    k = ["patch", "gap", "margin"]
    x = np.arange(3)
    b.bar(x - 0.18, [reg[r][3] for r in k], 0.34, color=INK2, label="one patch's syndromes")
    b.bar(x + 0.18, [reg[r][1] for r in k], 0.34, color=S1, label="all nine patches (array)")
    for xi, r in zip(x, k):
        b.annotate(f"det {100 * reg[r][2]:.0f}%", (xi - 0.18, reg[r][3]), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7)
        b.annotate(f"det {100 * reg[r][0]:.0f}%", (xi + 0.18, reg[r][1]), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7)
    b.set_xticks(x); b.set_xticklabels(["impact on a patch", "in a gap\nbetween patches", "outside the array"])
    b.set_ylabel("median error (qubit spacings)"); b.set_ylim(0, 17)
    b.legend(fontsize=7.5, frameon=False, loc="upper left"); b.grid(axis="x", visible=False)
    title(b, "b  A tiled chip is a detector array")
    fig.tight_layout()
    fig.savefig(R("fig2_accuracy.png"), dpi=200, facecolor="white")


def fig3():
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(12, 3.6))
    # a: R9 transport model
    txt = open(R("exp11_pde.txt")).read()
    vals = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in
            re.finditer(r"^\s*(iso|trap|aniso)\s+all\s+\d+\s+[\d.]+\s+([\d.]+)\s+[\d.]+\s+([\d.]+)", txt, re.M)}
    lab = {"iso": "homogeneous", "trap": "absorbing trap\n(shadowing)", "aniso": "anisotropic\n(3:1)"}
    x = np.arange(3)
    k = ["iso", "trap", "aniso"]
    a.bar(x - 0.18, [vals[v][0] for v in k], 0.34, color=S1, label="likelihood locator")
    a.bar(x + 0.18, [vals[v][1] for v in k], 0.34, color=INK2, label="centroid (REI-style)")
    for xi, v in zip(x, k):
        a.annotate(f"{vals[v][0]:.2f}", (xi - 0.18, vals[v][0]), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=7.5)
    a.set_xticks(x); a.set_xticklabels([lab[v] for v in k]); a.set_ylabel("median error (qubit spacings)")
    a.legend(fontsize=7.5, frameon=False); a.grid(axis="x", visible=False)
    title(a, "a  Phonon/QP transport model")
    # b: R13 frequency-shift phase sweep (eps = 0)
    res = json.load(open(R("willow_deltaf.json")))["res"]
    for lam, col in ((1.5, S1), (3.0, S2)):
        th = sorted({r["theta"] for r in res})
        med = [np.median([r["err"] for r in res if r["theta"] == t and r["lam"] == lam and r["eps"] == 0]) for t in th]
        b.plot(th, med, marker="o", color=col, lw=2, label=f"footprint λ = {lam:g}")
    b.axvline(1.0, color=INK2, lw=1, ls=":")
    b.annotate("phase wraps\n(hollow core)", (1.0, 1.75), xytext=(5, 0), textcoords="offset points", fontsize=7.5, color=INK2)
    b.axvspan(0, 1.4 / np.pi, color="#f2f2f2", lw=0)
    b.annotate("Willow range\n(≤ 3 MHz × 74 ns)", (0.03, 0.08), fontsize=7.5, color=INK2)
    b.set_xlabel("peak phase per cycle (π)"); b.set_ylabel("median error (qubit pitch)"); b.set_ylim(0, 2.2)
    b.legend(fontsize=7.5, frameon=False, loc="upper left")
    title(b, "b  Frequency-shift bursts on the Willow chain")
    # c: R10 footprint scale
    txt = open(R("exp12_scale_faults.txt")).read()
    rows = [tuple(map(float, m.groups())) for m in re.finditer(r"^\s+[\d.]+\s+([\d.]+)\s+\d+\s+([\d.]+)\s+([\d.]+)", txt, re.M)]
    lam_sp, pdet, err = zip(*rows)
    c.plot(lam_sp, err, marker="o", color=S1, lw=2, label="median error (spacings)")
    for x_, p_, e_ in zip(lam_sp, pdet, err):
        c.annotate(f"{100 * p_:.0f}%", (x_, e_), xytext=(4, -11), textcoords="offset points", fontsize=7, color=INK2)
    c.set_xscale("log"); c.set_xticks(lam_sp); c.set_xticklabels(["0.75" if v < 0.8 else f"{v:g}" for v in lam_sp])
    c.set_xlabel("true footprint scale λ (spacings), fixed energy"); c.set_ylabel("median error (qubit spacings)")
    c.annotate("labels: detection probability", (0.75, 8.2), fontsize=7.5, color=INK2)
    title(c, "c  Sharp footprints localize best")
    fig.tight_layout()
    fig.savefig(R("fig3_robustness.png"), dpi=200, facecolor="white")


def fig1():
    """Concept: one simulated impact between patches of a 3x3 chip; the syndromes it leaves; the fit."""
    from matplotlib.patches import Rectangle, Circle, FancyBboxPatch
    from .chip import Chip
    from .forward import Impact
    chip = Chip(d=7, n=3)
    c = chip.prep()
    imp = Impact(30.0, 17.0, 8, 0.12, 6.0, 1e4, "power")
    ev = chip.sample(imp, 2024).astype(float)
    loc = c["full"]
    f = loc.locate_refined(ev, chip.lo, chip.hi, (3.0, 6.0, 12.0), "power")
    post = loc.t >= imp.t0
    cnt = np.bincount(loc.site_of[post], weights=ev[post], minlength=len(loc.sites))
    exp_ = np.bincount(loc.site_of[post], weights=c["B"][post], minlength=len(loc.sites))
    fig = plt.figure(figsize=(12, 4.2))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.1, 1.1, 0.9], wspace=0.35)
    a = fig.add_subplot(gs[0])
    for ox, oy in chip.offsets:
        a.add_patch(Rectangle((ox, oy), 2 * chip.d, 2 * chip.d, fc="#f7f7f7", ec=INK2, lw=0.8))
    sc = a.scatter(loc.sites[:, 0], loc.sites[:, 1], c=cnt - exp_, cmap="Blues", vmin=0, vmax=max(1, np.percentile(cnt - exp_, 99)),
                   s=9, marker="s", lw=0)
    a.scatter([imp.x0], [imp.y0], marker="*", s=160, color=S2, ec="white", lw=0.8, zorder=4, label="true impact")
    a.scatter([f.x0], [f.y0], marker="+", s=120, color=INK, lw=2, zorder=5, label="located from syndromes")
    a.add_patch(Circle((imp.x0, imp.y0), imp.lam, fill=False, ls="--", ec=S2, lw=1))
    a.set_aspect("equal"); a.set_xlim(chip.lo, chip.hi); a.set_ylim(chip.lo, chip.hi)
    a.set_xticks([]); a.set_yticks([]); a.grid(False)
    for sp in a.spines.values(): sp.set_visible(False)
    cb = fig.colorbar(sc, ax=a, orientation="horizontal", fraction=0.05, pad=0.03, aspect=30)
    cb.set_label("excess detections per check after onset", fontsize=8)
    a.legend(loc="upper center", bbox_to_anchor=(0.5, 1.0), ncol=2, fontsize=7.5, frameon=False)
    title(a, "a  Each check is a pixel, each patch a station")
    b = fig.add_subplot(gs[1])
    d_ = np.hypot(loc.sites[loc.site_of, 0] - imp.x0, loc.sites[loc.site_of, 1] - imp.y0)
    near = d_ < 16
    T = loc.t.max() + 1
    order = np.argsort(d_[near])
    tt, dd = loc.t[near], d_[near]
    on = ev[near] > 0
    b.scatter(tt[on] + np.random.default_rng(0).uniform(-0.3, 0.3, on.sum()), dd[on], s=5, color=S1, lw=0)
    b.axvline(imp.t0 - 0.5, color=S2, lw=1.5, ls="--")
    b.annotate("onset", (imp.t0 - 0.5, 15.2), xytext=(4, 0), textcoords="offset points", color=S2, fontsize=8)
    b.set_xlabel("QEC round"); b.set_ylabel("distance of the check from the impact\n(coordinate units)")
    b.set_xlim(-0.5, T - 0.5)
    title(b, "b  Detection events near the impact")
    c_ = fig.add_subplot(gs[2]); c_.axis("off")
    steps = ["syndromes of every patch\n(already measured for decoding)",
             "per-check counts after onset\n(sufficient statistic)",
             "likelihood inversion,\ncalibrated by the sandwich bound",
             "position · onset · strength · footprint\nclass: impact / measure / data qubit"]
    for i, t_ in enumerate(steps):
        y = 0.9 - i * 0.26
        c_.add_patch(FancyBboxPatch((0.05, y - 0.08), 0.9, 0.16, boxstyle="round,pad=0.01", fc="#eef5fd" if i < 3 else "#fdeee6",
                                    ec="none", transform=c_.transAxes))
        c_.text(0.5, y, t_, ha="center", va="center", fontsize=8.5, color=INK, transform=c_.transAxes)
        if i < 3:
            c_.annotate("", xy=(0.5, y - 0.1), xytext=(0.5, y - 0.08 - 0.0), xycoords="axes fraction",
                        arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
    title(c_, "c  From syndromes to events")
    fig.savefig(R("fig1_concept.png"), dpi=200, bbox_inches="tight", facecolor="white")
    print("fig1: true", (imp.x0, imp.y0), "fit", (f.x0, f.y0), "t0", f.t0)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("ok")
