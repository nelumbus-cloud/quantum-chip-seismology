"""StepLocator on real bursts: Google 2022 public QEC data (Zenodo 6804040).

Follows real_google2022.py, which found the bursts by scanning count series and gave aggregate
least-squares centres. Here we run the paper's actual estimator, inverse.StepLocator, unchanged:

  * background b_k per detector = its mean over quiet shots (all shots at least 3000 shots from
    any burst);
  * detection threshold per run = 99th percentile of single-shot gain on 1000 random quiet shots
    (FAR 1%), like exp2;
  * each shot in [onset, onset + W) gets an independent SINGLE-SHOT fit (power-law footprint,
    t0 free). We report the fraction detected, and the median and spread of the per-shot centres;
  * JOINT fit: the first J shots after onset are concatenated into one likelihood (same s across
    shots), giving one centre per event.

Coordinates are Google chip (row, col): neighbouring data qubits are sqrt(2) apart, versus 2 in
our stim units. Footprint widths LAMS are in chip units (1.5, 3, 6 chip ~= 2.1, 4.2, 8.5 stim).

Run:  .venv-seismo/bin/python -m src.seismo.real_steplocator   (about 10-20 min on 16 cores)
Out:  results/real_steplocator.{txt,json,png}
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np
import stim

from .inverse import StepLocator
from .real_google2022 import DATA, REP, ROOT, load

LAMS, SHAPE = (1.5, 3.0, 6.0), "power"
LO, HI, STEP = -8.0, 18.0, 1.0       # search grid (chip units); the chip is about 0..10
W, J = 300, 100                      # single-shot window and joint-fit length (shots after onset)
N_NULL, QUIET = 1000, 3000
_g = {}


def onset_of(cnt, peak):
    quiet = np.ones(len(cnt), bool)
    quiet[max(0, peak - QUIET):peak + QUIET] = False
    base, sd = np.median(cnt[quiet]), np.std(cnt[quiet])
    # walk BACK from the burst peak until the smoothed count returns to baseline (taking the first
    # crossing in a wide window let pre-burst noise blips set the onset hundreds of shots early)
    lo = max(0, peak - 800)
    sm = np.convolve(cnt[lo:peak + 300], np.ones(20) / 20, "same")
    i = min(peak - lo, len(sm) - 1)
    i = int(np.argmax(sm[max(0, i - 100):i + 100])) + max(0, i - 100)   # local maximum near the peak
    while i > 0 and sm[i - 1] > base + 2 * sd / np.sqrt(20):
        i -= 1
    return lo + i


def init(run, bursts):
    """Per-process setup for one run: detectors, quiet-shot background, locator."""
    if _g.get("run") == run:
        return _g
    c, det = load(run)
    dc = c.get_detector_coordinates()
    dcoords = np.array([dc[i][:3] for i in range(c.num_detectors)], float)
    quiet = np.ones(len(det), bool)
    for p in bursts:
        quiet[max(0, p - QUIET):p + QUIET] = False
    b = np.clip(det[quiet].mean(0), 1e-5, 0.5)
    nr = int(dcoords[:, 2].max()) + 1
    _g.clear()
    _g.update(run=run, det=det, dcoords=dcoords, b=b, nr=nr, quiet=np.nonzero(quiet)[0],
              loc=StepLocator(dcoords, b, nr))
    return _g


def fit_shot(args):
    run, bursts, i = args
    g = init(run, bursts)
    f = g["loc"].locate_refined(g["det"][i].astype(float), LO, HI, LAMS, SHAPE, step=STEP)
    return i, f.x0, f.y0, f.t0, f.s, f.lam, f.gain


def joint_fit(run, bursts, on):
    g = init(run, bursts)
    n = len(g["b"])
    rows = np.arange(on, min(on + J, len(g["det"])))
    dct = np.tile(g["dcoords"], (len(rows), 1))
    loc = StepLocator(dct, np.tile(g["b"], len(rows)), g["nr"])
    ev = g["det"][rows].reshape(-1).astype(float)
    f = loc.locate_refined(ev, LO, HI, LAMS, SHAPE, step=STEP)
    assert ev.size == n * len(rows)
    return dict(x=f.x0, y=f.y0, s=f.s, lam=f.lam, gain=f.gain)


def analyze(run, peaks, pool, rng):
    c, det = load(run)
    cnt = det.sum(1).astype(float)
    init(run, peaks)
    quiet = _g["quiet"]
    null_idx = rng.choice(quiet, min(N_NULL, len(quiet)), replace=False)
    nulls = pool.map(fit_shot, [(run, peaks, int(i)) for i in null_idx], chunksize=8)
    thr = float(np.percentile([r[6] for r in nulls], 99))
    dc = c.get_detector_coordinates()
    sites = np.unique(np.array([dc[i][:2] for i in range(c.num_detectors)]), axis=0)
    events = []
    for p in peaks:
        on = onset_of(cnt, p)
        idx = list(range(on, min(on + W, len(det))))
        rs = pool.map(fit_shot, [(run, peaks, i) for i in idx], chunksize=4)
        gains = np.array([r[6] for r in rs])
        detd = np.array([r for r in rs if r[6] > thr])
        ev = dict(peak=p, onset=on, thr=thr, n=len(rs), frac_det=float((gains > thr).mean()),
                  frac_det_first100=float((gains[:100] > thr).mean()))
        if len(detd) >= 3:
            xy = detd[:, 1:3]
            med = np.median(xy, 0)
            ev.update(single_med=med.tolist(), single_mad=(1.4826 * np.median(np.abs(xy - med), 0)).tolist(),
                      single_xy=xy.tolist(), single_lam_med=float(np.median(detd[:, 5])))
        ev["joint"] = joint_fit(run, peaks, on)
        events.append(ev)
    return dict(run=run, sites=sites.tolist(), thr=thr, null_gain_med=float(np.median([r[6] for r in nulls])),
                events=events)


def main():
    t = time.time()
    rng = np.random.default_rng(0)
    prev = json.load(open(f"{ROOT}/results/real_google2022.json"))
    runs = [(REP, [e["scan_peak"] for e in prev["rep"]["bursts"]])]
    runs += [(s["run"], s["bursts"]) for s in prev["surface"] if s["bursts"]]
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    out, lines = [], []
    hdr = (f"{'run':>36} {'onset':>7} {'det%':>5} {'det%100':>7} {'single-shot median (row,col) ±MAD':>34} "
           f"{'joint (row,col)':>16} {'lam':>4}")
    lines += [f"StepLocator on real bursts (power-law, lams {LAMS} chip units, FAR 1% per run from "
              f"{N_NULL} quiet shots; window {W} shots, joint fit over first {J})", "", hdr]
    for run, peaks in runs:
        with Pool(workers) as pool:
            r = analyze(run, peaks, pool, rng)
        out.append(r)
        for e in r["events"]:
            sm = (f"({e['single_med'][0]:5.1f},{e['single_med'][1]:5.1f}) ±({e['single_mad'][0]:.1f},{e['single_mad'][1]:.1f})"
                  if "single_med" in e else f"{'(<3 detected)':>30}")
            j = e["joint"]
            lines.append(f"{run.replace('_center', ''):>36} {e['onset']:>7} {100 * e['frac_det']:>5.0f} "
                         f"{100 * e['frac_det_first100']:>7.0f} {sm:>34} ({j['x']:5.1f},{j['y']:5.1f}) {j['lam']:>4.1f}")
        print(lines[-1], f"[{time.time() - t:.0f}s]", flush=True)
    txt = "\n".join(lines) + f"\n\ntotal {time.time() - t:.0f}s on {workers} workers"
    print(txt)
    open(f"{ROOT}/results/real_steplocator.txt", "w").write(txt)
    json.dump(out, open(f"{ROOT}/results/real_steplocator.json", "w"), default=float)
    plot(out, f"{ROOT}/results/real_steplocator.png")


def plot(out, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 2, figsize=(12, 5.6), constrained_layout=True)
    # left: repetition-code events, per-shot cloud + joint centre
    a = axs[0]
    rep = out[0]
    s = np.array(rep["sites"])
    a.scatter(s[:, 1], s[:, 0], marker="s", s=60, color="0.85", label="rep-code measure qubits")
    for k, e in enumerate(rep["events"]):
        col = f"C{k}"
        if "single_xy" in e:
            xy = np.array(e["single_xy"])
            a.scatter(xy[:, 1], xy[:, 0], s=6, alpha=0.35, color=col)
        a.plot(e["joint"]["y"], e["joint"]["x"], "X", ms=13, mec="k", color=col, label=f"onset {e['onset']} (joint)")
    a.set(xlim=(LO, HI), ylim=(LO, HI), aspect="equal", xlabel="col", ylabel="row",
          title="d=25 repetition code: single-shot StepLocator fits\n(dots: one per detected shot; X: joint fit)")
    a.legend(fontsize=7, loc="upper left")
    # right: surface-code patches and joint-fit impact positions
    a = axs[1]
    names = sorted({r["run"].split("center_")[1] for r in out[1:]})
    cmap = {n: f"C{i}" for i, n in enumerate(names)}
    for r in out[1:]:
        pos = r["run"].split("center_")[1]
        s = np.array(r["sites"])
        a.scatter(s[:, 1], s[:, 0], marker="s", s=25, color=cmap[pos], alpha=0.12)
        for e in r["events"]:
            ok = e.get("frac_det_first100", 0) >= 0.2
            a.plot(e["joint"]["y"], e["joint"]["x"], "o" if ok else "x", ms=7, color=cmap[pos], mec="k" if ok else None)
    for n in names:
        a.plot([], [], "s", color=cmap[n], label=f"patch centred {n.replace('_', ',')}")
    a.set(xlim=(LO, HI), ylim=(LO, HI), aspect="equal", xlabel="col", ylabel="row",
          title="surface-code bursts: joint StepLocator impact positions\n(o: >=20% of first 100 shots detected; x: weaker)")
    a.legend(fontsize=7, loc="upper left")
    fig.savefig(path, dpi=130)


if __name__ == "__main__":
    main()
