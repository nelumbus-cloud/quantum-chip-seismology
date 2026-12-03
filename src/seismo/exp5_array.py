"""Experiment 5: a chip tiled with an array of surface-code patches (shared substrate).

A large fault-tolerant machine runs many logical patches on one chip, and one impact deposits
energy into the whole substrate, so all patches see the same burst. We locate impacts from the
joint detection events of all patches and compare with the same locator restricted to the central
patch (the single-patch setting of exp2/exp3). Chip size is fixed, independent of code distance.

  A. localization of uniformly distributed impacts (inside the array, in gaps, in the margin);
  B. radioactive-hotspot recovery: a fraction of impacts cluster around a hidden source placed in
     a GAP between patches (no patch directly underneath).

Run:  .venv/bin/python -m src.seismo.exp5_array
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .exp3_tomography import em_source
from .forward import Impact, base_circuit, detector_coords, with_impact
from .inverse import StepLocator

D, P0, ROUNDS, TAU, LAM_TRUE, SHAPE = 7, 1e-3, 20, 1e4, 6.0, "power"
LAMS_FIT = (3.0, 6.0, 12.0)
NP, GAP, MARGIN = 3, 4.0, 6.0                       # 3x3 patches, gap and chip margin (coord units)
SPAN = 2.0 * D                                      # one patch spans [0, 2d]
PITCH = SPAN + GAP
OFFS = [(i * PITCH, j * PITCH) for i in range(NP) for j in range(NP)]
CENTER = (NP * NP) // 2
LO, HI = -MARGIN, NP * PITCH - GAP + MARGIN         # chip extent
SRC = np.array([2 * PITCH - GAP / 2, 0.5 * SPAN])  # in the gap between columns 1 and 2, row 0
F_SRC, SRC_SIG = 0.4, 3.0
N_A, N_B, N_NULL = 300, 400, 200
NS = [25, 50, 100, 200, 400]
_g = {}


def prep():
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


def region(x, y):
    """'patch' if over a patch, 'gap' if between patches inside the array, else 'margin'."""
    inside = 0 <= x <= NP * PITCH - GAP and 0 <= y <= NP * PITCH - GAP
    if not inside:
        return "margin"
    on = ((x % PITCH) <= SPAN) and ((y % PITCH) <= SPAN)
    return "patch" if on else "gap"


def sample_chip(imp, seed):
    g = prep()
    evs = []
    for k, (ox, oy) in enumerate(OFFS):
        local = None if imp is None else Impact(imp.x0 - ox, imp.y0 - oy, imp.t0, imp.amp, imp.lam, imp.tau, imp.shape)
        evs.append(with_impact(g["c0"], local).compile_detector_sampler(seed=seed * 16 + k).sample(1)[0])
    return np.concatenate(evs).astype(float)


def draw(rng, source: bool):
    xy = SRC + rng.normal(0, SRC_SIG, 2) if source else rng.uniform(LO, HI, 2)
    amp = float(np.exp(rng.uniform(np.log(0.03), np.log(0.3))))
    return Impact(float(xy[0]), float(xy[1]), int(rng.integers(2, ROUNDS - 4)), amp, LAM_TRUE, TAU, SHAPE)


def job(args):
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
