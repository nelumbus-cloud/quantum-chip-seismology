"""Inverse model: locate a particle impact from surface-code detection events only.

Each detector k at space-time point (x_k, y_k, t_k) fires with probability

    q_k = b_k + (1 - 2 b_k) * s * w_k * g_k(theta),
    g_k = F(|r_k - r0|; lam) * exp(-(t_k - t0) / tau) * [t_k >= t0]

b_k: background rate (calibration shots); w_k: susceptibility weight (1 unless a map is known);
s: burst strength (fitted). We maximise the Bernoulli log-likelihood over (x0, y0, t0, s) on a grid
(vectorised over all spatial grid points), with s fitted per grid point by Newton iterations.
`gain` = log-likelihood ratio against the no-impact hypothesis; it is the detection statistic.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .forward import profile


@dataclass
class Fit:
    x0: float
    y0: float
    t0: int
    s: float
    lam: float
    gain: float


def _fit_s(ev, b, G, iters=12):
    """Per-row MLE of s in q = b + (1-2b) s G for rows of G (n_grid x n_det). Returns (s, loglik)."""
    a = (1 - 2 * b)[None, :] * G                      # dq/ds
    s = np.full(G.shape[0], 0.05)
    for _ in range(iters):
        q = np.clip(b[None, :] + s[:, None] * a, 1e-9, 1 - 1e-9)
        r = ev[None, :] / q - (1 - ev[None, :]) / (1 - q)        # dLL/dq
        g1 = np.sum(r * a, axis=1)
        h = -np.sum((ev[None, :] / q**2 + (1 - ev[None, :]) / (1 - q) ** 2) * a * a, axis=1)
        s = np.clip(s - g1 / np.minimum(h, -1e-12), 0.0, 0.5)
    q = np.clip(b[None, :] + s[:, None] * a, 1e-9, 1 - 1e-9)
    ll = np.sum(ev[None, :] * np.log(q) + (1 - ev[None, :]) * np.log1p(-q), axis=1)
    return s, ll


def locate(events, dcoords, b, tau, xs, ys, ts, lams=(3.0,), shape="exp", w=None) -> Fit:
    x, y, t = dcoords[:, 0], dcoords[:, 1], dcoords[:, 2]
    w = np.ones_like(b) if w is None else w
    q0 = np.clip(b, 1e-9, 1 - 1e-9)
    base = float(np.sum(events * np.log(q0) + (1 - events) * np.log1p(-q0)))
    X, Y = np.meshgrid(xs, ys, indexing="ij")
    X, Y = X.ravel(), Y.ravel()
    R = np.hypot(X[:, None] - x[None, :], Y[:, None] - y[None, :])
    best = Fit(np.nan, np.nan, -1, 0.0, np.nan, 0.0)
    for lam in lams:
        S = profile(R, lam, shape) * w[None, :]
        for t0 in ts:
            dt = t - t0
            gt = np.where(dt >= 0, np.exp(-np.clip(dt, 0, None) / tau), 0.0)
            s, ll = _fit_s(events, b, S * gt[None, :])
            i = int(np.argmax(ll))
            if ll[i] - base > best.gain:
                best = Fit(float(X[i]), float(Y[i]), int(t0), float(s[i]), float(lam), float(ll[i] - base))
    return best


def _fit_s_binom(K, N, b, G, iters=15):
    """Aggregated version of _fit_s: per site, K events out of N detectors with common rate."""
    a = (1 - 2 * b)[None, :] * G
    s = np.full(G.shape[0], 0.05)
    for _ in range(iters):
        q = np.clip(b[None, :] + s[:, None] * a, 1e-9, 1 - 1e-9)
        r = K[None, :] / q - (N - K)[None, :] / (1 - q)
        g1 = np.sum(r * a, axis=1)
        h = -np.sum((K[None, :] / q**2 + (N - K)[None, :] / (1 - q) ** 2) * a * a, axis=1)
        s = np.clip(s - g1 / np.minimum(h, -1e-12), 0.0, 0.5)
    q = np.clip(b[None, :] + s[:, None] * a, 1e-9, 1 - 1e-9)
    return s, np.sum(K[None, :] * np.log(q) + (N - K)[None, :] * np.log1p(-q), axis=1)


class StepLocator:
    """Fast exact-up-to-b-averaging locator for step-like bursts (tau >> window).

    With g_k = F(r_k) [t_k >= t0], the likelihood depends on the events only through, per stabilizer
    site j, the count K_j(t0) of events among its N_j(t0) detectors with t >= t0 (binomial with the
    site's mean background b_j).  Pre-onset detectors contribute a t0-dependent constant handled
    exactly.  Cost per (t0, grid) is O(sites) instead of O(detectors).
    """

    def __init__(self, dcoords, b, n_rounds):
        xy = dcoords[:, :2]
        self.sites, self.site_of = np.unique(xy, axis=0, return_inverse=True)
        self.site_of = self.site_of.ravel()
        self.t = dcoords[:, 2].astype(int)
        self.b = b
        self.n_rounds = n_rounds
        ns = len(self.sites)
        self.N = np.zeros((n_rounds + 1, ns))
        self.Bsum = np.zeros((n_rounds + 1, ns))
        for t0 in range(n_rounds, -1, -1):        # suffix sums over rounds >= t0
            if t0 < n_rounds:
                self.N[t0] = self.N[t0 + 1]
                self.Bsum[t0] = self.Bsum[t0 + 1]
            m = self.t == t0
            np.add.at(self.N[t0], self.site_of[m], 1)
            np.add.at(self.Bsum[t0], self.site_of[m], b[m])

    def locate(self, events, xs, ys, ts, lams, shape="exp", w_site=None) -> Fit:
        ns = len(self.sites)
        K = np.zeros((self.n_rounds + 1, ns))
        for t0 in range(self.n_rounds - 1, -1, -1):
            K[t0] = K[t0 + 1]
            m = (self.t == t0) & (events > 0)
            np.add.at(K[t0], self.site_of[m], 1)
        X, Y = np.meshgrid(xs, ys, indexing="ij")
        X, Y = X.ravel(), Y.ravel()
        R = np.hypot(X[:, None] - self.sites[None, :, 0], Y[:, None] - self.sites[None, :, 1])
        w = np.ones(ns) if w_site is None else w_site
        best = Fit(np.nan, np.nan, -1, 0.0, np.nan, 0.0)
        for lam in lams:
            G = profile(R, lam, shape) * w[None, :]
            for t0 in ts:
                Nn, Kk = self.N[t0], K[t0]
                bb = np.where(Nn > 0, self.Bsum[t0] / np.maximum(Nn, 1), 1e-5)
                # null log-lik of the post-onset part under the same binomial aggregation
                q0 = np.clip(bb, 1e-9, 1 - 1e-9)
                null_post = np.sum(Kk * np.log(q0) + (Nn - Kk) * np.log1p(-q0))
                s, ll = _fit_s_binom(Kk, Nn, bb, G)
                i = int(np.argmax(ll))
                gain = float(ll[i] - null_post)
                if gain > best.gain:
                    best = Fit(float(X[i]), float(Y[i]), int(t0), float(s[i]), float(lam), gain)
        return best

    def locate_refined(self, events, lo, hi, lams, shape="exp", w_site=None, step=2.0, t_step=1) -> Fit:
        """Coarse grid (spatial `step`, onset `t_step`) then a fine pass (0.5 spacing, onset +-t_step).
        Defaults (step=2, t_step=1) reproduce the exp2-exp5 search; exp8/exp9 use step=3, t_step=2
        (~4x faster) to fit cluster time limits."""
        xs = np.arange(lo, hi + 1e-9, step)
        f = self.locate(events, xs, xs, range(0, self.n_rounds, t_step), lams, shape, w_site)
        if not np.isfinite(f.x0):
            return f
        fx = np.arange(f.x0 - step, f.x0 + step + 0.01, 0.5)
        fy = np.arange(f.y0 - step, f.y0 + step + 0.01, 0.5)
        ft = range(max(0, f.t0 - t_step), min(self.n_rounds, f.t0 + t_step + 1))
        return self.locate(events, fx, fy, ft, (f.lam,), shape, w_site)


def locate_refined(events, dcoords, b, tau, lo, hi, n_rounds, lams=(3.0,), shape="exp", w=None) -> Fit:
    """Coarse grid (step 2) over the patch, then fine grid (step 0.5) around the optimum."""
    xs = np.arange(lo, hi + 1e-9, 2.0)
    f = locate(events, dcoords, b, tau, xs, xs, np.arange(n_rounds), lams, shape, w)
    if not np.isfinite(f.x0):
        return f
    fx = np.arange(f.x0 - 2, f.x0 + 2.01, 0.5)
    fy = np.arange(f.y0 - 2, f.y0 + 2.01, 0.5)
    ft = np.arange(max(0, f.t0 - 1), min(n_rounds, f.t0 + 2))
    return locate(events, dcoords, b, tau, fx, fy, ft, (f.lam,), shape, w)


def rei_centroid(events, sites, site_of, n_rounds):
    """REI-style baseline (Vallero et al. 2025, arXiv 2506.16834), adapted to a single shot.

    Per-site defect rate over the whole window; keep sites with rate > alpha = 1/(rounds+1);
    position = centroid of kept sites weighted by rate^2. Returns (x, y) or (nan, nan).
    """
    ns = len(sites)
    k = np.bincount(site_of, weights=events, minlength=ns)
    n = np.bincount(site_of, minlength=ns)
    rate = k / np.maximum(n, 1)
    keep = rate > 1.0 / (n_rounds + 1)
    if keep.sum() < 2:
        return np.nan, np.nan
    w = rate[keep] ** 2
    return float((w * sites[keep, 0]).sum() / w.sum()), float((w * sites[keep, 1]).sum() / w.sum())
