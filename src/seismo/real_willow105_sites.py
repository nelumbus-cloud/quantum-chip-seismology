"""Recurring Willow hot spots: is the faulty qubit a measure qubit or a data qubit?

An early check that led to the classifier's two features (paper Sec. III E). real_willow105 found
that many Willow surface-code bursts are short episodes pinned to a few checks. A fault on one
qubit leaves a different syndrome signature depending on the qubit:

  * measure-qubit fault (readout error, dephasing between its Hadamards, frequency shift): its own
    detector fires in cycles t and t+1 (time-like pair). Expected: excess lag-1 self-covariance,
    no excess same-cycle covariance with neighboring checks.
  * data-qubit fault (bit or phase flip, T1): the 2-4 checks around that data qubit fire together
    in the same cycle (or adjacent cycles, depending on gate order). Expected: excess covariance
    between the hot check and the checks sharing that data qubit; self lag-1 at its quiet value.
  * leakage of the measure qubit: its outcomes become random, so its detector rate goes toward
    0.5 and the pattern is noisy rather than paired.

For every burst whose hottest check is a recurring one, the burst window (onset to onset + 200
shots) is compared with quiet shots of the same run:
  rate(h)             detection rate of the hot check h
  self_lag1           Cov(d_h,t, d_h,t+1)
  nb_same, nb_lag     max over data qubits q adjacent to h of the mean covariance between h and
                      the other checks adjacent to q, same cycle / +-1 cycle
Coordinates: Willow (row, col); data qubits have odd row+col, measure qubits even; a data qubit
touches the measure qubits at distance 1.

`cov` is reused by real_willow105_events.py.

Run:  .venv-seismo/bin/python -m src.seismo.real_willow105_sites    (needs results/real_willow105.json)
Out:  results/real_willow105_sites.{txt,json}
"""
from __future__ import annotations

import json
import os
from collections import defaultdict

import numpy as np

from .real_google2022 import ROOT
from .real_willow105 import DATA, WIN, load_dir

MIN_COUNT = 5    # a site is "recurring" if it is the hottest site of at least this many bursts


def cov(a, b):
    """Covariance of two arrays."""
    return float((a * b).mean() - a.mean() * b.mean())


def stats(det3, h, nbrs):
    """det3: shots x checks x rounds (bool). h: hot check index; nbrs: {data qubit: [check idx]}."""
    x = det3.astype(float)
    hs = x[:, h, :]
    out = dict(rate=float(hs.mean()), self_lag1=cov(hs[:, 1:].ravel(), hs[:, :-1].ravel()))
    best_same, best_lag, best_q = -1.0, -1.0, None
    for q, cs in nbrs.items():
        if not cs:
            continue
        same = np.mean([cov(hs.ravel(), x[:, c, :].ravel()) for c in cs])
        lag = np.mean([0.5 * (cov(hs[:, 1:].ravel(), x[:, c, :-1].ravel()) + cov(hs[:, :-1].ravel(), x[:, c, 1:].ravel()))
                       for c in cs])
        if same + lag > best_same + best_lag:
            best_same, best_lag, best_q = float(same), float(lag), q
    out.update(nb_same=best_same, nb_lag=best_lag, nb_q=list(best_q) if best_q else None)
    return out


def analyze(run, fp):
    """Signature statistics of the recurring hot check in each burst of one run."""
    c, det = load_dir(os.path.join(DATA, run))
    dc = c.get_detector_coordinates()
    co = np.array([dc[i][:3] for i in range(c.num_detectors)])
    meta = json.load(open(os.path.join(DATA, run, "metadata.json")))
    sites = sorted(tuple(float(v) for v in m) for m in meta["meas_qubit_coords"])
    rounds = sorted({t for _, _, t in co})
    # keep only rounds where every check has a detector (drop the first/last boundary rounds)
    idx = {(a, b, t): i for i, (a, b, t) in enumerate(co)}
    full = [t for t in rounds if all((a, b, t) in idx for a, b in sites)]
    sel = np.array([[idx[(a, b, t)] for t in full] for a, b in sites])          # checks x rounds
    det3 = det[:, sel]                                                          # shots x checks x rounds
    hot = tuple(float(v) for v in fp["sites"][int(np.argmax(fp["excess"]))])
    if hot not in sites:
        return None                              # hottest "site" is a final-round data-qubit detector
    h = sites.index(hot)
    nbrs = {}
    for dq in [(hot[0] + 1, hot[1]), (hot[0] - 1, hot[1]), (hot[0], hot[1] + 1), (hot[0], hot[1] - 1)]:
        nbrs[dq] = [sites.index(s) for s in sites if s != hot and abs(s[0] - dq[0]) + abs(s[1] - dq[1]) == 1]
    on = fp["onset"]
    win = np.arange(on, min(on + WIN, len(det)))
    quiet = np.ones(len(det), bool)
    quiet[max(0, on - 3000):on + 3000] = False
    qi = np.random.default_rng(0).choice(np.nonzero(quiet)[0], 5000, replace=False)
    b, q = stats(det3[win], h, nbrs), stats(det3[qi], h, nbrs)
    return dict(run=run, hot=list(hot), onset=on, burst=b, quiet=q, n_rounds=len(full))


def main():
    J = json.load(open(f"{ROOT}/results/real_willow105.json"))
    count = defaultdict(int)
    for r in J["willow"]:
        for f in r["footprints"]:
            count[tuple(f["sites"][int(np.argmax(f["excess"]))])] += 1
    rec = {s for s, n in count.items() if n >= MIN_COUNT}
    res = [analyze(r["run"], f) for r in J["willow"] for f in r["footprints"]
           if tuple(f["sites"][int(np.argmax(f["excess"]))]) in rec]
    res = [r for r in res if r is not None]
    lines = ["Recurring Willow hot sites: measure-qubit (time-like self pairs) vs data-qubit (co-firing with",
             "checks that share a data qubit) signature. Values are burst-window minus quiet-shot covariances.", "",
             f"{'site':>8} {'n':>3} {'d rate':>8} {'d self_lag1':>11} {'d nb_same':>9} {'d nb_lag':>9}  "
             f"{'self>nb in':>10}  {'rate in burst (med)':>19}"]
    summ = {}
    for s in sorted(rec, key=lambda s: -count[s]):
        rs = [r for r in res if tuple(r["hot"]) == tuple(float(v) for v in s)]
        if not rs:
            continue
        d = lambda k: np.array([r["burst"][k] - r["quiet"][k] for r in rs])
        dr, ds, dn, dl = d("rate"), d("self_lag1"), d("nb_same"), d("nb_lag")
        frac = float((ds > np.maximum(dn, dl)).mean())
        summ[str(s)] = dict(n=len(rs), d_rate=float(np.median(dr)), d_self_lag1=float(np.median(ds)),
                            d_nb_same=float(np.median(dn)), d_nb_lag=float(np.median(dl)), frac_self_dominant=frac,
                            burst_rate=float(np.median([r["burst"]["rate"] for r in rs])))
        lines.append(f"{str((int(s[0]), int(s[1]))):>8} {len(rs):>3} {np.median(dr):>8.3f} {np.median(ds):>11.4f} "
                     f"{np.median(dn):>9.4f} {np.median(dl):>9.4f}  {100 * frac:>9.0f}%  "
                     f"{summ[str(s)]['burst_rate']:>19.3f}")
    txt = "\n".join(lines)
    print(txt)
    open(f"{ROOT}/results/real_willow105_sites.txt", "w").write(txt)
    json.dump(dict(summary=summ, events=res), open(f"{ROOT}/results/real_willow105_sites.json", "w"), default=float)


if __name__ == "__main__":
    main()
