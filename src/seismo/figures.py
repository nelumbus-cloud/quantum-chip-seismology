"""Paper Figs. 1-3, drawn from results already on disk (no new computation).

  Fig. 1  concept: one simulated impact between patches of a 3 x 3 chip (simulated here)
  Fig. 2  (a) locator error vs Cramer-Rao bound and sandwich precision (exp13_sandwich.json);
          (b) array vs single-patch localization (exp5_array.txt)
  Fig. 3  robustness: (a) transport model (exp11_pde.txt), (b) frequency-shift events
          (willow_deltaf.json), (c) footprint scale (exp12_scale_faults.txt)

Run:  .venv/bin/python -m src.seismo.figures   -> results/fig{1_concept,2_accuracy,3_robustness}.{pdf,png}
"""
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
# Shared paper style (figstyle.py): color by role. BLUE = our estimator / key result, BLUE2 = its
# second series, RED = ground truth / contrast, NEUTRAL/GREY = baselines and bounds, no grid.
S1, S2, S3 = fs.BLUE, fs.BLUE2, fs.TEAL
GREY_ = "#8a8a8a"
INK, INK2, GRID = fs.INK, fs.GREY, fs.NEUTRAL
fs.use()


def title(ax, t):
    """'a  Some title' -> bold panel letter + plain title."""
    letter, _, rest = t.partition("  ")
    fs.panel(ax, letter, rest)


def fig2():
    """Fig. 2: precision of the locator, and the array against one patch."""
    rows = json.load(open(R("exp13_sandwich.json")))["rows"]
    fig, (a, b) = plt.subplots(2, 1, figsize=(fs.COL, 3.6), gridspec_kw=dict(height_ratios=[1.25, 1], hspace=0.42))
    NAMES = {"patch centre": "corner patch", "patch centre (middle)": "central patch", "patch edge": "patch edge",
             "gap": "gap", "gap crossing": "gap crossing", "margin": "outside array"}
    names = [NAMES[r["name"]] for r in rows]
    y = np.arange(len(rows))[::-1]
    for key, col, lab, mk in (("naive", fs.GREY, "Cramér–Rao bound", "|"), ("sandwich", fs.NEUTRAL, "sandwich, model Fisher", "D"),
                              ("rmse", fs.BLUE, "locator RMSE", "o")):
        a.scatter([r[key] for r in rows], y, color=col, marker=mk, s=14 if mk != "|" else 40, zorder=3, label=lab,
                  lw=0.9 if mk == "|" else 0)
    obs = [(yy, r["sandwich_obs"]) for yy, r in zip(y, rows) if r["name"] != "margin"]   # the observed Hessian is ill-conditioned for the margin position
    a.scatter([v for _, v in obs], [yy for yy, _ in obs], marker="D", s=14, facecolor="white", edgecolor=fs.GREY,
              lw=0.7, zorder=3, label="sandwich, observed Hessian")
    for yy, r in zip(y, rows):
        a.plot([r["sandwich"], r["rmse"]], [yy, yy], color=GRID, lw=1.0, zorder=1, solid_capstyle="round")
    a.set_yticks(y); a.set_yticklabels(names); a.set_xlabel("RMS position error (qubit spacings)")
    a.set_xlim(0, 3); a.set_ylim(-0.6, len(rows) - 0.4)
    h, l = a.get_legend_handles_labels(); o = [0, 1, 3, 2]
    a.legend([h[i] for i in o], [l[i] for i in o], loc="center right", handletextpad=0.2, borderaxespad=0.2, labelspacing=0.3); a.tick_params(axis="y", which="both", left=False, right=False)
    title(a, "a  Error vs precision")
    txt = open(R("exp5_array.txt")).read()
    reg = {m.group(1): tuple(map(float, m.groups()[1:])) for m in re.finditer(
        r"^\s*(patch|gap|margin)\s+\d+\s+\|\s+([\d.]+)\s+([\d.]+)\s+[\d.]+\s+\|\s+([\d.]+)\s+([\d.]+)", txt, re.M)}
    k = ["patch", "gap", "margin"]
    x = np.arange(3)
    b.bar(x - 0.15, [reg[r][3] for r in k], 0.26, color=fs.NEUTRAL, lw=0, label="one patch's syndromes")
    b.bar(x + 0.15, [reg[r][1] for r in k], 0.26, color=S1, lw=0, label="all nine patches (array)")
    b.set_xticks(x); b.set_xticklabels(["on a patch", "in a gap", "outside the array"]); b.tick_params(axis="x", which="both", top=False, bottom=False)
    b.set_ylabel("median error (spacings)"); b.set_ylim(0, 16); b.set_yticks([0, 5, 10, 15])
    b.legend(["one patch", "all nine patches"], loc="upper left")
    title(b, "b  One patch vs the whole array")
    fs.save(fig, R("fig2_accuracy"))


def fig3():
    """Fig. 3: robustness to physics the locator does not model."""
    fig, (a, b, c) = plt.subplots(1, 3, figsize=(fs.PAGE, 1.75), gridspec_kw=dict(wspace=0.38))
    # a: transport model
    txt = open(R("exp11_pde.txt")).read()
    vals = {m.group(1): (float(m.group(2)), float(m.group(3))) for m in
            re.finditer(r"^\s*(iso|trap|aniso)\s+all\s+\d+\s+[\d.]+\s+([\d.]+)\s+[\d.]+\s+([\d.]+)", txt, re.M)}
    lab = {"iso": "uniform", "trap": "traps", "aniso": "anisotropic"}
    x = np.arange(3)
    k = ["iso", "trap", "aniso"]
    a.bar(x - 0.15, [vals[v][0] for v in k], 0.26, color=S1, lw=0, label="likelihood locator")
    a.bar(x + 0.15, [vals[v][1] for v in k], 0.26, color=fs.NEUTRAL, lw=0, label="centroid (REI-style)")
    a.set_xticks(x); a.set_xticklabels([lab[v] for v in k]); a.set_ylabel("median error (spacings)"); a.tick_params(axis="x", which="both", top=False, bottom=False)
    top = max(max(v) for v in vals.values())
    a.legend(["locator", "centroid"], loc="upper left"); a.set_ylim(0, max(9.5, 1.45 * top))   # room for the legend
    title(a, "a  Transport model")
    # b: frequency-shift events, peak-phase sweep (eps = 0)
    res = json.load(open(R("willow_deltaf.json")))["res"]
    med_by = {}
    for lam, col, mk in ((1.5, S1, "o"), (3.0, S2, "s")):
        th = sorted({r["theta"] for r in res})
        med = [np.median([r["err"] for r in res if r["theta"] == t and r["lam"] == lam and r["eps"] == 0]) for t in th]
        med_by[lam] = med
        b.plot(th, med, marker=mk, ms=3, color=col, lw=1.0, label=f"footprint $\\lambda$ = {lam:g}")
    b.axvline(0.5, color=fs.GREY, lw=0.6, ls=":")   # detector rate sin^2(phi)/2 peaks at pi/2
    b.axvspan(0, 1.4 / np.pi, color="#ececec", lw=0)
    b.set_xlabel("peak phase per cycle ($\\pi$)"); b.set_ylabel("median error (spacings)"); b.set_ylim(0, 2.2); b.set_yticks([0, 0.5, 1, 1.5, 2])
    b.text(1.12, 1.45, "$\\lambda=3$", ha="right", va="center", color=fs.BLUE_D)
    off = [(t, m) for t, m in zip(th, med_by[3.0]) if m > 2.2]          # off-scale points: arrow + value
    for t, m in off:
        b.annotate(f"{m:.1f}", xy=(t, 2.2), xytext=(t, 1.95), ha="center", va="top", fontsize=6, color=INK2,
                   arrowprops=dict(arrowstyle="->", color=S2, lw=0.8))
    b.text(2.45, 0.40, "$\\lambda=1.5$", ha="right", va="top", color=S1)
    b.text(0.22, 2.05, "device", ha="center", va="center", fontsize=6, color=INK2)
    title(b, "b  Frequency-shift bursts")
    # c: footprint scale
    txt = open(R("exp12_scale_faults.txt")).read()
    rows = [tuple(map(float, m.groups())) for m in re.finditer(r"^\s+[\d.]+\s+([\d.]+)\s+\d+\s+([\d.]+)\s+([\d.]+)", txt, re.M)]
    lam_sp, pdet, err = zip(*rows)
    c.plot(lam_sp, err, marker="o", ms=3, color=S1, lw=1.0, label="median error (spacings)")
    c.set_xscale("log"); c.set_xticks(lam_sp); c.set_xticklabels(["0.75" if v < 0.9 else f"{v:g}" for v in lam_sp])
    c.set_xlabel("footprint $\\lambda$ (spacings)"); c.set_yticks([0, 5, 10]); c.set_ylabel("median error (spacings)"); c.set_ylim(0, max(10, 1.1 * max(err)))
    c.minorticks_off()
    title(c, "c  Footprint scale")
    fs.save(fig, R("fig3_robustness"))


def fig1():
    """Concept: one simulated impact between patches of a 3x3 chip, and the step it leaves in nearby checks."""
    from matplotlib.patches import Rectangle
    from .chip import Chip
    from .forward import Impact
    chip = Chip(d=7, n=3)
    c = chip.prep()
    imp = Impact(30.0, 17.0, 8, 0.12, 6.0, 1e4, "power")
    ev = chip.sample(imp, 2024).astype(float)
    loc = c["full"]
    f = loc.locate_refined(ev, chip.lo, chip.hi, (3.0, 6.0, 12.0), "power")
    post = loc.t >= imp.t0
    npost = np.bincount(loc.site_of[post], minlength=len(loc.sites))
    cnt = np.bincount(loc.site_of[post], weights=ev[post], minlength=len(loc.sites))
    exp_ = np.bincount(loc.site_of[post], weights=c["B"][post], minlength=len(loc.sites))
    rate = (cnt - exp_) / np.maximum(npost, 1)
    fig = plt.figure(figsize=(fs.PAGE, 2.15))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.0, 2.6], wspace=0.1)
    a = fig.add_subplot(gs[0])
    for ox, oy in chip.offsets:
        a.add_patch(Rectangle((ox - 0.5, oy - 0.5), 2 * chip.d + 1, 2 * chip.d + 1, fc="none", ec=fs.NEUTRAL, lw=0.5))
    sc = a.scatter(loc.sites[:, 0], loc.sites[:, 1], c=np.clip(rate, 0, None), cmap="Blues", vmin=0, vmax=0.25,
                   s=6, marker="s", lw=0)
    a.scatter([imp.x0], [imp.y0], marker="*", s=70, color=fs.ORANGE, ec="white", lw=0.5, zorder=4)
    a.scatter([f.x0], [f.y0], marker="+", s=55, color=INK, lw=1.0, zorder=5)
    a.set_aspect("equal"); a.set_xlim(chip.lo + 4, chip.hi - 4); a.set_ylim(chip.lo + 4, chip.hi - 4)
    a.set_xticks([]); a.set_yticks([]); fs.open_axes(a)
    cax = a.inset_axes([0.2, -0.07, 0.6, 0.035])
    cb = fig.colorbar(sc, cax=cax, orientation="horizontal", ticks=[0, 0.1, 0.2])
    cb.set_label("excess detection probability", fontsize=6.5, labelpad=1.5); cb.ax.tick_params(labelsize=6, length=1.5, top=False, direction="out"); cb.outline.set_linewidth(0.4)
    title(a, "a  One impact on a tiled chip")
    b = fig.add_subplot(gs[1])
    d_ = np.hypot(loc.sites[:, 0] - imp.x0, loc.sites[:, 1] - imp.y0) / 2
    T = int(loc.t.max()) + 1
    for (lo_, hi_), col, lab in (((0, 4.5), S1, "near"), ((10, 99), fs.NEUTRAL, "far")):
        sel = (d_[loc.site_of] >= lo_) & (d_[loc.site_of] < hi_)
        r = [ev[sel & (loc.t == t)].mean() for t in range(T)]
        b.plot(range(T), r, color=col, lw=1.0, marker="o", ms=2.2, label=lab)
    b.axvline(imp.t0 - 0.5, color=INK2, lw=0.6, ls=":")
    b.text(imp.t0 - 0.2, 0.97, "onset", transform=b.get_xaxis_transform(), color=INK2, va="top")
    b.set_xlabel("QEC cycle"); b.set_ylabel("detection-event rate per cycle"); b.set_xlim(-0.5, T - 0.5); b.set_xticks([0, 5, 10, 15, 20]); b.set_ylim(0, 0.42)
    b.text(0.03, 0.93, "near the impact", transform=b.transAxes, color=S1, va="top")
    b.text(0.03, 0.83, "far from it", transform=b.transAxes, color=GREY_, va="top")
    title(b, "b  Nearby checks switch on at onset")
    fs.save(fig, R("fig1_concept"))
    print("fig1: true", (imp.x0, imp.y0), "fit", (f.x0, f.y0), "t0", f.t0)


if __name__ == "__main__":
    fig1()
    fig2()
    fig3()
    print("ok")
