"""Physics fingerprints of the six large Willow d=29 events (paper Sec. IV E, Fig. 5), from raw detection events.

Uses the raw shots kept around each large event (peak shot +-3) in data/willow_scan.
Cycles are contiguous within a shot; between shots the gap is unknown, so the decay fit
uses the peak shot (from onset) and the following shot (offset by one shot length, a lower bound).

1. Decay law of the per-cycle excess firing rate after onset: recombination 1/(1 + t/t_rec),
   exponential, and boxcar (on-off, like a defect or control glitch), Poisson likelihood with baseline from the
   pre-event shots. Reports best model, parameters and delta log-likelihoods.
2. Space-like vs time-like coincidences: a data-qubit error flips two chain-neighboring detectors
   in the same cycle (space-like); a measurement error flips one detector in two consecutive cycles
   (time-like). Observed coincidence counts in the event window over the count expected from the
   marginal per-detector rates (independence), compared with the same ratio in baseline shots.
3. Cross-fold test: per-site excess vs distance from the hottest site, measured either in 2D on the
   chip or along the chain. The snake folds, so the two differ; if the excess follows 2D distance
   (Spearman correlation), the event lives in the plane, not on the chain (rules out chain
   crosstalk and single-qubit faults). Also reports the excess on chain-distant (|di| >= 5) but
   physically near (2D <= 2) sites.
4. Basis split of events at several thresholds.

Run:  .venv/bin/python -m src.seismo.willow_physics    -> results/willow_physics.{txt,json}
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.optimize import minimize
from scipy.stats import spearmanr

ROOT = os.path.join(os.path.dirname(__file__), "../..")
SCAN = os.path.join(ROOT, "data/willow_scan")
N_DET, N_SITE, N_ROUND = 28056, 28, 1002
Z_BIG = 17.0


def bits(row):
    """Unpack one stored raw shot to detection events, cycles x sites."""
    return np.unpackbits(row, bitorder="little")[:N_DET].reshape(N_ROUND, N_SITE)


def fit_decay(y, base, t):
    """Poisson fits of y(t) ~ base + A g(t); returns {model: (loglik, params)}."""
    def nll(g):
        mu = np.clip(base + g, 1e-6, None)
        return -(y * np.log(mu) - mu).sum()
    out = {}
    best = None
    for tr in np.geomspace(5, 5000, 60):
        for kind, g0 in (("recomb", 1 / (1 + t / tr)), ("exp", np.exp(-t / tr)), ("boxcar", (t < tr).astype(float))):
            A = max((y - base).sum() / max(g0.sum(), 1e-9), 1e-6)
            r = minimize(lambda a: nll(a[0] * g0), [A], bounds=[(0, 50)])
            ll = -r.fun
            if kind not in out or ll > out[kind][0]:
                out[kind] = (ll, dict(A=float(r.x[0]), t_scale=float(tr)))
    return out


def coincidences(B):
    """Space-like (neighboring sites, same cycle) and time-like (same site, consecutive cycles) counts
    and their expectation if detectors fired independently at their own rates."""
    B = B.astype(float)
    p = B.mean(0)                                                    # per-site rate in this window
    sp = (B[:, :-1] * B[:, 1:]).sum()
    tl = (B[:-1] * B[1:]).sum()
    n = len(B)
    return sp, n * (p[:-1] * p[1:]).sum(), tl, (n - 1) * (p ** 2).sum()


def trace3(e, raw, idx):
    """Previous, peak and next shot concatenated (cycles x sites; the gap between shots is short, see
    willow_figure.py) and the onset index: first round where the 50-round mean reaches twice the baseline,
    refined to the best Poisson change point within +-50 rounds. Returns (B, onset, baseline per site)."""
    pk = e["shot"]
    pre = [bits(raw[idx.index(s)]) for s in range(pk - 3, pk - 1) if s in idx]
    base_site = np.mean([b.mean(0) for b in pre], 0)
    B = np.concatenate([bits(raw[idx.index(s)]) for s in (pk - 1, pk, pk + 1) if s in idx])
    tot = B.sum(1).astype(float)
    m50 = np.convolve(tot, np.ones(50) / 50, "valid")
    first = int(np.argmax(m50 >= 2 * base_site.sum()))
    cs = np.cumsum(tot)
    best, t0 = -np.inf, first
    for t in range(max(20, first - 50), min(len(tot) - 20, first + 50)):
        a, b_ = cs[t - 1], cs[-1] - cs[t - 1]
        m1, m2 = a / t, b_ / (len(tot) - t)
        ll = a * np.log(max(m1, 1e-9)) - a + b_ * np.log(max(m2, 1e-9)) - b_
        if ll > best:
            best, t0 = ll, t
    return B, t0, base_site


def main():
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    unc = os.path.join(ROOT, "results/willow_uncert.json")
    centres = {e["event"]: (e["x0"], e["y0"]) for e in json.load(open(unc))["events"]} if os.path.exists(unc) else {}
    xy = np.array(ev["site_xy"])
    big = sorted([e for e in ev["events"] if e["z_total"] >= Z_BIG], key=lambda e: -e["z_total"])
    L = ["1-3. per large event (rates per round summed over the 28 detectors)",
         f"{'event':>12} {'onset':>6} {'best':>7} {'t_scale':>7} {'dLL rec-exp':>11} {'dLL rec-box':>11} | "
         f"{'space x':>7} {'(base)':>6} {'time x':>6} {'(base)':>6} | {'rho 2D':>6} {'rho chain':>9} {'fold exc':>8} {'far exc':>8}"]
    res = []
    for e in big:
        d = np.load(os.path.join(SCAN, f"{e['block']}.npz"))
        raw, idx = d["raw"], list(d["raw_idx"])
        pk = e["shot"]
        B3, t0, base_site = trace3(e, raw, idx)
        pre = [bits(raw[idx.index(s)]) for s in range(pk - 3, pk - 1) if s in idx]
        base = float(base_site.sum())
        # 1. decay (from the corrected onset, across shot boundaries)
        y = B3[t0:].sum(1).astype(float)
        t = np.arange(len(y), dtype=float)
        fits = fit_decay(y, base, t)
        bk = max(fits, key=lambda k: fits[k][0])
        # 2. coincidences: event window = onset .. onset + 300 rounds of the peak shot
        w = B3[t0:t0 + 300]
        sp, spe, tl, tle = coincidences(w)
        bs = [coincidences(b) for b in pre]
        sp_b = sum(c[0] for c in bs) / max(sum(c[1] for c in bs), 1e-9)
        tl_b = sum(c[2] for c in bs) / max(sum(c[3] for c in bs), 1e-9)
        # 3. cross-fold
        exc = w.mean(0) - base_site
        h = int(np.argmax(exc))
        d2 = np.hypot(*(xy - xy[h]).T)
        dc = np.abs(np.arange(N_SITE) - h).astype(float)
        m = np.arange(N_SITE) != h
        r2, rc = spearmanr(-d2[m], exc[m])[0], spearmanr(-dc[m], exc[m])[0]
        fold = (dc >= 5) & (d2 <= 2.0)
        far = (dc >= 5) & (d2 > 4.0)
        fe = float(exc[fold].mean()) if fold.any() else np.nan
        fa = float(exc[far].mean()) if far.any() else np.nan
        name = f"{e['block']}:{pk}"
        L.append(f"{name:>12} {t0 - N_ROUND:>6} {bk:>7} {fits[bk][1]['t_scale']:>7.0f} {fits['recomb'][0] - fits['exp'][0]:>11.1f} "
                 f"{fits['recomb'][0] - fits['boxcar'][0]:>11.1f} | {sp / spe:>7.2f} {sp_b:>6.2f} {tl / tle:>6.2f} {tl_b:>6.2f} | "
                 f"{r2:>6.2f} {rc:>9.2f} {fe:>8.3f} {fa:>8.3f}")
        res.append(dict(event=name, onset3=int(t0) - N_ROUND, decay={k: v[1] | dict(ll=v[0]) for k, v in fits.items()}, best=bk,
                        space_ratio=sp / spe, space_ratio_base=sp_b, time_ratio=tl / tle, time_ratio_base=tl_b,
                        rho_2d=r2, rho_chain=rc, fold_exc=fe, far_exc=fa, hottest=h, excess=exc.tolist(),
                        trace=y.tolist(), base=base))
    L += ["  onset = round within the peak shot (negative: in the preceding shot); t_scale in rounds (~1 us each); 'space x' / 'time x' = observed / independent-expected coincidences in the",
          "  300 rounds after onset; rho = Spearman correlation of per-site excess with closeness to the hottest site",
          "  in 2D vs along the chain; fold exc = mean excess (firings/round) on chain-distant (|di|>=5) but 2D-near (<=2)",
          "  sites; far exc = chain-distant and 2D-far (>4).", "", "4. basis split (equal exposure, 100 blocks each)"]
    for thr in (8, 10, 14, Z_BIG):
        nx = sum(e["z_total"] >= thr and e["block"][0] == "X" for e in ev["events"])
        nz = sum(e["z_total"] >= thr and e["block"][0] == "Z" for e in ev["events"])
        L.append(f"  z >= {thr:>4}: X {nx:>3}  Z {nz:>3}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_physics.txt"), "w").write(txt)
    json.dump(dict(events=res), open(os.path.join(ROOT, "results/willow_physics.json"), "w"), default=float)


if __name__ == "__main__":
    main()
