"""A chip = an n x n array of rotated-surface-code patches (distance d) on one shared substrate.

Coordinates are chip coordinates (stim units; data-qubit spacing = 2). Patch k occupies
[ox, ox + 2d] x [oy, oy + 2d] with ox, oy multiples of the pitch 2d + gap.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pymatching

from .forward import Impact, base_circuit, detector_coords, with_impact
from .inverse import StepLocator


@dataclass
class Chip:
    d: int = 7
    n: int = 3
    gap: float = 4.0
    margin: float = 6.0
    p0: float = 1e-3
    rounds: int = 20
    calib_shots: int = 50000
    _c: dict = field(default_factory=dict, repr=False)

    @property
    def pitch(self):
        return 2.0 * self.d + self.gap

    @property
    def offsets(self):
        return [(i * self.pitch, j * self.pitch) for i in range(self.n) for j in range(self.n)]

    @property
    def lo(self):
        return -self.margin

    @property
    def hi(self):
        return self.n * self.pitch - self.gap + self.margin

    @property
    def center(self):
        return (self.n * self.n) // 2

    def prep(self):
        if not self._c:
            c0 = base_circuit(self.d, self.rounds, self.p0)
            dc = detector_coords(c0)
            b = np.clip(c0.compile_detector_sampler(seed=self.d).sample(self.calib_shots).mean(axis=0), 1e-5, 0.5)
            DC = np.concatenate([dc + np.array([ox, oy, 0.0]) for ox, oy in self.offsets])
            B = np.tile(b, len(self.offsets))
            n = len(b)
            self._c.update(c0=c0, n=n, DC=DC, B=B, full=StepLocator(DC, B, self.rounds),
                           m0=pymatching.Matching.from_detector_error_model(c0.detector_error_model(decompose_errors=True)))
            self._c["patch_loc"] = {}
        return self._c

    def patch_slice(self, k):
        n = self.prep()["n"]
        return slice(k * n, (k + 1) * n)

    def patch_locator(self, k):
        c = self.prep()
        if k not in c["patch_loc"]:
            s = self.patch_slice(k)
            c["patch_loc"][k] = StepLocator(c["DC"][s], c["B"][s], self.rounds)
        return c["patch_loc"][k]

    def local(self, imp, k):
        if imp is None:
            return None
        ox, oy = self.offsets[k]
        return Impact(imp.x0 - ox, imp.y0 - oy, imp.t0, imp.amp, imp.lam, imp.tau, imp.shape)

    def local_chi(self, chi, k):
        if chi is None:
            return None
        ox, oy = self.offsets[k]
        return lambda x, y: chi(x + ox, y + oy)

    def patch_circuit(self, imp, k, chi=None):
        return with_impact(self.prep()["c0"], self.local(imp, k), self.local_chi(chi, k))

    def sample(self, imp, seed, chi=None, with_obs=False):
        dets, obs = [], []
        for k in range(len(self.offsets)):
            d_, o_ = self.patch_circuit(imp, k, chi).compile_detector_sampler(seed=seed * 64 + k).sample(
                1, separate_observables=True)
            dets.append(d_[0])
            obs.append(o_[0])
        ev = np.concatenate(dets)
        return (ev, obs) if with_obs else ev

    def matcher(self, imp, k, chi=None):
        c = self.patch_circuit(imp, k, chi)
        return pymatching.Matching.from_detector_error_model(
            c.detector_error_model(decompose_errors=True, approximate_disjoint_errors=True))

    def region(self, x, y):
        span = 2.0 * self.d
        inside = 0 <= x <= self.n * self.pitch - self.gap and 0 <= y <= self.n * self.pitch - self.gap
        if not inside:
            return "margin"
        return "patch" if (x % self.pitch) <= span and (y % self.pitch) <= span else "gap"
