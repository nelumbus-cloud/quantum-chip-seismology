"""Fisher information and the Cramer-Rao bound on the impact position (paper Sec. III D, Eqs. 9-10).

Uses the same per-site binomial model as the locator: site j has K_j detection events among its
N_j post-onset detectors, with

    K_j ~ Binomial(N_j, q_j),   q_j = b_j + (1 - 2 b_j) * min(0.5, s * F(|r_j - r0|; lam))

and parameters theta = (x0, y0, s, lam). The Fisher information is

    I = sum_j N_j * grad q_j grad q_j^T / (q_j (1 - q_j))

with gradients by central differences. Inverting the full matrix accounts for the unknown strength
and footprint (they are nuisance parameters), and the position block of the inverse gives the bound.
"""
from __future__ import annotations

import numpy as np

from .forward import base_circuit, detector_coords, profile


def site_background(d: int, p0: float, rounds: int = 20, shots: int = 20000, seed: int = 0):
    """Site coordinates and each site's mean background firing probability (bulk cycles only)."""
    c = base_circuit(d, rounds, p0)
    dc = detector_coords(c)
    b = c.compile_detector_sampler(seed=seed).sample(shots).mean(axis=0)
    inner = (dc[:, 2] >= 1) & (dc[:, 2] <= rounds - 1)
    sites, inv = np.unique(dc[inner, :2], axis=0, return_inverse=True)
    inv = inv.ravel()
    bs = np.bincount(inv, weights=b[inner]) / np.bincount(inv)
    return sites, np.clip(bs, 1e-6, 0.5)


def tile(sites, b, offsets):
    """Copy one patch's sites and backgrounds to every patch offset of an array."""
    S = np.concatenate([sites + np.asarray(o)[None, :] for o in offsets])
    return S, np.tile(b, len(offsets))


def g_point(sites, th, shape="power"):
    """Event flip probability s * F at each site for theta = (x0, y0, s, lam)."""
    x0, y0, s, lam = th
    return s * profile(np.hypot(sites[:, 0] - x0, sites[:, 1] - y0), lam, shape)


def fisher(sites, b, n_post, th, gfun, rel_step=1e-4):
    """Fisher information matrix at theta, for n_post post-onset detectors per site."""
    th = np.asarray(th, float)

    def q(t):
        return b + (1 - 2 * b) * np.minimum(0.5, gfun(sites, t))

    q0 = q(th)
    J = np.empty((len(q0), len(th)))
    for i in range(len(th)):
        h = rel_step * max(1.0, abs(th[i]))
        tp, tm = th.copy(), th.copy()
        tp[i] += h
        tm[i] -= h
        J[:, i] = (q(tp) - q(tm)) / (2 * h)
    w = n_post / (q0 * (1 - q0))
    return (J * w[:, None]).T @ J


def crb(F, idx):
    """Block idx of the inverse Fisher information (the other parameters treated as unknown)."""
    C = np.linalg.pinv(F)
    return C[np.ix_(idx, idx)]


def pos_rms_crb(sites, b, n_post, th, gfun=g_point):
    """Cramer-Rao bound on the RMS position error, sqrt(tr C_r0), in chip coordinates."""
    return float(np.sqrt(np.trace(crb(fisher(sites, b, n_post, th, gfun), [0, 1]))))
