"""Events in the surface-code patches of both releases, classified (paper Sec. IV D, Tables II-III, Fig. 4).

Runs on the Willow 105-qubit data and, with the argument 2022, on the 2022 Sycamore data. Every
event is characterized on the measure-qubit checks of the bulk cycles only (the final-cycle
detectors sit at data-qubit positions and are single, noisy detectors).

  1. find events: the burst scan of real_google2022 on the per-shot count, at z > 8 and at a
     looser z > 5 (events more than 2000 shots apart);
  2. per-check excess rate in the WIN shots after onset against quiet shots of the same run; its
     z-score uses the empirical SD of the same statistic over 200 random quiet windows of the run
     (a binomial SD is far too small: cycles are correlated and rates drift);
  3. culprit qubit from the hottest check's signature: its measure qubit if its lag-1
     self-covariance rises more than its co-firing with the checks of any adjacent data qubit,
     otherwise that data qubit. The culprit's neighborhood is the checks within Manhattan distance
     2 of a measure qubit (its CZs reach checks that share a data qubit with it) or distance 1 of a
     data qubit. Residual = elevated checks outside that neighborhood (paper App. A 6);
  4. classes:
       measure / data : at most 1 elevated residual check
       two-fault      : a residual of >= 2 checks absorbed by one more single qubit
       extended       : >= 3 elevated residual checks that no second single qubit explains
       unclear        : the rest (called "unresolved" in the paper; no real event fell here)
  5. per event: the hot check's signature, an excess-weighted centroid, and a decay time.

A shuffled-order control runs the same scan on a permuted count series (no event should appear).
The positive control (`control`) injects impacts, data-qubit faults and measurement faults into
quiet shots of real runs and classifies them (paper Table II, patch rows).

Run:  .venv-seismo/bin/python -m src.seismo.real_willow105_events            (~1 min on 32 cores)
      .venv-seismo/bin/python -m src.seismo.real_willow105_events control    (injection control, ~20 min)
      add the argument 2022 for the 2022 Sycamore data (results/real_2022_events*)
Out:  results/real_willow105_events.{txt,json}, results/real_willow105_events_control.{txt,json}
"""
from __future__ import annotations

import glob
import json
import os
import re
import zlib
from collections import Counter
from multiprocessing import Pool

import numpy as np

from .real_google2022 import DATA as DATA22, K_ROLL, ROOT, SEP
from .real_willow105 import DATA, WIN, load_dir
from .real_willow105_sites import cov

Z_LEVELS = (8.0, 5.0)
Z_SIG = 4.0          # per-check excess significance, in units of the empirical null SD
N_NULLWIN = 200     # random quiet windows per run for that null


def scan_z(cnt, zthr):
    """Event shots: peaks of the robust z-score of the 100-shot rolling count above zthr, at least SEP apart."""
    rm = np.convolve(cnt, np.ones(K_ROLL) / K_ROLL, "valid")
    med = np.median(rm)
    mad = 1.4826 * np.median(np.abs(rm - med))
    z = (rm - med) / mad
    peaks = []
    for i in np.argsort(z)[::-1]:
        if z[i] < zthr:
            break
        if all(abs(i - j) > SEP for j in peaks):
            peaks.append(int(i))
    return sorted(p + K_ROLL // 2 for p in peaks), z


def onset_of(cnt, peak):
    """Onset shot: walk back from the peak while the smoothed count stays above half its excess."""
    base = np.median(cnt)
    lo = max(0, peak - 600)
    sm = np.convolve(cnt[lo:peak + 100], np.ones(20) / 20, "same")
    i = peak - lo
    while i > 0 and sm[i - 1] > base + 0.5 * (sm.max() - base):
        i -= 1
    return lo + i


def decay_shots(cnt, on, base):
    """Shots after onset until the 20-shot smoothed excess falls below 1/e of its early peak."""
    seg = np.convolve(cnt[on:on + 3000] - base, np.ones(20) / 20, "same")
    pk = seg[:60].max()
    if pk <= 0:
        return float("nan")
    below = np.nonzero(seg[np.argmax(seg[:60]):] < pk / np.e)[0]
    return float(below[0]) if len(below) else float(len(seg))


def runname(d):
    """Short name of a run directory, for the output tables."""
    return os.path.relpath(d, DATA) if os.path.realpath(d).startswith(os.path.realpath(DATA)) else os.path.basename(d)


def meta_of(d, c):
    """Willow runs ship metadata.json. The 2022 runs do not: measure qubits are then the detector
    positions of bulk round 1, data qubits the remaining circuit qubits; distance / rounds / basis
    come from the directory name (e.g. surface_code_bX_d3_r05_center_3_5)."""
    if os.path.exists(f"{d}/metadata.json"):
        return json.load(open(f"{d}/metadata.json"))
    dc = c.get_detector_coordinates()
    meas = sorted({tuple(dc[i][:2]) for i in range(c.num_detectors) if dc[i][2] == 1})
    allq = sorted({tuple(v[:2]) for v in c.get_final_qubit_coordinates().values()})
    m = re.search(r"_b([XZ])_d(\d+)_r(\d+)_", os.path.basename(d))
    return dict(basis=m.group(1), distance=int(m.group(2)), rounds=int(m.group(3)),
                meas_qubit_coords=[list(q) for q in meas], data_qubit_coords=[list(q) for q in allq if q not in meas],
                code=os.path.basename(d).split("_code")[0])


def setup(d):
    """Load a run and index its bulk-cycle detectors as (check, cycle)."""
    c, det = load_dir(d)
    meta = meta_of(d, c)
    dc = c.get_detector_coordinates()
    co = [tuple(dc[i][:3]) for i in range(c.num_detectors)]
    idx = {k: i for i, k in enumerate(co)}
    sites = sorted(tuple(float(v) for v in m) for m in meta["meas_qubit_coords"])
    rounds = sorted({t for _, _, t in co})
    full = [t for t in rounds if all((a, b, t) in idx for a, b in sites)
            and t not in (rounds[0], rounds[-1])]      # bulk rounds only (the 2022 repetition code has full ends)
    sel = np.array([[idx[(a, b, t)] for t in full] for a, b in sites])
    return c, det, meta, sites, sel


def window_excess(det3, rows, pq):
    """Per-check excess rate of the given shots over the quiet rate pq."""
    return det3[rows].mean((0, 2)) - pq


def classify(det3, sites, on, quiet_idx, null_sd):
    """Classify the event with onset `on` (rules in the module docstring).

    det3: shots x checks x cycles; quiet_idx: quiet shots of the same run; null_sd: per-check SD of
    the WIN-shot excess over random quiet windows (empirical, so it includes correlations between
    cycles and slow drift).
    """
    W = np.arange(on, min(on + WIN, len(det3)))
    xb, xq = det3[W].astype(float), det3[quiet_idx].astype(float)
    pq = xq.mean((0, 2))
    ex = xb.mean((0, 2)) - pq
    zc = ex / null_sd
    sig = set(np.nonzero(zc > Z_SIG)[0].tolist())
    S = np.array(sites)
    h = int(np.argmax(zc))
    hot = sites[h]
    # Hot-check signature: time-like self pairs (measure qubit) vs co-firing with a data qubit's checks.
    d_self = cov(xb[:, h, 1:].ravel(), xb[:, h, :-1].ravel()) - cov(xq[:, h, 1:].ravel(), xq[:, h, :-1].ravel())
    d_nb, best_q = -1.0, None
    for dq in [(hot[0] + 1, hot[1]), (hot[0] - 1, hot[1]), (hot[0], hot[1] + 1), (hot[0], hot[1] - 1)]:
        o = [j for j, s_ in enumerate(sites) if j != h and abs(s_[0] - dq[0]) + abs(s_[1] - dq[1]) == 1]
        if not o:
            continue
        v = float(np.mean([cov(xb[:, h].ravel(), xb[:, j].ravel()) - cov(xq[:, h].ravel(), xq[:, j].ravel()) for j in o]))
        if v > d_nb:
            d_nb, best_q = v, dq
    if d_self >= d_nb or best_q is None:
        kind, qubit = "measure", hot
        near = set(np.nonzero(np.abs(S - np.array(hot)).sum(1) <= 2)[0].tolist())   # checks sharing a data qubit with it
    else:
        kind, qubit = "data", best_q
        near = set(np.nonzero(np.abs(S - np.array(best_q)).sum(1) <= 1)[0].tolist())
    resid = sig - near
    frac_sig = len(sig) / len(sites)
    second = None
    if len(resid) >= 2:   # can a SECOND single qubit (any measure qubit or data qubit) absorb the residual?
        D = [(a + da, b + db) for a, b in sites for da, db in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        hoods = [("measure", sites[j], set(np.nonzero(np.abs(S - np.array(sites[j])).sum(1) <= 2)[0].tolist()))
                 for j in resid]
        hoods += [("data", q, set(np.nonzero(np.abs(S - np.array(q)).sum(1) == 1)[0].tolist())) for q in set(D)]
        k2, q2, n2 = max(hoods, key=lambda h_: (len(resid & h_[2]), -len(h_[2])))
        if len(resid - n2) <= 1:
            second = [k2, list(q2)]
    if len(resid) >= 3 and second is None:
        cls = "extended"
    elif len(resid) >= 2 and second is not None:
        cls = "two-fault"
    elif len(resid) <= 1:
        cls = kind
    else:
        cls = "unclear"
    w = np.clip(ex, 0, None)
    cen = (S * w[:, None]).sum(0) / w.sum() if w.sum() > 0 else np.array([np.nan, np.nan])
    return dict(cls=cls, kind=kind, hot=list(hot), qubit=list(qubit), second=second, n_sig=len(sig), n_checks=len(sites),
                frac_sig=frac_sig, n_resid=len(resid), d_self=float(d_self), d_nb=float(d_nb), max_excess=float(ex.max()),
                max_z=float(zc.max()), centroid=cen.tolist(), excess=ex.tolist(), z=zc.tolist(),
                sites=[list(s_) for s_ in sites])


def analyze(d):
    """Scan one run (real and shuffled order) and classify every event."""
    c, det, meta, sites, sel = setup(d)
    cnt = det.sum(1).astype(float)
    run = runname(d)
    if sel.ndim < 2 or sel.shape[1] < 2:           # r01 has no bulk rounds: nothing to classify
        return dict(run=run, distance=meta["distance"], rounds=meta["rounds"], basis=meta["basis"],
                    n_shots=len(cnt), mean_cnt=float(cnt.mean()), events=[], shuf={str(z): 0 for z in Z_LEVELS})
    det3 = det[:, sel]
    base = float(np.median(cnt))
    rng = np.random.default_rng(zlib.crc32(d.encode()))
    out = dict(run=run, distance=meta["distance"], rounds=meta["rounds"], basis=meta["basis"], n_shots=len(cnt),
               mean_cnt=float(cnt.mean()), events=[], shuf={})
    peaks_lo, _ = scan_z(cnt, min(Z_LEVELS))
    _, z = scan_z(cnt, 1e9)
    for zt in Z_LEVELS:
        out["shuf"][str(zt)] = len(scan_z(rng.permutation(cnt), zt)[0])
    # empirical null for the per-check window excess: random quiet windows away from all candidates
    away = np.ones(len(cnt), bool)
    for p in peaks_lo:
        away[max(0, p - 3000):p + 3000] = False
    starts = np.nonzero(away[:len(cnt) - WIN])[0]
    starts = starts[away[starts + WIN - 1]]
    pq_all = det3[np.nonzero(away)[0]].mean((0, 2))
    nulls = np.array([window_excess(det3, np.arange(s0, s0 + WIN), pq_all)
                      for s0 in rng.choice(starts, min(N_NULLWIN, len(starts)), replace=False)])
    null_sd = np.clip(nulls.std(0), 1e-4, None)
    out["null_sd_med"] = float(np.median(null_sd))
    for p in peaks_lo:
        on = onset_of(cnt, p)
        quiet = np.ones(len(cnt), bool)
        quiet[max(0, on - 3000):on + 3000] = False
        qi = rng.choice(np.nonzero(quiet)[0], min(5000, int(quiet.sum())), replace=False)
        e = classify(det3, sites, on, qi, null_sd)
        zi = min(max(p - K_ROLL // 2, 0), len(z) - 1)
        e.update(peak=int(p), onset=int(on), zscan=float(z[zi]), decay=decay_shots(cnt, on, base),
                 count_excess=float(np.convolve(cnt[on:on + 60], np.ones(20) / 20, "valid").max() - base))
        out["events"].append(e)
    return out


def main(ds="willow"):
    if ds == "2022":
        dirs = sorted(os.path.dirname(p) for p in glob.glob(f"{DATA22}/*_code_*/detection_events.b8"))
        tag, out = "Google 2022 Sycamore surface (d3/d5) + repetition (d25) codes", "real_2022_events"
    else:
        dirs = sorted(os.path.dirname(p) for p in glob.glob(f"{DATA}/*/*/*/detection_events.b8"))
        tag, out = "Willow 105Q surface-code", "real_willow105_events"
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    with Pool(workers) as pool:
        R = pool.map(analyze, dirs, chunksize=1)
    ev = [dict(e, run=r["run"], rounds=r["rounds"], distance=r["distance"]) for r in R for e in r["events"]]
    cyc = sum(r["n_shots"] * r["rounds"] for r in R)
    lines = [f"{tag} events on measure-qubit checks only; per-check excess z > {Z_SIG} "
             f"in the {WIN} shots after onset; {len(R)} runs, {sum(r['n_shots'] for r in R)} shots, {cyc:.3g} cycles.", ""]
    for zt in Z_LEVELS:
        es = [e for e in ev if e["zscan"] >= zt]
        sh = sum(r["shuf"][str(zt)] for r in R)
        cc = Counter(e["cls"] for e in es)
        lines.append(f"scan z > {zt:g}: {len(es)} events (shuffled control {sh}); " +
                     ", ".join(f"{k} {v}" for k, v in sorted(cc.items())))
        for dd in sorted({e["distance"] for e in es}):
            ed = [e for e in es if e["distance"] == dd]
            cd = Counter(e["cls"] for e in ed)
            lines.append(f"   d={dd:<2} ({ed[0]['n_checks']:>2} checks): {len(ed):>3} events, median significant checks "
                         f"{np.median([e['n_sig'] for e in ed]):.0f} ({100 * np.median([e['frac_sig'] for e in ed]):.0f}%); "
                         + ", ".join(f"{k} {v}" for k, v in sorted(cd.items())))
        q = Counter(tuple(e["qubit"]) for e in es if e["cls"] in ("measure", "data"))
        lines.append("   single-qubit faults by qubit: " + ", ".join(
            f"{[e['cls'] for e in es if e['cls'] in ('measure', 'data') and tuple(e['qubit']) == x][0]}({x[0]:g},{x[1]:g}) x{v}"
            for x, v in q.most_common(8)))
    lines += ["", "Extended / two-fault / unclear events (z > 5):",
              f"{'run':>20} {'onset':>6} {'z':>5} {'class':>8} {'sig/checks':>10} {'resid':>5} {'hot':>9} "
              f"{'centroid':>13} {'max ex':>6} {'d self':>7} {'d nb':>7} {'decay':>6}"]
    for e in sorted((e for e in ev if e["cls"] in ("extended", "two-fault", "unclear")), key=lambda e: -e["zscan"]):
        lines.append(f"{e['run']:>20} {e['onset']:>6} {e['zscan']:>5.1f} {e['cls']:>8} {e['n_sig']:>4}/{e['n_checks']:<5} "
                     f"{e['n_resid']:>5} ({e['hot'][0]:g},{e['hot'][1]:g}){'':>2} ({e['centroid'][0]:5.1f},{e['centroid'][1]:5.1f}) "
                     f"{e['max_excess']:>6.3f} {e['d_self']:>7.4f} {e['d_nb']:>7.4f} {e['decay']:>6.0f}")
    txt = "\n".join(lines)
    print(txt)
    open(f"{ROOT}/results/{out}.txt", "w").write(txt)
    json.dump(dict(events=ev, cycles=cyc, shuf={r["run"]: r["shuf"] for r in R}), open(f"{ROOT}/results/{out}.json", "w"),
              default=float)


# ---------------------------------------------------------------- positive control (injection)
INJ_PER = 60                       # injections per (run, kind, amplitude)
INJ_AMPS = (0.02, 0.05, 0.1)       # peak error probability per qubit-round
INJ_LAMS = (1.5, 3.0)              # impact footprint scale in qubit pitches (power law, as forward.py)
KINDS = [("impact", 1.5), ("impact", 3.0), ("data", 0.0), ("measure", 0.0)]
INJ_TAU = 120.0                    # decay (shots), like the observed events


def inject_one(args):
    """Inject one known event into a quiet stretch of a real run and classify it."""
    d, kind, amp, lam, seed = args
    rng = np.random.default_rng(seed)
    c, det, meta, sites, sel = setup(d)
    det3 = det[:, sel].copy()
    cnt = det.sum(1).astype(float)
    S = np.array(sites)
    peaks, _ = scan_z(cnt, min(Z_LEVELS))
    away = np.ones(len(cnt), bool)
    for p in peaks:
        away[max(0, p - 3000):p + 3000] = False
    starts = np.nonzero(away[:len(cnt) - 4 * WIN])[0]
    on = int(rng.choice(starts))
    D = np.array(meta["data_qubit_coords"], float)
    nr = det3.shape[2]
    T = 3 * WIN
    env = np.exp(-np.arange(T) / INJ_TAU)[:, None]                    # shots x 1
    # physical error mechanisms (shots x rounds draws): a data-qubit error flips ALL its checks in
    # that round; a measurement error on a measure qubit flips its check in rounds t and t+1.
    if kind == "impact":                # phase errors near the epicenter hit data AND measure qubits
        c0 = S[rng.integers(len(S))] + rng.uniform(-1, 1, 2)
        pd_ = amp / (1 + (np.hypot(*(D - c0).T) / lam) ** 2)
        pm_ = amp / (1 + (np.hypot(*(S - c0).T) / lam) ** 2)
    elif kind == "data":
        k = rng.integers(len(D)); c0 = D[k]
        pd_ = amp * (np.arange(len(D)) == k); pm_ = np.zeros(len(S))
    else:
        k = rng.integers(len(S)); c0 = S[k]
        pd_ = np.zeros(len(D)); pm_ = amp * (np.arange(len(S)) == k)
    F = np.zeros((T, len(S), nr), bool)
    for q in np.nonzero(pd_)[0]:
        e = rng.random((T, nr)) < pd_[q] * env
        for j in np.nonzero(np.abs(S - D[q]).sum(1) == 1)[0]:
            F[:, j, :] ^= e
    for j in np.nonzero(pm_)[0]:
        m = rng.random((T, nr)) < pm_[j] * env
        F[:, j, :] ^= m
        F[:, j, 1:] ^= m[:, :-1]
    det3[on:on + T] ^= F
    away2 = away.copy()
    away2[max(0, on - 3000):on + 3000] = False
    st2 = np.nonzero(away2[:len(cnt) - WIN])[0]
    st2 = st2[away2[st2 + WIN - 1]]
    pq_all = det3[np.nonzero(away2)[0]].mean((0, 2))
    nulls = np.array([window_excess(det3, np.arange(s0, s0 + WIN), pq_all)
                      for s0 in rng.choice(st2, min(N_NULLWIN, len(st2)), replace=False)])
    qi = rng.choice(np.nonzero(away2)[0], 5000, replace=False)
    e = classify(det3, sites, on, qi, np.clip(nulls.std(0), 1e-4, None))
    return dict(run=runname(d), kind=kind, amp=amp, lam=lam, cls=e["cls"], n_sig=e["n_sig"],
                truth=list(map(float, c0)), centroid=e["centroid"])


def control(ds="willow"):
    """Positive control: classification of injected events (paper Table II)."""
    if ds == "2022":
        pick = [f"{DATA22}/surface_code_bX_d3_r25_center_5_5" if os.path.exists(f"{DATA22}/surface_code_bX_d3_r25_center_5_5")
                else f"{DATA22}/surface_code_bX_d3_r25_center_3_5",
                f"{DATA22}/surface_code_bX_d5_r25_center_5_5", f"{DATA22}/repetition_code_bZ_d25_r50_center_5_5"]
        out = "real_2022_events_control"
    else:
        pick = [os.path.join(DATA, r) for r in ("d3_at_q8_5/X/r130", "d5_at_q6_5/Z/r130", "d7_at_q6_7/X/r130")]
        out = "real_willow105_events_control"
    cells = [(r, k, lam, a) for r in pick for k, lam in KINDS for a in INJ_AMPS]
    jobs = [(r, k, a, lam, 1000 * i + j) for i, (r, k, lam, a) in enumerate(cells) for j in range(INJ_PER)]
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    with Pool(workers) as pool:
        R = pool.map(inject_one, jobs, chunksize=2)
    lines = ["Positive control: physical error mechanisms injected into quiet shots of the same runs, then classified as above.",
             "impact = data+measure errors with a power-law footprint (lam pitches, random centre); data = one data",
             f"qubit (flips all its checks together); measure = one measurement error (check flips in t and t+1); "
             f"decay {INJ_TAU:g} shots; {INJ_PER} per cell.", "",
             f"{'run':>20} {'kind':>12} {'amp':>5}  " + " ".join(f"{c:>9}" for c in ("extended", "two-fault", "unclear", "data", "measure"))]
    for r, k, lam, a in cells:
        cs = Counter(x["cls"] for x in R if x["run"] == runname(r) and x["kind"] == k and x["lam"] == lam and x["amp"] == a)
        n = sum(cs.values())
        tag = f"{k} {lam:g}" if k == "impact" else k
        lines.append(f"{runname(r)[-20:]:>20} {tag:>12} {a:>5.2f}  " + " ".join(f"{100 * cs.get(c, 0) / n:>8.0f}%"
                                                              for c in ("extended", "two-fault", "unclear", "data", "measure")))
    txt = "\n".join(lines)
    print(txt)
    open(f"{ROOT}/results/{out}.txt", "w").write(txt)
    json.dump(R, open(f"{ROOT}/results/{out}.json", "w"), default=float)


if __name__ == "__main__":
    import sys
    a = sys.argv[1:]
    ds = "2022" if "2022" in a else "willow"
    control(ds) if "control" in a else main(ds)
