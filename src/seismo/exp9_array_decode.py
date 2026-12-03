"""Experiment 9: neighbour-informed decoding on a multi-patch chip.

Question: can the syndromes of NEIGHBOURING patches improve the decoding of a given patch during a
burst? (None of the related burst-aware decoders use cross-patch information.)

Chip: 3x3 array of d=11 patches. For the central patch, decode with
  * static   : the static (no-impact) detector error model;
  * local    : DEM reweighted from the impact located with the central patch's syndromes only;
  * array    : DEM reweighted from the impact located with ALL patches' syndromes;
  * oracle   : DEM of the true impact.
Impacts are uniform over the chip (so many bursts originate outside the central patch).
kappa (strength -> depolarizing amplitude) is calibrated on separate shots, as in exp4.

Run:  .venv/bin/python -m src.seismo.exp9_array_decode     (heavy: intended for a 32-core node)
      SEISMO_QUICK=1 ... for a small smoke test
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np
from scipy.stats import binomtest

from .chip import Chip
from .forward import Impact

QUICK = os.environ.get("SEISMO_QUICK") == "1"
CHIP = Chip(d=11, n=3)
TAU, LAM_TRUE, SHAPE, LAMS_FIT = 1e4, 6.0, "power", (3.0, 6.0, 12.0)
AMP_RANGE = (0.05, 0.4)
N_SHOTS, N_CAL, N_NULL = (12, 12, 12) if QUICK else (1200, 300, 1000)
K = CHIP.center
FAST = dict(step=3.0, t_step=2)


def locate(ev, mode):
    if mode == "array":
        return CHIP.prep()["full"].locate_refined(ev, CHIP.lo, CHIP.hi, LAMS_FIT, SHAPE, **FAST)
    s = CHIP.patch_slice(K)
    return CHIP.patch_locator(K).locate_refined(ev[s], CHIP.lo, CHIP.hi, LAMS_FIT, SHAPE, **FAST)


def draw(rng):
    x, y = rng.uniform(CHIP.lo, CHIP.hi, 2)
    return Impact(float(x), float(y), int(rng.integers(2, CHIP.rounds - 4)),
                  float(np.exp(rng.uniform(*np.log(AMP_RANGE)))), LAM_TRUE, TAU, SHAPE)


def shot(args):
    kind, i, kappa, thr = args
    rng = np.random.default_rng({"null": 1, "cal": 2, "run": 3}[kind] * 10_000_000 + i)
    imp = None if kind == "null" else draw(rng)
    ev, obs = CHIP.sample(imp, {"null": 1, "cal": 2, "run": 3}[kind] * 10_000_000 + i, with_obs=True)
    ev = ev.astype(float)
    fits = {m: locate(ev, m) for m in ("local", "array")}
    if kind == "null":
        return {m: f.gain for m, f in fits.items()}
    if kind == "cal":
        return dict(amp=imp.amp, region=CHIP.region(imp.x0, imp.y0), **{m: (f.s, f.gain) for m, f in fits.items()})
    s = CHIP.patch_slice(K)
    det_k, obs_k = ev[s].astype(bool), obs[K]
    fail = lambda m: bool((m.decode(det_k) != obs_k).any())
    ox, oy = CHIP.offsets[K]
    edge = float(np.hypot(max(ox - imp.x0, 0, imp.x0 - ox - 2 * CHIP.d), max(oy - imp.y0, 0, imp.y0 - oy - 2 * CHIP.d)))
    out = dict(amp=imp.amp, true=[imp.x0, imp.y0], region=CHIP.region(imp.x0, imp.y0), edge_dist=edge,
               dist=float(np.hypot(imp.x0 - (CHIP.offsets[K][0] + CHIP.d), imp.y0 - (CHIP.offsets[K][1] + CHIP.d))))
    out["static"] = fail(CHIP.prep()["m0"])
    out["oracle"] = fail(CHIP.matcher(imp, K))
    for m, f in fits.items():
        if f.gain > thr[m]:
            est = Impact(f.x0, f.y0, f.t0, min(0.5, kappa[m] * f.s), f.lam, TAU, SHAPE)
            out[m] = fail(CHIP.matcher(est, K))
        else:
            out[m] = out["static"]
        out[m + "_detected"] = bool(f.gain > thr[m])
    return out


def mcnemar(rows, a, b):
    x = sum(r[a] and not r[b] for r in rows)
    y = sum(r[b] and not r[a] for r in rows)
    return x, y, (binomtest(x, x + y).pvalue if x + y else 1.0)


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    with Pool(min(30, os.cpu_count())) as pool:
        nulls = pool.map(shot, [("null", i, None, None) for i in range(N_NULL)])
        thr = {m: float(np.percentile([n[m] for n in nulls], 99)) for m in ("local", "array")}
        cal = pool.map(shot, [("cal", i, None, None) for i in range(N_CAL)])
        kappa = {}
        for m in ("local", "array"):
            r = [c["amp"] / c[m][0] for c in cal if c[m][1] > thr[m] and c[m][0] > 1e-4 and c["region"] == "patch"]
            kappa[m] = float(np.median(r)) if r else 1.0 / 3
        print(f"thresholds {thr}, kappa {kappa}  [{time.time() - t:.0f}s]", flush=True)
        rows = pool.map(shot, [("run", i, kappa, thr) for i in range(N_SHOTS)], chunksize=1)
    L = [f"central d={CHIP.d} patch of a {CHIP.n}x{CHIP.n} chip; impacts uniform on chip, amp {AMP_RANGE}; "
         f"n={len(rows)}; thresholds {thr}; kappa {kappa}",
         f"{'subset':>22} {'n':>5} {'static':>7} {'local':>7} {'array':>7} {'oracle':>7} | "
         f"{'array vs static p':>17} {'array vs local p':>16}"]
    # geometry relative to the decoded (central) patch: distance from the impact to the patch boundary
    subsets = [("all", rows),
               ("inside patch", [r for r in rows if r["edge_dist"] == 0]),
               ("grazing (<=6 units)", [r for r in rows if 0 < r["edge_dist"] <= 6]),
               ("near (6-14 units)", [r for r in rows if 6 < r["edge_dist"] <= 14]),
               ("far (>14 units)", [r for r in rows if r["edge_dist"] > 14])]
    for name, rs in subsets:
        if not rs:
            continue
        ler = {m: np.mean([r[m] for r in rs]) for m in ("static", "local", "array", "oracle")}
        L.append(f"{name:>22} {len(rs):>5} {ler['static']:>7.3f} {ler['local']:>7.3f} {ler['array']:>7.3f} "
                 f"{ler['oracle']:>7.3f} | {mcnemar(rs, 'static', 'array')[2]:>17.3g} {mcnemar(rs, 'local', 'array')[2]:>16.3g}")
    txt = "\n".join(L) + f"\ntotal {time.time() - t:.0f}s"
    print(txt)
    if not QUICK:
        open(f"{root}/exp9_array_decode.txt", "w").write(txt)
        json.dump(dict(rows=rows, thr=thr, kappa=kappa), open(f"{root}/exp9_array_decode.json", "w"), default=float)


if __name__ == "__main__":
    main()
