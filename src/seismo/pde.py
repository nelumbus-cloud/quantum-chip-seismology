"""Transport model: impacts that do not follow the locator's own model (paper Sec. IV B, App. B 1).

The locator assumes a radial footprint, a step in time and depolarizing noise. To test it on events
it was not built for, this model generates impacts from phonon and quasiparticle transport on a 2D
grid of the chip with reflecting edges, and turns them into amplitude-damping-like errors.

  Phonons spread and down-convert within about one cycle, so they are solved as a steady state
  (paper Eq. B1):
      D_ph * lap(u) - (gamma_esc + gamma_abs(r)) * u = -E * delta(r - r0)
  A phonon trap (large gamma_abs) absorbs phonons in transit and shadows the far side.
  Setting D_x != D_y mimics phonon focusing along crystal axes.

  Quasiparticles start from x = eta * u at onset and evolve over cycles (paper Eq. B2):
      dx/dt = D_qp * lap(x) - r_rec * x^2 - s_trap(r) * x
  The x^2 recombination term gives slow 1/(1 + t/tau)-like tails and a flattened core.

  Errors (paper Eq. B3): in each cycle qubit q suffers Pauli-twirled amplitude damping with
  p_q(t) = min(0.5, c * x(r_q, t)), i.e. PAULI_CHANNEL_1(p/4, p/4, p/2), and measure qubits get an
  extra readout flip with probability p/2.

Units: chip coordinates (neighboring data qubits 2 apart); time in cycles.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla
import stim


@dataclass
class Substrate:
    """Square chip [lo, hi]^2 on a grid, with its phonon and quasiparticle parameters."""
    lo: float
    hi: float
    h: float = 0.5                     # grid spacing (chip coordinates): 4 cells per qubit spacing
    D_ph: float = 36.0                 # phonon diffusion constant
    aniso: float = 1.0                 # D_x / D_y (1 = isotropic)
    gamma_esc: float = 1.0             # phonon loss rate; footprint length ~ sqrt(D_ph / gamma_esc) = 6
    traps: list = field(default_factory=list)   # vertical trap stripes: [(x_lo, x_hi, gamma_abs, s_trap)]
    D_qp: float = 0.3                  # quasiparticle diffusion (per cycle)
    r_rec: float = 2.0                 # recombination coefficient (per cycle per unit density)
    s_bulk: float = 0.02               # weak quasiparticle trapping everywhere (per cycle)
    _A: object = None                  # cached factorization of the phonon operator

    def __post_init__(self):
        self.n = int(round((self.hi - self.lo) / self.h)) + 1
        self.xs = self.lo + self.h * np.arange(self.n)
        X, Y = np.meshgrid(self.xs, self.xs, indexing="ij")
        self.X, self.Y = X, Y
        self.gabs = np.zeros_like(X)
        self.strap = np.full_like(X, self.s_bulk)
        for x0, x1, g, s in self.traps:
            m = (X >= x0) & (X <= x1)
            self.gabs[m] += g
            self.strap[m] += s

    def _lap_matrix(self, Dx, Dy):
        """Sparse 2D Laplacian with reflecting (zero-flux) edges."""
        n, h = self.n, self.h
        def d1(D):
            main = -2 * np.ones(n); main[0] = main[-1] = -1             # Neumann (reflecting) ends
            return sp.diags([np.ones(n - 1), main, np.ones(n - 1)], [-1, 0, 1]) * (D / h**2)
        I = sp.identity(n)
        return sp.kron(d1(Dx), I) + sp.kron(I, d1(Dy))

    def phonon_field(self, x0, y0, E=1.0):
        """Steady-state phonon density u on the grid for a point deposit of energy E at (x0, y0)."""
        if self._A is None:
            Dy = self.D_ph / np.sqrt(self.aniso)
            Dx = self.D_ph * np.sqrt(self.aniso)
            L = self._lap_matrix(Dx, Dy)
            self._A = spla.splu((L - sp.diags((self.gamma_esc + self.gabs).ravel())).tocsc())
        b = np.zeros(self.n * self.n)
        i = int(np.clip(round((x0 - self.lo) / self.h), 0, self.n - 1))
        j = int(np.clip(round((y0 - self.lo) / self.h), 0, self.n - 1))
        b[i * self.n + j] = -E / self.h**2
        return self._A.solve(b).reshape(self.n, self.n)

    def qp_evolve(self, x_init, n_rounds, dt=0.1):
        """Integrate the quasiparticle equation (explicit Euler); density at the start of each cycle, (n_rounds, n, n)."""
        x = x_init.copy()
        out = np.empty((n_rounds,) + x.shape)
        steps = int(round(1 / dt))
        h2 = self.h**2
        for r in range(n_rounds):
            out[r] = x
            for _ in range(steps):
                xp = np.pad(x, 1, mode="edge")                                   # reflecting edges
                lap = (xp[2:, 1:-1] + xp[:-2, 1:-1] + xp[1:-1, 2:] + xp[1:-1, :-2] - 4 * x) / h2
                x = np.maximum(x + dt * (self.D_qp * lap - self.r_rec * x * x - self.strap * x), 0.0)
        return out

    def sample_at(self, field2d, pts):
        """Value of a grid field at the nearest grid point to each (x, y) in pts."""
        i = np.clip(np.round((pts[:, 0] - self.lo) / self.h).astype(int), 0, self.n - 1)
        j = np.clip(np.round((pts[:, 1] - self.lo) / self.h).astype(int), 0, self.n - 1)
        return field2d[i, j]


def error_field(sub: Substrate, x0, y0, t0, strength, qubit_xy, n_rounds, eta=1.0, c=1.0):
    """Error probability p[t, q] of each qubit in each cycle for one impact (zero before onset t0).

    `strength` is the peak initial quasiparticle density; c converts density to error probability per cycle.
    """
    u = sub.phonon_field(x0, y0, E=strength)
    u = u / max(u.max(), 1e-12) * strength          # normalize so the peak equals `strength`
    xq = sub.qp_evolve(eta * u, n_rounds - t0)
    p = np.zeros((n_rounds, len(qubit_xy)))
    for r in range(n_rounds - t0):
        p[t0 + r] = np.minimum(0.5, c * sub.sample_at(xq[r], qubit_xy))
    return p


def with_t1_noise(c: stim.Circuit, p_tq: np.ndarray, qubits: list[int], ancillas: set[int]) -> stim.Circuit:
    """Copy of circuit c with the transport errors: readout flips before, and amplitude damping after, each MR."""
    out = stim.Circuit()
    rnd = 0
    for inst in c:
        if inst.name == "MR" and rnd < len(p_tq):
            # extra readout flips on measure qubits, just before this cycle's measurement
            for q, p in zip(qubits, p_tq[rnd]):
                if q in ancillas and p > 1e-6:
                    out.append("X_ERROR", [q], p / 2)
        out.append(inst)
        if inst.name == "MR":
            if rnd < len(p_tq):
                for q, p in zip(qubits, p_tq[rnd]):
                    if p > 1e-6:
                        out.append("PAULI_CHANNEL_1", [q], [p / 4, p / 4, p / 2])
            rnd += 1
    return out
