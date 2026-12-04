"""Readout-asymmetry test for the six large Willow d=29 events (claim 3: which mechanism?).

In this circuit each measure qubit is reset every round and its detector is m_t XOR m_{t-1}; the
data qubits are echoed (Y) every round, which preserves every check's parity, so a measure qubit's
ideal outcome is constant within a shot. A single-round deviation of the RAW outcome
(m_{t-1} = m_{t+1} != m_t) is a measurement-type error, and its direction is known:
  1 -> 0 (ideal 1 read as 0) or 0 -> 1 (ideal 0 read as 1).
Decay (T1) during readout produces only 1 -> 0; dephasing of the measure qubit between its two
Hadamards (or any symmetric flip) produces both, at equal rates per slot.

For each event: raw outcomes of the shot before (quiet), the event shot and the shot after are read
from the public archive (measurements.b8, streamed; nothing stored). For each direction we compute
the rate of single-round deviations per measurement slot with that ideal value, in the 300 rounds
after the event's onset vs in the quiet shot, and report the excess per direction and their ratio.

Run:  .venv/bin/python -m src.seismo.willow_readout
"""
from __future__ import annotations

import io
import json
import os
import zipfile
from multiprocessing import Pool

import numpy as np

from .willow_scan import URL, _Remote

ROOT = os.path.join(os.path.dirname(__file__), "../..")
NS, NR, ND = 28, 1001, 29                    # measure qubits, measured rounds, final data measurements
BITS = NS * NR + ND
BYTES = (BITS + 7) // 8
WIN = 300


def raw_shots(block, shots):
    """Raw measurement records (rounds x 28) of the given shots of one block, streamed from the archive."""
    basis, num = block.split("_")
    z = zipfile.ZipFile(io.BufferedReader(_Remote(URL), buffer_size=1 << 22))
    name = f"google_72Q_repetition_code_d29/{basis}/sample_{num}/measurements.b8"
    want, out = sorted(shots), {}
    with z.open(name) as f:
        pos = 0
        for s in want:
            skip = (s - pos) * BYTES
            while skip > 0:
                n = len(f.read(min(skip, 1 << 24)))
                skip -= n
            buf = np.frombuffer(f.read(BYTES), np.uint8)
            bits = np.unpackbits(buf, bitorder="little")[:BITS]
            out[s] = bits[:NS * NR].reshape(NR, NS)
            pos = s + 1
    return out


def deviations(m, t0, t1):
    """Single-round deviations in rounds [t0, t1): counts and slots by ideal value."""
    a, b, c = m[t0 - 1:t1 - 1], m[t0:t1], m[t0 + 1:t1 + 1]
    dev = (a == c) & (b != a)
    ideal = a                                    # = c when dev
    return dict(d10=int((dev & (ideal == 1)).sum()), d01=int((dev & (ideal == 0)).sum()),
                n1=int((ideal == 1).sum()), n0=int((ideal == 0).sum()))


def one(e):
    from .willow_physics import trace3
    d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz"))
    _, t0, _ = trace3(e, d["raw"], list(d["raw_idx"]))
    pk = e["shot"]
    R = raw_shots(e["block"], [pk - 2, pk - 1, pk, pk + 1])
    # onset index t0 is in the 3-shot trace (prev+peak+next, 1002 detector rounds each)
    seq = [pk - 1, pk, pk + 1]
    k, t = divmod(t0, 1002)
    ev_m = R[seq[min(k, 2)]]
    a = max(1, min(t, NR - 2))
    ev = deviations(ev_m, a, min(NR - 1, a + WIN))
    q = deviations(R[pk - 2], 1, NR - 1)
    return dict(event=f"{e['block']}:{pk}", onset_shot=int(seq[min(k, 2)] - pk), onset_round=int(t), ev=ev, quiet=q)


def main():
    evs = json.load(open(os.path.join(ROOT, "results/willow_events.json")))["events"]
    big = sorted([e for e in evs if e["z_total"] >= 17], key=lambda e: -e["z_total"])
    with Pool(6) as pool:
        res = pool.map(one, big)
    L = [f"Readout asymmetry of measurement-type errors in the {WIN} rounds after onset vs a quiet shot "
         "(single-round deviations of raw outcomes; rate per measurement slot with that ideal value)",
         f"  {'event':>12} | {'quiet 1->0':>10} {'quiet 0->1':>10} | {'event 1->0':>10} {'event 0->1':>10} | "
         f"{'excess 1->0':>11} {'excess 0->1':>11} {'ratio':>6}"]
    tot = np.zeros(2)
    for r in res:
        q, v = r["quiet"], r["ev"]
        q10, q01 = q["d10"] / max(q["n1"], 1), q["d01"] / max(q["n0"], 1)
        v10, v01 = v["d10"] / max(v["n1"], 1), v["d01"] / max(v["n0"], 1)
        x10, x01 = v10 - q10, v01 - q01
        tot += [x10, x01]
        L.append(f"  {r['event']:>12} | {q10:>10.4f} {q01:>10.4f} | {v10:>10.4f} {v01:>10.4f} | {x10:>11.4f} "
                 f"{x01:>11.4f} {x10 / x01 if x01 > 0 else float('nan'):>6.2f}")
    L.append(f"  mean excess: 1->0 {tot[0] / len(res):.4f}, 0->1 {tot[1] / len(res):.4f}, ratio "
             f"{tot[0] / tot[1]:.2f}  (decay during readout: 0->1 excess ~ 0; symmetric dephasing: ratio ~ 1)")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_readout.txt"), "w").write(txt)
    json.dump(res, open(os.path.join(ROOT, "results/willow_readout.json"), "w"))


if __name__ == "__main__":
    main()
