"""Experiment 4: seismically informed decoding.

For each shot hit by a burst, compare logical failure of MWPM decoding with
  * baseline : the static (no-impact) detector error model;
  * seismic  : a DEM rebuilt from the impact *located from this shot's own syndrome* (two-pass
               decoding: locate -> reweight -> decode); falls back to baseline if not detected;
  * oracle   : the DEM of the true impact (upper bound).
The fitted strength s (detector-flip units) is converted to a depolarizing amplitude with a
factor kappa calibrated on separate shots (median of amp_true / s for on-patch impacts).

Run:  .venv/bin/python -m src.seismo.exp4_decode
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np
import pymatching

from .forward import Impact, base_circuit, detector_coords, with_impact
from .inverse import StepLocator

P0, ROUNDS, TAU, LAM_TRUE, SHAPE = 1e-3, 20, 1e4, 6.0, "power"
LAMS_FIT = (3.0, 6.0, 12.0)
DISTS = [7, 11]
AMP_BINS = [(0.02, 0.05), (0.05, 0.1), (0.1, 0.2), (0.2, 0.4)]
N_SHOTS, N_CAL, N_NULL = 250, 120, 200
_g = {}


def prep(d):
    if d not in _g:
        c0 = base_circuit(d, ROUNDS, P0)
        dc = detector_coords(c0)
        b = np.clip(c0.compile_detector_sampler(seed=d).sample(50000).mean(axis=0), 1e-5, 0.5)
        m0 = pymatching.Matching.from_detector_error_model(c0.detector_error_model(decompose_errors=True))
        _g[d] = dict(c0=c0, dc=dc, loc=StepLocator(dc, b, ROUNDS), m0=m0)
    return _g[d]


def matcher_for(c0, imp):
    c = with_impact(c0, imp)
    return pymatching.Matching.from_detector_error_model(
        c.detector_error_model(decompose_errors=True, approximate_disjoint_errors=True))


def draw(d, rng, amp_rng):
    lo, hi = -float(d), 3.0 * d
    return Impact(rng.uniform(lo, hi), rng.uniform(lo, hi), int(rng.integers(2, ROUNDS - 4)),
                  float(np.exp(rng.uniform(*np.log(amp_rng)))), LAM_TRUE, TAU, SHAPE)


def shot(args):
    """mode 'cal' -> (s_fit, amp_true, on_patch); 'null' -> gain; 'run' -> failures per decoder."""
    mode, d, seed, amp_rng, kappa, thr = args
    g = prep(d)
    rng = np.random.default_rng(seed)
    imp = None if mode == "null" else draw(d, rng, amp_rng)
    det, obs = with_impact(g["c0"], imp).compile_detector_sampler(seed=seed).sample(1, separate_observables=True)
    lo, hi = -float(d), 3.0 * d
    f = g["loc"].locate_refined(det[0].astype(float), lo, hi, LAMS_FIT, SHAPE)
    if mode == "null":
        return f.gain
    if mode == "cal":
        return f.s, imp.amp * 1.0, bool(0 <= imp.x0 <= 2 * d and 0 <= imp.y0 <= 2 * d), f.gain
    fail = lambda m: bool((m.decode(det[0]) != obs[0]).any())
    out = dict(d=d, amp=imp.amp, gain=f.gain, detected=f.gain > thr)
    out["baseline"] = fail(g["m0"])
    out["oracle"] = fail(matcher_for(g["c0"], imp))
    if f.gain > thr:
        est = Impact(f.x0, f.y0, f.t0, min(0.5, kappa * f.s), f.lam, TAU, SHAPE)
        out["seismic"] = fail(matcher_for(g["c0"], est))
    else:
        out["seismic"] = out["baseline"]
    return out


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    rows, lines = [], []
    with Pool(30) as pool:
        for d in DISTS:
            nulls = pool.map(shot, [("null", d, 7_000_000 + i, None, 0, 0) for i in range(N_NULL)])
            thr = float(np.percentile(nulls, 99))
            cal = pool.map(shot, [("cal", d, 8_000_000 + i, (0.02, 0.4), 0, 0) for i in range(N_CAL)])
            ratios = [a / s for s, a, on, gn in cal if on and gn > thr and s > 1e-4]
            kappa = float(np.median(ratios))
            print(f"d={d}: threshold {thr:.1f}, kappa {kappa:.3f} (from {len(ratios)} cal shots) "
                  f"[{time.time() - t:.0f}s]", flush=True)
            jobs = [("run", d, 9_000_000 + 1000 * bi + i, ab, kappa, thr)
                    for bi, ab in enumerate(AMP_BINS) for i in range(N_SHOTS)]
            res = pool.map(shot, jobs, chunksize=2)
            for r, j in zip(res, jobs):
                r["bin"] = j[3]
            rows += res
            for ab in AMP_BINS:
                r = [x for x in res if x["bin"] == ab]
                n = len(r)
                pf = {k: np.mean([x[k] for x in r]) for k in ("baseline", "seismic", "oracle")}
                se = {k: np.sqrt(pf[k] * (1 - pf[k]) / n) for k in pf}
                den = pf["baseline"] - pf["oracle"]
                gap = (pf["baseline"] - pf["seismic"]) / den if den > 2 * se["baseline"] else float("nan")
                lines.append(f"{d:>3} {str(ab):>12} {np.mean([x['detected'] for x in r]):>6.2f} "
                             f"{pf['baseline']:>7.3f}±{se['baseline']:.3f} {pf['seismic']:>7.3f}±{se['seismic']:.3f} "
                             f"{pf['oracle']:>7.3f}±{se['oracle']:.3f} {gap:>9.2f}")
    hdr = f"{'d':>3} {'amp bin':>12} {'P(det)':>6} {'baseline':>13} {'seismic':>13} {'oracle':>13} {'gap closed':>9}"
    s = "\n".join([hdr] + lines)
    open(f"{root}/exp4_decode.txt", "w").write(s)
    json.dump(rows, open(f"{root}/exp4_decode.json", "w"), default=float)
    print(s, f"\ntotal {time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
