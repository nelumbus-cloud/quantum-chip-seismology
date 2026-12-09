"""Neighbor-informed decoding: do neighboring patches help decode a patch during a burst?

Paper Sec. IV C reports the outcome in one sentence: a location taken from neighboring patches did
not raise the ceiling of event-aware decoding.

Chip: 3 x 3 array of distance-11 patches. The central patch is decoded with
  static   the static detector error model, without any event;
  local    a model rebuilt from the event located with the central patch's syndromes only;
  array    a model rebuilt from the event located with all patches' syndromes;
  oracle   the model of the true impact.
Impacts are drawn in equal numbers per distance from the decoded patch's boundary (inside,
grazing <= 6, near 6-14, far > 14 chip coordinates), so every geometry has enough shots. kappa
(strength -> depolarizing amplitude) is calibrated on separate shots with impacts inside the
decoded patch, as in exp4_decode, for both locators.

On a cluster, run one geometry per job with SEISMO_BIN=<inside|grazing|near|far> (writes
results/exp9_array_decode_<bin>.json), then `python -m src.seismo.exp9_array_decode summarize`.
Burst-free and calibration shots use fixed seeds, so all jobs get identical thresholds and kappa.

Run:  .venv/bin/python -m src.seismo.exp9_array_decode     (heavy: intended for a 32-core node)
      SEISMO_QUICK=1 for a small test run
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
AMP_RANGE = (0.05, 0.4)                                   # impact amplitude, log-uniform
N_PER_BIN, N_CAL, N_NULL = (4, 12, 12) if QUICK else (600, 300, 1000)
BINS = {"inside": (0.0, 0.0), "grazing": (0.0, 6.0), "near": (6.0, 14.0), "far": (14.0, 1e9)}   # distance to patch edge
K = CHIP.center                                           # index of the decoded patch
FAST = dict(step=3.0, t_step=2)                           # coarser locator search, to fit cluster time limits


def locate(ev, mode):
    """Locate with all patches (mode 'array') or with the decoded patch only ('local')."""
    if mode == "array":
        return CHIP.prep()["full"].locate_refined(ev, CHIP.lo, CHIP.hi, LAMS_FIT, SHAPE, **FAST)
    s = CHIP.patch_slice(K)
    return CHIP.patch_locator(K).locate_refined(ev[s], CHIP.lo, CHIP.hi, LAMS_FIT, SHAPE, **FAST)


def edge_dist(x, y):
    """Distance from (x, y) to the decoded patch (0 inside it)."""
    ox, oy = CHIP.offsets[K]
    return float(np.hypot(max(ox - x, 0, x - ox - 2 * CHIP.d), max(oy - y, 0, y - oy - 2 * CHIP.d)))


def in_bin(e, b):
    """Is edge distance e in geometry bin b?"""
    lo, hi = BINS[b]
    return e == 0 if b == "inside" else lo < e <= hi


def draw(rng, b=None):
    """Impact uniform on the chip, conditioned (by rejection) on geometry bin b if given."""
    while True:
        x, y = rng.uniform(CHIP.lo, CHIP.hi, 2)
        if b is None or in_bin(edge_dist(x, y), b):
            break
    return Impact(float(x), float(y), int(rng.integers(2, CHIP.rounds - 4)),
                  float(np.exp(rng.uniform(*np.log(AMP_RANGE)))), LAM_TRUE, TAU, SHAPE)


def shot(args):
    """One chip shot: 'null' (no impact), 'cal' (impact inside the patch) or 'run' (decode with all four models)."""
    kind, i, kappa, thr, b = args
    rng = np.random.default_rng({"null": 1, "cal": 2, "run": 3}[kind] * 10_000_000 + i)
    imp = None if kind == "null" else draw(rng, "inside" if kind == "cal" else b)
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
    edge = edge_dist(imp.x0, imp.y0)
    out = dict(bin=b, amp=imp.amp, true=[imp.x0, imp.y0], region=CHIP.region(imp.x0, imp.y0), edge_dist=edge,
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
    """Shots where only a fails, only b fails, and the two-sided exact McNemar p-value."""
    x = sum(r[a] and not r[b] for r in rows)
    y = sum(r[b] and not r[a] for r in rows)
    return x, y, (binomtest(x, x + y).pvalue if x + y else 1.0)


def calibrate(pool):
    """1% false-alarm thresholds and kappa for both locators."""
    nulls = pool.map(shot, [("null", i, None, None, None) for i in range(N_NULL)])
    thr = {m: float(np.percentile([n[m] for n in nulls], 99)) for m in ("local", "array")}
    cal = pool.map(shot, [("cal", i, None, None, None) for i in range(N_CAL)])   # impacts inside patch K
    kappa = {}
    for m in ("local", "array"):
        r = [c["amp"] / c[m][0] for c in cal if c[m][1] > thr[m] and c[m][0] > 1e-4]
        kappa[m] = float(np.median(r)) if r else 1.0 / 3
    return thr, kappa


def report(rows, thr, kappa):
    """Logical error rates per geometry bin and the paired tests."""
    L = [f"central d={CHIP.d} patch of a {CHIP.n}x{CHIP.n} chip; impacts stratified by distance to the patch "
         f"boundary; amp {AMP_RANGE}; n={len(rows)}; thresholds {thr}; kappa {kappa}",
         f"{'bin':>9} {'n':>5} {'static':>7} {'local':>7} {'array':>7} {'oracle':>7} | "
         f"{'array<static p':>14} {'array<local p':>13} {'P(det) local':>12} {'P(det) array':>12}"]
    for name in ["all"] + list(BINS):
        rs = rows if name == "all" else [r for r in rows if r["bin"] == name]
        if not rs:
            continue
        ler = {m: np.mean([r[m] for r in rs]) for m in ("static", "local", "array", "oracle")}
        L.append(f"{name:>9} {len(rs):>5} {ler['static']:>7.3f} {ler['local']:>7.3f} {ler['array']:>7.3f} "
                 f"{ler['oracle']:>7.3f} | {mcnemar(rs, 'static', 'array')[2]:>14.3g} "
                 f"{mcnemar(rs, 'local', 'array')[2]:>13.3g} {np.mean([r['local_detected'] for r in rs]):>12.2f} "
                 f"{np.mean([r['array_detected'] for r in rs]):>12.2f}")
    return "\n".join(L)


def main():
    import sys
    root = os.path.join(os.path.dirname(__file__), "../../results")
    if len(sys.argv) > 1 and sys.argv[1] == "summarize":
        rows, meta = [], None
        for b in BINS:
            f = f"{root}/exp9_array_decode_{b}.json"
            if os.path.exists(f):
                d = json.load(open(f))
                rows += d["rows"]
                meta = d
        txt = report(rows, meta["thr"], meta["kappa"])
        print(txt)
        open(f"{root}/exp9_array_decode.txt", "w").write(txt)
        return
    bins = [os.environ["SEISMO_BIN"]] if os.environ.get("SEISMO_BIN") else list(BINS)
    t = time.time()
    with Pool(min(30, os.cpu_count())) as pool:
        thr, kappa = calibrate(pool)
        print(f"thresholds {thr}, kappa {kappa}  [{time.time() - t:.0f}s]", flush=True)
        for b in bins:
            rows = pool.map(shot, [("run", 100_000 * list(BINS).index(b) + i, kappa, thr, b)
                                   for i in range(N_PER_BIN)], chunksize=1)
            print(report(rows, thr, kappa) + f"\n[{b}] {time.time() - t:.0f}s", flush=True)
            if not QUICK:
                json.dump(dict(rows=rows, thr=thr, kappa=kappa), open(f"{root}/exp9_array_decode_{b}.json", "w"),
                          default=float)


if __name__ == "__main__":
    main()
