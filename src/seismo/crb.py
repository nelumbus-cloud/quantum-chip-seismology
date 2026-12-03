"""Fisher information / Cramer-Rao bounds for impact parameters carried by QEC syndromes.

Step-burst, site-aggregated observation model (the same model the StepLocator inverts):
for stabilizer site j with N_j post-onset detectors and background b_j,

    K_j ~ Binomial(N_j, q_j),   q_j(theta) = b_j + (1 - 2 b_j) * min(0.5, s * G_j(theta))

Point source: theta = (x0, y0, s, lam),       G_j = F(|r_j - r0|; lam)
Line source:  theta = (xc, yc, phi, L, s, lam), G_j = mean over the segment of F(dist)   (muon track)

Fisher information I = sum_j N_j grad q_j grad q_j^T / (q_j (1 - q_j)); nuisance parameters
(s, lam, ...) are profiled out by inverting the full matrix. Gradients by central differences.
"""
from __future__ import annotations

import numpy as np

from .forward import base_circuit, detector_coords, profile


def site_background(d: int, p0: float, rounds: int = 20, shots: int = 20000, seed: int = 0):
    """Per-site stabilizer coordinates and mean background firing rate (interior rounds)."""
    c = base_circuit(d, rounds, p0)
    dc = detector_coords(c)
    b = c.compile_detector_sampler(seed=seed).sample(shots).mean(axis=0)
    inner = (dc[:, 2] >= 1) & (dc[:, 2] <= rounds - 1)
    sites, inv = np.unique(dc[inner, :2], axis=0, return_inverse=True)
    inv = inv.ravel()
    bs = np.bincount(inv, weights=b[inner]) / np.bincount(inv)
    return sites, np.clip(bs, 1e-6, 0.5)


def tile(sites, b, offsets):
    S = np.concatenate([sites + np.asarray(o)[None, :] for o in offsets])
    return S, np.tile(b, len(offsets))


def g_point(sites, th, shape="power"):
    x0, y0, s, lam = th
    return s * profile(np.hypot(sites[:, 0] - x0, sites[:, 1] - y0), lam, shape)


def g_line(sites, th, shape="power", n=33):
    xc, yc, phi, L, s, lam = th
    u = np.linspace(-0.5, 0.5, n) * L
    px, py = xc + u * np.cos(phi), yc + u * np.sin(phi)
    r = np.hypot(sites[:, 0, None] - px[None, :], sites[:, 1, None] - py[None, :])
    return s * profile(r, lam, shape).mean(axis=1)


def fisher(sites, b, n_post, th, gfun, rel_step=1e-4):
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
    """Cramer-Rao covariance block for parameter indices idx (nuisances profiled out)."""
    C = np.linalg.pinv(F)
    return C[np.ix_(idx, idx)]


def pos_rms_crb(sites, b, n_post, th, gfun=g_point):
    """Lower bound on RMS radial position error (coordinate units)."""
    return float(np.sqrt(np.trace(crb(fisher(sites, b, n_post, th, gfun), [0, 1]))))
