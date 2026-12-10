"""First look at bursts in Google's 2022 public QEC data; defines the shared burst scan.

Data: "Suppressing quantum errors by scaling a surface code logical qubit" (Google Quantum AI,
Nature 2023), Zenodo record 6804040, file google_qec3v5_experiment_data.zip (315.5 MB, CC BY 4.0,
md5 a7fd8b481c3087090093106382dc217d). A Sycamore-generation chip without gap engineering, so
impacts were frequent. Unzip it into data/google_qec3v5/ (git-ignored).

Shots are stored in acquisition order (the dataset README points to a high-energy event near shot
57775 of the distance-25 repetition code), so a burst that outlasts a shot appears as a run of
consecutive shots with high detection counts (paper Sec. IV D, App. C).

The scan settings (K_ROLL, Z_BURST, SEP), the data loader and the scan are reused by
real_willow105_events.py, which produces the paper's event lists. This module's own run is an
earlier, simpler characterization:
  A. distance-25 repetition code, 50 cycles, 500k shots: bursts in the per-shot count series, with
     onset, decay constant (in shots), per-site excess, and a least-squares power-law center
     with shot-bootstrap intervals;
  B. all surface-code runs (d = 3 and 5, 50k shots each): the same scan.

Run:  .venv/bin/python -m src.seismo.real_google2022
Out:  results/real_google2022.{txt,json,png}
"""
from __future__ import annotations

import glob
import json
import os
import zlib

import numpy as np
import stim
from scipy.optimize import curve_fit, least_squares

ROOT = os.path.join(os.path.dirname(__file__), "../..")
DATA = os.path.join(ROOT, "data/google_qec3v5")
# Root path as it was on the machine that produced the paper's results. Seeds built from it make
# the random null windows, and so every count, identical wherever the repository is cloned.
SEED_ROOT = "/home/sb2ek/quantum_research/src/seismo/../.."


def path_seed(d):
    """Random seed for a run directory d (under ROOT) that does not depend on the clone location."""
    return zlib.crc32(os.path.join(SEED_ROOT, os.path.relpath(d, ROOT)).encode())
REP = "repetition_code_bZ_d25_r50_center_5_5"
K_ROLL = 100           # rolling window (shots) for the burst scan
Z_BURST = 8.0          # robust z threshold on the rolling count for calling a burst
SEP = 2000             # minimum separation (shots) between distinct bursts
N_BOOT = 200           # bootstrap resamples for the center intervals


def load(name):
    """Circuit, detection events and observable flips of one run of the 2022 dataset."""
    d = os.path.join(DATA, name)
    c = stim.Circuit.from_file(f"{d}/circuit_ideal.stim")
    det = stim.read_shot_data_file(path=f"{d}/detection_events.b8", format="b8", num_detectors=c.num_detectors)
    return c, det


def scan(cnt):
    """Robust z-score of the rolling mean count per shot; returns (z, list of burst centers)."""
    rm = np.convolve(cnt, np.ones(K_ROLL) / K_ROLL, "valid")
    med = np.median(rm)
    mad = 1.4826 * np.median(np.abs(rm - med))
    z = (rm - med) / mad
    peaks = []
    for i in np.argsort(z)[::-1]:
        if z[i] < Z_BURST:
            break
        if all(abs(i - j) > SEP for j in peaks):
            peaks.append(int(i))
    return z, sorted(p + K_ROLL // 2 for p in peaks)


def fit_center(sites, ex):
    """Least-squares power-law footprint fitted to per-site excess rates; returns the center and fit."""
    peak = sites[np.argmax(ex)]
    res = lambda p: p[2] / (1 + (np.hypot(sites[:, 0] - p[0], sites[:, 1] - p[1]) / p[3]) ** 2) - ex
    f = least_squares(res, [*peak, max(ex.max(), 1e-3), 2.0], bounds=([-15, -15, 0, 0.2], [25, 25, 1, 30]))
    return f.x


def characterize(det, cnt, sites, inv, ev, rng):
    """Onset, decay, per-site excess and center (with bootstrap interval) of the burst near shot ev."""
    b = np.median(cnt[ev - 6000:ev - 1000])
    seg = np.convolve(cnt[ev - 3000:ev + 3000], np.ones(20) / 20, "same")
    on = ev - 3000 + int(np.argmax(seg > b + 25))
    post = np.convolve(cnt[on:on + 5000] - b, np.ones(20) / 20, "same")
    t = np.arange(len(post))
    try:
        (amp, tau), _ = curve_fit(lambda t, a, tau: a * np.exp(-t / tau), t[5:3000], post[5:3000], p0=(post[:20].mean(), 300))
    except RuntimeError:
        amp, tau = float(post[:20].mean()), float("nan")
    W = int(np.clip(2 * tau if np.isfinite(tau) else 200, 20, 1500))
    nsite = np.bincount(inv)
    rate = lambda rows: np.bincount(inv, weights=det[rows].mean(0)) / nsite
    base_rows, win_rows = np.arange(on - 6000, on - 1000), np.arange(on, on + W)
    rb, re = rate(base_rows), rate(win_rows)
    ex = np.clip(re - rb, 0, None)
    p = fit_center(sites, ex)
    boot = []
    for _ in range(N_BOOT):   # resample shots within the burst window and the baseline
        exb = np.clip(rate(rng.choice(win_rows, W)) - rate(rng.choice(base_rows, len(base_rows))), 0, None)
        boot.append(fit_center(sites, exb)[:2])
    boot = np.array(boot)
    lo, hi = np.percentile(boot, [16, 84], axis=0)
    inside = bool(sites[:, 0].min() <= p[0] <= sites[:, 0].max() and sites[:, 1].min() <= p[1] <= sites[:, 1].max())
    return dict(scan_peak=ev, onset=on, baseline=float(b), peak_excess=float(amp), tau_shots=float(tau), window=W,
                max_excess_rate=float(ex.max()), center=[float(p[0]), float(p[1])], lam=float(p[3]),
                center_lo=lo.tolist(), center_hi=hi.tolist(), inside_array=inside,
                frac_sites_over_half=float((ex > 0.5 * ex.max()).mean()), excess=ex.tolist())


def main():
    rng = np.random.default_rng(0)
    out, lines = {}, []
    # A. repetition code
    c, det = load(REP)
    cnt = det.sum(1).astype(float)
    dc = c.get_detector_coordinates()
    xy = np.array([dc[i][:2] for i in range(c.num_detectors)])
    sites, inv = np.unique(xy, axis=0, return_inverse=True)
    inv = inv.ravel()
    z, bursts = scan(cnt)
    evs = [characterize(det, cnt, sites, inv, ev, rng) for ev in bursts]
    out["rep"] = dict(n_shots=len(cnt), sites=sites.tolist(), bursts=evs, z=z[::50].tolist())
    lines += [f"A. {REP}: {len(cnt)} shots, {len(sites)} measure-qubit sites spanning "
              f"rows {sites[:, 0].min():g}-{sites[:, 0].max():g}, cols {sites[:, 1].min():g}-{sites[:, 1].max():g}",
              f"   baseline {np.median(cnt):.0f} detection events/shot; bursts = rolling({K_ROLL}) robust z > {Z_BURST}",
              f"{'onset':>8} {'peak +cnt':>9} {'tau(shots)':>10} {'max dRate':>9} {'centre (row,col) [16-84%]':>36} {'lam':>5} {'in array':>8}"]
    for e in evs:
        lines.append(f"{e['onset']:>8} {e['peak_excess']:>9.0f} {e['tau_shots']:>10.0f} {e['max_excess_rate']:>9.3f} "
                     f"  ({e['center'][0]:5.1f},{e['center'][1]:5.1f}) [{e['center_lo'][0]:5.1f}-{e['center_hi'][0]:5.1f},"
                     f"{e['center_lo'][1]:5.1f}-{e['center_hi'][1]:5.1f}] {e['lam']:>5.1f} {str(e['inside_array']):>8}")
    # B. surface-code runs
    lines += ["", f"B. surface-code runs (50k shots each): bursts with rolling({K_ROLL}) robust z > {Z_BURST}"]
    sc = []
    for d in sorted(glob.glob(f"{DATA}/surface_code_*")):
        name = os.path.basename(d)
        _, det_s = load(name)
        zs, bs = scan(det_s.sum(1).astype(float))
        sc.append(dict(run=name, n_shots=len(det_s), max_z=float(zs.max()), bursts=bs))
    hits = [s for s in sc if s["bursts"]]
    tot = sum(s["n_shots"] for s in sc)
    lines.append(f"   {len(sc)} runs, {tot} shots total; runs with a burst: {len(hits)}")
    for s in hits:
        lines.append(f"   {s['run']}: max z {s['max_z']:.1f}, burst near shot(s) {s['bursts']}")
    out["surface"] = sc
    txt = "\n".join(lines)
    print(txt)
    open(f"{ROOT}/results/real_google2022.txt", "w").write(txt)
    json.dump(out, open(f"{ROOT}/results/real_google2022.json", "w"), default=float)
    plot(cnt, sites, evs, f"{ROOT}/results/real_google2022.png")


def plot(cnt, sites, evs, path):
    """Diagnostic plot of the count series and burst footprints (results/real_google2022.png)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    n = len(evs)
    fig = plt.figure(figsize=(3.2 * max(n, 2), 6.4), constrained_layout=True)
    gs = fig.add_gridspec(2, max(n, 2))
    ax = fig.add_subplot(gs[0, :])
    rm = np.convolve(cnt, np.ones(K_ROLL) / K_ROLL, "valid")
    ax.plot(np.arange(len(rm)) + K_ROLL // 2, rm, lw=0.5, color="0.3")
    for e in evs:
        ax.axvline(e["onset"], color="C3", lw=0.8, alpha=0.6)
    ax.set(xlabel="shot index (acquisition order)", ylabel=f"detection events / shot\n(rolling {K_ROLL})",
           title="Google 2022 d=25 repetition code: burst events in the syndrome stream")
    for k, e in enumerate(evs):
        a = fig.add_subplot(gs[1, k])
        sc = a.scatter(sites[:, 1], sites[:, 0], c=e["excess"], s=90, cmap="viridis", marker="s")
        a.plot(e["center"][1], e["center"][0], "x", color="C3", ms=10, mew=2)
        a.set(xlim=(-2, 12), ylim=(-2, 12), aspect="equal", xlabel="col", ylabel="row",
              title=f"onset {e['onset']}\ntau {e['tau_shots']:.0f} shots")
        fig.colorbar(sc, ax=a, shrink=0.7, label="excess det. rate")
    fig.savefig(path, dpi=130)


if __name__ == "__main__":
    main()
