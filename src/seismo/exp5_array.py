"""A tiled chip as a sensor array (paper Sec. IV A, Fig. 2b, App. D 2).

A large machine runs many patches on one chip, and an impact raises errors in all patches near it.
Impacts are located from the joint detection events of a 3 x 3 array of distance-7 patches and,
for comparison, from the central patch alone.

  A. localization of impacts uniform over the chip (over patches, in the gaps between them, and
     in the margin outside the array): detection probability and position error, Fig. 2b;
  B. a recurring source: 40% of impacts cluster around a hidden source in a gap between patches,
     and the source is recovered from the located positions by em_source (App. D 2).

Errors are reported in qubit spacings (chip coordinates / 2). Thresholds are the 99th percentile
of the detection statistic over 200 burst-free chips (1% false alarms).

Run:  .venv/bin/python -m src.seismo.exp5_array    -> results/exp5_array.{txt,json}
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .forward import Impact, base_circuit, detector_coords, with_impact
from .inverse import StepLocator

D, P0, ROUNDS = 7, 1e-3, 20                         # distance, background error rate, cycles per shot
TAU, LAM_TRUE, SHAPE = 1e4, 6.0, "power"            # true impacts: step in time, footprint 3 qubit spacings
LAMS_FIT = (3.0, 6.0, 12.0)                         # footprint lengths searched by the locator
NP, GAP, MARGIN = 3, 4.0, 6.0                       # 3x3 patches, gap and chip margin (chip coordinates)
SPAN = 2.0 * D                                      # one patch spans [0, 2d]
PITCH = SPAN + GAP
OFFS = [(i * PITCH, j * PITCH) for i in range(NP) for j in range(NP)]
CENTER = (NP * NP) // 2
LO, HI = -MARGIN, NP * PITCH - GAP + MARGIN         # chip extent
SRC = np.array([2 * PITCH - GAP / 2, 0.5 * SPAN])  # in the gap between columns 1 and 2, row 0
F_SRC, SRC_SIG = 0.4, 3.0                           # share of impacts from the source; its spread (1.5 spacings)
N_A, N_B, N_NULL = 300, 400, 200                    # impacts in part A, in part B; burst-free chips
NS = [25, 50, 100, 200, 400]                        # numbers of events used to find the source
_g = {}


def prep():
    """Patch circuit, backgrounds, and locators for the whole chip and the central patch (once per process)."""
    if not _g:
        c0 = base_circuit(D, ROUNDS, P0)
        dc = detector_coords(c0)
        b = np.clip(c0.compile_detector_sampler(seed=3).sample(50000).mean(axis=0), 1e-5, 0.5)
        DC = np.concatenate([dc + np.array([ox, oy, 0.0]) for ox, oy in OFFS])
        B = np.tile(b, len(OFFS))
        n = len(b)
        cen = slice(CENTER * n, (CENTER + 1) * n)
        _g.update(c0=c0, n=n, cen=cen, full=StepLocator(DC, B, ROUNDS), single=StepLocator(DC[cen], B[cen], ROUNDS))
    return _g


def em_source(pts, lo, hi, iters=200):
    """Fit a recurring source to located positions (paper App. D 2).

    Model: a mixture of a uniform background over the square [lo, hi]^2 and one isotropic
    Gaussian hotspot. Fitted by expectation-maximization, starting from the densest cell of an
    8 x 8 histogram with sigma = 4 and weight 0.3. Returns (mu, sigma, weight).
    """
    pts = pts[np.all(np.isfinite(pts), axis=1)]
    if len(pts) < 3:
        return np.array([np.nan, np.nan]), np.nan, np.nan
    area = (hi - lo) ** 2
    H, xe, ye = np.histogram2d(pts[:, 0], pts[:, 1], bins=8, range=[[lo, hi], [lo, hi]])
    i, j = np.unravel_index(np.argmax(H), H.shape)
    mu, sig, pi = np.array([(xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2]), 4.0, 0.3
    for _ in range(iters):
        # E-step: responsibility of the hotspot for each point.
        gauss = np.exp(-np.sum((pts - mu) ** 2, axis=1) / (2 * sig**2)) / (2 * np.pi * sig**2)
        rr = pi * gauss / (pi * gauss + (1 - pi) / area)
        if rr.sum() < 1e-6:
            break
        # M-step: weighted mean, width (floored at 0.5 coordinate units) and weight.
        mu = (rr[:, None] * pts).sum(0) / rr.sum()
        sig = max(0.5, np.sqrt((rr * np.sum((pts - mu) ** 2, axis=1)).sum() / (2 * rr.sum())))
        pi = rr.mean()
    return mu, float(sig), float(pi)


def region(x, y):
    """'patch' if over a patch, 'gap' if between patches inside the array, else 'margin'."""
    inside = 0 <= x <= NP * PITCH - GAP and 0 <= y <= NP * PITCH - GAP
    if not inside:
        return "margin"
    on = ((x % PITCH) <= SPAN) and ((y % PITCH) <= SPAN)
    return "patch" if on else "gap"


def sample_chip(imp, seed):
    """Joint detection events of all patches for one shot."""
    g = prep()
    evs = []
    for k, (ox, oy) in enumerate(OFFS):
        local = None if imp is None else Impact(imp.x0 - ox, imp.y0 - oy, imp.t0, imp.amp, imp.lam, imp.tau, imp.shape)
        evs.append(with_impact(g["c0"], local).compile_detector_sampler(seed=seed * 16 + k).sample(1)[0])
    return np.concatenate(evs).astype(float)


def draw(rng, source: bool):
    """Random impact, from the source or uniform over the chip; amplitude log-uniform in [0.03, 0.3]."""
    xy = SRC + rng.normal(0, SRC_SIG, 2) if source else rng.uniform(LO, HI, 2)
    amp = float(np.exp(rng.uniform(np.log(0.03), np.log(0.3))))
    return Impact(float(xy[0]), float(xy[1]), int(rng.integers(2, ROUNDS - 4)), amp, LAM_TRUE, TAU, SHAPE)


def job(args):
    """One shot of kind 'null' (no impact), 'A' (uniform impact) or 'B' (source study), fitted twice."""
    kind, i = args
    g = prep()
    rng = np.random.default_rng({"null": 1, "A": 2, "B": 3}[kind] * 1_000_000 + i)
    imp = None if kind == "null" else draw(rng, kind == "B" and rng.random() < F_SRC)
    ev = sample_chip(imp, {"null": 1, "A": 2, "B": 3}[kind] * 1_000_000 + i)
    out = dict(kind=kind, true=None if imp is None else [imp.x0, imp.y0, imp.t0, imp.amp])
    for name, loc, e in (("full", g["full"], ev), ("single", g["single"], ev[g["cen"]])):
        f = loc.locate_refined(e, LO, HI, LAMS_FIT, SHAPE)
        out[name] = [f.x0, f.y0, f.t0, f.s, f.lam, f.gain]
    return out


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    with Pool(30) as pool:
        res = pool.map(job, [("null", i) for i in range(N_NULL)] + [("A", i) for i in range(N_A)]
                       + [("B", i) for i in range(N_B)], chunksize=2)
    print(f"{len(res)} shots in {time.time() - t:.0f}s")
    thr = {m: float(np.percentile([r[m][5] for r in res if r["kind"] == "null"], 99)) for m in ("full", "single")}
    lines = [f"chip [{LO}, {HI}]^2, {NP}x{NP} patches d={D}, gap {GAP}; thresholds (FAR 1%): {thr}",
             "", "A. localization (median / p90 error in qubit spacings, detected events only)",
             f"{'region':>7} {'n':>4} | {'full P(det)':>11} {'med':>6} {'p90':>6} | {'single P(det)':>13} {'med':>6} {'p90':>6}"]
    A = [r for r in res if r["kind"] == "A"]
    for reg in ("patch", "gap", "margin", "all"):
        rs = [r for r in A if reg == "all" or region(r["true"][0], r["true"][1]) == reg]
        row = f"{reg:>7} {len(rs):>4} |"
        for m in ("full", "single"):
            det = [r for r in rs if r[m][5] > thr[m]]
            e = np.array([np.hypot(r[m][0] - r["true"][0], r[m][1] - r["true"][1]) / 2 for r in det] or [np.nan])
            w = 11 if m == "full" else 13
            row += f" {len(det) / max(len(rs), 1):>{w}.2f} {np.nanmedian(e):>6.2f} {np.nanpercentile(e, 90):>6.2f} |"
        lines.append(row)

    B = [r for r in res if r["kind"] == "B"]
    lines += ["", f"B. hidden source at {SRC.tolist()} (region: {region(*SRC)}), {int(F_SRC * 100)}% of impacts; "
              "source error in qubit spacings (median of 5 resamples)",
              f"{'N':>4} | {'full kept':>9} {'src err':>8} | {'single kept':>11} {'src err':>8}"]
    rng = np.random.default_rng(0)
    rows = []
    for n in NS:
        reps = []
        for rep in range(5 if n < N_B else 1):
            idx = rng.choice(N_B, n, replace=False) if n < N_B else np.arange(N_B)
            rr = {}
            for m in ("full", "single"):
                pts = np.array([B[i][m][:2] for i in idx if B[i][m][5] > thr[m]])
                mu, sig, pi = em_source(pts, lo=LO, hi=HI) if len(pts) else (np.array([np.nan, np.nan]), np.nan, np.nan)
                rr[m] = (len(pts), float(np.hypot(*(mu - SRC)) / 2))
            reps.append(rr)
        med = {m: (np.median([x[m][0] for x in reps]), np.median([x[m][1] for x in reps])) for m in ("full", "single")}
        rows.append(dict(n=n, **{f"{m}_kept": med[m][0] for m in med}, **{f"{m}_err": med[m][1] for m in med}))
        lines.append(f"{n:>4} | {med['full'][0]:>9.0f} {med['full'][1]:>8.2f} | {med['single'][0]:>11.0f} {med['single'][1]:>8.2f}")
    s = "\n".join(lines)
    print(s)
    open(f"{root}/exp5_array.txt", "w").write(s)
    json.dump(dict(res=res, thr=thr, src=SRC.tolist(), rows=rows), open(f"{root}/exp5_array.json", "w"), default=float)


if __name__ == "__main__":
    main()
