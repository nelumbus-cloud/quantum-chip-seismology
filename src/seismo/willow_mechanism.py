"""Readout direction and footprint stability of the six large Willow d=29 events (paper Sec. IV E), from raw outcomes.

In this circuit each measure qubit is reset every cycle and its detector is m_t XOR m_{t-1}. A
single-cycle deviation of the raw outcome (m_{t-1} = m_{t+1} != m_t) is a measurement-type error with
a known direction: 1 -> 0 or 0 -> 1. (It is robust to data-qubit flips, which change a check's
outcome persistently, not for one cycle.) Decay during readout gives 1 -> 0 only; dephasing between
the Hadamards, or symmetric readout misassignment, gives both equally.

1. Readout direction per event: excess deviation rate by direction in the 300 cycles after onset,
   against a quiet shot two shots before; 95% interval of the 1->0 / 0->1 excess ratio by binomial
   resampling.
2. Direction in the hottest checks (core: top 3 per event) vs weakly hit checks (wings), pooled.
3. Early vs late footprint: the localization fit on the first and second 500 cycles after onset;
   a footprint that keeps its shape while decaying gives the same center.

Raw outcomes are streamed from the public archive (nothing stored).
Run:  .venv/bin/python -m src.seismo.willow_mechanism    -> results/willow_mechanism.{txt,json}
"""
from __future__ import annotations

import io
import json
import os
import zipfile
from multiprocessing import Pool

import numpy as np

from . import willow_uncert as wu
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
    out = {}
    with z.open(name) as f:
        pos = 0
        for s in sorted(set(shots)):
            skip = (s - pos) * BYTES
            while skip > 0:
                skip -= len(f.read(min(skip, 1 << 24)))
            bits = np.unpackbits(np.frombuffer(f.read(BYTES), np.uint8), bitorder="little")[:BITS]
            out[s] = bits[:NS * NR].reshape(NR, NS)
            pos = s + 1
    return out


def deviations(m, r0, r1):
    """Per-check single-round deviations in rounds [r0, r1), by direction, and slots by ideal value."""
    r0, r1 = max(1, r0), min(NR - 1, r1)
    a, b, c = m[r0 - 1:r1 - 1], m[r0:r1], m[r0 + 1:r1 + 1]
    dev = (a == c) & (b != a)
    return dict(d10=(dev & (a == 1)).sum(0), n1=(a == 1).sum(0), d01=(dev & (a == 0)).sum(0), n0=(a == 0).sum(0))


def one(e):
    """All three tests for one event."""
    from .willow_physics import trace3
    d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz"))
    B, t0, base = trace3(e, d["raw"], list(d["raw_idx"]))
    pk = e["shot"]
    k, t = divmod(t0, 1002)
    shot = [pk - 1, pk, pk + 1][min(k, 2)]
    R = raw_shots(e["block"], [pk - 2, shot])
    lo = max(1, min(t, NR - 2))
    ev = deviations(R[shot], lo, lo + WIN)
    q = deviations(R[pk - 2], 1, NR - 1)
    # early / late centers (detector counts in the three-shot trace)
    xy = np.array(json.load(open(os.path.join(ROOT, "results/willow_events.json")))["site_xy"])
    gx, gy = wu.grid(xy)
    D = np.hypot(xy[None, :, 0] - gx[:, None], xy[None, :, 1] - gy[:, None])
    G = np.concatenate([1 / (1 + (D / l) ** 2) for l in wu.LAMS])
    halves = []
    for r0, r1 in ((t0, t0 + 500), (t0 + 500, t0 + 1000)):
        r1 = min(r1, len(B))
        wu.N_ROUND = r1 - r0
        _, kk, _ = wu.fit(B[r0:r1].sum(0).astype(float), base, xy, G)
        halves.append((float(gx[kk % len(gx)]), float(gy[kk % len(gx)])))
    tolist = lambda x: {k: v.tolist() for k, v in x.items()}
    return dict(event=f"{e['block']}:{pk}", ev=tolist(ev), quiet=tolist(q), early=halves[0], late=halves[1])


def main():
    evs = json.load(open(os.path.join(ROOT, "results/willow_events.json")))["events"]
    big = sorted([e for e in evs if e["z_total"] >= 17], key=lambda e: -e["z_total"])
    with Pool(6) as pool:
        res = pool.map(one, big)
    cal = {c["event"]: c for c in json.load(open(os.path.join(ROOT, "results/willow_calib.json")))["calibrated"]}
    rng = np.random.default_rng(0)
    L = [f"1. Readout direction: excess single-round deviations in the {WIN} rounds after onset vs a quiet shot",
         f"  {'event':>12} | {'quiet 1->0':>10} {'quiet 0->1':>10} | {'excess 1->0':>11} {'excess 0->1':>11} | "
         f"{'ratio':>5} {'95% interval':>14}"]
    tot = np.zeros(2)
    acc = {"core": np.zeros(3), "wing": np.zeros(3)}
    for r in res:
        v = {k: np.array(x, float) for k, x in r["ev"].items()}
        q = {k: np.array(x, float) for k, x in r["quiet"].items()}
        S = lambda d, k: d[k].sum()
        q10, q01 = S(q, "d10") / S(q, "n1"), S(q, "d01") / S(q, "n0")
        x10, x01 = S(v, "d10") / S(v, "n1") - q10, S(v, "d01") / S(v, "n0") - q01
        draw = lambda k, n: rng.binomial(int(n), max(k, 0.5) / n, 20000) / n
        rb = (draw(S(v, "d10"), S(v, "n1")) - draw(S(q, "d10"), S(q, "n1"))) / \
             (draw(S(v, "d01"), S(v, "n0")) - draw(S(q, "d01"), S(q, "n0")))
        lo95, hi95 = np.percentile(rb, [2.5, 97.5])
        tot += [x10, x01]
        L.append(f"  {r['event']:>12} | {q10:>10.4f} {q01:>10.4f} | {x10:>11.4f} {x01:>11.4f} | "
                 f"{x10 / x01:>5.2f} {f'[{lo95:.2f}, {hi95:.2f}]':>14}")
        # per check: core (top 3 by total excess) vs wings (excess > 0.01)
        c10 = v["d10"] / np.maximum(v["n1"], 1) - q["d10"] / np.maximum(q["n1"], 1)
        c01 = v["d01"] / np.maximum(v["n0"], 1) - q["d01"] / np.maximum(q["n0"], 1)
        totc = (c10 + c01) / 2
        order = np.argsort(-totc)
        core, wing = order[:3], order[3:]
        wing = wing[totc[wing] > 0.01]
        for name, idx in (("core", core), ("wing", wing)):
            acc[name] += [c10[idx].sum(), c01[idx].sum(), len(idx)]
    L.append(f"  mean excess 1->0 {tot[0] / len(res):.4f}, 0->1 {tot[1] / len(res):.4f}, ratio {tot[0] / tot[1]:.2f} "
             "(decay during readout: no 0->1 excess; symmetric flips: ratio ~ 1)")
    L.append("\n2. Direction in the hottest three checks of each event (core) vs weakly hit checks (wings), pooled")
    for name, a in acc.items():
        L.append(f"  {name:>5}: {int(a[2]):>3} checks, excess 1->0 {a[0]:.3f}, 0->1 {a[1]:.3f}, ratio {a[0] / a[1]:.2f}")
    L.append("\n3. Fitted centre from rounds 0-500 vs 500-1000 after onset, against the calibrated 68% envelope radius")
    for r in res:
        sh = float(np.hypot(r["early"][0] - r["late"][0], r["early"][1] - r["late"][1]))
        L.append(f"  {r['event']:>12}: early ({r['early'][0]:.1f}, {r['early'][1]:.1f}) late ({r['late'][0]:.1f}, "
                 f"{r['late'][1]:.1f}) shift {sh:.2f}, r68 {cal[r['event']]['r68']:.2f}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_mechanism.txt"), "w").write(txt)
    json.dump(res, open(os.path.join(ROOT, "results/willow_mechanism.json"), "w"))


if __name__ == "__main__":
    main()
