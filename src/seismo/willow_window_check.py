"""Does Willow's longer shot length hide bursts from the counting? (paper App. C 6, the >= 45x bound)

The scan (100-shot rolling mean) and the per-check excess (200 shots after onset) are fixed in
shots, but Willow 105-qubit shots run up to T = 250 cycles against T <= 25-50 in 2022. A burst of
fixed wall-clock length therefore covers fewer shots on long Willow runs and is diluted. The
injection control of real_willow105_events used a 120-shot decay on T = 130 runs and skipped the
scan, so it validates long bursts only.

Here 2022-like impacts are injected into quiet stretches of real runs and put through the full
counting pipeline of the bound: scan z >= 5 near the injection, onset from the count series,
per-check excess over the next 200 shots, and the common rule (at least half of the checks with
per-cycle excess >= 0.035). Counting efficiency is measured on 2022 runs (reference) and on
Willow d = 5 and 7 runs at T = 50, 130, 250 for three burst lengths:

  equal    decay 120 shots, as in the injection control;
  worst    decay of a 2022 burst in Willow shots if Willow had no dead time between shots:
           tau_W = tau_22 * t_shot22 / (T * t_cyc). The 2022 decay is about 140 shots whatever T
           (3 to 50 cycles; printed below), so t_shot22 is dominated by overhead: >= 120 us is
           used (lower bound), t_cyc = 1.1 us. tau_W = 140 * 120 / (1.1 T) = 15273 / T shots;
  ms       a ~1 ms event (like the d=29 events): ~909 cycles, tau = max(1, 909 / T) shots.

The corrected bound uses effective exposures C * efficiency, with the Willow efficiency weighted by
the d >= 5 cycles at each T (each run mapped to the nearest tested T).

Run:  srun -p <partition> -c 32 --mem=60G .venv-seismo/bin/python -m src.seismo.willow_window_check
Out:  results/willow_window_check.{txt,json}
"""
from __future__ import annotations

import glob
import json
import os
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

from .real_google2022 import DATA as DATA22, ROOT
from .real_willow105 import DATA, WIN
from .real_willow105_events import N_NULLWIN, classify, onset_of, scan_z, setup, window_excess

A_THR, Z_DET = 0.035, 5.0
AMPS, LAMS = (0.05, 0.1, 0.2), (3.0, 6.0)
N_PER = int(os.environ.get("NPER", 30))
TAU22 = 140.0
WILLOW_T = {5: (50, 130, 250), 7: (130, 250)}
REF22 = ["surface_code_bX_d5_r25_center_5_5", "repetition_code_bZ_d25_r50_center_5_5"]
C22, C24 = 4.18e7, 8.52e8          # distance >= 5 cycles, from real_rates.py


def tau_of(scen, T):
    """Injected decay time in shots for a scenario at shot length T."""
    return {"equal": 120.0, "worst": 15273.0 / T, "ms": max(1.0, 909.0 / T), "ref": TAU22}[scen]


def group(args):
    """Inject a group of events of one kind into one run and count how many pass the full pipeline."""
    d, scen, T, amp, lam, seed = args
    rng = np.random.default_rng(seed)
    c, det, meta, sites, sel = setup(d)
    det3 = det[:, sel]
    nr = det3.shape[2]
    cnt0 = det.sum(1).astype(float)
    S, D = np.array(sites), np.array(meta["data_qubit_coords"], float)
    peaks0, _ = scan_z(cnt0, Z_DET)
    away = np.ones(len(cnt0), bool)
    for p in peaks0:
        away[max(0, p - 3000):p + 3000] = False
    tau = tau_of(scen, T)
    L = int(max(3 * WIN, np.ceil(6 * tau)))
    starts = np.nonzero(away[:len(cnt0) - L - WIN])[0]
    starts = starts[(starts > 3000) & away[np.minimum(starts + L, len(cnt0) - 1)]]
    st_null = np.nonzero(away[:len(cnt0) - WIN])[0]
    st_null = st_null[away[st_null + WIN - 1]]
    pq_all = det3[np.nonzero(away)[0]].mean((0, 2))
    nulls = np.array([window_excess(det3, np.arange(s0, s0 + WIN), pq_all)
                      for s0 in rng.choice(st_null, min(N_NULLWIN, len(st_null)), replace=False)])
    null_sd = np.clip(nulls.std(0), 1e-4, None)
    env = np.exp(-np.arange(L) / tau)[:, None]
    out = []
    for _ in range(N_PER):
        on = int(rng.choice(starts))
        c0 = S[rng.integers(len(S))] + rng.uniform(-1, 1, 2)
        pd_ = amp / (1 + (np.hypot(*(D - c0).T) / lam) ** 2)
        pm_ = amp / (1 + (np.hypot(*(S - c0).T) / lam) ** 2)
        F = np.zeros((L, len(S), nr), bool)
        for q in range(len(D)):
            e = rng.random((L, nr)) < pd_[q] * env
            for j in np.nonzero(np.abs(S - D[q]).sum(1) == 1)[0]:
                F[:, j, :] ^= e
        for j in range(len(S)):
            m = rng.random((L, nr)) < pm_[j] * env
            F[:, j, :] ^= m
            F[:, j, 1:] ^= m[:, :-1]
        old = det3[on:on + L].sum((1, 2)).astype(float)
        det3[on:on + L] ^= F
        cnt = cnt0.copy()
        cnt[on:on + L] += det3[on:on + L].sum((1, 2)) - old
        peaks, z = scan_z(cnt, Z_DET)
        hit = [p for p in peaks if on - 50 <= p <= on + L]
        rec = dict(scen=scen, T=T, tau=tau, amp=amp, lam=lam, detected=bool(hit), counted=False, frac=0.0, z=0.0)
        if hit:
            p = max(hit, key=lambda x: z[min(max(x - 50, 0), len(z) - 1)])
            on2 = onset_of(cnt, p)
            quiet = away.copy()
            quiet[max(0, on - 3000):on + L + 3000] = False
            qi = rng.choice(np.nonzero(quiet)[0], min(5000, int(quiet.sum())), replace=False)
            e = classify(det3, sites, on2, qi, null_sd)
            frac = float(np.mean(np.array(e["excess"]) >= A_THR))
            rec.update(frac=frac, counted=frac >= 0.5, z=float(z[min(max(p - 50, 0), len(z) - 1)]), cls=e["cls"])
        det3[on:on + L] ^= F                                   # restore
        out.append(rec)
    return dict(run=os.path.relpath(d, DATA) if os.path.realpath(d).startswith(os.path.realpath(DATA)) else os.path.basename(d), recs=out)


def first_run(dist, T):
    """First Willow run directory with the given distance and shot length."""
    m = sorted(glob.glob(f"{DATA}/d{dist}_at_*/*/r{T:02d}/detection_events.b8"))
    return os.path.dirname(m[0])


def main():
    e22 = json.load(open(f"{ROOT}/results/real_2022_events.json"))["events"]
    dec = defaultdict(list)
    for e in e22:
        if e["cls"] in ("extended", "two-fault") and e["zscan"] >= 8 and np.isfinite(e.get("decay", np.nan)):
            dec[e["rounds"]].append(e["decay"])
    jobs, k = [], 0
    for name in REF22:
        for a in AMPS:
            for l in LAMS:
                jobs.append((f"{DATA22}/{name}", "ref", 25, a, l, k)); k += 1
    for dist, Ts in WILLOW_T.items():
        for T in Ts:
            d = first_run(dist, T)
            for scen in ("equal", "worst", "ms"):
                for a in AMPS:
                    for l in LAMS:
                        jobs.append((d, scen, T, a, l, k)); k += 1
    workers = min(16, int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count())))
    with Pool(workers) as pool:
        G = pool.map(group, jobs, chunksize=1)
    R = [dict(r, run=g["run"]) for g in G for r in g["recs"]]

    L = ["Window-dilution check of the common-threshold count (>= half of checks with per-round excess >= "
         f"{A_THR}, scan z >= {Z_DET:g}), full pipeline on injected 2022-like impacts.",
         f"Impacts: power-law footprint, amp {AMPS}, lambda {LAMS} pitches, {N_PER} per cell, random centre.", "",
         "2022 decay (1/e, shots) of strong impact-like/two-fault events vs rounds per shot:"]
    for T in sorted(dec):
        L.append(f"   T = {T:>2}: median {np.median(dec[T]):>5.0f} shots (n = {len(dec[T])})")
    L += ["", f"{'data':>26} {'T':>4} {'scenario':>8} {'tau':>6} | {'detected':>8} {'counted':>8}   counted by (amp, lam)"]
    eff = {}
    keys = sorted({(r["run"], r["T"], r["scen"]) for r in R}, key=lambda x: (x[2] != "ref", x[0], x[1]))
    for run, T, scen in keys:
        rs = [r for r in R if r["run"] == run and r["T"] == T and r["scen"] == scen]
        cells = " ".join(f"{np.mean([r['counted'] for r in rs if r['amp'] == a and r['lam'] == l]):.2f}"
                         for a in AMPS for l in LAMS)
        eff[(run, T, scen)] = float(np.mean([r["counted"] for r in rs]))
        L.append(f"{run[-26:]:>26} {T:>4} {scen:>8} {rs[0]['tau']:>6.1f} | {np.mean([r['detected'] for r in rs]):>8.2f} "
                 f"{eff[(run, T, scen)]:>8.2f}   {cells}")
    e22_eff = float(np.mean([v for (run, T, s), v in eff.items() if s == "ref"]))

    # Willow efficiency weighted by d>=5 cycles per T (nearest tested T)
    cyc_T = defaultdict(float)
    for d in glob.glob(f"{DATA}/d[57]_at_*/*/r*/detection_events.b8"):
        dd = os.path.dirname(d)
        T = int(os.path.basename(dd)[1:])
        if T < 3:
            continue
        m = json.load(open(f"{dd}/metadata.json"))
        nb = None
        try:
            import stim
            nb = (stim.Circuit.from_file(f"{dd}/circuit_ideal.stim").num_detectors + 7) // 8
        except Exception:
            pass
        shots = os.path.getsize(d) // nb
        cyc_T[(m["distance"], T)] += shots * T
    tested = sorted({T for Ts in WILLOW_T.values() for T in Ts})
    pi_lo = 0.025 ** (1 / 10)
    L += ["", f"2022 reference counting efficiency (pooled): {e22_eff:.2f}"]
    out = dict(eff={f"{k[0]}|{k[1]}|{k[2]}": v for k, v in eff.items()}, eff2022=e22_eff, res=R)
    for scen in ("equal", "worst", "ms"):
        num = den = 0.0
        for (dist, T), cy in cyc_T.items():
            Ts = WILLOW_T[dist]
            Tn = min(Ts, key=lambda t: abs(t - T))
            v = [val for (run, t, s), val in eff.items() if s == scen and t == Tn and run.startswith(f"d{dist}_")]
            num += cy * v[0]
            den += cy
        ew = num / den
        rlo = pi_lo / (1 - pi_lo) * (C24 * ew) / (C22 * e22_eff)
        out[scen] = dict(eff_willow=ew, ratio_lb=rlo)
        L.append(f"   {scen:>5}: Willow efficiency (cycle-weighted) {ew:.2f}; corrected ratio lower bound "
                 f"{rlo:.0f}x (uncorrected 45.7x)")
    L.append(f"   d>=5 Willow cycles: {den:.3g} (real_rates: {C24:.3g})")
    txt = "\n".join(L)
    print(txt)
    open(f"{ROOT}/results/willow_window_check.txt", "w").write(txt)
    json.dump(out, open(f"{ROOT}/results/willow_window_check.json", "w"), default=float)


if __name__ == "__main__":
    main()
