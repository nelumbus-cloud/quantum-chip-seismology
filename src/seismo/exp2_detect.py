"""Experiment 2: calibrated detection + localization in the realistic regime.

Realistic regime: power-law (ballistic-phonon) footprint, step-like burst (tau >> window), impacts
anywhere on a substrate larger than the code patch (margin of d around the patch), unknown onset.
The inverse model is run (a) matched (power-law family) and (b) mismatched (exponential family) to
test robustness to the footprint model. Detection thresholds are calibrated on no-impact shots at a
fixed false-alarm rate (FAR); we report P(detect | FAR) and localization error.

Run:  .venv/bin/python -m src.seismo.exp2_detect
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .forward import Impact, base_circuit, detector_coords, with_impact
from .inverse import StepLocator

P0, ROUNDS, TAU = 1e-3, 20, 1e4
DISTS = [7, 11, 15]
AMPS = [0.0, 0.01, 0.02, 0.05, 0.1]          # 0.0 = null (false-alarm calibration)
LAM_TRUE = 6.0                               # 3 qubit spacings
LAMS_FIT = (3.0, 6.0, 12.0)
N_SIG, N_NULL = 40, 120
_cache = {}


def prep(d):
    if d not in _cache:
        c0 = base_circuit(d, ROUNDS, P0)
        b = c0.compile_detector_sampler(seed=d).sample(50000).mean(axis=0)
        dc = detector_coords(c0)
        _cache[d] = (c0, dc, StepLocator(dc, np.clip(b, 1e-5, 0.5), ROUNDS))
    return _cache[d]


def run_one(args):
    d, amp, seed = args
    rng = np.random.default_rng(seed)
    c0, dc, loc = prep(d)
    lo, hi = -float(d), 3.0 * d                   # substrate extends one patch-width beyond the code
    imp = Impact(rng.uniform(lo, hi), rng.uniform(lo, hi), int(rng.integers(2, ROUNDS - 4)),
                 amp, LAM_TRUE, TAU, "power")
    det = with_impact(c0, imp).compile_detector_sampler(seed=seed).sample(1)[0]
    ev = det.astype(float)
    out = dict(d=d, amp=amp, seed=seed, true=[imp.x0, imp.y0, imp.t0],
               on_patch=bool(0 <= imp.x0 <= 2 * d and 0 <= imp.y0 <= 2 * d))
    for name, shape in (("matched", "power"), ("mismatched", "exp")):
        f = loc.locate_refined(ev, lo, hi, LAMS_FIT, shape)
        out[name] = dict(est=[f.x0, f.y0, f.t0], gain=f.gain, s=f.s, lam=f.lam,
                         err=float(np.hypot(f.x0 - imp.x0, f.y0 - imp.y0) / 2.0),
                         dt=int(f.t0 - imp.t0))
    return out


def summarize(res):
    lines = []
    for model in ("matched", "mismatched"):
        lines.append(f"\n[{model} footprint model]  threshold = 99th pct of null gain (FAR 1%)")
        lines.append(f"{'d':>3} {'amp':>6} {'thr':>6} {'P(det)':>7} {'med err':>8} {'p90 err':>8} "
                     f"{'med err on-patch':>17} {'|dt|<=1':>8}")
        for d in DISTS:
            null = np.array([r[model]["gain"] for r in res if r["d"] == d and r["amp"] == 0])
            thr = float(np.percentile(null, 99))
            for a in AMPS[1:]:
                rs = [r for r in res if r["d"] == d and r["amp"] == a]
                det = [r for r in rs if r[model]["gain"] > thr]
                e = np.array([r[model]["err"] for r in det]) if det else np.array([np.nan])
                eon = np.array([r[model]["err"] for r in det if r["on_patch"]] or [np.nan])
                dtok = np.mean([abs(r[model]["dt"]) <= 1 for r in det]) if det else np.nan
                lines.append(f"{d:>3} {a:>6} {thr:>6.1f} {len(det) / len(rs):>7.2f} {np.nanmedian(e):>8.2f} "
                             f"{np.nanpercentile(e, 90):>8.2f} {np.nanmedian(eon):>17.2f} {dtok:>8.2f}")
    return "\n".join(lines)


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    jobs = [(d, a, 100000 * d + 1000 * i + int(a * 1e4))
            for d in DISTS for a in AMPS for i in range(N_NULL if a == 0 else N_SIG)]
    t = time.time()
    with Pool(30) as pool:
        res = pool.map(run_one, jobs, chunksize=1)
    json.dump(res, open(f"{root}/exp2_detect.json", "w"), indent=1, default=float)
    s = summarize(res)
    open(f"{root}/exp2_detect.txt", "w").write(s)
    print(f"{len(res)} shots in {time.time() - t:.0f}s{s}")


if __name__ == "__main__":
    main()
