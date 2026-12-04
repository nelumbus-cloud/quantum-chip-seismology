"""Second round of mechanism and stability tests on the six large Willow d=29 events (R11).

A. Raw outcome inversion. [INVALID as implemented: data-qubit errors at the background rate (~1 per
   qubit per shot) change a check's ideal outcome mid-shot, so the majority 'ideal' is wrong after any
   data flip and p ~ 1 reflects a data error. Kept for the record; not used.] Detectors d_t = m_t XOR m_{t-1} fold: P(d=1) = 2p(1-p) <= 1/2 even if the
   per-round flip probability p of a measure qubit exceeds 1/2. Coherent dephasing between the
   Hadamards gives p = sin^2(theta/2), which exceeds 1/2 for theta in (pi/2, 3pi/2); symmetric readout
   misassignment saturates at p = 1/2. We compare RAW outcomes with each check's ideal value (constant
   within a shot here; taken as the majority outcome of the shot's rounds outside the burst) and report
   the largest 100-round mean of p per event, with its binomial 2-sigma lower edge.
B. Direction asymmetry, core vs wings. The 1->0 / 0->1 excess ratio of single-round deviations, pooled
   over the six events, separately on the hottest three checks of each event (core) and on the
   checks with smaller excess (wings). Pure Hadamard-window dephasing is symmetric at every amplitude.
C. Early vs late footprint. The localization fit (willow_uncert) on the first and second 500 rounds
   after onset, separately: a separable footprint A(t)F(r) gives the same centre; a wrapped phase,
   whose core fills in as theta decays, need not.

Run:  .venv/bin/python -m src.seismo.willow_mech2
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np

from . import willow_uncert as wu
from .willow_readout import NR, raw_shots

ROOT = os.path.join(os.path.dirname(__file__), "../..")
WIN, BURST = 100, 400


def one(e):
    from .willow_physics import trace3
    d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz"))
    B, t0, base = trace3(e, d["raw"], list(d["raw_idx"]))
    pk = e["shot"]
    seq = [pk - 1, pk, pk + 1]
    k, t = divmod(t0, 1002)
    shot = seq[min(k, 2)]
    m = raw_shots(e["block"], [shot])[shot]                      # rounds x 28
    lo, hi = t, min(NR, t + BURST)
    out = np.ones(NR, bool); out[lo:hi] = False
    ideal = (m[out].mean(0) > 0.5).astype(np.uint8)              # per-check ideal outcome
    wrong = (m != ideal).astype(float)
    # A: largest 100-round mean of p after onset
    best = (0.0, -1, -1)
    for j in range(m.shape[1]):
        for s in range(lo, max(lo + 1, min(NR, lo + 600) - WIN + 1), 10):
            p = wrong[s:s + WIN, j].mean()
            if p > best[0]:
                best = (float(p), j, s - lo)
    pA = best[0]
    # B: single-round deviations by direction, per check, in [lo, lo+300) vs quiet (outside burst)
    a, b, c = m[lo - 1 if lo > 0 else 0:], None, None
    def dev(r0, r1):
        r0 = max(1, r0); r1 = min(NR - 1, r1)
        A, Bm, C = m[r0 - 1:r1 - 1], m[r0:r1], m[r0 + 1:r1 + 1]
        dv = (A == C) & (Bm != A)
        return (dv & (A == 1)).sum(0), (A == 1).sum(0), (dv & (A == 0)).sum(0), (A == 0).sum(0)
    e10, n1, e01, n0 = dev(lo, lo + 300)
    q10, qn1, q01, qn0 = dev(1, NR - 1) if hi < NR else dev(1, max(2, lo))
    # C: early / late halves of detector counts after onset (3-shot trace)
    xy = np.array(json.load(open(os.path.join(ROOT, "results/willow_events.json")))["site_xy"])
    gx, gy = wu.grid(xy)
    npos = len(gx)
    D = np.hypot(xy[None, :, 0] - gx[:, None], xy[None, :, 1] - gy[:, None])
    G = np.concatenate([1 / (1 + (D / l) ** 2) for l in wu.LAMS])
    halves = []
    for r0, r1 in ((t0, t0 + 500), (t0 + 500, t0 + 1000)):
        cnt = B[r0:min(r1, len(B))].sum(0).astype(float)
        wu.N_ROUND = min(r1, len(B)) - r0
        _, kk, _ = wu.fit(cnt, base, xy, G)
        halves.append((float(gx[kk % npos]), float(gy[kk % npos])))
    return dict(event=f"{e['block']}:{pk}", pmax=pA, pmax_lo=pA - 2 * np.sqrt(pA * (1 - pA) / WIN),
                pmax_check=best[1], pmax_delay=best[2],
                dev=dict(e10=e10.tolist(), n1=n1.tolist(), e01=e01.tolist(), n0=n0.tolist(),
                         q10=q10.tolist(), qn1=qn1.tolist(), q01=q01.tolist(), qn0=qn0.tolist()),
                early=halves[0], late=halves[1])


def main():
    evs = json.load(open(os.path.join(ROOT, "results/willow_events.json")))["events"]
    big = sorted([e for e in evs if e["z_total"] >= 17], key=lambda e: -e["z_total"])
    with Pool(6) as pool:
        res = pool.map(one, big)
    cal = {c["event"]: c for c in json.load(open(os.path.join(ROOT, "results/willow_calib.json")))["calibrated"]}
    L = [f"A. Largest {WIN}-round mean raw flip probability p after onset (vs ideal outcome); > 0.5 rules out symmetric readout",
         f"  {'event':>12} {'p max':>6} {'2-sigma low':>11} {'check':>5} {'rounds after onset':>18}"]
    for r in res:
        L.append(f"  {r['event']:>12} {r['pmax']:>6.3f} {r['pmax_lo']:>11.3f} {r['pmax_check']:>5} {r['pmax_delay']:>18}")
    # B pooled core vs wings
    acc = {"core": np.zeros(4), "wing": np.zeros(4)}
    for r in res:
        d = {k: np.array(v, float) for k, v in r["dev"].items()}
        x10 = d["e10"] / np.maximum(d["n1"], 1) - d["q10"] / np.maximum(d["qn1"], 1)
        x01 = d["e01"] / np.maximum(d["n0"], 1) - d["q01"] / np.maximum(d["qn0"], 1)
        tot = (d["e10"] + d["e01"]) / np.maximum(d["n1"] + d["n0"], 1)
        order = np.argsort(-tot)
        core, wing = order[:3], order[3:]
        wing = wing[tot[wing] - (d["q10"] + d["q01"])[wing] / np.maximum((d["qn1"] + d["qn0"])[wing], 1) > 0.01]
        for name, idx in (("core", core), ("wing", wing)):
            acc[name] += [x10[idx].sum(), x01[idx].sum(), len(idx), 0]
    L.append("\nB. Excess single-round deviations by direction, pooled over events (summed per-check excess rates)")
    for name, v in acc.items():
        L.append(f"  {name:>5}: checks {int(v[2]):>3}, excess 1->0 {v[0]:.3f}, 0->1 {v[1]:.3f}, ratio {v[0] / v[1]:.2f}")
    L.append("\nC. Early (rounds 0-500 after onset) vs late (500-1000) fitted centre, against the calibrated 68% radius")
    for r in res:
        sh = float(np.hypot(r["early"][0] - r["late"][0], r["early"][1] - r["late"][1]))
        L.append(f"  {r['event']:>12}: early ({r['early'][0]:.1f}, {r['early'][1]:.1f}) late ({r['late'][0]:.1f}, "
                 f"{r['late'][1]:.1f}) shift {sh:.2f}  r68 {cal[r['event']]['r68']:.2f}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_mech2.txt"), "w").write(txt)
    json.dump(res, open(os.path.join(ROOT, "results/willow_mech2.json"), "w"))


if __name__ == "__main__":
    main()
