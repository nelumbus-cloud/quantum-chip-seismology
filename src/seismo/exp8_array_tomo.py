"""Experiment 8: substrate tomography + source finding on a multi-patch chip (exp3 ported to an array).

Hidden ground truth on a 3x3 array of d=7 patches:
  * chi map: a phonon-trap stripe (chi=0.3) crossing the left column of patches, and a defect disk
    (chi=2.5) inside the top-right patch;
  * radioactive source in an inter-patch gap (40% of impacts).
Inference: alternating (locate all events with site weights) <-> (per-site binomial MLE of chi),
using all patches' detection events jointly. Reports chi recovery and source error vs N events,
compared with a single-patch pipeline (top-right patch, which contains the hidden defect) on the
same events; the single-patch chi map is compared on that patch's sites only.

Run:  .venv/bin/python -m src.seismo.exp8_array_tomo        (heavy: intended for a 32-core node)
      SEISMO_QUICK=1 ... for a small smoke test
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .chip import Chip
from .exp3_tomography import em_source, fit_chi
from .forward import Impact
from .inverse import rei_centroid

QUICK = os.environ.get("SEISMO_QUICK") == "1"
CHIP = Chip(d=7, n=3)
TAU, LAM_TRUE, SHAPE, LAMS_FIT = 1e4, 6.0, "power", (3.0, 6.0, 12.0)
SRC = np.array([2 * CHIP.pitch - CHIP.gap / 2, 0.5 * 2 * CHIP.d])
F_SRC, SRC_SIG = 0.4, 3.0
N_EVENTS, N_NULL, N_ITER = (60, 40, 2) if QUICK else (600, 1000, 3)
FAST = dict(step=3.0, t_step=2)
# single-patch comparison uses the top-right patch (it contains the hidden defect; the central
# patch has uniform chi, so a chi correlation there is undefined)
SINGLE_K = 8
NS = [25, 50] if QUICK else [25, 50, 100, 200, 400, 600]


def chi_true(x, y):
    if 4.0 <= x <= 8.0:                                       # trap stripe through left column
        return 0.3
    if np.hypot(x - (2 * CHIP.pitch + 9.0), y - (2 * CHIP.pitch + 9.0)) <= 3.5:   # defect in top-right patch
        return 2.5
    return 1.0


def simulate(args):
    i, null = args
    rng = np.random.default_rng(20_000 + i + (900_000 if null else 0))
    imp = None
    if not null:
        xy = SRC + rng.normal(0, SRC_SIG, 2) if rng.random() < F_SRC else rng.uniform(CHIP.lo, CHIP.hi, 2)
        imp = Impact(float(xy[0]), float(xy[1]), int(rng.integers(2, CHIP.rounds - 4)),
                     float(np.exp(rng.uniform(np.log(0.03), np.log(0.3)))), LAM_TRUE, TAU, SHAPE)
    ev = CHIP.sample(imp, 20_000 + i + (900_000 if null else 0), chi_true)
    return np.packbits(ev), None if imp is None else [imp.x0, imp.y0, imp.t0, imp.amp]


def _unpack(e):
    return np.unpackbits(e)[: len(CHIP.prep()["B"])].astype(float)


def fit_event(args):
    e, w, mode = args
    ev = _unpack(e)
    if mode == "full":
        f = CHIP.prep()["full"].locate_refined(ev, CHIP.lo, CHIP.hi, LAMS_FIT, SHAPE, w, **FAST)
    else:
        s = CHIP.patch_slice(SINGLE_K)
        f = CHIP.patch_locator(SINGLE_K).locate_refined(ev[s], CHIP.lo, CHIP.hi, LAMS_FIT, SHAPE, w, **FAST)
    loc = CHIP.prep()["full"] if mode == "full" else CHIP.patch_locator(SINGLE_K)
    e_ = ev if mode == "full" else ev[CHIP.patch_slice(SINGLE_K)]
    rx, ry = rei_centroid(e_, loc.sites, loc.site_of, CHIP.rounds)
    return [f.x0, f.y0, f.t0, f.s, f.lam, f.gain, rx, ry]


def run_mode(pool, mode, sims, nulls, truth):
    loc = CHIP.prep()["full"] if mode == "full" else CHIP.patch_locator(SINGLE_K)
    sl = slice(None) if mode == "full" else CHIP.patch_slice(SINGLE_K)
    null_thr = lambda w_: float(np.percentile([r[5] for r in pool.map(fit_event, [(e, w_, mode) for e, _ in nulls],
                                                                          chunksize=2)], 99))
    thr = null_thr(None)
    evs = [_unpack(e)[sl] for e, _ in sims]
    site_true = np.array([chi_true(x, y) for x, y in loc.sites])
    w, hist = None, []
    for it in range(N_ITER if mode == "full" else 1):
        if it > 0:
            thr = null_thr(w)          # keep the cut at 1% FAR under the current site weights
        fits = np.array(pool.map(fit_event, [(e, w, mode) for e, _ in sims], chunksize=2))
        keep = fits[:, 5] > thr
        chi = fit_chi(fits[keep], [evs[k] for k in np.flatnonzero(keep)], loc, loc.sites)
        w = chi
        corr = float(np.corrcoef(np.log(chi), np.log(site_true))[0, 1])
        err = np.hypot(fits[keep, 0] - truth[keep, 0], fits[keep, 1] - truth[keep, 1]) / 2
        err_rei = np.hypot(fits[keep, 6] - truth[keep, 0], fits[keep, 7] - truth[keep, 1]) / 2
        hist.append(dict(iter=it, thr=thr, kept=int(keep.sum()), med_err=float(np.median(err)),
                         med_err_rei=float(np.nanmedian(err_rei)), chi_logcorr=corr))
        print(f"[{mode}] iter {it}: kept {keep.sum()}, median loc err {np.median(err):.2f} "
              f"(REI-style centroid {np.nanmedian(err_rei):.2f}), chi log-corr {corr:.3f}", flush=True)
    rows, rng = [], np.random.default_rng(0)
    for n in NS:
        for rep in range(5 if n < len(sims) else 1):
            idx = np.sort(rng.choice(len(sims), n, replace=False)) if n < len(sims) else np.arange(len(sims))
            k = idx[keep[idx]]
            if len(k) < 3:
                continue
            chi_n = fit_chi(fits[k], [evs[j] for j in k], loc, loc.sites)
            mu, _, _ = em_source(fits[k, :2], lo=CHIP.lo, hi=CHIP.hi)
            rows.append(dict(n=n, kept=int(len(k)),
                             chi_logcorr=float(np.corrcoef(np.log(chi_n), np.log(site_true))[0, 1]),
                             trap_recall=float(np.mean(chi_n[site_true < 0.6] < 0.6)) if np.any(site_true < 0.6) else np.nan,
                             hot_recall=float(np.mean(chi_n[site_true > 1.6] > 1.6)) if np.any(site_true > 1.6) else np.nan,
                             src_err=float(np.hypot(*(mu - SRC)) / 2)))
    return dict(threshold=thr, history=hist, scaling=rows, chi_est=chi.tolist(), chi_true=site_true.tolist(),
                sites=loc.sites.tolist(), fits=fits.tolist())


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    truth_out = {}
    with Pool(min(30, os.cpu_count())) as pool:
        sims = pool.map(simulate, [(i, False) for i in range(N_EVENTS)], chunksize=2)
        nulls = pool.map(simulate, [(i, True) for i in range(N_NULL)], chunksize=2)
        truth = np.array([tr for _, tr in sims])
        print(f"simulated {len(sims)}+{len(nulls)} chip shots in {time.time() - t:.0f}s", flush=True)
        for mode in ("full", "single"):
            truth_out[mode] = run_mode(pool, mode, sims, nulls, truth)
    L = [f"chip {CHIP.n}x{CHIP.n} d={CHIP.d}, source {SRC.tolist()} ({CHIP.region(*SRC)}), {N_EVENTS} events",
         f"{'N':>4} | {'full: chi corr':>14} {'trap rec':>8} {'hot rec':>7} {'src err':>7} | "
         f"{'single: chi corr':>16} {'src err':>7}"]
    for n in NS:
        f = [r for r in truth_out["full"]["scaling"] if r["n"] == n]
        s = [r for r in truth_out["single"]["scaling"] if r["n"] == n]
        m = lambda rs, k: np.nanmedian([r[k] for r in rs]) if rs else np.nan
        L.append(f"{n:>4} | {m(f, 'chi_logcorr'):>14.3f} {m(f, 'trap_recall'):>8.2f} {m(f, 'hot_recall'):>7.2f} "
                 f"{m(f, 'src_err'):>7.2f} | {m(s, 'chi_logcorr'):>16.3f} {m(s, 'src_err'):>7.2f}")
    txt = "\n".join(L) + f"\ntotal {time.time() - t:.0f}s"
    print(txt)
    if not QUICK:
        open(f"{root}/exp8_array_tomo.txt", "w").write(txt)
        json.dump(dict(truth=truth.tolist(), src=SRC.tolist(), **truth_out), open(f"{root}/exp8_array_tomo.json", "w"), default=float)


if __name__ == "__main__":
    main()
