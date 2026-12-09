"""Simple localization baselines on the Fig. 2b events (paper App. A 5).

Does the likelihood inversion beat what one would try first? Same 300 impacts and 200 burst-free
chips as exp5_array part A (same seeds, so identical detection events), and two baselines that
use the same joint syndrome of all nine patches:

  loudest check   position of the site with the largest excess count over the shot
                  (count minus its expected background);
  centroid        excess-weighted centroid of the sites whose excess exceeds 3 sigma of their
                  Poisson background (the loudest site if none does).

All three are scored on the events the joint locator detects (its 1% false-alarm threshold from
exp5_array). Each baseline's own detection rate (largest site excess above the 99th percentile
over burst-free chips) is also reported.

Run:  .venv-seismo/bin/python -m src.seismo.exp5_baseline     (~10 min on 32 cores; needs results/exp5_array.json)
Out:  results/exp5_baseline.{txt,json}
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np

from .exp5_array import N_A, N_NULL, OFFS, draw, prep, region, sample_chip

ROOT = os.path.join(os.path.dirname(__file__), "../..")
_s = {}


def site_table():
    """(unique site xy, detector -> site index, expected background per site) for the full chip."""
    if "tab" not in _s:
        from .forward import detector_coords
        g = prep()
        dc = detector_coords(g["c0"])
        b = np.clip(g["c0"].compile_detector_sampler(seed=3).sample(50000).mean(axis=0), 1e-5, 0.5)
        DC = np.concatenate([dc + np.array([ox, oy, 0.0]) for ox, oy in OFFS])
        B = np.tile(b, len(OFFS))
        xy = np.round(DC[:, :2], 6)
        uniq, inv = np.unique(xy, axis=0, return_inverse=True)
        bsite = np.bincount(inv.ravel(), weights=B, minlength=len(uniq))
        _s["tab"] = (uniq, inv.ravel(), bsite)
    return _s["tab"]


def job(args):
    """One chip shot ('null' or 'A') and the two baseline positions."""
    kind, i = args
    seed = {"null": 1, "A": 2}[kind] * 1_000_000 + i
    rng = np.random.default_rng(seed)
    imp = None if kind == "null" else draw(rng, False)
    ev = sample_chip(imp, seed)
    uniq, inv, bsite = site_table()
    ex = np.bincount(inv, weights=ev, minlength=len(uniq)) - bsite
    k = int(np.argmax(ex))
    w = np.where(ex > 3 * np.sqrt(bsite), ex, 0.0)            # significant sites only (Poisson 3 sigma)
    cen = (w[:, None] * uniq).sum(0) / w.sum() if w.sum() > 0 else uniq[k]
    return dict(kind=kind, i=i, true=None if imp is None else [imp.x0, imp.y0, imp.amp],
                loudest=uniq[k].tolist(), centroid=cen.tolist(), max_excess=float(ex[k]))


def main():
    ref = json.load(open(f"{ROOT}/results/exp5_array.json"))
    thr = ref["thr"]["full"]
    refA = [r for r in ref["res"] if r["kind"] == "A"]
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    with Pool(workers) as pool:
        res = pool.map(job, [("null", i) for i in range(N_NULL)] + [("A", i) for i in range(N_A)], chunksize=2)
    A = [r for r in res if r["kind"] == "A"]
    for r, q in zip(A, refA):                      # same seeds, so the same impacts as exp5_array
        assert np.allclose(r["true"][:2], q["true"][:2]), "impact mismatch with exp5_array"
        r["full"] = q["full"]
    bthr = float(np.percentile([r["max_excess"] for r in res if r["kind"] == "null"], 99))
    err = lambda p, t: float(np.hypot(p[0] - t[0], p[1] - t[1]) / 2)      # in qubit spacings
    L = ["Naive localization baselines on the Fig. 2b events (exp5_array A: 3x3 array of d=7 patches, joint syndrome).",
         f"Scored on the events the joint locator detects (1% FAR, threshold {thr:.1f}); errors in qubit spacings.", "",
         f"{'region':>7} {'n det':>5} | {'locator med':>11} {'p90':>5} | {'loudest med':>11} {'p90':>5} | "
         f"{'centroid med':>12} {'p90':>5}"]
    out = {}
    for reg in ("patch", "gap", "margin", "all"):
        rs = [r for r in A if (reg == "all" or region(*r["true"][:2]) == reg) and r["full"][5] > thr]
        e = {m: np.array([err(r[m][:2] if m == "full" else r[m], r["true"]) for r in rs]) for m in ("full", "loudest", "centroid")}
        out[reg] = {m: dict(n=len(rs), median=float(np.median(v)), p90=float(np.percentile(v, 90))) for m, v in e.items()}
        L.append(f"{reg:>7} {len(rs):>5} | {np.median(e['full']):>11.2f} {np.percentile(e['full'], 90):>5.2f} | "
                 f"{np.median(e['loudest']):>11.2f} {np.percentile(e['loudest'], 90):>5.2f} | "
                 f"{np.median(e['centroid']):>12.2f} {np.percentile(e['centroid'], 90):>5.2f}")
    allr = [r for r in A if r["full"][5] > thr]
    win = np.mean([err(r["full"][:2], r["true"]) < err(r["loudest"], r["true"]) for r in allr])
    L += ["", f"locator closer than the loudest check on {100 * win:.0f}% of detected events",
          f"baseline detection (largest site excess > null 99th pct {bthr:.1f}): "
          f"{np.mean([r['max_excess'] > bthr for r in A]):.2f} of impacts, vs locator {np.mean([r['full'][5] > thr for r in A]):.2f}"]
    txt = "\n".join(L)
    print(txt)
    open(f"{ROOT}/results/exp5_baseline.txt", "w").write(txt)
    json.dump(dict(summary=out, win_vs_loudest=float(win), baseline_thr=bthr, res=res), open(f"{ROOT}/results/exp5_baseline.json", "w"),
              default=float)


if __name__ == "__main__":
    main()
