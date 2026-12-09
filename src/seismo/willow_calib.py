"""Calibration of the d=29 position regions: coverage on injected events, and a jackknife (paper App. C 5, Fig. 7a).

1. Coverage. Synthetic events with known truth are injected onto REAL quiet shots of the Willow d=29
   repetition code (per-check counts of a burst-free shot), then fitted exactly as the real events
   (willow_uncert: power-law footprint, binomial composite likelihood, quasi-likelihood regions
   Delta(2 logL) <= 2.30 phi / 5.99 phi with phi = Pearson chi2/dof). Injection is in the physics of
   the real events: measurement-type errors on measure qubits. Each cycle, a check's outcome flips
   with probability p_j; its detector compares two consecutive outcomes, so it fires when exactly one
   of them flipped (rate 2p(1-p)), and it is XORed with the background firing of that cycle. The
   cycles are simulated explicitly, with the quiet shot's background firings placed at random, so
   consecutive flips cancel and event and background combine as in the device. Variants of the
   injected physics (the fit model is never changed):
     exact      power-law footprint, uniform response
     chi        per-qubit response chi_j ~ lognormal(0, 0.5)
     aniso      3:1 elliptical power-law footprint, random orientation
     wrap       coherent phase phi_j = phi0 F_j, phi0 ~ U(0.5, 1.5) pi: outcome flip probability
                sin^2(phi_j/2), detector rate 1/2 sin^2(phi_j), dark at phi = pi (phase wrapping)
     all        chi + aniso + wrap (chi scales the phase)
   Strength: the total excess is drawn uniformly over the range of the six real large events
   (1,100-3,200 detection events per shot). Non-wrap variants reach it by scaling p (capped at 0.45)
   over the whole shot; the wrap variant keeps its physical phase and reaches it through the number
   of active cycles K from a random onset (the real events decay within the shot); footprint lambda ~ {1, 1.5, 2, 3}; position uniform over
   the chain's bounding box +-1.
   Reports, per variant: coverage of the nominal 68% and 95% regions, median error, median r68.
2. Jackknife of the six real large events: refit with each single check left out and with each pair
   of adjacent checks left out; reports the largest shift of the fitted center and the fraction of
   leave-outs that move it outside the event's own 68% region.

Run:  .venv/bin/python -m src.seismo.willow_calib    -> results/willow_calib.{txt,json}
      SEISMO_QUICK=1: 30 injections per variant
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np

from .willow_uncert import LAMS, N_ROUND, SCAN, fit, grid, profile

ROOT = os.path.join(os.path.dirname(__file__), "../..")
QUICK = os.environ.get("SEISMO_QUICK") == "1"
N_INJ = 30 if QUICK else 300
VARIANTS = ("exact", "chi", "aniso", "wrap", "all")
LAM_TRUE = (1.0, 1.5, 2.0, 3.0)
EXCESS = (1100, 3200)

_S = {}


def _setup():
    """Load the real events, quiet-shot pool, chain layout and fit grid (cached)."""
    if _S:
        return _S
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    xy = np.array(ev["site_xy"])
    gx, gy = grid(xy)
    npos = len(gx)
    D = np.hypot(xy[None, :, 0] - gx[:, None], xy[None, :, 1] - gy[:, None])
    G = np.concatenate([1 / (1 + (D / l) ** 2) for l in LAMS])
    bad = {}
    for e in ev["events"]:
        bad.setdefault(e["block"], []).append((e["first"] - 5, e["last"] + 6))
    _S.update(ev=ev, xy=xy, gx=gx, gy=gy, npos=npos, G=G, bad=bad)
    return _S


def quiet_shot(rng):
    """A real burst-free shot: (per-check counts, per-check background from +-2000 shots of the same block)."""
    S = _setup()
    blocks = sorted(f[:-4] for f in os.listdir(SCAN) if f[0] in "XZ" and f.endswith(".npz"))
    while True:
        blk = blocks[rng.integers(len(blocks))]
        site = np.load(os.path.join(SCAN, f"{blk}.npz"))["site"].astype(float)
        ok = np.ones(len(site), bool)
        for a, b in S["bad"].get(blk, []):
            ok[max(0, a):max(0, b)] = False
        tot = site.sum(1)
        ok &= tot < np.median(tot) + 4 * tot.std()          # no unlisted burst in the background shot
        idx = np.flatnonzero(ok)
        if len(idx) < 5000:
            continue
        pk = int(idx[rng.integers(len(idx))])
        lo, hi = max(0, pk - 2001), min(len(site), pk + 2001)
        w = np.arange(lo, hi)
        w = w[ok[w] & (w != pk)]
        return site[pk], site[w].mean(0)


def flip_probs(variant, F, chi, b, target, rng):
    """Per-round outcome-flip probability of each check and the number of active rounds K.

    Expected excess detections of check j over K active rounds: K (1 - 2 b_j) 2 p_j (1 - p_j)."""
    gain = (1 - 2 * np.clip(b, 0, 0.5))
    if variant in ("wrap", "all"):
        phi = rng.uniform(0.5, 1.5) * np.pi * F * chi                  # coherent phase per round
        p = np.sin(phi / 2) ** 2                                       # outcome flip probability
        per_round = (gain * 2 * p * (1 - p)).sum()                     # = sum gain * sin^2(phi) / 2
        K = int(np.clip(round(target / max(per_round, 1e-12)), 1, N_ROUND))
        return p, K
    shape = F * chi
    lo, hi = 0.0, 0.45 / shape.max()
    for _ in range(60):                                                # bisection on the scale
        mid = (lo + hi) / 2
        pm = np.minimum(0.45, mid * shape)
        if N_ROUND * (gain * 2 * pm * (1 - pm)).sum() < target:
            lo = mid
        else:
            hi = mid
    return np.minimum(0.45, hi * shape), N_ROUND


def add_flips(c0, p, K, rng):
    """Counts after adding per-round outcome flips (probability p_j, K rounds from a random onset) to a
    quiet shot with per-check counts c0. Background firings are placed at random rounds; each detector
    fires when exactly one of two consecutive outcomes flipped, XORed with its background firing."""
    n = len(c0)
    bg = np.zeros((n, N_ROUND), bool)
    for j in range(n):
        bg[j, rng.choice(N_ROUND, int(min(c0[j], N_ROUND)), replace=False)] = True
    s0 = int(rng.integers(0, N_ROUND - K + 1))
    m = np.zeros((n, N_ROUND + 1), bool)                               # m[:, t+1]: outcome flip in round t
    m[:, s0 + 1:s0 + 1 + K] = rng.random((n, K)) < p[:, None]
    det = m[:, 1:] ^ m[:, :-1]                                         # detector of round t
    return (bg ^ det).sum(1).astype(float)


def inject(args):
    """Inject one synthetic event of a variant into a real quiet shot and fit it."""
    variant, i = args
    S = _setup()
    xy, gx, gy, npos, G = S["xy"], S["gx"], S["gy"], S["npos"], S["G"]
    rng = np.random.default_rng(1_000 * VARIANTS.index(variant) + i)
    c0, bmean = quiet_shot(rng)
    lo, hi = xy.min(0) - 1, xy.max(0) + 1
    x0, y0 = rng.uniform(lo, hi)
    lam = rng.choice(LAM_TRUE)
    dx, dy = xy[:, 0] - x0, xy[:, 1] - y0
    if variant in ("aniso", "all"):
        a = rng.uniform(0, np.pi)
        u, v = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        r = np.hypot(u / np.sqrt(3), v * np.sqrt(3))       # 3:1 axes, same area
    else:
        r = np.hypot(dx, dy)
    F = 1 / (1 + (r / lam) ** 2)
    chi = np.exp(rng.normal(0, 0.5, len(xy))) if variant in ("chi", "all") else np.ones(len(xy))
    target = rng.uniform(*EXCESS)
    b = bmean / N_ROUND
    p, K = flip_probs(variant, F, chi, b, target, rng)
    c = add_flips(c0, p, K, rng)
    ll, k, s = fit(c, b, xy, G)
    xf, yf = gx[k % npos], gy[k % npos]
    bb = np.clip(b, 1e-4, 0.5)
    q = bb + (1 - 2 * bb) * s * G[k]
    phi = max(float((((c - N_ROUND * q) ** 2) / (N_ROUND * q * (1 - q))).sum() / (len(c) - 4)), 1.0)
    prof = profile(c, b, G, npos)
    d2 = 2 * (prof.max() - prof)
    jt = int(np.argmin(np.hypot(gx - x0, gy - y0)))            # grid point nearest the truth
    rr = np.hypot(gx - xf, gy - yf)
    return dict(variant=variant, err=float(np.hypot(xf - x0, yf - y0)), phi=phi,
                in68=bool(d2[jt] <= 2.30 * phi), in95=bool(d2[jt] <= 5.99 * phi),
                r68=float(rr[d2 <= 2.30 * phi].max()), raw68=bool(d2[jt] <= 2.30), t=float(d2[jt] / phi))


def jackknife():
    """Refit the real large events with each check, and each adjacent pair, left out."""
    S = _setup()
    xy, gx, gy, npos, G = S["xy"], S["gx"], S["gy"], S["npos"], S["G"]
    unc = json.load(open(os.path.join(ROOT, "results/willow_uncert.json")))["events"]
    rows = []
    for e in unc:
        c, b = np.array(e["counts"], float), np.array(e["base"], float) / N_ROUND
        drops = [[j] for j in range(len(c))] + [[j, j + 1] for j in range(len(c) - 1)]
        shifts = []
        for dset in drops:
            m = np.ones(len(c), bool); m[dset] = False
            _, k, _ = fit(c[m], b[m], xy[m], G[:, m])
            shifts.append(np.hypot(gx[k % npos] - e["x0"], gy[k % npos] - e["y0"]))
        shifts = np.array(shifts)
        n1 = len(c)
        rows.append(dict(event=e["event"], r68=e["r68"], max1=float(shifts[:n1].max()), max2=float(shifts[n1:].max()),
                         out1=float(np.mean(shifts[:n1] > e["r68"])), out2=float(np.mean(shifts[n1:] > e["r68"])),
                         worst=int(np.argmax(shifts[:n1]))))
    return rows


def main():
    _setup()
    jobs = [(v, i) for v in VARIANTS for i in range(N_INJ)]
    with Pool(min(24, os.cpu_count())) as pool:
        res = pool.map(inject, jobs, chunksize=4)
    L = [f"A. Coverage of quasi-likelihood position regions: {N_INJ} injections per variant onto real quiet "
         f"Willow d=29 shots (measurement-type errors, 2 detection events each; excess {EXCESS[0]}-{EXCESS[1]} "
         f"per shot; lambda {LAM_TRUE}). Fit model unchanged (power-law, uniform response).",
         f"  {'variant':>8} {'cov68':>6} {'cov95':>6} {'raw68':>6} {'med err':>8} {'p90 err':>8} {'med r68':>8} {'med phi':>8}"]
    for v in VARIANTS:
        r = [x for x in res if x["variant"] == v]
        e = np.array([x["err"] for x in r])
        L.append(f"  {v:>8} {np.mean([x['in68'] for x in r]):>6.2f} {np.mean([x['in95'] for x in r]):>6.2f} "
                 f"{np.mean([x['raw68'] for x in r]):>6.2f} {np.median(e):>8.2f} {np.percentile(e, 90):>8.2f} "
                 f"{np.median([x['r68'] for x in r]):>8.2f} {np.median([x['phi'] for x in r]):>8.1f}")
    L.append("  cov68/cov95: fraction of injections whose true position lies in the nominal 68%/95% region; raw68: "
             "the same without the phi inflation. Errors and radii in qubit pitches.")
    # calibrated thresholds: quantiles of Delta(2 logL)/phi at the truth over all variants
    T = np.array([x["t"] for x in res])
    t68, t95 = float(np.quantile(T, 0.68)), float(np.quantile(T, 0.95))
    L.append(f"\n  Calibrated thresholds (all variants pooled): Delta(2 logL)/phi <= {t68:.2f} (68%), <= {t95:.2f} (95%); "
             f"nominal 2.30 / 5.99.")
    for v in VARIANTS:
        tv = np.array([x["t"] for x in res if x["variant"] == v])
        L.append(f"    {v:>8}: coverage with calibrated thresholds 68% -> {np.mean(tv <= t68):.2f}, 95% -> {np.mean(tv <= t95):.2f}")
    S = _setup()
    gx, gy, npos, G = S["gx"], S["gy"], S["npos"], S["G"]
    unc = json.load(open(os.path.join(ROOT, "results/willow_uncert.json")))["events"]
    L.append("  Real large events, calibrated regions (radius of the region around the best fit, qubit pitches):")
    cal = []
    for e in unc:
        c, b = np.array(e["counts"], float), np.array(e["base"], float) / N_ROUND
        prof = profile(c, b, G, npos)
        d2 = 2 * (prof.max() - prof)
        rr = np.hypot(gx - e["x0"], gy - e["y0"])
        r68, r95 = float(rr[d2 <= t68 * e["phi"]].max()), float(rr[d2 <= t95 * e["phi"]].max())
        cal.append(dict(event=e["event"], r68=r68, r95=r95, r68_nominal=e["r68"], r95_nominal=e["r95"]))
        L.append(f"    {e['event']:>12}: r68 {e['r68']:.2f} -> {r68:.2f}, r95 {e['r95']:.2f} -> {r95:.2f}")
    jk = jackknife()
    L.append("\nB. Jackknife of the six real large events (refit with checks left out)")
    L.append(f"  {'event':>12} {'r68':>5} {'max shift (1 out)':>18} {'frac > r68':>10} {'max shift (2 adj)':>18} "
             f"{'frac > r68':>10} {'worst check':>11}")
    for r in jk:
        L.append(f"  {r['event']:>12} {r['r68']:>5.2f} {r['max1']:>18.2f} {r['out1']:>10.2f} {r['max2']:>18.2f} "
                 f"{r['out2']:>10.2f} {r['worst']:>11}")
    txt = "\n".join(L)
    print(txt)
    if not QUICK:
        open(os.path.join(ROOT, "results/willow_calib.txt"), "w").write(txt)
        json.dump(dict(coverage=res, jackknife=jk, t68=t68, t95=t95, calibrated=cal), open(os.path.join(ROOT, "results/willow_calib.json"), "w"))


if __name__ == "__main__":
    main()
