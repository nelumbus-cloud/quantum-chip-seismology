"""Experiment 10: radiation forensics against background clutter (scan test).

Question: a weak localized source (contaminant or fault-injection) sits in a gap between patches,
on top of a uniform background of impacts (cosmic + ambient). How many detected impacts does it
take to declare "there is a localized source" at 1% false-alarm rate, as a function of the
source-to-background ratio (SBR = source impact rate / background impact rate over the chip)?
Array (all patches) vs single (central) patch.

Method: a parametric bootstrap on exp5's measured pipeline.
  * Event truths: background uniform over the chip; source ~ N(src, SRC_SIG^2).
  * For each true position, detection and localization error are resampled from exp5's measured
    (detected?, error vector) pairs in the same chip region (patch / gap / margin), separately for
    the array and the single-patch locator. Source events use the measured near-source errors.
  * Scan statistic: max over a grid of candidate positions and kernel widths of the likelihood
    ratio for (uniform + Gaussian cluster) vs uniform, with the mixture weight profiled.
  * The 1% false-alarm threshold comes from background-only streams of the same size.
Caveat: errors are resampled from 300-700 measured events, so this is a first pass; the full
version should simulate fresh events.

Run:  .venv/bin/python -m src.seismo.exp10_forensics
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .chip import Chip

CHIP = Chip(d=7, n=3)               # geometry identical to exp5
SRC_SIG = 3.0
SBRS = [0.0, 0.01, 0.02, 0.05, 0.1, 0.2]
NS = [50, 100, 200, 500, 1000, 2000]   # number of impacts (before detection) in the stream
N_TRIALS = 200
KERNELS = (3.0, 5.0, 8.0)
GRID = np.arange(CHIP.lo, CHIP.hi + 1e-9, 2.0)
_E = {}


def load():
    if not _E:
        root = os.path.join(os.path.dirname(__file__), "../../results")
        d = json.load(open(f"{root}/exp5_array.json"))
        thr, src = d["thr"], np.array(d["src"])
        pools = {m: {"patch": [], "gap": [], "margin": [], "source": []} for m in ("full", "single")}
        for r in d["res"]:
            if r["kind"] == "null":
                continue
            tx, ty = r["true"][:2]
            near = r["kind"] == "B" and np.hypot(tx - src[0], ty - src[1]) < 2.5 * SRC_SIG
            reg = "source" if near else CHIP.region(tx, ty)
            if r["kind"] == "B" and not near:
                continue                                  # keep B only for near-source error statistics
            for m in ("full", "single"):
                det = r[m][5] > thr[m]
                err = (r[m][0] - tx, r[m][1] - ty) if det else (np.nan, np.nan)
                pools[m][reg].append((det, *err))
        _E.update(src=src, pools={m: {k: np.array(v) for k, v in p.items()} for m, p in pools.items()})
    return _E


def stream(rng, n, sbr, mode):
    E = load()
    pools = E["pools"][mode]
    n_src = rng.binomial(n, sbr / (1 + sbr))
    pts = []
    for is_src in [True] * n_src + [False] * (n - n_src):
        if is_src:
            t = E["src"] + rng.normal(0, SRC_SIG, 2)
            pool = pools["source"]
        else:
            t = rng.uniform(CHIP.lo, CHIP.hi, 2)
            pool = pools[CHIP.region(*t)]
        det, ex, ey = pool[rng.integers(len(pool))]
        if det:
            pts.append(np.clip(t + (ex, ey), CHIP.lo, CHIP.hi))
    return np.array(pts).reshape(-1, 2)


def scan(pts):
    """Max over grid centres and kernels of the profiled LLR (uniform+Gaussian vs uniform)."""
    if len(pts) < 3:
        return 0.0, (np.nan, np.nan)
    area = (CHIP.hi - CHIP.lo) ** 2
    X, Y = np.meshgrid(GRID, GRID, indexing="ij")
    C = np.stack([X.ravel(), Y.ravel()], 1)
    d2 = ((C[:, None, :] - pts[None, :, :]) ** 2).sum(-1)
    best, arg = 0.0, (np.nan, np.nan)
    for s in KERNELS:
        g = np.exp(-d2 / (2 * s * s)) / (2 * np.pi * s * s) * area      # density ratio vs uniform
        w = np.full(len(C), 0.05)
        for _ in range(25):                                            # Newton on mixture weight
            den = 1 + w[:, None] * (g - 1)
            gr = ((g - 1) / den).sum(1)
            h = -(((g - 1) / den) ** 2).sum(1)
            w = np.clip(w - gr / np.minimum(h, -1e-12), 0.0, 1.0)
        ll = np.log(1 + w[:, None] * (g - 1)).sum(1)
        i = int(np.argmax(ll))
        if ll[i] > best:
            best, arg = float(ll[i]), (float(C[i, 0]), float(C[i, 1]))
    return best, arg


def trial(args):
    mode, n, sbr, seed = args
    rng = np.random.default_rng(seed)
    pts = stream(rng, n, sbr, mode)
    llr, (x, y) = scan(pts)
    E = load()
    return dict(mode=mode, n=n, sbr=sbr, llr=llr, n_det=len(pts),
                err=float(np.hypot(x - E["src"][0], y - E["src"][1]) / 2) if np.isfinite(x) else np.nan)


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    jobs = [(m, n, s, hash((m, n, s, i)) % 2**31) for m in ("full", "single") for n in NS for s in SBRS
            for i in range(N_TRIALS)]
    with Pool(min(30, os.cpu_count()), initializer=load) as pool:
        res = pool.map(trial, jobs, chunksize=8)
    L = [f"source at {load()['src'].tolist()} ({CHIP.region(*load()['src'])}); power at 1% FAR "
         f"(threshold from SBR=0 streams of the same size); {N_TRIALS} trials per cell; "
         "median source-position error (spacings) among detections in brackets"]
    rows = []
    for m in ("full", "single"):
        L.append(f"\n[{m}]  impacts N ->" + "".join(f"{n:>14}" for n in NS))
        for s in SBRS[1:]:
            cells = []
            for n in NS:
                null = [r["llr"] for r in res if r["mode"] == m and r["n"] == n and r["sbr"] == 0]
                thr = float(np.percentile(null, 99))
                alt = [r for r in res if r["mode"] == m and r["n"] == n and r["sbr"] == s]
                hit = [r for r in alt if r["llr"] > thr]
                pw = len(hit) / len(alt)
                e = np.nanmedian([r["err"] for r in hit]) if hit else np.nan
                rows.append(dict(mode=m, n=n, sbr=s, power=pw, thr=thr, med_src_err=e))
                cells.append(f"{pw:>6.2f} ({e:>4.1f})")
            L.append(f"  SBR={s:<5}         " + "".join(f"{c:>14}" for c in cells))
    # minimum N for 90% power
    L.append("\nminimum number of impacts for >=90% power at 1% FAR:")
    for s in SBRS[1:]:
        mn = {}
        for m in ("full", "single"):
            ok = [r["n"] for r in rows if r["mode"] == m and r["sbr"] == s and r["power"] >= 0.9]
            mn[m] = min(ok) if ok else None
        L.append(f"  SBR={s:<5} array: {mn['full'] or '>' + str(NS[-1]):>6}   single patch: {mn['single'] or '>' + str(NS[-1]):>6}")
    txt = "\n".join(L) + f"\ntotal {time.time() - t:.0f}s"
    print(txt)
    open(f"{root}/exp10_forensics.txt", "w").write(txt)
    json.dump(dict(rows=rows), open(f"{root}/exp10_forensics.json", "w"), default=float, indent=1)


if __name__ == "__main__":
    main()
