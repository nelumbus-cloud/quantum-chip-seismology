"""Forward model: particle impact -> space-time error field -> surface-code detection events.

An impact at (x0, y0) in round t0 with amplitude A raises the depolarizing probability of qubit q
in round t >= t0 to

    p_q(t) = p0 + min(0.5, chi(r_q) * A * F(|r_q - r0|) * exp(-(t - t0) / tau))

F is the spatial footprint of the quasiparticle burst:
  * "exp":   F(r) = exp(-r / lam)                         (phenomenological, McEwen et al. 2021)
  * "power": F(r) = (1 + (r / lam)^2)^(-1)                 (2D ballistic phonon flux ~ 1/r^2 tail)
chi(r) >= 0 is the substrate susceptibility map (phonon traps < 1, hot regions > 1); default 1.
Real bursts relax over ~10^4 rounds, so tau >> window ("step") is the realistic regime.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import stim


@dataclass
class Impact:
    x0: float
    y0: float
    t0: int
    amp: float               # peak extra depolarizing probability at the impact site
    lam: float = 3.0         # footprint length (stim coordinate units; data-qubit spacing = 2)
    tau: float = 4.0         # temporal decay (rounds)
    shape: str = "exp"       # "exp" | "power"


def profile(r: np.ndarray, lam: float, shape: str) -> np.ndarray:
    if shape == "exp":
        return np.exp(-r / lam)
    if shape == "power":
        return 1.0 / (1.0 + (r / lam) ** 2)
    raise ValueError(shape)


def base_circuit(d: int, rounds: int, p0: float) -> stim.Circuit:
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
    return {q: (v[0], v[1]) for q, v in c.get_final_qubit_coordinates().items()}


def footprint(coords, imp: Impact | None, t: int, chi: Callable | None = None) -> dict[int, float]:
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
    """Insert the impact's extra DEPOLARIZE1 noise right after each round's ancilla measure-reset."""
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
    dc = c.get_detector_coordinates()
    return np.array([dc[i][:3] for i in range(c.num_detectors)], dtype=float)
