"""Paper figures 2 (accuracy vs bound, array scaling) and 3 (robustness to unmodelled physics).
Reads only results/*.json|txt. Run:  .venv/bin/python -m src.seismo.figures"""
import json
import os
import re

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import figstyle as fs

ROOT = os.path.join(os.path.dirname(__file__), "../..")
R = lambda f: os.path.join(ROOT, "results", f)
# Shared paper style (figstyle.py): colour by role. BLUE = our estimator / key result, BLUE2 = its
# second series, RED = ground truth / contrast, NEUTRAL/GREY = baselines and bounds, no grid.
S1, S2, S3 = fs.BLUE, fs.BLUE2, fs.TEAL
INK, INK2, GRID = fs.INK, fs.GREY, fs.NEUTRAL
fs.use()


def title(ax, t):
    """'a  Some title' -> bold panel letter + plain title."""
    letter, _, rest = t.partition("  ")
    fs.label(ax, letter, x=-0.1 if not ax.axison else -0.14, y=1.03)
    ax.set_title(rest, loc="left", fontsize=8.5, color=INK, pad=6)


def fig2():
    rows = json.load(open(R("exp13_sandwich.json")))["rows"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 2.9), gridspec_kw=dict(width_ratios=[1.35, 1], wspace=0.55))
    names = [r["name"].replace(" (middle)", "\n(middle)") for r in rows]
    y = np.arange(len(rows))[::-1]
    for key, col, lab, mk in (("naive", fs.GREY, "independent-detector CRB", "|"), ("sandwich", fs.DARK, "sandwich (Godambe) bound", "D"),
                              ("rmse", fs.BLUE, "achieved RMSE (locator)", "o")):
        a.scatter([r[key] for r in rows], y, color=col, marker=mk, s=28 if mk != "|" else 80, zorder=3, label=lab,
                  lw=1.4 if mk == "|" else 0)
    for yy, r in zip(y, rows):
        a.plot([r["sandwich"], r["rmse"]], [yy, yy], color=GRID, lw=2.5, zorder=1, solid_capstyle="round")
    a.set_yticks(y); a.set_yticklabels(names); a.set_xlabel("RMS position error (qubit spacings)")
    a.set_xlim(0, 3); a.legend(loc="center right", bbox_to_anchor=(1.0, 0.42), fontsize=6.8); a.tick_params(axis="y", length=0)
    title(a, "a  Achieved error vs bounds, per impact position")
    txt = open(R("exp5_array.txt")).read()
    reg = {m.group(1): tuple(map(float, m.groups()[1:])) for m in re.finditer(
        r"^\s*(patch|gap|margin)\s+\d+\s+\|\s+([\d.]+)\s+([\d.]+)\s+[\d.]+\s+\|\s+([\d.]+)\s+([\d.]+)", txt, re.M)}
    k = ["patch", "gap", "margin"]
    x = np.arange(3)
    b.bar(x - 0.18, [reg[r][3] for r in k], 0.34, color=fs.NEUTRAL, edgecolor=fs.DARK, lw=0.6, label="one patch's syndromes")
    b.bar(x + 0.18, [reg[r][1] for r in k], 0.34, color=S1, edgecolor=fs.DARK, lw=0.6, label="all nine patches (array)")
    for xi, r in zip(x, k):
        b.annotate(f"det {100 * reg[r][2]:.0f}%", (xi - 0.18, reg[r][3]), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=6.3, color=INK2)
        b.annotate(f"det {100 * reg[r][0]:.0f}%", (xi + 0.18, reg[r][1]), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=6.3, color=fs.BLUE)
    b.set_xticks(x); b.set_xticklabels(["on a\npatch", "in a gap", "outside\nthe array"])
    b.set_ylabel("median error (qubit spacings)"); b.set_ylim(0, 20); b.set_yticks([0, 5, 10, 15])
    b.legend(fontsize=6.8, loc="upper left")
    title(b, "b  A tiled chip is a detector array")
    fs.save(fig, R("fig2_accuracy"))


def fig3():
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(7.1, 2.5), gridspec_kw=dict(wspace=0.5))
    # a: R9 transport model
    txt = open(R("exp11_pde.txt")).read()
    vals = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in
            re.finditer(r"^\s*(iso|trap|aniso)\s+all\s+\d+\s+[\d.]+\s+([\d.]+)\s+[\d.]+\s+([\d.]+)", txt, re.M)}
    lab = {"iso": "homo-\ngeneous", "trap": "trap\n(shadow)", "aniso": "aniso-\ntropic 3:1"}
    x = np.arange(3)
    k = ["iso", "trap", "aniso"]
    a.bar(x - 0.18, [vals[v][0] for v in k], 0.34, color=S1, edgecolor=fs.DARK, lw=0.6, label="likelihood locator")
    a.bar(x + 0.18, [vals[v][1] for v in k], 0.34, color=fs.NEUTRAL, edgecolor=fs.DARK, lw=0.6, label="centroid (REI-style)")
    for xi, v in zip(x, k):
        a.annotate(f"{vals[v][0]:.2f}", (xi - 0.18, vals[v][0]), xytext=(0, 2), textcoords="offset points", ha="center", fontsize=6.3, color=fs.BLUE)
    a.set_xticks(x); a.set_xticklabels([lab[v] for v in k], fontsize=6.5); a.set_ylabel("median error (spacings)")
    a.legend(fontsize=6.5, loc="upper left")
    title(a, "a  Phonon/QP transport model")
    # b: R13 frequency-shift phase sweep (eps = 0)
    res = json.load(open(R("willow_deltaf.json")))["res"]
    for lam, col, mk in ((1.5, S1, "o"), (3.0, S2, "s")):
        th = sorted({r["theta"] for r in res})
        med = [np.median([r["err"] for r in res if r["theta"] == t and r["lam"] == lam and r["eps"] == 0]) for t in th]
        b.plot(th, med, marker=mk, ms=4, color=col, lw=1.6, label=f"footprint λ = {lam:g}")
    b.axvline(1.0, color=INK2, lw=1, ls=":")
    b.annotate("phase wraps", (1.0, 0.04), xytext=(3, 0), textcoords="offset points", fontsize=6.5, color=INK2)
    b.axvspan(0, 1.4 / np.pi, color="#EEEEEE", lw=0)
    b.annotate("Willow\nrange", (0.03, 0.08), fontsize=6.5, color=INK2)
    b.set_xlabel("peak phase per cycle (π)"); b.set_ylabel("median error (pitch)"); b.set_ylim(0, 2.2)
    b.legend(fontsize=6.5, loc="upper left", bbox_to_anchor=(0.17, 1.0))
    title(b, "b  Frequency-shift bursts")
    # c: R10 footprint scale
    txt = open(R("exp12_scale_faults.txt")).read()
    rows = [tuple(map(float, m.groups())) for m in re.finditer(r"^\s+[\d.]+\s+([\d.]+)\s+\d+\s+([\d.]+)\s+([\d.]+)", txt, re.M)]
    lam_sp, pdet, err = zip(*rows)
    c.plot(lam_sp, err, marker="o", ms=4, color=S1, lw=1.6, label="median error (spacings)")
    for i_, (x_, p_, e_) in enumerate(zip(lam_sp, pdet, err)):
        c.annotate(f"{100 * p_:.0f}%", (x_, e_), xytext=(3 if i_ == 0 else -2, 6), textcoords="offset points", fontsize=6.3,
                   color=INK2, ha="left" if i_ == 0 else "right")
    c.set_xscale("log"); c.set_xticks(lam_sp); c.set_xticklabels(["0.75" if v < 0.8 else f"{v:g}" for v in lam_sp])
    c.set_xlabel("footprint λ (spacings)"); c.set_ylabel("median error (spacings)"); c.set_ylim(0, 10)
    c.minorticks_off()
    c.annotate("fixed energy; labels:\ndetection probability", (0.7, 8.2), fontsize=6.3, color=INK2)
    title(c, "c  Footprint scale")
    fs.save(fig, R("fig3_robustness"))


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
    fig = plt.figure(figsize=(7.1, 2.6))
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 1.1, 0.95], wspace=0.5)
    a = fig.add_subplot(gs[0])
    for ox, oy in chip.offsets:
        a.add_patch(Rectangle((ox, oy), 2 * chip.d, 2 * chip.d, fc="#F7F7F7", ec=fs.NEUTRAL, lw=0.8))
    sc = a.scatter(loc.sites[:, 0], loc.sites[:, 1], c=cnt - exp_, cmap="Blues", vmin=0, vmax=max(1, np.percentile(cnt - exp_, 99)),
                   s=4, marker="s", lw=0)
    a.scatter([imp.x0], [imp.y0], marker="*", s=90, color=fs.RED, ec="white", lw=0.6, zorder=4, label="true impact")
    a.scatter([f.x0], [f.y0], marker="+", s=70, color=INK, lw=1.6, zorder=5, label="located")
    a.add_patch(Circle((imp.x0, imp.y0), imp.lam, fill=False, ls="--", ec=fs.RED, lw=0.9))
    a.set_aspect("equal"); a.set_xlim(chip.lo, chip.hi); a.set_ylim(chip.lo, chip.hi); a.set_anchor("N")
    a.set_xticks([]); a.set_yticks([]); a.grid(False)
    for sp in a.spines.values(): sp.set_visible(False)
    cax = a.inset_axes([0.12, -0.06, 0.76, 0.035])
    cb = fig.colorbar(sc, cax=cax, orientation="horizontal")
    cb.set_label("excess detections per check", fontsize=6.8); cb.ax.tick_params(labelsize=6.3); cb.outline.set_linewidth(0.6)
    a.legend(loc="upper center", bbox_to_anchor=(0.5, 1.02), ncol=2, fontsize=6.5, handletextpad=0.2, columnspacing=0.8)
    title(a, "a  Checks as pixels")
    b = fig.add_subplot(gs[1])
    d_ = np.hypot(loc.sites[loc.site_of, 0] - imp.x0, loc.sites[loc.site_of, 1] - imp.y0)
    near = d_ < 16
    T = loc.t.max() + 1
    order = np.argsort(d_[near])
    tt, dd = loc.t[near], d_[near]
    on = ev[near] > 0
    b.scatter(tt[on] + np.random.default_rng(0).uniform(-0.3, 0.3, on.sum()), dd[on], s=3, color=S1, lw=0, alpha=0.8)
    b.axvline(imp.t0 - 0.5, color=fs.RED, lw=1.2, ls="--")
    b.annotate("onset", (imp.t0 - 0.5, 15.2), xytext=(4, 0), textcoords="offset points", color=fs.RED, fontsize=7)
    b.set_xlabel("QEC round"); b.set_ylabel("distance from impact\n(coordinate units)")
    b.set_xlim(-0.5, T - 0.5)
    title(b, "b  Detections near the impact")
    c_ = fig.add_subplot(gs[2]); c_.axis("off")
    steps = ["syndromes of every patch\n(already measured for decoding)",
             "per-check counts after onset\n(sufficient statistic)",
             "likelihood inversion,\ncalibrated by the sandwich bound",
             "position · onset · strength · footprint\nclass: impact / measure / data qubit"]
    for i, t_ in enumerate(steps):
        y = 0.9 - i * 0.26
        c_.add_patch(FancyBboxPatch((0.0, y - 0.09), 1.0, 0.18, boxstyle="round,pad=0.01", fc="#E6EEF7" if i < 3 else "#F6CFCB",
                                    ec="none", transform=c_.transAxes))
        c_.text(0.5, y, t_, ha="center", va="center", fontsize=6.6, color=INK, transform=c_.transAxes)
        if i < 3:
            c_.annotate("", xy=(0.5, y - 0.1), xytext=(0.5, y - 0.08 - 0.0), xycoords="axes fraction",
                        arrowprops=dict(arrowstyle="-|>", color=INK2, lw=1))
    title(c_, "c  From syndromes to events")
    fs.save(fig, R("fig1_concept"))
    print("fig1: true", (imp.x0, imp.y0), "fit", (f.x0, f.y0), "t0", f.t0)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("ok")
