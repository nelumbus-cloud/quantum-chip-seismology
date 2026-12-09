"""Find and characterize correlated events in the Willow d=29 repetition code (paper Sec. IV E, App. C).

Input: data/willow_scan/<basis>_<nn>.npz from willow_scan.py (per-shot per-site counts, per-shot time-bin
counts, raw detection events of outlier shots) and, if present, data/willow_scan/logical.npz
(`willow_scan logical`).

1. Per-shot total firings, detrended per block with a rolling median; robust z-score (MAD).
   Same for the largest within-shot time bin (catches events shorter than a shot).
2. Candidate shots: total z > Z_THR, or largest time bin z > ZB_THR (that statistic is heavy-tailed),
   or a logical failure (actual observable flip != released MWPM prediction; at distance 29 these are
   essentially only produced by large correlated events). Grouped into events (gap <= GAP shots).
3. Per event: duration, excess firings, spatial profile = per-site excess over the local baseline;
   indicators: fraction of excess on the hottest site (single-qubit fault), fraction of sites
   elevated (chain-wide event).
4. Localization on the chip's 2D layout: binomial maximum likelihood of a power-law footprint
   q_j = b_j + (1 - 2 b_j) s / (1 + (|r_j - r0| / lam)^2) over measure-qubit positions r_j, grid over
   (x0, y0, lam) with s profiled; compared with a single-site model (lam -> 0).
5. Onset cycle within the peak shot from its raw detection events (best single change point).

Run:  .venv/bin/python -m src.seismo.willow_events    -> results/willow_events.{txt,json}
"""
from __future__ import annotations

import glob
import json
import os

import numpy as np
from scipy.ndimage import median_filter
from scipy.optimize import minimize_scalar

ROOT = os.path.join(os.path.dirname(__file__), "../..")
SCAN = os.path.join(ROOT, "data/willow_scan")
N_DET, N_SITE, N_ROUND = 28056, 28, 1002
CYCLES_PER_SHOT = 1000
Z_THR, ZB_THR, GAP, WIN = 8.0, 25.0, 50, 2001


def robust_z(x):
    """Robust z-score after removing a rolling median (scale: 1.4826 x median absolute deviation)."""
    base = median_filter(x.astype(float), size=WIN, mode="nearest")
    r = x - base
    mad = np.median(np.abs(r - np.median(r))) * 1.4826
    return r / max(mad, 1e-9), base


def site_coords():
    """Chip coordinates of the 28 measure qubits, in chain order."""
    meta = json.load(open(os.path.join(SCAN, "index.json")))["meta"]
    return np.array(meta["meas_qubits"], float)


def fit_footprint(counts, base, xy, n=N_ROUND):
    """Binomial MLE of a power-law footprint; returns best (x0, y0, lam, s, llr) and single-site llr."""
    b = np.clip(base / n, 1e-4, 0.5)
    c = counts.astype(float)

    def ll_of(g):
        def nll(s):
            q = np.clip(b + (1 - 2 * b) * s * g, 1e-9, 1 - 1e-9)
            return -(c * np.log(q) + (n - c) * np.log(1 - q)).sum()
        r = minimize_scalar(nll, bounds=(0, 0.5), method="bounded")
        return -r.fun, r.x

    ll0 = (c * np.log(b) + (n - c) * np.log(1 - b)).sum()
    lo, hi = xy.min(0) - 3, xy.max(0) + 3
    best = (-np.inf,)
    for lam in (0.7, 1.5, 3.0, 6.0, 12.0, 24.0):
        for x0 in np.arange(lo[0], hi[0] + 1e-9, 0.5):
            for y0 in np.arange(lo[1], hi[1] + 1e-9, 0.5):
                g = 1 / (1 + (np.hypot(xy[:, 0] - x0, xy[:, 1] - y0) / lam) ** 2)
                ll, s = ll_of(g)
                if ll > best[0]:
                    best = (ll, x0, y0, lam, s)
    single = max(ll_of(np.eye(N_SITE)[j])[0] for j in range(N_SITE))
    return dict(x0=best[1], y0=best[2], lam=best[3], s=best[4], llr=2 * (best[0] - ll0),
                llr_single=2 * (single - ll0), llr_uniform=2 * (ll_of(np.ones(N_SITE))[0] - ll0))


def onset(raw_row):
    """Onset cycle within a shot: the best single change point of the per-cycle firing count."""
    bits = np.unpackbits(raw_row, bitorder="little")[:N_DET].reshape(N_ROUND, N_SITE).sum(1).astype(float)
    cs = np.cumsum(bits)
    best, tb = -np.inf, None
    for t in range(20, N_ROUND - 20):           # Poisson change point in the per-round firing rate
        a, b_ = cs[t - 1], cs[-1] - cs[t - 1]
        m1, m2 = a / t, b_ / (N_ROUND - t)
        ll = (a * np.log(max(m1, 1e-9)) - a) + (b_ * np.log(max(m2, 1e-9)) - b_)
        if ll > best:
            best, tb = ll, t
    return int(tb), float(cs[tb - 1] / tb), float((cs[-1] - cs[tb - 1]) / (N_ROUND - tb)), bits


def main():
    xy = site_coords()
    files = sorted(glob.glob(os.path.join(SCAN, "[XZ]_[0-9][0-9].npz")))
    events, n_shots, null_max = [], 0, []
    lf = os.path.join(SCAN, "logical.npz")
    logical = dict(np.load(lf)) if os.path.exists(lf) else {}
    for f in files:
        key = os.path.basename(f)[:-4]
        d = np.load(f)
        site, tbin, raw, raw_idx = d["site"], d["tbin"], d["raw"], d["raw_idx"]
        tot = site.sum(1)
        z_tot, base_tot = robust_z(tot)
        z_bin, _ = robust_z(tbin.max(1))
        n_shots += len(tot)
        z = np.maximum(z_tot, z_bin * Z_THR / ZB_THR)
        null_max.append(float(np.median(z)))
        fail = logical.get(key, np.zeros(len(tot), bool))[:len(tot)]
        cand = np.flatnonzero((z > Z_THR) | fail)
        groups = []
        for i in cand:
            if groups and i - groups[-1][-1] <= GAP:
                groups[-1].append(i)
            else:
                groups.append([i])
        for g in groups:
            pk = g[int(np.argmax(z[g]))]
            lo_, hi_ = max(0, pk - WIN), min(len(tot), pk + WIN)
            quiet = np.setdiff1d(np.arange(lo_, hi_), np.arange(g[0] - 5, g[-1] + 6))
            bsite = site[quiet].mean(0)
            exc = site[pk] - bsite
            sd = np.sqrt(np.maximum(bsite, 1))
            ev = dict(block=key, shot=int(pk), logical_fail=int(fail[g].sum()), first=int(g[0]), last=int(g[-1]), n_flagged=len(g),
                      z_total=float(z_tot[pk]), z_bin=float(z_bin[pk]), excess=float(exc.sum()),
                      hot_frac=float(exc.max() / max(exc[exc > 0].sum(), 1)),
                      frac_sites_elevated=float(np.mean(exc > 3 * sd)),
                      profile=exc.round(1).tolist())
            ev.update(fit_footprint(site[pk], bsite, xy))
            if pk in raw_idx:
                t0, r1, r2, _ = onset(raw[list(raw_idx).index(pk)])
                ev.update(onset_round=t0, rate_before=r1, rate_after=r2)
            events.append(ev)
    cycles = n_shots * CYCLES_PER_SHOT
    L = [f"blocks {len(files)}, shots {n_shots:,}, cycles {cycles:.2e}; events with z > {Z_THR}: {len(events)} "
         f"(expected at ~1 per 3e9 cycles: {cycles / 3e9:.1f}); blocks with logical data {len(logical)}, "
         f"logical failures {sum(int(v.sum()) for v in logical.values())}",
         f"{'block':>6} {'shot':>6} {'LF':>3} {'dur':>4} {'z_tot':>6} {'z_bin':>6} {'excess':>7} {'hot%':>5} {'elev%':>6} "
         f"{'x0':>5} {'y0':>5} {'lam':>5} {'LLR fp':>7} {'LLR 1q':>7} {'LLR uni':>7} {'onset':>6} {'rate b->a':>12}"]
    for e in sorted(events, key=lambda e: -e["z_total"]):
        L.append(f"{e['block']:>6} {e['shot']:>6} {e['logical_fail']:>3} {e['last'] - e['first'] + 1:>4} {e['z_total']:>6.1f} {e['z_bin']:>6.1f} "
                 f"{e['excess']:>7.0f} {100 * e['hot_frac']:>5.0f} {100 * e['frac_sites_elevated']:>6.0f} "
                 f"{e['x0']:>5.1f} {e['y0']:>5.1f} {e['lam']:>5.1f} {e['llr']:>7.0f} {e['llr_single']:>7.0f} "
                 f"{e['llr_uniform']:>7.0f} {e.get('onset_round', -1):>6} "
                 f"{e.get('rate_before', np.nan):>5.1f}->{e.get('rate_after', np.nan):<5.1f}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_events.txt"), "w").write(txt)
    json.dump(dict(events=events, n_shots=n_shots, site_xy=xy.tolist()),
              open(os.path.join(ROOT, "results/willow_events.json"), "w"), default=float)


if __name__ == "__main__":
    main()
