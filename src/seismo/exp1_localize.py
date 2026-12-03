"""Experiment 1 (feasibility): how accurately can a surface code locate a particle impact
using only its own detection events, as a function of burst amplitude and code distance?

Run:  .venv/bin/python -m src.seismo.exp1_localize
"""
from __future__ import annotations

import json
import os
import sys
import time
from multiprocessing import Pool

import numpy as np
import pymatching

from .forward import Impact, base_circuit, detector_coords, with_impact
from .inverse import locate

P0, ROUNDS, T0, LAM, TAU = 1e-3, 20, 6, 3.0, 4.0
AMPS = [0.0, 0.02, 0.05, 0.1, 0.2]
LAMS = [3.0, 8.0]
DISTS = [5, 9, 13]
N_EVENTS = 40


def run_one(args):
    d, amp, lam, seed = args
    rng = np.random.default_rng(seed)
    c0 = base_circuit(d, ROUNDS, P0)
    dc = detector_coords(c0)
    # background per-detector firing rate from quiet calibration shots
    b = c0.compile_detector_sampler(seed=seed).sample(20000).mean(axis=0)
    b = np.clip(b, 1e-5, 0.5)
    lo, hi = 0.0, 2.0 * d
    imp = Impact(x0=rng.uniform(lo, hi), y0=rng.uniform(lo, hi), t0=T0, amp=amp, lam=lam, tau=TAU)
    c = with_impact(c0, imp)
    det, obs = c.compile_detector_sampler(seed=seed + 1).sample(1, separate_observables=True)
    ev = det[0].astype(float)
    matcher = pymatching.Matching.from_detector_error_model(c0.detector_error_model(decompose_errors=True))
    logical_fail = bool((matcher.decode(det[0]) != obs[0]).any())
    # coarse grid, then a fine grid around the coarse optimum
    xs = np.arange(lo, hi + 1e-9, 2.0)
    ts = np.arange(0, ROUNDS)
    x0, y0, t0, s, gain = locate(ev, dc, b, lam, TAU, xs, xs, ts)
    if np.isfinite(x0):
        fx = np.arange(x0 - 2, x0 + 2.01, 0.5)
        fy = np.arange(y0 - 2, y0 + 2.01, 0.5)
        x0, y0, t0, s, gain = locate(ev, dc, b, lam, TAU, fx, fy, np.array([t0 - 1, t0, t0 + 1]))
    # naive baseline: centroid of detection events after t0 minus nothing (no background model)
    m = (dc[:, 2] >= T0 - 1) & (ev > 0)
    cx, cy = (dc[m, 0].mean(), dc[m, 1].mean()) if m.any() else (np.nan, np.nan)
    err = np.hypot(x0 - imp.x0, y0 - imp.y0) / 2.0          # in qubit spacings
    err_c = np.hypot(cx - imp.x0, cy - imp.y0) / 2.0
    return dict(d=d, amp=amp, seed=seed, true=(imp.x0, imp.y0, T0), est=(x0, y0, t0), s=s,
                gain=gain, err=err, err_centroid=err_c, n_events=int(ev.sum()),
                logical_flip=logical_fail, lam=lam)


def main():
    out = os.path.join(os.path.dirname(__file__), "../../results/exp1_localize.json")
    jobs = [(d, a, l, 1000 * i + 7 * d + int(a * 1e4) + int(l)) for l in LAMS for d in DISTS for a in AMPS for i in range(N_EVENTS)]
    t = time.time()
    with Pool(min(30, os.cpu_count())) as pool:
        res = pool.map(run_one, jobs, chunksize=1)
    json.dump(res, open(out, "w"), indent=1, default=float)
    print(f"{len(res)} events in {time.time() - t:.0f}s -> {out}")
    print(f"{'lam':>4} {'d':>3} {'amp':>5} {'median err':>10} {'p90 err':>8} {'centroid med':>12} {'P(detect)':>11} {'P(logical)':>10}")
    for l in LAMS:
     for d in DISTS:
        for a in AMPS:
            r = [x for x in res if x["d"] == d and x["amp"] == a and x["lam"] == l]
            e = np.array([x["err"] for x in r]); ec = np.array([x["err_centroid"] for x in r])
            print(f"{l:>4} {d:>3} {a:>5} {np.nanmedian(e):>10.2f} {np.nanpercentile(e, 90):>8.2f} {np.nanmedian(ec):>12.2f}"
                  f" {np.mean([x['gain'] > 10 for x in r]):>11.2f} {np.mean([x['logical_flip'] for x in r]):>10.2f}")
    sys.stdout.flush()


if __name__ == "__main__":
    main()
