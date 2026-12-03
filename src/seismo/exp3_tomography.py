"""Experiment 3 (main result): passive substrate tomography from a stream of impacts.

Hidden ground truth on a distance-d patch embedded in a larger substrate:
  (a) a radioactive hotspot: a fraction F_SRC of impacts cluster (sigma = SRC_SIG) around a hidden
      source position; the rest are uniform (cosmic background);
  (b) a susceptibility map chi(x, y): a phonon-trap stripe (chi = 0.3) and a defect disk (chi = 2.5)
      on a chi = 1 background.
Impact energies are log-uniform. Only detection events are observed.

Inference (alternating maximisation):
  1. locate every event with the current site weights w (start w = 1); keep events whose
     likelihood-ratio gain exceeds the null-calibrated threshold (FAR 1%);
  2. per stabilizer site j, fit chi_j by binomial MLE over all kept events given their fits;
     normalise median(chi) = 1 (global scale is degenerate with burst strength);
  3. repeat.
Source: EM fit of (uniform + isotropic Gaussian) mixture to the located impact positions.
Baselines: same pipeline on naive centroids of post-onset detection events; and chance.

Run:  .venv/bin/python -m src.seismo.exp3_tomography
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np

from .forward import Impact, base_circuit, detector_coords, profile, with_impact
from .inverse import StepLocator

D, P0, ROUNDS, TAU, LAM_TRUE, SHAPE = 11, 1e-3, 20, 1e4, 6.0, "power"
LAMS_FIT = (3.0, 6.0, 12.0)
LO, HI = -float(D), 3.0 * D
SRC = np.array([30.0, 4.0])            # hidden source (off-patch corner region: patch is [0, 22]^2)
F_SRC, SRC_SIG = 0.4, 3.0
N_EVENTS, N_NULL, N_ITER = 600, 300, 3
NS = [25, 50, 100, 200, 400, 600]


def chi_true(x, y):
    if 6.0 <= x <= 9.0:                                 # phonon-trap stripe
        return 0.3
    if np.hypot(x - 16.0, y - 16.0) <= 3.5:             # defect / hot region
        return 2.5
    return 1.0


_g = {}


def prep():
    if not _g:
        c0 = base_circuit(D, ROUNDS, P0)
        dc = detector_coords(c0)
        b = np.clip(c0.compile_detector_sampler(seed=1).sample(50000).mean(axis=0), 1e-5, 0.5)
        _g.update(c0=c0, dc=dc, b=b, loc=StepLocator(dc, b, ROUNDS))
    return _g


def simulate(args):
    i, null = args
    g = prep()
    rng = np.random.default_rng(10_000 + i + (500_000 if null else 0))
    if null:
        imp = None
    elif rng.random() < F_SRC:
        x, y = SRC + rng.normal(0, SRC_SIG, 2)
        imp = Impact(x, y, int(rng.integers(2, ROUNDS - 4)), float(np.exp(rng.uniform(np.log(0.03), np.log(0.3)))),
                     LAM_TRUE, TAU, SHAPE)
    else:
        x, y = rng.uniform(LO, HI, 2)
        imp = Impact(x, y, int(rng.integers(2, ROUNDS - 4)), float(np.exp(rng.uniform(np.log(0.03), np.log(0.3)))),
                     LAM_TRUE, TAU, SHAPE)
    c = with_impact(g["c0"], imp, chi_true)
    ev = c.compile_detector_sampler(seed=i + (500_000 if null else 0)).sample(1)[0]
    true = None if imp is None else [imp.x0, imp.y0, imp.t0, imp.amp]
    return np.packbits(ev), true


def fit_event(args):
    ev_packed, w = args
    g = prep()
    ev = np.unpackbits(ev_packed)[: len(g["b"])].astype(float)
    f = g["loc"].locate_refined(ev, LO, HI, LAMS_FIT, SHAPE, w)
    # naive baseline: centroid of post-onset detection events (onset from the fit's time only)
    m = (g["dc"][:, 2] >= f.t0) & (ev > 0)
    cen = g["dc"][m, :2].mean(axis=0) if m.any() else np.array([np.nan, np.nan])
    return [f.x0, f.y0, f.t0, f.s, f.lam, f.gain, float(cen[0]), float(cen[1])]


def fit_chi(fits, evs, loc, sites_xy):
    """Per-site binomial MLE of chi given the event fits (aggregated over post-onset detectors)."""
    ns = len(sites_xy)
    A = []  # per event: (K_j, N_j, bbar_j, s*F_j)
    for f, ev in zip(fits, evs):
        x0, y0, t0, s, lam = f[:5]
        t0 = int(t0)
        K = np.zeros(ns)
        m = (loc.t >= t0) & (ev > 0)
        np.add.at(K, loc.site_of[m], 1)
        N = loc.N[t0]
        bb = np.where(N > 0, loc.Bsum[t0] / np.maximum(N, 1), 1e-5)
        a = (1 - 2 * bb) * s * profile(np.hypot(sites_xy[:, 0] - x0, sites_xy[:, 1] - y0), lam, SHAPE)
        A.append((K, N, bb, a))
    K, N, bb, a = (np.array([x[k] for x in A]) for k in range(4))
    chi = np.ones(ns)
    for _ in range(30):
        q = np.clip(bb + chi[None, :] * a, 1e-9, 1 - 1e-9)
        r = K / q - (N - K) / (1 - q)
        g1 = np.sum(r * a, axis=0)
        h = -np.sum((K / q**2 + (N - K) / (1 - q) ** 2) * a * a, axis=0)
        chi = np.clip(chi - g1 / np.minimum(h, -1e-12), 0.02, 10.0)
    return chi / np.median(chi)


def em_source(pts, iters=200, lo=LO, hi=HI):
    """Uniform(LO,HI)^2 + Gaussian mixture; returns (mu, sigma, weight)."""
    pts = pts[np.all(np.isfinite(pts), axis=1)]
    if len(pts) < 3:
        return np.array([np.nan, np.nan]), np.nan, np.nan
    area = (hi - lo) ** 2
    # init at densest grid cell
    H, xe, ye = np.histogram2d(pts[:, 0], pts[:, 1], bins=8, range=[[lo, hi], [lo, hi]])
    i, j = np.unravel_index(np.argmax(H), H.shape)
    mu, sig, pi = np.array([(xe[i] + xe[i + 1]) / 2, (ye[j] + ye[j + 1]) / 2]), 4.0, 0.3
    for _ in range(iters):
        gauss = np.exp(-np.sum((pts - mu) ** 2, axis=1) / (2 * sig**2)) / (2 * np.pi * sig**2)
        rr = pi * gauss / (pi * gauss + (1 - pi) / area)
        if rr.sum() < 1e-6:
            break
        mu = (rr[:, None] * pts).sum(0) / rr.sum()
        sig = max(0.5, np.sqrt((rr * np.sum((pts - mu) ** 2, axis=1)).sum() / (2 * rr.sum())))
        pi = rr.mean()
    return mu, float(sig), float(pi)


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    t = time.time()
    with Pool(30) as pool:
        sims = pool.map(simulate, [(i, False) for i in range(N_EVENTS)], chunksize=4)
        nulls = pool.map(simulate, [(i, True) for i in range(N_NULL)], chunksize=4)
        print(f"simulated in {time.time() - t:.0f}s", flush=True)
        g = prep()
        loc = g["loc"]
        sites = loc.sites
        site_chi_true = np.array([chi_true(x, y) for x, y in sites])
        null_gain = np.array([r[5] for r in pool.map(fit_event, [(e, None) for e, _ in nulls], chunksize=4)])
        thr = float(np.percentile(null_gain, 99))
        evs_packed = [e for e, _ in sims]
        evs = [np.unpackbits(e)[: len(g["b"])].astype(float) for e in evs_packed]
        truth = np.array([tr for _, tr in sims])
        w = None
        history = []
        for it in range(N_ITER):
            fits = np.array(pool.map(fit_event, [(e, w) for e in evs_packed], chunksize=4))
            keep = fits[:, 5] > thr
            chi = fit_chi(fits[keep], [evs[k] for k in np.flatnonzero(keep)], loc, sites)
            w = chi
            err = np.hypot(fits[keep, 0] - truth[keep, 0], fits[keep, 1] - truth[keep, 1]) / 2
            corr = float(np.corrcoef(np.log(chi), np.log(site_chi_true))[0, 1])
            history.append(dict(iter=it, kept=int(keep.sum()), med_loc_err=float(np.median(err)), chi_logcorr=corr))
            print(f"iter {it}: kept {keep.sum()}/{N_EVENTS} (thr {thr:.1f}), median loc err {np.median(err):.2f} "
                  f"spacings, log-chi corr {corr:.3f}  [{time.time() - t:.0f}s]", flush=True)

    # --- scaling with number of events (prefix subsets of the final fits) ---
    rows = []
    rng = np.random.default_rng(0)
    for n in NS:
        for rep in range(5 if n < N_EVENTS else 1):
            idx = np.sort(rng.choice(N_EVENTS, n, replace=False)) if n < N_EVENTS else np.arange(N_EVENTS)
            k = idx[keep[idx]]
            chi_n = fit_chi(fits[k], [evs[j] for j in k], loc, sites)
            mu, sig, pi = em_source(fits[k, :2])
            mu_c, _, _ = em_source(fits[k, 6:8])
            # trap / defect classification from recovered chi
            trap_true, hot_true = site_chi_true < 0.6, site_chi_true > 1.6
            rows.append(dict(
                n=n, rep=rep, kept=int(len(k)),
                chi_logcorr=float(np.corrcoef(np.log(chi_n), np.log(site_chi_true))[0, 1]),
                trap_acc=float(np.mean((chi_n < 0.6) == trap_true)),
                hot_recall=float(np.mean(chi_n[hot_true] > 1.6)), trap_recall=float(np.mean(chi_n[trap_true] < 0.6)),
                src_err=float(np.hypot(*(mu - SRC)) / 2), src_err_centroid=float(np.hypot(*(mu_c - SRC)) / 2),
                src_sigma=sig, src_weight=pi))
    print(f"\n{'N':>4} {'kept':>5} {'chi log-corr':>13} {'trap recall':>11} {'hot recall':>10} "
          f"{'src err':>8} {'src err (centroid)':>18}")
    for n in NS:
        r = [x for x in rows if x["n"] == n]
        f = lambda k: np.nanmedian([x[k] for x in r])
        print(f"{n:>4} {f('kept'):>5.0f} {f('chi_logcorr'):>13.3f} {f('trap_recall'):>11.2f} {f('hot_recall'):>10.2f} "
              f"{f('src_err'):>8.2f} {f('src_err_centroid'):>18.2f}")
    json.dump(dict(history=history, scaling=rows, threshold=thr, sites=sites.tolist(),
                   chi_true=site_chi_true.tolist(), chi_est=chi.tolist(), fits=fits.tolist(),
                   truth=truth.tolist(), src=SRC.tolist()),
              open(f"{root}/exp3_tomography.json", "w"), default=float)
    print(f"total {time.time() - t:.0f}s")


if __name__ == "__main__":
    main()
