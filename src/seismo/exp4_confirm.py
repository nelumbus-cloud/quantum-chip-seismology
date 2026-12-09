"""Event-aware decoding, the confirmatory run (paper Sec. IV C, Table I, App. D 1).

Reuses exp4_decode.shot unchanged, with fresh seeds and more shots (d = 7, 11, 15), and with the
analysis fixed before the run:

  primary    d = 11, amplitude >= 0.05 (three bins pooled): event-aware logical error rate below
             baseline. One-sided exact McNemar test on paired shots (a binomial test on the shots
             where exactly one of the two decoders fails).
  secondary  d = 7 and 15, the same test; per-bin rates; relative reduction of the logical error
             rate with a paired-bootstrap 95% interval; share of the baseline-to-oracle gap closed.

Run:  .venv-seismo/bin/python -m src.seismo.exp4_confirm    -> results/exp4_confirm.{txt,json}
      Heavy (about a day of CPU time); scripts/run_seismo.slurm runs it on a cluster node.
      CONFIRM_SCALE=0.01 scales all shot counts down for a quick test.
"""
from __future__ import annotations

import json
import os
import time
from multiprocessing import Pool

import numpy as np
from scipy.stats import binomtest

from .exp4_decode import AMP_BINS, shot

SCALE = float(os.environ.get("CONFIRM_SCALE", "1"))
N_SHOTS = {7: 4000, 11: 4000, 15: 1000}          # per amplitude bin
N_CAL, N_NULL = 400, 1000                        # calibration and burst-free shots per distance
SEED_NULL, SEED_CAL, SEED_RUN = 20_000_000, 30_000_000, 40_000_000
PRIMARY_D, PRIMARY_AMP = 11, 0.05
N_BOOT = 2000


def n(x):
    """Shot count scaled by CONFIRM_SCALE (at least 4)."""
    return max(4, int(round(x * SCALE)))


def paired_stats(rs, rng):
    """Logical error rates, one-sided McNemar test (event-aware better) and bootstrap interval of the reduction."""
    b = np.array([r["baseline"] for r in rs], bool)
    s = np.array([r["seismic"] for r in rs], bool)
    o = np.array([r["oracle"] for r in rs], bool)
    n10, n01 = int((b & ~s).sum()), int((~b & s).sum())   # shots where only baseline fails / only event-aware fails
    p = binomtest(n10, n10 + n01, 0.5, alternative="greater").pvalue if n10 + n01 else float("nan")
    idx = rng.integers(0, len(rs), (N_BOOT, len(rs)))
    bb, sb = b[idx].mean(1), s[idx].mean(1)
    rel = np.where(bb > 0, 1 - sb / np.where(bb > 0, bb, 1), np.nan)
    lo, hi = np.nanpercentile(rel, [2.5, 97.5]) if np.isfinite(rel).any() else (np.nan, np.nan)
    den = b.mean() - o.mean()
    return dict(n=len(rs), base=b.mean(), seis=s.mean(), orac=o.mean(), n10=n10, n01=n01, p=float(p),
                rel=1 - s.mean() / b.mean() if b.mean() > 0 else float("nan"), rel_lo=float(lo), rel_hi=float(hi),
                gap=(b.mean() - s.mean()) / den if den > 0 else float("nan"))


def fmt(tag, st):
    """One row of the output table."""
    return (f"{tag:>22} {st['n']:>6} {st['base']:>7.4f} {st['seis']:>7.4f} {st['orac']:>7.4f} "
            f"{st['n10']:>5}/{st['n01']:<5} {st['p']:>9.2e} {100 * st['rel']:>6.1f}% "
            f"[{100 * st['rel_lo']:>5.1f},{100 * st['rel_hi']:>5.1f}] {st['gap']:>6.2f}")


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    workers = int(os.environ.get("SLURM_CPUS_PER_TASK", os.cpu_count()))
    t = time.time()
    rows, calib = [], {}
    with Pool(workers) as pool:
        for d in sorted(N_SHOTS):
            nulls = pool.map(shot, [("null", d, SEED_NULL + 100_000 * d + i, None, 0, 0) for i in range(n(N_NULL))])
            thr = float(np.percentile(nulls, 99))
            cal = pool.map(shot, [("cal", d, SEED_CAL + 100_000 * d + i, (0.02, 0.4), 0, 0) for i in range(n(N_CAL))])
            ratios = [a / s for s, a, on, gn in cal if on and gn > thr and s > 1e-4]
            if not ratios:
                raise RuntimeError(f"d={d}: no calibration shot passed the threshold; kappa undefined")
            kappa = float(np.median(ratios))
            calib[d] = dict(thr=thr, kappa=kappa, n_ratios=len(ratios))
            print(f"d={d}: threshold {thr:.1f}, kappa {kappa:.3f} ({len(ratios)} cal shots) [{time.time() - t:.0f}s]",
                  flush=True)
            jobs = [("run", d, SEED_RUN + 1_000_000 * d + 100_000 * bi + i, ab, kappa, thr)
                    for bi, ab in enumerate(AMP_BINS) for i in range(n(N_SHOTS[d]))]
            for r, j in zip(pool.imap(shot, jobs, chunksize=4), jobs):
                r["bin"] = list(j[3])
                rows.append(r)
            print(f"d={d}: {len(jobs)} shots done [{time.time() - t:.0f}s]", flush=True)
            part = f"{root}/exp4_confirm{'' if SCALE == 1 else '_smoke'}.partial.json"
            json.dump(dict(calib=calib, rows=rows), open(part, "w"), default=float)   # checkpoint, in case the job times out

    rng = np.random.default_rng(1)
    hdr = (f"{'subset':>22} {'n':>6} {'base':>7} {'seis':>7} {'oracle':>7} {'b/s disc':>11} {'p (1-sided)':>9} "
           f"{'rel red':>7} {'95% CI':>13} {'gap':>6}")
    lines = [f"exp4 confirmation (fresh seeds, scale {SCALE}); calibration: "
             + ", ".join(f"d={d}: thr {c['thr']:.1f}, kappa {c['kappa']:.3f}" for d, c in calib.items()), "", hdr]
    stats = {}
    for d in sorted(N_SHOTS):
        for ab in AMP_BINS:
            rs = [r for r in rows if r["d"] == d and tuple(r["bin"]) == ab]
            stats[f"d{d}_{ab}"] = st = paired_stats(rs, rng)
            lines.append(fmt(f"d={d} amp {ab}", st))
        rs = [r for r in rows if r["d"] == d and r["bin"][0] >= PRIMARY_AMP]
        stats[f"d{d}_pooled"] = st = paired_stats(rs, rng)
        tag = f"d={d} amp>={PRIMARY_AMP}" + (" PRIMARY" if d == PRIMARY_D else "")
        lines += [fmt(tag, st), ""]
    pr = stats[f"d{PRIMARY_D}_pooled"]
    lines.append(f"PRIMARY (d={PRIMARY_D}, amp>={PRIMARY_AMP}): baseline {pr['base']:.4f} -> seismic {pr['seis']:.4f}, "
                 f"relative reduction {100 * pr['rel']:.1f}% [{100 * pr['rel_lo']:.1f}, {100 * pr['rel_hi']:.1f}], "
                 f"McNemar one-sided p = {pr['p']:.2e}  -> {'CONFIRMED' if pr['p'] < 0.01 else 'NOT confirmed'} at alpha 0.01")
    lines.append(f"(exp4 original: 0.092 -> 0.063, 32% reduction, p = 0.0026, n = 750)")
    lines.append(f"total {time.time() - t:.0f}s on {workers} workers")
    s = "\n".join(lines)
    print(s)
    suffix = "" if SCALE == 1 else "_smoke"
    if os.path.exists(f"{root}/exp4_confirm{suffix}.partial.json"):
        os.remove(f"{root}/exp4_confirm{suffix}.partial.json")
    open(f"{root}/exp4_confirm{suffix}.txt", "w").write(s)
    json.dump(dict(calib=calib, stats=stats, rows=rows), open(f"{root}/exp4_confirm{suffix}.json", "w"), default=float)


if __name__ == "__main__":
    main()
