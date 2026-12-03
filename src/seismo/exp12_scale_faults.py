"""Experiment 12: (A) footprint-scale trade-off and (B) rejection of single-qubit faults.

A. Physical footprint scale. A phonon-trapped / backside-metallized chip gives a sharp footprint
   (lambda ~ a few spacings); an untrapped substrate spreads energy over the whole die. At FIXED
   deposited energy, the peak error probability scales as (LAM_REF / lambda)^2. Sweep lambda_true and
   report detection probability, localization error, and how many patches see the event.
   Expected trade-off: sharp footprints localize well but are seen by few patches (and weak ones are
   missed); broad footprints are seen everywhere but have flat gradients.

B. Single-qubit faults (leakage-like: ~5-round decay; TLS-like: persistent) on one qubit. A
   threshold-only burst detector fires on them; our spatial model should label them point-like
   (best-fit lambda = smallest grid value) rather than as substrate impacts. Compared with the
   point-like label rate on real impacts.
   Proxy caveat: the fault is a very narrow footprint around one qubit; leakage spreading through
   two-qubit gates is not modelled.

Same 3x3 d=7 chip as exp5/exp11; 1% FAR threshold from 1000 burst-free shots with the same lambda grid.
Run:  .venv/bin/python -m src.seismo.exp12_scale_faults        SEISMO_QUICK=1 for a smoke test
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .chip import Chip
from .forward import Impact

QUICK = os.environ.get("SEISMO_QUICK") == "1"
CHIP = Chip(d=7, n=3)
LAMS_FIT = (0.5, 1.5, 3.0, 6.0, 12.0, 24.0, 48.0)
FAST = dict(step=3.0, t_step=2)
TAU = 1e4
LAM_REF, A_REF = 6.0, (0.05, 0.4)          # amplitude range at the reference footprint scale
LAM_TRUE = (1.5, 3.0, 6.0, 12.0, 24.0, 48.0)
FAULTS = {"leak": 5.0, "tls": 1e4}          # fault decay constant (rounds)
FAULT_P = (0.05, 0.2)
N_NULL, N_A, N_B = (20, 6, 6) if QUICK else (1000, 150, 100)


def job(args):
    kind, key, i = args
    seed = hash((kind, key, i)) % 2**31
    rng = np.random.default_rng(seed)
    t0 = int(rng.integers(2, CHIP.rounds - 4))
    if kind == "null":
        imp = None
    elif kind == "scale":
        x, y = rng.uniform(CHIP.lo, CHIP.hi, 2)
        a0 = float(np.exp(rng.uniform(*np.log(A_REF))))
        imp = Impact(float(x), float(y), t0, min(0.5, a0 * (LAM_REF / key) ** 2), key, TAU, "power")
    else:                                    # single-qubit fault on a random data qubit
        kfault, p = key
        k = int(rng.integers(len(CHIP.offsets)))
        ox, oy = CHIP.offsets[k]
        qx, qy = 2 * rng.integers(0, CHIP.d, 2) + 1
        imp = Impact(float(ox + qx), float(oy + qy), t0, p, 0.3, FAULTS[kfault], "exp")
    ev = CHIP.sample(imp, seed).astype(float)
    f = CHIP.prep()["full"].locate_refined(ev, CHIP.lo, CHIP.hi, LAMS_FIT, "power", **FAST)
    out = dict(kind=kind, key=key, gain=f.gain, lam=f.lam, est=[f.x0, f.y0])
    if imp is not None:
        out["true"] = [imp.x0, imp.y0]
        out["amp"] = imp.amp
        # patches that "see" the event: footprint at the patch's nearest qubit >= 10% of peak
        seen = 0
        for ox, oy in CHIP.offsets:
            dx = max(ox - imp.x0, 0, imp.x0 - ox - 2 * CHIP.d)
            dy = max(oy - imp.y0, 0, imp.y0 - oy - 2 * CHIP.d)
            seen += (1 / (1 + (np.hypot(dx, dy) / imp.lam) ** 2)) >= 0.1
        out["patches_seen"] = int(seen)
    return out


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    jobs = ([("null", 0, i) for i in range(N_NULL)] + [("scale", l, i) for l in LAM_TRUE for i in range(N_A)]
            + [("fault", (kf, p), i) for kf in FAULTS for p in FAULT_P for i in range(N_B)])
    with Pool(min(30, os.cpu_count())) as pool:
        res = pool.map(job, jobs, chunksize=2)
    thr = float(np.percentile([r["gain"] for r in res if r["kind"] == "null"], 99))
    L = [f"3x3 d={CHIP.d} chip; threshold {thr:.1f} (1% FAR, {N_NULL} nulls); lambda grid {LAMS_FIT}",
         "\nA. footprint scale at fixed deposited energy (peak = A0*(6/lambda)^2, A0 in [0.05, 0.4])",
         f"{'lambda':>7} {'spacings':>8} {'n':>4} {'P(det)':>7} {'med err':>8} {'p90 err':>8} {'patches seen':>12} {'point-label':>11}"]
    for l in LAM_TRUE:
        rs = [r for r in res if r["kind"] == "scale" and r["key"] == l]
        det = [r for r in rs if r["gain"] > thr]
        e = np.array([np.hypot(r["est"][0] - r["true"][0], r["est"][1] - r["true"][1]) / 2 for r in det] or [np.nan])
        pl = np.mean([r["lam"] == LAMS_FIT[0] for r in det]) if det else np.nan
        L.append(f"{l:>7} {l / 2:>8.1f} {len(rs):>4} {len(det) / len(rs):>7.2f} {np.nanmedian(e):>8.2f} "
                 f"{np.nanpercentile(e, 90):>8.2f} {np.mean([r['patches_seen'] for r in rs]):>12.1f} {pl:>11.2f}")
    L += ["\nB. single-qubit faults (threshold-only detection vs spatial model's point-like label)",
          f"{'fault':>6} {'p':>5} {'n':>4} {'P(fires)':>9} {'labelled point-like | fired':>28} {'med err':>8}"]
    for kf in FAULTS:
        for p in FAULT_P:
            rs = [r for r in res if r["kind"] == "fault" and tuple(r["key"]) == (kf, p)]
            det = [r for r in rs if r["gain"] > thr]
            pl = np.mean([r["lam"] == LAMS_FIT[0] for r in det]) if det else np.nan
            e = np.nanmedian([np.hypot(r["est"][0] - r["true"][0], r["est"][1] - r["true"][1]) / 2 for r in det]) if det else np.nan
            L.append(f"{kf:>6} {p:>5} {len(rs):>4} {len(det) / len(rs):>9.2f} {pl:>28.2f} {e:>8.2f}")
    txt = "\n".join(L) + f"\ntotal {time.time() - t:.0f}s"
    print(txt)
    if not QUICK:
        open(f"{root}/exp12_scale_faults.txt", "w").write(txt)
        json.dump(dict(res=res, thr=thr), open(f"{root}/exp12_scale_faults.json", "w"), default=float)


if __name__ == "__main__":
    main()
