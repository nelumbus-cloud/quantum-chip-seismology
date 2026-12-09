"""Mechanism signatures: which error mechanisms can syndromes tell apart? (paper Table V, App. B 3)

Circuit-level check with Stim on a distance-5 rotated surface-code memory (Z basis), converted to
Google's form (every measure qubit sits between two Hadamards, all entangling gates are CZ), with
uniform background noise p = 1e-3. One mechanism at a time is switched on at rate Q per round on
one central Z-type measure qubit, one of its data qubits, or the CZ between them:

  data X / data Z / data T1-like   Pauli error on the data qubit after each round (T1-like: amplitude
                                   damping plus dephasing, X:Y:Z = 1:1:2; not the exact Pauli twirl of
                                   amplitude damping, whose Z part is ~p^2/16)
  measure dephasing (between H)    Z on the measure qubit between its Hadamards (after its first CZ)
  readout assignment (symmetric)   X before the measurement
  decay during readout (1->0)      raw outcome 1 read as 0 with probability Q (post-processed)
  measure leakage                  for L = 5 rounds the outcome reads 1 with probability 0.75
                                   (leaked state read mostly as 1); onset rate Q / L per round
  CZ detuning (conditional phase)  ZI / IZ / ZZ after that CZ, Q/3 each (Pauli twirl of a phase error)

Signatures, from the detection events of the bulk rounds (normalized by the hottest check's excess):
  time   cov(check t, same check t+1) / excess      measurement-type flips -> ~0.5
  space  max cov(check, other check, same round) / excess   data-type flips -> ~0.5-1
  lag2   cov(check t, same check t+2) / excess      memory over >= 2 rounds (leakage)
  types  which check types are raised (Z-type sees data X, X-type sees data Z)
  1->0 / 0->1   excess raw-outcome deviations of the measure qubit by direction, from two runs in
                which its stabilizer reads 0 and 1 (an X on one of its data qubits at the start)
Phase wrapping (re-brightening as a coherent shift grows) is not a Pauli effect; that column is
from the physics of each mechanism (coherent phase: sin^2 dependence; stochastic: monotone).

Run:  .venv-seismo/bin/python -m src.seismo.mech_table      (~2 min on 32 cores)
Out:  results/mech_table.{txt,json}
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np
import stim

ROOT = os.path.join(os.path.dirname(__file__), "../..")
D, ROUNDS, P, Q, L_LEAK = 5, 30, 1e-3, 0.03, 5    # distance, cycles, background, mechanism rate, leakage length
SHOTS = 40_000
MECHS = ["baseline", "data X", "data Z", "data T1-like", "measure dephasing (between H)",
         "readout assignment (symmetric)", "decay during readout (1->0)", "measure leakage", "CZ detuning"]
WRAP = {"data X": "no", "data Z": "no", "data T1-like": "no", "measure dephasing (between H)": "yes",
        "readout assignment (symmetric)": "no*", "decay during readout (1->0)": "no", "measure leakage": "no",
        "CZ detuning": "yes"}


def base():
    """Distance-5 surface-code memory with uniform background noise P."""
    return stim.Circuit.generated("surface_code:rotated_memory_z", distance=D, rounds=ROUNDS,
                                  after_clifford_depolarization=P, before_measure_flip_probability=P,
                                  after_reset_flip_probability=P).flattened()


def layout(c):
    """Qubit coordinates, X- and Z-type measure qubits, data qubits, the central Z measure qubit and one of its data qubits."""
    coords = {q: tuple(v) for q, v in c.get_final_qubit_coordinates().items()}
    xanc = {t.value for t in next(op for op in c if op.name == "H").targets_copy()}
    mr = [t.value for t in next(op for op in c if op.name == "MR").targets_copy()]
    zanc = [q for q in mr if q not in xanc]
    data = [q for q in coords if q not in mr]
    nb = lambda a: [q for q in data if abs(coords[q][0] - coords[a][0]) == 1 and abs(coords[q][1] - coords[a][1]) == 1]
    cx, cy = np.mean([coords[q] for q in data], 0)
    tgt = min((a for a in zanc if len(nb(a)) == 4), key=lambda a: np.hypot(coords[a][0] - cx, coords[a][1] - cy))
    return coords, xanc, set(zanc), data, tgt, nb(tgt)[0]


def build(mech, flip_stab=False):
    """Google-form circuit (Z checks as H-CZ-H) with mechanism `mech` injected."""
    c0 = base()
    coords, xanc, zanc, data, tgt, dq = layout(c0)
    out = stim.Circuit()
    seen_h, first_cz_done, started = 0, False, False
    for op in c0:
        n, tg, args = op.name, [t.value for t in op.targets_copy()], op.gate_args_copy()
        if n == "H" and set(tg) <= xanc:
            seen_h += 1
            out.append("H", tg + sorted(zanc))
            first_cz_done = False
            continue
        if n == "DEPOLARIZE1" and set(tg) <= xanc:
            out.append("DEPOLARIZE1", tg + sorted(zanc), args)
            continue
        if n == "CX":
            pairs = list(zip(tg[::2], tg[1::2]))
            cx = [q for p in pairs if p[1] not in zanc for q in p]
            cz = [q for p in pairs if p[1] in zanc for q in p]
            if cx:
                out.append("CX", cx)
            if cz:
                out.append("CZ", cz)
            continue
        if n == "DEPOLARIZE2":
            out.append(op)
            pairs = list(zip(tg[::2], tg[1::2]))
            if (dq, tgt) in pairs and mech == "CZ detuning":
                pc = [0.0] * 15
                pc[2] = pc[11] = pc[14] = Q / 3            # IZ, ZI, ZZ
                out.append("PAULI_CHANNEL_2", [dq, tgt], pc)
            if mech == "measure dephasing (between H)" and not first_cz_done and any(tgt in p for p in pairs):
                out.append("Z_ERROR", [tgt], Q)
                first_cz_done = True
            continue
        if n == "MR":
            if mech == "readout assignment (symmetric)":
                out.append("X_ERROR", [tgt], Q)
            out.append(op)
            if mech == "data X":
                out.append("X_ERROR", [dq], Q)
            elif mech == "data Z":
                out.append("Z_ERROR", [dq], Q)
            elif mech == "data T1-like":
                out.append("PAULI_CHANNEL_1", [dq], [Q / 4, Q / 4, Q / 2])
            continue
        if n == "TICK" and not started and flip_stab and seen_h == 0:
            out.append("X", [dq])                          # stabilizer of tgt now reads 1
            started = True
        out.append(op)
    return out, coords, tgt, dq


def post(meas, mech, c, tgt, rng):
    """Raw-outcome mechanisms (not Pauli channels): applied to the target's MR records."""
    if mech not in ("decay during readout (1->0)", "measure leakage"):
        return meas
    idx = [k for k, q in enumerate(mr_order(c)) if q == tgt]
    m = meas.copy()
    sub = m[:, idx]
    if mech.startswith("decay"):
        sub &= ~(rng.random(sub.shape) < Q)
    else:
        onset = rng.random(sub.shape) < Q / L_LEAK
        on = np.zeros_like(sub)
        for k in range(L_LEAK):
            on[:, k:] |= onset[:, :sub.shape[1] - k]
        sub = np.where(on, rng.random(sub.shape) < 0.75, sub)
    m[:, idx] = sub
    return m


def mr_order(c):
    """Qubit measured by each measurement record, in order."""
    order = []
    for op in c:
        if op.name in ("M", "MR"):
            order += [t.value for t in op.targets_copy()]
    return order


def job(args):
    """Simulate one mechanism (with the stabilizer reading 0 or 1) and return packed detection events and raw outcomes."""
    mech, flip, seed = args
    c, coords, tgt, dq = build(mech, flip)
    rng = np.random.default_rng(seed)
    meas = c.compile_sampler(seed=seed).sample(SHOTS)
    meas = post(meas, mech, c, tgt, rng)
    order = mr_order(c)
    traw = meas[:, [k for k, q in enumerate(order) if q == tgt]][:, 1:-1]   # bulk rounds
    if flip:
        return dict(mech=mech, flip=True, dev=float((~traw).mean()))      # expected 1, read 0
    det = c.compile_m2d_converter().convert(measurements=meas, separate_observables=False)
    dc = c.get_detector_coordinates()
    sites = sorted({tuple(v[:2]) for v in dc.values()})
    ts = sorted({v[2] for v in dc.values()})
    bulk = ts[1:-1]
    idx = {tuple(v[:3]): k for k, v in dc.items()}
    arr = np.zeros((SHOTS, len(sites), len(bulk)), bool)
    for i, s in enumerate(sites):
        for j, t in enumerate(bulk):
            k = idx.get((s[0], s[1], t))
            if k is not None:
                arr[:, i, j] = det[:, k]
    return dict(mech=mech, flip=False, dev=float(traw.mean()), sites=sites, arr=np.packbits(arr, axis=None),
                shape=arr.shape, tgt=coords[tgt][:2], dq=coords[dq][:2])


def stats(r, b, xanc_xy):
    """Signatures of one mechanism against the baseline run (time, space, lag-2, check types, readout direction)."""
    A = np.unpackbits(r["arr"])[:np.prod(r["shape"])].reshape(r["shape"]).astype(float)
    B = np.unpackbits(b["arr"])[:np.prod(b["shape"])].reshape(b["shape"]).astype(float)
    ex = A.mean((0, 2)) - B.mean((0, 2))
    h = int(np.argmax(ex))
    lag = lambda X, i, k: np.mean([np.cov(X[:, i, t], X[:, i, t + k])[0, 1] for t in range(X.shape[2] - k)])
    co = lambda X, i, j: np.mean([np.cov(X[:, i, t], X[:, j, t])[0, 1] for t in range(X.shape[2])])
    e = max(ex[h], 1e-9)
    time = (lag(A, h, 1) - lag(B, h, 1)) / e
    lag2 = (lag(A, h, 2) - lag(B, h, 2)) / e
    lit = [i for i in range(len(ex)) if ex[i] > 0.25 * e]
    space = max([(co(A, h, j) - co(B, h, j)) / e for j in lit if j != h] or [0.0])
    types = sorted({"X" if tuple(r["sites"][i]) in xanc_xy else "Z" for i in lit})
    return dict(excess=float(ex[h]), n_lit=len(lit), types="+".join(types), time=float(time), space=float(space),
                lag2=float(lag2), hot=r["sites"][h])


def main():
    c0 = base()
    coords, xanc, zanc, data, tgt, dq = layout(c0)
    xanc_xy = {tuple(coords[q][:2]) for q in xanc}
    jobs = [(m, f, 1000 + 10 * i + f) for i, m in enumerate(MECHS) for f in (0, 1)]
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    with Pool(min(workers, len(jobs))) as pool:
        R = pool.map(job, jobs)
    get = lambda m, f: next(r for r in R if r["mech"] == m and r["flip"] == bool(f))
    b0, b1 = get("baseline", 0), get("baseline", 1)
    L = [f"Mechanism signatures: d={D} rotated surface code in Google form (H-CZ-H), Z-basis memory, {ROUNDS} rounds, "
         f"background p={P:g}, mechanism rate Q={Q:g} per round, {SHOTS} shots.",
         f"Target measure qubit (Z-type) at {coords[tgt][:2]}, data qubit {coords[dq][:2]}.", "",
         f"{'mechanism':>31} {'excess':>7} {'checks':>6} {'types':>5} {'time':>6} {'space':>6} {'lag2':>6} "
         f"{'0->1':>8} {'1->0':>8} {'direction':>10} {'wrap':>5}"]
    rows = []
    for m in MECHS[1:]:
        s = stats(get(m, 0), b0, xanc_xy)
        d01 = get(m, 0)["dev"] - b0["dev"]
        d10 = get(m, 1)["dev"] - b1["dev"]
        ratio = d10 / d01 if abs(d01) > 2e-4 else float("nan")
        thr = 2e-3
        direction = ("not seen" if max(d01, d10) < thr else "symmetric" if min(d01, d10) >= thr
                     else "1->0 only" if d10 >= thr else "0->1 only")
        rows.append(dict(mech=m, **s, dev01=d01, dev10=d10, ratio=ratio, direction=direction, wrap=WRAP[m]))
        L.append(f"{m:>31} {s['excess']:>7.4f} {s['n_lit']:>6} {s['types']:>5} {s['time']:>6.2f} {s['space']:>6.2f} "
                 f"{s['lag2']:>6.2f} {d01:>8.4f} {d10:>8.4f} {direction:>10} {WRAP[m]:>5}")
    L += ["",
          "time/space/lag2: covariance excess over the hottest check's excess firing (measurement-type ~0.5 time,",
          "  data-type ~0.5-1 space). 0->1, 1->0: excess raw-outcome deviation of the target measure qubit when its",
          "  stabilizer reads 0 / 1. wrap: whether the error probability re-brightens as a coherent shift keeps growing",
          "  (sin^2 of an accumulated phase); not a Pauli property, from the physics. *readout assignment can be",
          "  non-monotone in a dispersive shift, but does not wrap with the phase accumulated between the Hadamards."]
    txt = "\n".join(L)
    print(txt)
    open(f"{ROOT}/results/mech_table.txt", "w").write(txt)
    json.dump(dict(rows=rows, D=D, rounds=ROUNDS, p=P, q=Q, shots=SHOTS), open(f"{ROOT}/results/mech_table.json", "w"),
              default=float, indent=1)


if __name__ == "__main__":
    main()
