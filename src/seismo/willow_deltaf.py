"""Frequency-shift events on the Willow d=29 chain (paper Sec. IV B, Fig. 3b, App. B 2).

Simulated on the real chain layout and fitted with the unchanged locator.

Physics (Kurilovich et al., PRX 2026): an impact lowers qubit frequencies by
    df(r, t) = df0 / (1 + (|r - r0| / lam)^2) / (1 + t / t_rec)
Measure qubits sit in superposition for T_H = 74 ns between their two Hadamards, so they pick up a
phase theta = 2 pi df T_H and the measured outcome flips with probability sin^2(theta / 2)
(Pauli-twirled coherent error; van der Meer et al. 2026 find coherent and stochastic injections
indistinguishable on hardware). The outcome flip probability peaks at theta = pi, but a detector
compares consecutive outcomes, so its rate sin^2(theta)/2 peaks at theta = pi/2 and vanishes at
theta = pi: events beyond pi/2 have a dark core in the syndromes. Data qubits dephase over the idle part
of the cycle, suppressed by dynamical decoupling by a factor eps (eps = 0: perfect echo, also the
Z-basis case where data phase errors are invisible; eps > 0: X basis with imperfect DD).

Circuit: the d=29 repetition chain with the released qubit coordinates (measure qubit j between data
qubits j and j+1, chain order), background data flips and measurement flips tuned to Willow's
detector rate. Detector index = round * 28 + site, as in the real data.

For each event: true epicenter uniform over the chain's bounding box, onset at round T0, peak phase
theta_max at the epicenter at onset. Inversion: the same binomial power-law footprint fit used on the
real events (willow_uncert.fit), on per-site counts after onset, baseline from null shots.
Also reports the detrended space-like vs time-like covariance excess, to compare with the real
events (space ~ 0, lag-1 time doubles).

Run:  .venv/bin/python -m src.seismo.willow_deltaf    -> results/willow_deltaf.{txt,json}
      Needs data/willow_scan/index.json (written by willow_scan.py) for the chain layout.
      SEISMO_QUICK=1 for a small test run
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np
import stim
from scipy.ndimage import uniform_filter1d

from .willow_uncert import LAMS, fit, grid

ROOT = os.path.join(os.path.dirname(__file__), "../..")
QUICK = os.environ.get("SEISMO_QUICK") == "1"
META = json.load(open(os.path.join(ROOT, "data/willow_scan/index.json")))["meta"]
MQ = np.array(META["meas_qubits"], float)
DQ = np.array(META["data_qubits"], float)
NS = len(MQ)
ROUNDS, T0, WIN = 400, 50, 300           # cycles simulated, onset cycle, fit window after onset
P_DATA, P_MEAS = 0.012, 0.012           # background flips, tuned to Willow's ~0.048 detector rate per cycle
T_REC = 250.0                            # recovery time of the frequency shift (cycles)
THETAS = (0.25, 0.5, 1.0, 1.5, 2.5)     # peak phase in units of pi
LAM_TRUE = (1.5, 3.0)                    # true footprint lengths (chip coordinates)
EPS = (0.0, 0.1)                         # residual data-qubit dephasing after dynamical decoupling
N_EV = 6 if QUICK else 60


def xor(p, q):
    """Probability that exactly one of two independent flips occurs. NOT capped at 1/2: a phase
    near pi flips the outcome almost every cycle, which consecutive-cycle detectors do not see
    (detector rate 2p(1-p) = sin^2(theta)/2 peaks at theta = pi/2 and vanishes at theta = pi)."""
    return float(p * (1 - q) + q * (1 - p))


def circuit(p_meas, p_data):
    """The d=29 chain circuit with extra flips p_meas[t, j] (measure qubits) and p_data[t, i] (data qubits) per cycle."""
    c = stim.Circuit()
    nd = len(DQ)
    d = list(range(nd))
    a = list(range(nd, nd + NS))
    c.append("R", d + a)
    for t in range(ROUNDS):
        for i in d:
            c.append("X_ERROR", [i], xor(P_DATA, p_data[t, i]))
        for j in range(NS):
            c.append("CX", [d[j], a[j]])
        for j in range(NS):
            c.append("CX", [d[j + 1], a[j]])
        for j in range(NS):
            c.append("X_ERROR", [a[j]], xor(P_MEAS, p_meas[t, j]))
        c.append("MR", a)
        for j in range(NS):
            if t == 0:
                c.append("DETECTOR", [stim.target_rec(-NS + j)])
            else:
                c.append("DETECTOR", [stim.target_rec(-NS + j), stim.target_rec(-2 * NS + j)])
    return c


def event_probs(x0, y0, theta_max, lam, eps):
    """Per-cycle flip probabilities of measure and data qubits for one frequency-shift event."""
    t = np.arange(ROUNDS) - T0
    tt = np.where(t >= 0, 1 / (1 + np.maximum(t, 0) / T_REC), 0.0)
    gm = 1 / (1 + (np.hypot(MQ[:, 0] - x0, MQ[:, 1] - y0) / lam) ** 2)
    gd = 1 / (1 + (np.hypot(DQ[:, 0] - x0, DQ[:, 1] - y0) / lam) ** 2)
    th_m = np.pi * theta_max * tt[:, None] * gm[None]
    p_m = np.sin(th_m / 2) ** 2
    # data idle ~ 944 - 74 ns per cycle, 12.8x the Hadamard window, suppressed by DD factor eps
    th_d = np.pi * theta_max * tt[:, None] * gd[None] * 12.8 * eps
    p_d = np.sin(th_d / 2) ** 2 if eps > 0 else np.zeros_like(th_d)
    return p_m, p_d


def sample(p_m, p_d, seed):
    """One simulated shot as detection events, cycles x checks."""
    s = circuit(p_m, p_d).compile_detector_sampler(seed=seed).sample(1)[0]
    return s.reshape(ROUNDS, NS)


def covs(B):
    """Detrended same-cycle neighbor covariance (space-like) and lag-1 self-covariance (time-like)."""
    B = B.astype(float)
    r = B - uniform_filter1d(B, 31, axis=0, mode="nearest")
    n = len(B)
    return (r[:, :-1] * r[:, 1:]).sum() / n, (r[:-1] * r[1:]).sum() / n


_null = {}


def null_base():
    """Background rate per check and baseline covariances, from 200 burst-free simulated shots."""
    if "b" not in _null:
        z = np.zeros((ROUNDS, NS)), np.zeros((ROUNDS, len(DQ)))
        s = circuit(*z).compile_detector_sampler(seed=1).sample(200).reshape(200, ROUNDS, NS)[:, 1:]
        _null["b"] = s.mean((0, 1))
        _null["cov"] = np.mean([covs(x) for x in s[:20]], 0)
    return _null["b"], _null["cov"]


_G = {}


def geom():
    """Fit grid positions and the footprint at every site for each footprint length (cached)."""
    if not _G:
        gx, gy = grid(MQ)
        D = np.hypot(MQ[None, :, 0] - gx[:, None], MQ[None, :, 1] - gy[:, None])
        _G.update(gx=gx, gy=gy, G=np.concatenate([1 / (1 + (D / l) ** 2) for l in LAMS]))
    return _G


def job(args):
    """Simulate one event with peak phase th, footprint lam and dephasing eps, and fit it."""
    th, lam, eps, i = args
    rng = np.random.default_rng(hash(args) % 2**31)
    lo, hi = MQ.min(0), MQ.max(0)
    x0, y0 = rng.uniform(lo, hi)
    B = sample(*event_probs(x0, y0, th, lam, eps), seed=int(rng.integers(2**31)))
    b, cov0 = null_base()
    W = B[T0:T0 + WIN]
    c = W.sum(0).astype(float)
    import src.seismo.willow_uncert as wu
    wu.N_ROUND = WIN
    g = geom()
    _, k, s = fit(c, b, MQ, g["G"])
    npos = len(g["gx"])
    ex, ey = g["gx"][k % npos], g["gy"][k % npos]
    sp, tl = covs(W)
    return dict(theta=th, lam=lam, eps=eps, true=[x0, y0], est=[ex, ey], lam_fit=LAMS[k // npos],
                err=float(np.hypot(ex - x0, ey - y0)), rate_ratio=float(c.sum() / WIN / b.sum()),
                d_space=float(sp - cov0[0]), d_time=float(tl - cov0[1]),
                inside=bool(lo[0] + 1 <= x0 <= hi[0] - 1 and lo[1] + 1 <= y0 <= hi[1] - 1))


def main():
    b, cov0 = null_base()
    jobs = [(th, l, e, i) for th in THETAS for l in LAM_TRUE for e in EPS for i in range(N_EV)]
    with Pool(min(30, os.cpu_count())) as pool:
        res = pool.map(job, jobs, chunksize=1)
    L = [f"Willow d=29 chain, frequency-shift bursts (measure-qubit dephasing, wraps at theta = pi); "
         f"null detector rate {b.mean():.4f}/round; t_rec {T_REC:.0f} rounds; fit window {WIN} rounds; "
         f"{N_EV} events per cell; errors in grid units (qubit pitch)",
         f"{'theta/pi':>8} {'lam':>4} {'eps':>4} | {'rate x':>6} {'med err':>7} {'p90':>5} {'med err in':>10} "
         f"{'lam_fit':>7} | {'d space':>7} {'d time':>7}"]
    for th in THETAS:
        for l in LAM_TRUE:
            for e in EPS:
                r = [x for x in res if (x["theta"], x["lam"], x["eps"]) == (th, l, e)]
                err = np.array([x["err"] for x in r])
                ein = np.array([x["err"] for x in r if x["inside"]] or [np.nan])
                L.append(f"{th:>8} {l:>4} {e:>4} | {np.median([x['rate_ratio'] for x in r]):>6.2f} {np.median(err):>7.2f} "
                         f"{np.percentile(err, 90):>5.2f} {np.nanmedian(ein):>10.2f} {np.median([x['lam_fit'] for x in r]):>7.1f} | "
                         f"{np.median([x['d_space'] for x in r]):>+7.3f} {np.median([x['d_time'] for x in r]):>+7.3f}")
    L.append(f"null detrended covariance per round: space {cov0[0]:+.3f}, time lag-1 {cov0[1]:+.3f} "
             f"(real Willow baseline: space +0.26, time +0.23; real events: space excess ~0, time excess +0.2-0.4)")
    txt = "\n".join(L)
    print(txt)
    if not QUICK:
        open(os.path.join(ROOT, "results/willow_deltaf.txt"), "w").write(txt)
        json.dump(dict(res=res), open(os.path.join(ROOT, "results/willow_deltaf.json"), "w"), default=float)


if __name__ == "__main__":
    main()
