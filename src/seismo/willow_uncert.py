"""Position regions of the large Willow d=29 events, and the basis comparison (paper Sec. IV E, App. C 5).

For each large event (z_total >= Z_BIG) in results/willow_events.json:
  * refit the power-law footprint on a fine vectorized grid (x0, y0 step 0.25; lam grid; s grid);
  * position region from the profile likelihood over (x0, y0), inflated by the Pearson overdispersion
    phi = chi2/dof of the fit (quasi-likelihood): 68% / 95% regions are Delta(2 logL) <= 2.30 phi /
    5.99 phi; reported as the largest distance of the region from the best fit. (A parametric
    bootstrap would understate the spread about 5x: phi ~ 30 on real events.)
  * geometry-bias control: uniform synthetic events on the exact chain coordinates (footprint and
    strength drawn like the real large events), fitted the same way; reports the density of fitted
    centers near each real event's position relative to uniform, so a repeated position can be
    compared with what the folded chain's geometry alone produces.

Basis comparison: per-basis baseline detector rate, number of events above each z threshold, and a
Poisson test for equal event rates (equal exposure: 100 blocks per basis).

`fit`, `grid` and `profile` are the locator used for the d=29 chain; willow_calib.py and
willow_deltaf.py reuse them.

Run:  .venv/bin/python -m src.seismo.willow_uncert    -> results/willow_uncert.{txt,json}
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.stats import binomtest

ROOT = os.path.join(os.path.dirname(__file__), "../..")
SCAN = os.path.join(ROOT, "data/willow_scan")
N_ROUND, Z_BIG, N_SIM = 1002, 17.0, 1000
LAMS = np.array([0.5, 0.7, 1.0, 1.5, 2.0, 3.0, 4.5, 6.0, 9.0, 12.0, 24.0])
SGRID = np.geomspace(0.002, 0.5, 50)


def grid(xy):
    """Fit grid: positions every 0.25 over the chain's bounding box +-3."""
    lo, hi = xy.min(0) - 3, xy.max(0) + 3
    X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1e-9, 0.25), np.arange(lo[1], hi[1] + 1e-9, 0.25), indexing="ij")
    return X.ravel(), Y.ravel()


def fit(c, b, xy, G):
    """Max over (x0, y0, lam, s) of the binomial log-likelihood; G = footprints [n_pos*n_lam, n_site]."""
    b = np.clip(b, 1e-4, 0.5)
    best = (-np.inf, None, None)
    for s in SGRID:                                  # loop over s, vectorized over geometry
        q = np.clip(b + (1 - 2 * b) * s * G, 1e-9, 1 - 1e-9)
        ll = (c * np.log(q) + (N_ROUND - c) * np.log(1 - q)).sum(1)
        k = int(np.argmax(ll))
        if ll[k] > best[0]:
            best = (ll[k], k, s)
    return best


def profile(c, b, G, npos):
    """Profile 2*logL per position: max over lam and s."""
    b = np.clip(b, 1e-4, 0.5)
    best = np.full(len(G), -np.inf)
    for s in SGRID:
        q = np.clip(b + (1 - 2 * b) * s * G, 1e-9, 1 - 1e-9)
        best = np.maximum(best, (c * np.log(q) + (N_ROUND - c) * np.log(1 - q)).sum(1))
    return best.reshape(-1, npos).max(0)


def main():
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    xy = np.array(ev["site_xy"])
    gx, gy = grid(xy)
    npos = len(gx)
    D = np.hypot(xy[None, :, 0] - gx[:, None], xy[None, :, 1] - gy[:, None])          # [npos, site]
    G = np.concatenate([1 / (1 + (D / l) ** 2) for l in LAMS])                          # [nlam*npos, site]
    big = sorted([e for e in ev["events"] if e["z_total"] >= Z_BIG], key=lambda e: -e["z_total"])
    rng = np.random.default_rng(0)
    out, L = [], [f"large events (z_total >= {Z_BIG}): {len(big)}; quasi-likelihood regions; "
                  f"coordinates in device grid units (qubit pitch)",
                  f"{'event':>14} {'x0':>5} {'y0':>5} {'lam':>5} {'s':>6} {'r68':>5} {'r95':>5} {'':>14} "
                  f"{'chi2/dof':>8}"]
    for e in big:
        d = np.load(os.path.join(SCAN, f"{e['block']}.npz"))
        site = d["site"].astype(float)
        pk = e["shot"]
        lo_, hi_ = max(0, pk - 2001), min(len(site), pk + 2001)
        quiet = np.setdiff1d(np.arange(lo_, hi_), np.arange(e["first"] - 5, e["last"] + 6))
        bmean = site[quiet].mean(0)
        c = site[pk]
        ll, k, s = fit(c, bmean / N_ROUND, xy, G)
        x0, y0, lam = gx[k % npos], gy[k % npos], LAMS[k // npos]
        b = np.clip(bmean / N_ROUND, 1e-4, 0.5)
        q = b + (1 - 2 * b) * s * G[k]
        chi2 = float((((c - N_ROUND * q) ** 2) / (N_ROUND * q * (1 - q))).sum() / (len(c) - 4))
        # quasi-likelihood: profile 2*logL over (x0, y0) (max over lam, s), region Delta <= q * phi,
        # phi = Pearson chi2/dof overdispersion (the binomial model is badly overdispersed on real data)
        prof = profile(c, bmean / N_ROUND, G, npos)
        phi = max(chi2, 1.0)
        d2 = 2 * (prof.max() - prof)
        r = np.hypot(gx - x0, gy - y0)
        bs = np.c_[gx, gy, d2]
        name = f"{e['block']}:{pk}"
        L.append(f"{name:>14} {x0:>5.2f} {y0:>5.2f} {lam:>5.1f} {s:>6.3f} {r[d2 <= 2.30 * phi].max():>5.2f} "
                 f"{r[d2 <= 5.99 * phi].max():>5.2f} {'':>14} "
                 f"{chi2:>8.2f}")
        out.append(dict(event=name, x0=x0, y0=y0, lam=float(lam), s=float(s), r68=float(r[d2 <= 2.30 * phi].max()),
                        r95=float(r[d2 <= 5.99 * phi].max()), phi=phi, chi2_dof=chi2, counts=c.tolist(),
                        base=bmean.tolist()))
        print(L[-1], flush=True)
    # geometry-bias control
    lo, hi = xy.min(0) - 1, xy.max(0) + 1
    base = np.median([o["base"] for o in out], 0) / N_ROUND
    sims = []
    for i in range(N_SIM):
        x, y = rng.uniform(lo, hi)
        lam = rng.choice([1.5, 3.0])
        s_ = rng.uniform(0.02, 0.08)
        g = 1 / (1 + (np.hypot(xy[:, 0] - x, xy[:, 1] - y) / lam) ** 2)
        cnt = rng.binomial(N_ROUND, base + (1 - 2 * base) * s_ * g)
        _, k, _ = fit(cnt, base, xy, G)
        sims.append((x, y, gx[k % npos], gy[k % npos]))
    sims = np.array(sims)
    err = np.hypot(sims[:, 0] - sims[:, 2], sims[:, 1] - sims[:, 3])
    area = np.prod(hi - lo)
    L.append(f"\ngeometry control: {N_SIM} uniform synthetic events on the chain coordinates; median fit error "
             f"{np.median(err):.2f}, p90 {np.percentile(err, 90):.2f} grid units")
    for o in out:
        n_true = np.mean(np.hypot(sims[:, 0] - o["x0"], sims[:, 1] - o["y0"]) <= 1.0)
        n_fit = np.mean(np.hypot(sims[:, 2] - o["x0"], sims[:, 3] - o["y0"]) <= 1.0)
        L.append(f"  {o['event']:>14}: fitted-centre density within 1 unit / true density = {n_fit / max(n_true, 1e-9):.2f} "
                 f"(fraction of fitted centres there {n_fit:.3f}; uniform expectation {np.pi / area:.3f})")
    L.append("")
    # basis comparison
    for thr in (8.0, Z_BIG):
        nx = sum(e["z_total"] >= thr and e["block"][0] == "X" for e in ev["events"])
        nz = sum(e["z_total"] >= thr and e["block"][0] == "Z" for e in ev["events"])
        p = binomtest(nx, nx + nz).pvalue if nx + nz else 1.0
        L.append(f"basis split, z_total >= {thr:>4}: X {nx}, Z {nz} (equal exposure; two-sided p = {p:.2f})")
    for basis in "XZ":
        rates = []
        for i in range(100):
            f = os.path.join(SCAN, f"{basis}_{i:02d}.npz")
            rates.append(np.load(f)["site"].mean(0) / N_ROUND)
        rates = np.array(rates)
        L.append(f"basis {basis}: mean detector rate {rates.mean():.4f} (block-to-block sd {rates.mean(1).std():.4f}); "
                 f"hottest site {int(rates.mean(0).argmax())} at {rates.mean(0).max():.4f}")
    txt = "\n".join(L)
    print("\n".join(L[-4:]))
    open(os.path.join(ROOT, "results/willow_uncert.txt"), "w").write(txt)
    json.dump(dict(events=out, site_xy=xy.tolist(), sims=sims.tolist()), open(os.path.join(ROOT, "results/willow_uncert.json"), "w"),
              default=float)


if __name__ == "__main__":
    main()
