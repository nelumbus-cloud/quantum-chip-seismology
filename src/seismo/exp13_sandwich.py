"""Precision of the locator on correlated syndromes (paper Sec. III D and IV A, Fig. 2a).

The locator's likelihood treats the per-site counts as independent binomials. Real syndromes are
correlated (one data-qubit error flips up to four detectors, one measurement error flips its check
in two consecutive cycles), so the inverse Fisher information H^-1 (the Cramer-Rao bound) need not
describe the locator. The sandwich covariance H^-1 J H^-1, with J the covariance of the per-shot
score, does (paper Eq. 11).

For six fixed impacts on the 3 x 3 chip of distance-7 patches (patch centers, patch edge, gap,
gap crossing, margin), with the onset known:
  1. simulate M circuit-level shots;
  2. pseudo-true strength s*: the strength that best fits all shots together, with position and
     footprint at their true values;
  3. J = covariance of the per-shot scores at theta* (central differences);
  4. H = model Fisher information at theta*; also the observed mean Hessian Ho;
  5. report the Cramer-Rao bound sqrt(tr H^-1), the sandwich precision sqrt(tr H^-1 J H^-1)
     (position block), and the locator's actual RMS error, median error and bias on the same shots.

Run:  .venv/bin/python -m src.seismo.exp13_sandwich   -> results/exp13_sandwich.{txt,json}
      SEISMO_QUICK=1 for a small test run (writes nothing)
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np
from scipy.optimize import minimize_scalar

from .chip import Chip
from .crb import fisher, g_point
from .forward import Impact, profile

QUICK = os.environ.get("SEISMO_QUICK") == "1"
CHIP = Chip(d=7, n=3)
AMP, LAM, T0, TAU = 0.1, 6.0, 6, 1e4        # impact amplitude, footprint length, onset cycle, decay time
LAMS_FIT = (3.0, 6.0, 12.0)
POS = {"patch centre": (7.0, 7.0), "patch centre (middle)": (25.0, 25.0), "patch edge": (25.0, 18.5),
       "gap": (16.0, 25.0), "gap crossing": (16.0, 16.0), "margin": (-3.0, 25.0)}
M = 8 if QUICK else 200                     # shots per position


def site_stats(ev):
    """Post-onset counts K, detector numbers N and mean backgrounds per site for one shot."""
    loc = CHIP.prep()["full"]
    m = (loc.t >= T0) & (ev > 0)
    K = np.bincount(loc.site_of[m], minlength=len(loc.sites)).astype(float)
    N = loc.N[T0]
    bb = np.where(N > 0, loc.Bsum[T0] / np.maximum(N, 1), 1e-5)
    return K, N, bb


def ll(th, K, N, bb):
    """Composite (independent-binomial) log-likelihood of one shot at theta = (x0, y0, s, lam)."""
    sites = CHIP.prep()["full"].sites
    q = np.clip(bb + (1 - 2 * bb) * np.minimum(0.5, g_point(sites, th)), 1e-9, 1 - 1e-9)
    return float((K * np.log(q) + (N - K) * np.log1p(-q)).sum())


def score(th, K, N, bb, h=1e-4):
    """Gradient of ll with respect to theta (central differences)."""
    th = np.asarray(th, float)
    g = np.empty(len(th))
    for i in range(len(th)):
        e = np.zeros(len(th)); e[i] = h * max(1.0, abs(th[i]))
        g[i] = (ll(th + e, K, N, bb) - ll(th - e, K, N, bb)) / (2 * e[i])
    return g


def hess(th, K, N, bb, h=1e-3):
    """Numerical Hessian of the per-shot composite log-likelihood (central differences of the score)."""
    th = np.asarray(th, float)
    Hm = np.empty((len(th), len(th)))
    for i in range(len(th)):
        e = np.zeros(len(th)); e[i] = h * max(1.0, abs(th[i]))
        Hm[:, i] = (score(th + e, K, N, bb) - score(th - e, K, N, bb)) / (2 * e[i])
    return -(Hm + Hm.T) / 2


def shot(args):
    """Simulate one shot at position `name`; keep its site counts and the locator's estimate."""
    name, i = args
    x0, y0 = POS[name]
    seed = 13_000_000 + 1000 * list(POS).index(name) + i
    ev = CHIP.sample(Impact(x0, y0, T0, AMP, LAM, TAU, "power"), seed).astype(float)
    K, N, bb = site_stats(ev)
    f = CHIP.prep()["full"].locate_refined(ev, CHIP.lo, CHIP.hi, LAMS_FIT, "power")
    return dict(name=name, K=K.tolist(), est=[f.x0, f.y0], t0=f.t0)


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    CHIP.prep()
    jobs = [(n, i) for n in POS for i in range(M)]
    with Pool(min(30, os.cpu_count())) as pool:
        res = pool.map(shot, jobs, chunksize=2)
    sites = CHIP.prep()["full"].sites
    _, N, bb = site_stats(np.zeros(len(CHIP.prep()["B"])))
    L = [f"3x3 d={CHIP.d} chip, amp {AMP}, power footprint lam {LAM} (coord units), onset known (t0={T0}); "
         f"{M} circuit-level shots per position; bounds and errors in qubit spacings (RMS radial)",
         f"{'position':>22} {'s*':>6} {'naive CRB':>9} {'sandwich':>8} {'inflation':>9} | {'RMSE':>6} {'median':>6} "
         f"{'bias':>5} {'RMSE/sandw':>10} | {'sandw(Ho)':>8} {'RMSE/(Ho)':>9}"]
    out = []
    for name, (x0, y0) in POS.items():
        rs = [r for r in res if r["name"] == name]
        Ks = np.array([r["K"] for r in rs])
        tot = lambda s: -sum(ll((x0, y0, s, LAM), K, N, bb) for K in Ks)
        s_star = minimize_scalar(tot, bounds=(1e-4, 0.5), method="bounded").x
        th = np.array([x0, y0, s_star, LAM])
        U = np.array([score(th, K, N, bb) for K in Ks])
        J = np.cov(U.T)
        H = fisher(sites, bb, N, th, g_point)            # model Fisher information at theta*
        Ho = np.mean([hess(th, K, N, bb) for K in Ks], 0)  # observed: mean Hessian under the true distribution
        Hi = np.linalg.pinv(H)
        V = Hi @ J @ Hi
        Hoi = np.linalg.pinv(Ho)
        Vo = Hoi @ J @ Hoi
        sand_o = np.sqrt(np.trace(Vo[:2, :2])) / 2
        naive = np.sqrt(np.trace(Hi[:2, :2])) / 2
        sand = np.sqrt(np.trace(V[:2, :2])) / 2
        est = np.array([r["est"] for r in rs])
        e = np.hypot(est[:, 0] - x0, est[:, 1] - y0) / 2
        rmse = float(np.sqrt(np.mean(e ** 2)))
        bias = float(np.hypot(*(est.mean(0) - [x0, y0])) / 2)
        L.append(f"{name:>22} {s_star:>6.3f} {naive:>9.2f} {sand:>8.2f} {sand ** 2 / naive ** 2:>9.2f} | {rmse:>6.2f} "
                 f"{np.median(e):>6.2f} {bias:>5.2f} {rmse / sand:>10.2f} | {sand_o:>8.2f} {rmse / sand_o:>9.2f}")
        out.append(dict(name=name, s_star=s_star, naive=naive, sandwich=sand, rmse=rmse, median=float(np.median(e)),
                        bias=bias, J=J.tolist(), H=H.tolist(), H_obs=Ho.tolist(), sandwich_obs=sand_o))
    L.append("sandw(Ho): sandwich with the observed mean Hessian under the true distribution instead of the model "
             "Fisher information at theta* (robust to misspecification).")
    L.append("inflation = sandwich variance / naive variance (position block); > 1 means the independent-detector "
             "CRB is optimistic. Median radial error of a 2D Gaussian = 0.83 x RMS.")
    txt = "\n".join(L)
    print(txt)
    if not QUICK:
        open(f"{root}/exp13_sandwich.txt", "w").write(txt)
        json.dump(dict(rows=out), open(f"{root}/exp13_sandwich.json", "w"), default=float)


if __name__ == "__main__":
    main()
