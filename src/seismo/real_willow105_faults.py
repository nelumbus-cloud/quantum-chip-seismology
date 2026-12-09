"""Are the four recurring Willow qubits really the source of most single-qubit faults? (paper Sec. IV D)

real_willow105_events attributes 78% of the 366 single-qubit events (scan z > 5) to four qubits:
measure qubit (6,6) and data qubits (6,7), (8,5), (10,9). Two tests that do not reuse the
classifier:

  1. Exclusion. Mask the checks that carry each faulty qubit's signature (a measure qubit: its own
     check; a data qubit: the checks adjacent to it), recompute the per-shot count over the
     remaining bulk-cycle checks, and rescan. If those qubits cause the events, the events
     attributed to them disappear, while events attributed to other qubits survive at about the
     same rate. The unmasked scan of the same bulk-cycle series is the reference, and a control
     masks the same number of random other checks in each run.
  2. Persistence in time. Split every run into its first and second half (shots are in
     acquisition order) and count each faulty qubit's events per half. A persistent fault fires
     in both halves of most runs that contain it. Also counts the patches in which each qubit
     recurs.

Run:  .venv-seismo/bin/python -m src.seismo.real_willow105_faults      (~1 min on 32 cores)
Out:  results/real_willow105_faults.{txt,json}
"""
from __future__ import annotations

import glob
import json
import os
import zlib
from collections import Counter
from multiprocessing import Pool

import numpy as np
from scipy.stats import binomtest

from .real_google2022 import ROOT
from .real_willow105 import DATA
from .real_willow105_events import scan_z, setup

Z = 5.0
MATCH = 300                       # shots: an event survives if a masked-scan peak lies this close
FAULTS = [("measure", (6.0, 6.0)), ("data", (6.0, 7.0)), ("data", (8.0, 5.0)), ("data", (10.0, 9.0))]


def signature_checks(sites, kind, q):
    """Indices of the checks that carry a qubit's signature (its own check, or the checks around a data qubit)."""
    S = np.array(sites)
    if kind == "measure":
        return [j for j, s in enumerate(sites) if tuple(s) == q]
    return list(np.nonzero(np.abs(S - np.array(q)).sum(1) == 1)[0])


def run_one(d):
    """Rescan one run with each faulty qubit masked and with random checks masked (control)."""
    c, det, meta, sites, sel = setup(d)
    run = os.path.relpath(d, DATA)
    if sel.ndim < 2 or sel.shape[1] < 2:
        return None
    det3 = det[:, sel]
    n = len(det3)
    per_check = det3.sum(2).astype(float)                    # shots x checks
    full = per_check.sum(1)
    masked = sorted({j for k, q in FAULTS for j in signature_checks(sites, k, q)})
    keep = np.setdiff1d(np.arange(len(sites)), masked)
    rng = np.random.default_rng(zlib.crc32(d.encode()))
    ctrl = rng.choice(keep, min(len(masked), max(0, len(keep) - 1)), replace=False) if len(masked) else np.array([], int)
    peaks_full, _ = scan_z(full, Z)
    peaks_mask, _ = scan_z(per_check[:, keep].sum(1), Z) if len(keep) else ([], None)
    peaks_ctrl, _ = scan_z(per_check[:, np.setdiff1d(np.arange(len(sites)), ctrl)].sum(1), Z)
    return dict(run=run, n=n, n_masked=len(masked), n_checks=len(sites), peaks_full=peaks_full,
                masked_sites=[list(sites[j]) for j in masked],
                peaks_mask=list(peaks_mask), peaks_ctrl=peaks_ctrl)


def survives(p, peaks):
    """Does an event at shot p still appear among the rescan's peaks?"""
    return any(abs(p - x) <= MATCH for x in peaks)


def main():
    dirs = sorted(os.path.dirname(p) for p in glob.glob(f"{DATA}/*/*/*/detection_events.b8"))
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    with Pool(workers) as pool:
        R = {r["run"]: r for r in pool.map(run_one, dirs, chunksize=1) if r}
    ev = [e for e in json.load(open(f"{ROOT}/results/real_willow105_events.json"))["events"]
          if e["zscan"] >= Z and e["run"] in R]
    label = lambda e: (e["cls"], tuple(e["qubit"])) if e["cls"] in ("measure", "data") else ("other", None)
    fault_set = set(FAULTS)

    # 1. exclusion: classified events, matched to the masked / control rescans
    rows = {"faulty": Counter(), "other, overlapping": Counter(), "other, disjoint": Counter()}
    for e in ev:
        r = R[e["run"]]
        if r["n_masked"] == 0:
            continue                                   # run's patch contains none of the four
        if label(e) in fault_set:
            g = "faulty"
        else:
            # does this event's own signature (its culprit's checks, or its significant checks for
            # extended/two-fault events) touch the masked checks?
            ms = {tuple(x) for x in r["masked_sites"]}
            if e["cls"] in ("measure", "data"):
                own = {tuple(e["sites"][j]) for j in signature_checks([tuple(x) for x in e["sites"]], e["cls"], tuple(e["qubit"]))}
            else:
                own = {tuple(e["sites"][j]) for j, z in enumerate(e["z"]) if z > 4}
            g = "other, overlapping" if own & ms else "other, disjoint"
        rows[g]["n"] += 1
        rows[g]["kept_masked"] += survives(e["peak"], r["peaks_mask"])
        rows[g]["kept_ctrl"] += survives(e["peak"], r["peaks_ctrl"])
    new_mask = sum(sum(not survives(p, R[k]["peaks_full"]) for p in R[k]["peaks_mask"]) for k in R if R[k]["n_masked"])

    # 2. persistence: events per half, per faulty qubit
    pers = {}
    for k, q in FAULTS:
        es = [e for e in ev if label(e) == (k, q)]
        runs = Counter(e["run"] for e in es)
        h1 = sum(e["peak"] < R[e["run"]]["n"] // 2 for e in es)
        h2 = len(es) - h1
        both = sum(1 for run in runs if any(e["peak"] < R[run]["n"] // 2 for e in es if e["run"] == run)
                   and any(e["peak"] >= R[run]["n"] // 2 for e in es if e["run"] == run))
        multi = sum(1 for run, m in runs.items() if m >= 2)
        p = binomtest(h1, len(es), 0.5).pvalue if es else float("nan")
        pers[f"{k}{q}"] = dict(n=len(es), first=h1, second=h2, p_equal=float(p), runs=len(runs), runs_multi=multi,
                               runs_both_halves=both, patches=len({e["run"].split("/")[0] for e in es}))

    L = [f"Recurring-fault checks on the Willow 105Q data (scan z > {Z}, events from real_willow105_events; "
         f"faulty qubits: " + ", ".join(f"{k} ({q[0]:g},{q[1]:g})" for k, q in FAULTS) + ")", "",
         "1. EXCLUSION: mask the faulty qubits' signature checks (measure: own check; data: adjacent checks), rescan.",
         f"   control: mask the same number of random other checks. An event survives if a rescan peak is within {MATCH} shots.",
         f"{'events attributed to':>22} {'n':>5} {'survive masking':>16} {'survive control':>16}"]
    names = {"faulty": "the four faulty qubits", "other, overlapping": "other, sharing a check",
             "other, disjoint": "other, disjoint checks"}
    for g in rows:
        c = rows[g]
        L.append(f"{names[g]:>22} {c['n']:>5} "
                 f"{c['kept_masked']:>8} ({100 * c['kept_masked'] / max(c['n'], 1):>3.0f}%) "
                 f"{c['kept_ctrl']:>8} ({100 * c['kept_ctrl'] / max(c['n'], 1):>3.0f}%)")
    L.append(f"   new peaks that appear only after masking: {new_mask}")
    L += ["", "2. PERSISTENCE: events of each faulty qubit in the first vs second half of each run (acquisition order).",
          f"{'qubit':>16} {'events':>6} {'1st half':>8} {'2nd half':>8} {'p(equal)':>8} {'runs':>5} "
          f"{'runs >=2 ev':>11} {'of those, both halves':>21} {'patches':>7}"]
    for name, v in pers.items():
        L.append(f"{name:>16} {v['n']:>6} {v['first']:>8} {v['second']:>8} {v['p_equal']:>8.2f} {v['runs']:>5} "
                 f"{v['runs_multi']:>11} {v['runs_both_halves']:>21} {v['patches']:>7}")
    txt = "\n".join(L)
    print(txt)
    open(f"{ROOT}/results/real_willow105_faults.txt", "w").write(txt)
    json.dump(dict(exclusion={g: dict(c) for g, c in rows.items()}, new_peaks_after_mask=new_mask, persistence=pers),
              open(f"{ROOT}/results/real_willow105_faults.json", "w"), default=float)


if __name__ == "__main__":
    main()
