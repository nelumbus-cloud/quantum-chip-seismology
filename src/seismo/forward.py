"""Forward model: how an impact raises qubit error rates (paper Sec. III A, Eq. 1).

An impact at position (x0, y0) in cycle t0 with amplitude A gives qubit q in cycle t >= t0 the
depolarizing probability

    p_q(t) = p0 + min(0.5, chi(r_q) * A * F(|r_q - r0|; lam) * exp(-(t - t0) / tau))

with one of two footprints F (paper Eq. 2):

    "exp"    F(r) = exp(-r / lam)              the phenomenological profile of earlier burst studies
    "power"  F(r) = 1 / (1 + (r / lam)^2)      the r^-2 tail of phonons spreading in two dimensions

chi(r) >= 0 is an optional susceptibility map (1 by default). Simulations build a Stim
surface-code memory circuit and insert the impact's extra noise as single-qubit depolarizing
channels after every measure-and-reset layer.

Units: Stim chip coordinates, in which neighboring data qubits are 2 apart. The paper reports
distances in qubit spacings, i.e. coordinate distances divided by 2.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import stim


@dataclass
class Impact:
    """Parameters of one impact."""
    x0: float                # position (chip coordinates)
    y0: float
    t0: int                  # onset cycle
    amp: float               # extra depolarizing probability at the impact site, at onset
    lam: float = 3.0         # footprint length (chip coordinates)
    tau: float = 4.0         # decay time (cycles); tau >> shot length makes the burst a step
    shape: str = "exp"       # footprint: "exp" or "power"


def profile(r: np.ndarray, lam: float, shape: str) -> np.ndarray:
    """Footprint F(r; lam), equal to 1 at the impact site."""
    if shape == "exp":
        return np.exp(-r / lam)
    if shape == "power":
        return 1.0 / (1.0 + (r / lam) ** 2)
    raise ValueError(shape)


def base_circuit(d: int, rounds: int, p0: float) -> stim.Circuit:
    """Rotated surface-code memory (Z basis) with uniform circuit-level background noise p0."""
    return stim.Circuit.generated(
        "surface_code:rotated_memory_z",
        distance=d,
        rounds=rounds,
        after_clifford_depolarization=p0,
        before_round_data_depolarization=p0,
        before_measure_flip_probability=p0,
        after_reset_flip_probability=p0,
    ).flattened()


def qubit_coords(c: stim.Circuit) -> dict[int, tuple[float, float]]:
    """Map qubit index -> (x, y) chip coordinates."""
    return {q: (v[0], v[1]) for q, v in c.get_final_qubit_coordinates().items()}


def footprint(coords, imp: Impact | None, t: int, chi: Callable | None = None) -> dict[int, float]:
    """Extra depolarizing probability of each qubit in cycle t (qubits below 1e-6 are skipped)."""
    if imp is None or t < imp.t0 or imp.amp <= 0:
        return {}
    decay_t = np.exp(-(t - imp.t0) / imp.tau)
    out = {}
    for q, (x, y) in coords.items():
        p = imp.amp * profile(np.hypot(x - imp.x0, y - imp.y0), imp.lam, imp.shape) * decay_t
        if chi is not None:
            p *= chi(x, y)
        if p > 1e-6:
            out[q] = min(p, 0.5)
    return out


def with_impact(c: stim.Circuit, imp: Impact | None, chi: Callable | None = None) -> stim.Circuit:
    """Copy of circuit c with the impact's noise added after each cycle's measure-and-reset (MR)."""
    coords = qubit_coords(c)
    out = stim.Circuit()
    rnd = 0
    for inst in c:
        out.append(inst)
        if inst.name == "MR":
            for q, p in footprint(coords, imp, rnd, chi).items():
                out.append("DEPOLARIZE1", [q], p)
            rnd += 1
    return out


def detector_coords(c: stim.Circuit) -> np.ndarray:
    """Array (n_detectors, 3) of detector (x, y, cycle)."""
    dc = c.get_detector_coordinates()
    return np.array([dc[i][:3] for i in range(c.num_detectors)], dtype=float)
