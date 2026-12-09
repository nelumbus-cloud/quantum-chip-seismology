"""Are Willow 105-qubit shots stored in acquisition order? Defines the shared Willow data loader.

Data: Google Quantum AI, "Quantum error correction below the surface code threshold" (Nature 2025),
Zenodo record 13273331, file google_105Q_surface_code_d3_d5_d7.zip (5.7 GB, CC BY 4.0,
md5 21fa6ad35b395d838ebcdbc92e364a12). Willow chip, with gap-engineered junctions
(McEwen et al. 2024) that should suppress quasiparticle bursts. Extract the detection_events.b8,
circuit_ideal.stim and metadata.json files into data/google_willow105/ (git-ignored).
14 patches (d=3 x9, d=5 x4, d=7 x1), X and Z bases, 15 cycle counts (1 to 250), 50k shots each:
420 runs, 21M shots.

Unlike the 2022 README, this release does not state that shots are stored in acquisition order.
The paper relies on temporal correlations that a random shot order would erase (Sec. IV D):
  * lag-1 autocorrelation of the per-shot detection count, with its z-score against a shuffled
    copy (about N(0, 1/sqrt(n)) under shuffling);
  * the burst scan of real_google2022 on the real order and on a shuffled order (control).
The 2022 surface-code runs go through the same code for comparison.

DATA, WIN and load_dir are reused by real_willow105_events.py and the scripts built on it.

Run:  .venv-seismo/bin/python -m src.seismo.real_willow105      (minutes on 32 cores)
Out:  results/real_willow105.{txt,json,png}
"""
from __future__ import annotations

import glob
import json
import os
import time
import zlib
from multiprocessing import Pool

import numpy as np
import stim

from .real_google2022 import DATA as DATA22, ROOT, SEP, Z_BURST, K_ROLL, scan

DATA = os.path.join(ROOT, "data/google_willow105/google_105Q_surface_code_d3_d5_d7")
WIN = 200           # shots after onset for the burst footprint


def load_dir(d):
    """Circuit and detection events of one run directory."""
    c = stim.Circuit.from_file(f"{d}/circuit_ideal.stim")
    det = stim.read_shot_data_file(path=f"{d}/detection_events.b8", format="b8", num_detectors=c.num_detectors)
    return c, det


def lag1(x):
    """Lag-1 autocorrelation of a series."""
    x = x - x.mean()
    v = (x * x).sum()
    return float((x[1:] * x[:-1]).sum() / v) if v > 0 else 0.0


def footprint(c, det, cnt, peak):
    """Excess per-site detection rate in the WIN shots after the burst onset vs the run median."""
    dc = c.get_detector_coordinates()
    xy = np.array([dc[i][:2] for i in range(c.num_detectors)])
    sites, inv = np.unique(xy, axis=0, return_inverse=True)
    inv = inv.ravel()
    nsite = np.bincount(inv)
    base = np.median(cnt)
    sm = np.convolve(cnt[max(0, peak - 600):peak + 100], np.ones(20) / 20, "same")
    i = min(600, peak) if peak >= 600 else peak
    while i > 0 and sm[i - 1] > base + 0.5 * (sm.max() - base):
        i -= 1
    on = max(0, peak - min(600, peak)) + i
    quiet = np.ones(len(cnt), bool)
    quiet[max(0, on - 3000):on + 3000] = False
    rate = lambda rows: np.bincount(inv, weights=det[rows].mean(0)) / nsite
    ex = rate(np.arange(on, min(on + WIN, len(cnt)))) - rate(np.nonzero(quiet)[0])
    exp_ = np.clip(ex, 0, None)
    return dict(onset=int(on), sites=sites.tolist(), excess=ex.tolist(),
                frac_sites_over_half=float((exp_ > 0.5 * exp_.max()).mean()) if exp_.max() > 0 else 0.0,
                max_excess=float(ex.max()), peak_count_excess=float(sm.max() - base))


def analyze(d):
    """Autocorrelation, bursts (real and shuffled order) and burst footprints of one run."""
    rng = np.random.default_rng(zlib.crc32(d.encode()))
    c, det = load_dir(d)
    cnt = det.sum(1).astype(float)
    sh = rng.permutation(cnt)
    z, bursts = scan(cnt)
    zs, bursts_sh = scan(sh)
    n = len(cnt)
    r1 = lag1(cnt)
    out = dict(run=os.path.relpath(d, os.path.dirname(os.path.dirname(os.path.dirname(d)))),
               n_shots=n, n_det=c.num_detectors, mean_cnt=float(cnt.mean()),
               lag1=r1, lag1_z=r1 * np.sqrt(n), lag1_shuf=lag1(sh),
               max_z=float(z.max()), bursts=bursts, max_z_shuf=float(zs.max()), bursts_shuf=bursts_sh,
               fano_roll=float(np.var(np.convolve(cnt, np.ones(K_ROLL) / K_ROLL, "valid"))
                               / (np.var(cnt) / K_ROLL)) if np.var(cnt) > 0 else float("nan"))
    try:
        m = json.load(open(f"{d}/metadata.json"))
        out.update(distance=m["distance"], rounds=m["rounds"], basis=m["basis"])
    except FileNotFoundError:
        pass
    out["footprints"] = [footprint(c, det, cnt, p) for p in bursts]
    return out


def footprint_stats(rs):
    """Footprint size (sites above half the max excess) and how often the same site is the hottest."""
    nsite, hot = [], {}
    for r in rs:
        for f in r["footprints"]:
            ex = np.clip(f["excess"], 0, None)
            nsite.append(int((ex > 0.5 * ex.max()).sum()) if ex.max() > 0 else 0)
            h = tuple(f["sites"][int(np.argmax(f["excess"]))])
            hot[h] = hot.get(h, 0) + 1
    top = sorted(hot.items(), key=lambda kv: -kv[1])[:3]
    return dict(sites_over_half_med=float(np.median(nsite)) if nsite else float("nan"),
                frac_over_half_med=float(np.median([f["frac_sites_over_half"] for r in rs for f in r["footprints"]]))
                if nsite else float("nan"),
                top_hot_sites=[[list(k), v] for k, v in top], n_distinct_hot=len(hot))


def summary(tag, rs):
    """Text summary over a set of runs."""
    n = sum(r["n_shots"] for r in rs)
    nb = sum(len(r["bursts"]) for r in rs)
    nbs = sum(len(r["bursts_shuf"]) for r in rs)
    lz = np.array([r["lag1_z"] for r in rs])
    fano = np.array([r["fano_roll"] for r in rs])
    return dict(tag=tag, runs=len(rs), shots=n, bursts=nb, bursts_shuf=nbs,
                runs_with_burst=sum(bool(r["bursts"]) for r in rs), bursts_per_Mshot=nb / n * 1e6,
                lag1_z_median=float(np.median(lz)), frac_lag1_z_gt3=float((lz > 3).mean()),
                fano_roll_median=float(np.nanmedian(fano)), **footprint_stats(rs))


def main():
    t = time.time()
    dirs24 = sorted(os.path.dirname(p) for p in glob.glob(f"{DATA}/*/*/*/detection_events.b8"))
    dirs22 = sorted(glob.glob(f"{DATA22}/surface_code_*"))
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    with Pool(workers) as pool:
        r24 = pool.map(analyze, dirs24, chunksize=2)
        r22 = pool.map(analyze, dirs22, chunksize=2)
    S = [summary("2022 Sycamore surface (d3/d5)", r22), summary("2024 Willow surface (d3/d5/d7)", r24)]
    for dd in (3, 5, 7):
        S.append(summary(f"   Willow d={dd}", [r for r in r24 if r.get("distance") == dd]))
    lines = [f"Burst scan, identical code for both datasets: rolling({K_ROLL}) robust z > {Z_BURST}, "
             f"bursts >{SEP} shots apart; control = same scan on a random shot order.",
             "Order check: lag-1 autocorrelation of per-shot counts (z = r*sqrt(n); ~N(0,1) if order is random);",
             "fano_roll = var(rolling-100 mean) / (var(count)/100); 1 if shots are independent.", "",
             f"{'dataset':>32} {'runs':>5} {'shots':>9} {'bursts':>6} {'shuf':>5} {'runs w/':>7} "
             f"{'/Mshot':>7} {'lag1 z med':>10} {'frac z>3':>8} {'fano med':>8}"]
    for s in S:
        lines.append(f"{s['tag']:>32} {s['runs']:>5} {s['shots']:>9} {s['bursts']:>6} {s['bursts_shuf']:>5} "
                     f"{s['runs_with_burst']:>7} {s['bursts_per_Mshot']:>7.2f} {s['lag1_z_median']:>10.1f} "
                     f"{s['frac_lag1_z_gt3']:>8.2f} {s['fano_roll_median']:>8.2f}")
    lines += ["", "Burst footprints (excess per-site rate in the 200 shots after onset vs quiet shots):",
              f"{'dataset':>32} {'sites>half-max':>14} {'frac of patch':>13} {'distinct hottest sites':>22}  top hottest (count)"]
    for s in S:
        lines.append(f"{s['tag']:>32} {s['sites_over_half_med']:>14.0f} {s['frac_over_half_med']:>13.2f} "
                     f"{s['n_distinct_hot']:>22}  " + ", ".join(f"({k[0]:g},{k[1]:g}) x{v}" for k, v in s["top_hot_sites"]))
    lines += ["", "Willow runs with a burst:"]
    for r in r24:
        for p, f in zip(r["bursts"], r["footprints"]):
            lines.append(f"   {r['run']:>32} shot {p:>6} (onset {f['onset']:>6})  +{f['peak_count_excess']:.1f} det/shot "
                         f"(mean {r['mean_cnt']:.1f})  max site excess {f['max_excess']:.3f}  "
                         f"sites >half-max {100 * f['frac_sites_over_half']:.0f}%")
    lines.append(f"\ntotal {time.time() - t:.0f}s on {workers} workers")
    txt = "\n".join(lines)
    print(txt)
    open(f"{ROOT}/results/real_willow105.txt", "w").write(txt)
    json.dump(dict(summary=S, willow=r24, sycamore=r22), open(f"{ROOT}/results/real_willow105.json", "w"),
              default=float)
    plot(r22, r24, f"{ROOT}/results/real_willow105.png")


def plot(r22, r24, path):
    """Diagnostic plot comparing 2022 and Willow runs (results/real_willow105.png)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(15, 4.5), constrained_layout=True)
    bins = np.linspace(-5, 60, 66)
    for rs, lab, col in ((r22, "2022 Sycamore", "C0"), (r24, "2024 Willow", "C3")):
        axs[0].hist(np.clip([r["max_z"] for r in rs], -5, 60), bins, alpha=0.5, color=col, label=lab, density=True)
        axs[0].hist(np.clip([r["max_z_shuf"] for r in rs], -5, 60), bins, histtype="step", color=col,
                    ls="--", density=True, label=f"{lab}, shuffled")
        axs[1].hist(np.clip([r["lag1_z"] for r in rs], -10, 60), np.linspace(-10, 60, 71), alpha=0.5, color=col,
                    label=lab, density=True)
    axs[0].axvline(Z_BURST, color="k", lw=0.8)
    axs[0].set(xlabel="max rolling-100 robust z per run", ylabel="density", title="burst statistic per run")
    axs[1].set(xlabel="lag-1 autocorrelation z of per-shot count", title="temporal order check")
    for a in axs[:2]:
        a.legend(fontsize=7)
    # right: count series of the Willow run with the largest max_z
    r = max(r24, key=lambda r: r["max_z"])
    c, det = load_dir(os.path.join(DATA, r["run"]))
    cnt = det.sum(1)
    rm = np.convolve(cnt, np.ones(K_ROLL) / K_ROLL, "valid")
    axs[2].plot(np.arange(len(rm)) + K_ROLL // 2, rm, lw=0.5, color="0.3")
    axs[2].set(xlabel="shot index", ylabel=f"det. events/shot (rolling {K_ROLL})",
               title=f"Willow run with largest burst statistic\n{r['run']} (max z {r['max_z']:.1f})")
    fig.savefig(path, dpi=130)


if __name__ == "__main__":
    main()
