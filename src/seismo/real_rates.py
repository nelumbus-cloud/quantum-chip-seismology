"""Event rates across processor generations (paper Sec. IV D, Table IV, App. C 6).

  1. Exposure. Cycles per code distance for both releases, from the circuits and shot files.
     Runs with fewer than 3 cycles have no bulk cycle, which the classifier needs, and are
     excluded. Distance-3 patches almost never yield the extended label (paper Table II), so
     extended rates use distance >= 5 cycles only. Rates per qubit-cycle (all qubits of the patch)
     are given next to rates per cycle, since the codes cover different numbers of qubits.
  2. Common threshold. The scan statistic z is in units of each run's own noise, so z > 5 means a
     weaker event on Willow's quieter background. A physical rule instead: an event counts at
     amplitude a if at least half of its patch's measure-qubit checks show a per-cycle excess
     detection probability >= a (window: the 200 shots after onset, as in real_willow105_events).
     A threshold is usable only above both datasets' per-check noise: 4 x the median per-check
     null SD of the noisier dataset (the rule asks about the median check, and 4 SD is the
     classifier's own significance cut). Per-check null SDs come from the events (excess / z).
     This gives the "at least 45 times rarer" bound of the paper.
  3. Expectations. Expected extended counts in the Willow 105-qubit distance-5/7 exposure at the
     2022 rate (same rule and threshold) and at the Willow d=29 rate, with Poisson P(0).

Intervals: exact Poisson 95% limits from the chi-square distribution.

Inputs: results/real_2022_events.json, results/real_willow105_events.json, the run directories.
Run:  .venv-seismo/bin/python -m src.seismo.real_rates          (~1 min)
Out:  results/real_rates.{txt,json}
"""
from __future__ import annotations

import glob
import json
import os
from collections import defaultdict

import numpy as np
import stim
from scipy.stats import chi2, poisson

from .real_google2022 import DATA as DATA22, ROOT
from .real_willow105 import DATA

D29 = dict(cycles=2.0e10, extended=23, large=6, qubits=57)      # Willow d=29 chain (from willow_events.py and taxonomy.py)
A_GRID = [0.005, 0.01, 0.02, 0.03, 0.035, 0.04, 0.05, 0.08]
Z_SIG = 4.0


def ci(n, conf=0.95):
    """Exact Poisson confidence interval for a count n."""
    a = 1 - conf
    lo = 0.0 if n == 0 else chi2.ppf(a / 2, 2 * n) / 2
    return lo, chi2.ppf(1 - a / 2, 2 * n + 2) / 2


def exposure(dirs):
    """Cycles and qubit-cycles per code distance, skipping runs with no bulk cycle."""
    cyc, qcyc, runs = defaultdict(float), defaultdict(float), defaultdict(int)
    for d in dirs:
        c = stim.Circuit.from_file(f"{d}/circuit_ideal.stim")
        nb = (c.num_detectors + 7) // 8
        shots = os.path.getsize(f"{d}/detection_events.b8") // nb
        if os.path.exists(f"{d}/metadata.json"):
            m = json.load(open(f"{d}/metadata.json"))
            dist, rounds, nq = m["distance"], m["rounds"], len(m["data_qubit_coords"]) + len(m["meas_qubit_coords"])
        else:
            import re
            g = re.search(r"_d(\d+)_r(\d+)_", os.path.basename(d))
            dist, rounds = int(g.group(1)), int(g.group(2))
            nq = len(c.get_final_qubit_coordinates())
        if rounds < 3:                       # no bulk round once the first and last are dropped
            continue
        cyc[dist] += shots * rounds
        qcyc[dist] += shots * rounds * nq
        runs[dist] += 1
    return dict(cyc), dict(qcyc), dict(runs)


def null_sd(ev):
    """Median and 95th percentile of the per-check null SD over all events (excess / z)."""
    v = [x / z for e in ev for x, z in zip(e["excess"], e["z"]) if z > 0.5 and x > 0]
    return float(np.median(v)), float(np.percentile(v, 95))


def frac_above(e, a):
    """Share of an event's checks with excess >= a."""
    return float(np.mean(np.array(e["excess"]) >= a))


def main():
    e22 = json.load(open(f"{ROOT}/results/real_2022_events.json"))["events"]
    e24 = json.load(open(f"{ROOT}/results/real_willow105_events.json"))["events"]
    d22 = sorted(os.path.dirname(p) for p in glob.glob(f"{DATA22}/*_code_*/detection_events.b8"))
    d24 = sorted(os.path.dirname(p) for p in glob.glob(f"{DATA}/*/*/*/detection_events.b8"))
    c22, q22, r22 = exposure(d22)
    c24, q24, r24 = exposure(d24)
    big = lambda c: sum(v for k, v in c.items() if k >= 5)
    C22, C24, Q22, Q24 = big(c22), big(c24), big(q22), big(q24)
    sd22, sd24 = null_sd(e22), null_sd(e24)
    floor = Z_SIG * max(sd22[0], sd24[0])
    L = ["Rate denominators and a common detection threshold (2022 vs Willow).", "",
         "1. EXPOSURE (runs with bulk rounds only)",
         f"{'dataset':>12} {'d':>3} {'runs':>5} {'cycles':>10} {'qubit-cycles':>13}"]
    for name, c, q, r in (("2022", c22, q22, r22), ("Willow 105Q", c24, q24, r24)):
        for k in sorted(c):
            L.append(f"{name:>12} {k:>3} {r[k]:>5} {c[k]:>10.3g} {q[k]:>13.3g}")
    L.append(f"   distance >= 5: 2022 {C22:.3g} cycles ({Q22:.3g} qubit-cycles); Willow 105Q {C24:.3g} cycles "
             f"({Q24:.3g} qubit-cycles); Willow d=29 chain {D29['cycles']:.3g} cycles "
             f"({D29['cycles'] * D29['qubits']:.3g} qubit-cycles, {D29['qubits']} qubits)")

    # classifier-based rates (z > 5, distance >= 5), paper Table IV
    n22 = sum(1 for e in e22 if e["cls"] == "extended" and e["distance"] >= 5 and e["zscan"] >= 5)
    n24 = sum(1 for e in e24 if e["cls"] == "extended" and e["distance"] >= 5 and e["zscan"] >= 5)
    rows = [("2022 (d>=5)", n22, C22, Q22), ("Willow 105Q (d>=5)", n24, C24, Q24),
            ("Willow d=29", D29["extended"], D29["cycles"], D29["cycles"] * D29["qubits"]),
            ("Willow d=29, large", D29["large"], D29["cycles"], D29["cycles"] * D29["qubits"])]
    L += ["", "2. EXTENDED-EVENT RATES, classifier labels (scan z > 5; d=29: chain classifier), 95% Poisson CIs",
          f"{'dataset':>20} {'n':>4} {'per cycle':>28} {'per qubit-cycle':>28}"]
    rates = {}
    for name, n, c, q in rows:
        lo, hi = ci(n)
        rates[name] = dict(n=n, cycles=c, qubit_cycles=q, per_cycle=n / c, per_cycle_ci=[lo / c, hi / c],
                           per_qubit_cycle=n / q, per_qubit_cycle_ci=[lo / q, hi / q])
        L.append(f"{name:>20} {n:>4} {n / c:>9.2e} [{lo / c:.2e}, {hi / c:.2e}] {n / q:>9.2e} [{lo / q:.2e}, {hi / q:.2e}]")
    r22c, r29c = rates["2022 (d>=5)"], rates["Willow d=29"]
    L.append(f"   ratio 2022 / d=29: per cycle {r22c['per_cycle'] / r29c['per_cycle']:.0f}x, "
             f"per qubit-cycle {r22c['per_qubit_cycle'] / r29c['per_qubit_cycle']:.0f}x")
    L.append(f"   2022 d>=5 extended: 95% upper limit for Willow 105Q (0 events): "
             f"{ci(0)[1] / C24:.2e} per cycle, {ci(0)[1] / Q24:.2e} per qubit-cycle")

    # expectations in the Willow 105Q d>=5 exposure
    L += ["", "3. EXPECTED EXTENDED EVENTS IN THE WILLOW 105Q EXPOSURE (observed: 0)",
          f"{'at the rate of':>26} {'denominator':>22} {'expected':>9} {'P(0)':>8}"]
    exp = {}
    for nm, rr, key in (("2022 (d>=5)", r22c, "per_cycle"), ("2022 (d>=5)", r22c, "per_qubit_cycle"),
                        ("Willow d=29", r29c, "per_cycle"), ("Willow d=29", r29c, "per_qubit_cycle"),
                        ("Willow d=29, large", rates["Willow d=29, large"], "per_cycle"),
                        ("Willow d=29, large", rates["Willow d=29, large"], "per_qubit_cycle")):
        for den_name, den in ((("d>=5 cycles", C24), ("all cycles", sum(c24.values())))
                              if key == "per_cycle" else (("d>=5 qubit-cycles", Q24),)):
            mu = rr[key] * den
            exp[f"{nm} | {den_name}"] = dict(expected=mu, p0=float(poisson.pmf(0, mu)))
            L.append(f"{nm:>26} {den_name:>22} {mu:>9.2f} {poisson.pmf(0, mu):>8.2g}")

    # common physical threshold
    L += ["", "4. COMMON THRESHOLD: impact-like = >= half of the patch's checks with excess >= a (per round, 200-shot window)",
          f"   per-check null SD (median / 95th pct): 2022 {sd22[0]:.4f} / {sd22[1]:.4f};  Willow 105Q {sd24[0]:.4f} / {sd24[1]:.4f}",
          f"   usable thresholds: a >= {Z_SIG:g} x {max(sd22[0], sd24[0]):.4f} = {floor:.4f} (above both datasets' median-check noise)",
          f"{'a':>7} {'usable':>6} {'2022 n':>6} {'2022 rate/cycle':>28} {'105Q n':>6} {'105Q 95% UL/cycle':>17} "
          f"{'expected 105Q':>13} {'P(0)':>8} {'ratio LB (95%)':>14}"]
    common = []
    for a in A_GRID:
        m22 = sum(1 for e in e22 if e["distance"] >= 5 and e["zscan"] >= 5 and frac_above(e, a) >= 0.5)
        m24 = sum(1 for e in e24 if e["distance"] >= 5 and e["zscan"] >= 5 and frac_above(e, a) >= 0.5)
        lo, hi = ci(m22)
        ul24 = ci(m24)[1] / C24
        mu = m22 / C22 * C24
        lb = (lo / C22) / ul24 if m24 == 0 else float("nan")
        common.append(dict(a=a, usable=a >= floor, n2022=m22, rate2022=m22 / C22, rate2022_ci=[lo / C22, hi / C22],
                           n105=m24, ul105=ul24, expected105=mu, p0=float(poisson.pmf(m24, mu)), ratio_lb=lb))
        L.append(f"{a:>7.3f} {'yes' if a >= floor else 'no':>6} {m22:>6} {m22 / C22:>9.2e} [{lo / C22:.2e}, {hi / C22:.2e}] "
                 f"{m24:>6} {ul24:>17.2e} {mu:>13.1f} {poisson.pmf(m24, mu):>8.2g} {lb:>14.0f}")
    L += ["   ratio LB: lower 95% limit of the 2022 rate over the upper 95% limit of the Willow 105Q rate.",
          "   d=29 is not on this scale here (its events come from willow_events.py): applying the same rule there",
          "   needs per-check excess per round in the event window."]
    txt = "\n".join(L)
    print(txt)
    open(f"{ROOT}/results/real_rates.txt", "w").write(txt)
    json.dump(dict(exposure=dict(c2022=c22, c105=c24, q2022=q22, q105=q24), rates=rates, expected105=exp,
                   null_sd=dict(y2022=sd22, willow105=sd24), floor=floor, common=common),
              open(f"{ROOT}/results/real_rates.json", "w"), default=float, indent=1)


if __name__ == "__main__":
    main()
