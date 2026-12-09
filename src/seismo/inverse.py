"""The locator: maximum-likelihood position of an impact from detection events (paper Sec. III B-C).

Without an event, detector k fires with background probability b_k. An event flips it with
probability s * w_k * F(|r_k - r0|; lam) from the onset t0 on, and the detector fires when exactly
one of the two flips happens:

    q_k = b_k + (1 - 2 b_k) * s * w_k * F(|r_k - r0|; lam) * [t_k >= t0]        (paper Eq. 3)

Because the burst is a step in time, the likelihood depends on the data only through per-site
counts: K_j(t0) detection events among the N_j(t0) detectors of site j from cycle t0 on
(paper Eq. 6). StepLocator precomputes N_j and the background sums once, so one likelihood
evaluation costs one term per site rather than one per detector.

The strength s is fitted by Newton's method at every grid point (the likelihood is concave in s),
and position, onset and footprint are searched on a coarse-to-fine grid. The returned `gain` is
the log-likelihood ratio against "no event", which is also the detection statistic (paper Eq. 8).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .forward import profile


@dataclass
class Fit:
    """Best-fit event. gain = log-likelihood ratio against no event (0 if nothing better was found)."""
    x0: float
    y0: float
    t0: int
    s: float
    lam: float
    gain: float


def _fit_s_binom(K, N, b, G, iters=15):
    """Fit the strength s at every grid point by Newton's method.

    Site j has K_j events among N_j detectors, each firing with q_j = b_j + (1 - 2 b_j) s G_j.
    G has one row per grid point and one column per site. Returns (s, log-likelihood) per row.
    """
    a = (1 - 2 * b)[None, :] * G                     # dq/ds
    s = np.full(G.shape[0], 0.05)
    for _ in range(iters):
        q = np.clip(b[None, :] + s[:, None] * a, 1e-9, 1 - 1e-9)
        r = K[None, :] / q - (N - K)[None, :] / (1 - q)                          # dlogL/dq
        g1 = np.sum(r * a, axis=1)                                                # dlogL/ds
        h = -np.sum((K[None, :] / q**2 + (N - K)[None, :] / (1 - q) ** 2) * a * a, axis=1)  # d2logL/ds2
        s = np.clip(s - g1 / np.minimum(h, -1e-12), 0.0, 0.5)
    q = np.clip(b[None, :] + s[:, None] * a, 1e-9, 1 - 1e-9)
    return s, np.sum(K[None, :] * np.log(q) + (N - K)[None, :] * np.log1p(-q), axis=1)


class StepLocator:
    """Locator for step-like bursts, working on per-site counts.

    dcoords: (n_detectors, 3) detector (x, y, cycle); detectors at the same (x, y) form one site.
    b:       background firing probability of each detector (from burst-free shots).
    Each site's backgrounds are replaced by their mean, the only approximation made here.
    """

    def __init__(self, dcoords, b, n_rounds):
        xy = dcoords[:, :2]
        self.sites, self.site_of = np.unique(xy, axis=0, return_inverse=True)
        self.site_of = self.site_of.ravel()
        self.t = dcoords[:, 2].astype(int)
        self.b = b
        self.n_rounds = n_rounds
        ns = len(self.sites)
        # N[t0, j] = number of detectors of site j in cycles >= t0; Bsum = sum of their backgrounds.
        self.N = np.zeros((n_rounds + 1, ns))
        self.Bsum = np.zeros((n_rounds + 1, ns))
        for t0 in range(n_rounds, -1, -1):
            if t0 < n_rounds:
                self.N[t0] = self.N[t0 + 1]
                self.Bsum[t0] = self.Bsum[t0 + 1]
            m = self.t == t0
            np.add.at(self.N[t0], self.site_of[m], 1)
            np.add.at(self.Bsum[t0], self.site_of[m], b[m])

    def locate(self, events, xs, ys, ts, lams, shape="exp", w_site=None) -> Fit:
        """Best fit over the grid xs x ys (positions), ts (onsets) and lams (footprint lengths).

        events: 0/1 detection events of one shot. w_site: optional per-site susceptibility.
        """
        ns = len(self.sites)
        # K[t0, j] = detection events of site j in cycles >= t0.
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
                # Detectors before onset are identical under both hypotheses and cancel in the ratio,
                # so the gain compares the post-onset counts with and without the event.
                q0 = np.clip(bb, 1e-9, 1 - 1e-9)
                null_post = np.sum(Kk * np.log(q0) + (Nn - Kk) * np.log1p(-q0))
                s, ll = _fit_s_binom(Kk, Nn, bb, G)
                i = int(np.argmax(ll))
                gain = float(ll[i] - null_post)
                if gain > best.gain:
                    best = Fit(float(X[i]), float(Y[i]), int(t0), float(s[i]), float(lam), gain)
        return best

    def locate_refined(self, events, lo, hi, lams, shape="exp", w_site=None, step=2.0, t_step=1) -> Fit:
        """Coarse-to-fine search over the square [lo, hi]^2.

        Coarse pass: positions every `step`, onsets every `t_step`, all footprint lengths.
        Fine pass: positions every 0.5 within +-step of the coarse optimum, onsets within +-t_step,
        footprint fixed at the coarse optimum. Neighbor-informed decoding uses step=3, t_step=2.
        """
        xs = np.arange(lo, hi + 1e-9, step)
        f = self.locate(events, xs, xs, range(0, self.n_rounds, t_step), lams, shape, w_site)
        if not np.isfinite(f.x0):
            return f
        fx = np.arange(f.x0 - step, f.x0 + step + 0.01, 0.5)
        fy = np.arange(f.y0 - step, f.y0 + step + 0.01, 0.5)
        ft = range(max(0, f.t0 - t_step), min(self.n_rounds, f.t0 + t_step + 1))
        return self.locate(events, fx, fy, ft, (f.lam,), shape, w_site)


def rei_centroid(events, sites, site_of, n_rounds):
    """Centroid baseline: a single-shot version of the method of Vallero et al. 2025 (arXiv 2506.16834).

    Takes each site's detection-event rate over the shot, keeps the sites whose rate exceeds
    1 / (n_rounds + 1), and weights their positions by the squared rate (paper App. A 5).
    Returns (x, y), or (nan, nan) when fewer than two sites are kept.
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
