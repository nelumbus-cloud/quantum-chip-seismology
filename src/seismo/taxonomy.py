"""Event classifier for the distance-29 repetition chain (paper Sec. III E, App. A 6, Table II).

The surface-code patches use the classifier in real_willow105_events.py. Both follow the same
idea; this one works on a chain, where each data qubit is shared by two neighboring checks.

Classes:
  extended     a correlated event spread over several checks (impact-like)
  chip-wide    nearly every check elevated (an extent label: a footprint wider than the chain)
  measure      a fault of one measure qubit: its check flips in consecutive cycles (time-like)
  data         a fault of one data qubit: the two checks sharing it fire together (space-like)
  unresolved   no check individually elevated (too weak to classify)

Features of an event window W (cycles x checks, after onset), compared with quiet windows:
  excess e_j = mean of W_j minus the check's quiet rate b_j, and z_j = e_j / sd_j, where sd_j is the
  spread of the same statistic over quiet windows (an empirical null). A check is elevated when
  z_j > Z_EL and e_j > E_MIN.
  concentration = share of the clear excess (checks with z > 2) carried by the hottest check h and
  its hottest neighbor p (the check sharing a data qubit with h).
  d_time  = excess lag-1 self-covariance of h (raised by measurement errors);
  d_space = excess same-cycle covariance of h with p (raised by data-qubit errors).
  Both covariances are taken after removing a 31-cycle moving average from each check.

Rules (fixed before looking at real events, validated on simulation by `validate`):
  share elevated >= CHIP_WIDE                          -> chip-wide
  concentration >= CONC, or only h (and p) elevated    -> measure if d_time > d_space, else data
  otherwise                                            -> extended

Run:  .venv/bin/python -m src.seismo.taxonomy     -> results/taxonomy_willow_d29.{txt,json}
      Part A validates on simulated chain events; part B classifies the real d=29 events
      (needs data/willow_scan from willow_scan.py and results/willow_events.json).
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np
from scipy.ndimage import uniform_filter1d

ROOT = os.path.join(os.path.dirname(__file__), "../..")
Z_EL = 4.0        # elevated: z above this ...
E_MIN = 0.01      # ... and excess above this (per cycle)
CHIP_WIDE = 0.9   # share of elevated checks for the chip-wide label
CONC = 0.6        # concentration above which an event is single-qubit
WIN = 300         # event window (cycles after onset)


def _detr(B):
    """Subtract a 31-cycle moving average from each check (removes slow drifts)."""
    B = B.astype(float)
    return B - uniform_filter1d(B, 31, axis=0, mode="nearest")


def classify(W, bg, pairs, sd=None, b=None):
    """Classify one event.

    W:     event window, cycles x checks (0/1 detection events)
    bg:    list of quiet windows with the same layout (for the covariance baselines)
    pairs: (i, j) pairs of checks that share a data qubit
    sd:    empirical SD of each check's window-mean rate over quiet windows of the same length;
           a binomial SD is several times too small on hardware, where cycles are correlated and
           rates drift (binomial is used only if sd is None)
    b:     quiet rate of each check (default: from bg)
    Returns (class, features).
    """
    W = np.asarray(W, float)
    if b is None:
        b = np.mean([x.mean(0) for x in bg], 0)
    n = len(W)
    e = W.mean(0) - b
    if sd is None:
        sd = np.sqrt(np.maximum(b * (1 - b), 1e-6) / n)
    z = e / np.maximum(sd, 1e-9)
    elev = (z > Z_EL) & (e > E_MIN)
    h = int(np.argmax(e))
    partners = [j for i, j in pairs if i == h] + [i for i, j in pairs if j == h]
    p = max(partners, key=lambda j: e[j]) if partners else h
    sig = (z > 2) & (e > 0)                       # checks with a clear excess
    pos = e[sig].sum()
    conc = (e[h] + (e[p] if (p != h and sig[p]) else 0)) / max(pos, 1e-9)

    def cov(X, i, j, lag):
        """Covariance of check i with check j `lag` cycles later, after detrending."""
        r = _detr(X)
        return float((r[:len(r) - lag, i] * r[lag:, j]).mean())

    d_time = cov(W, h, h, 1) - np.mean([cov(x, h, h, 1) for x in bg])
    d_space = (cov(W, h, p, 0) - np.mean([cov(x, h, p, 0) for x in bg])) if p != h else 0.0
    f = dict(frac_elev=float(elev.mean()), conc=float(conc), d_time=d_time, d_space=d_space, hot=h, partner=p,
             excess=float(e.sum()))
    if not elev.any():
        c = "unresolved"
    elif f["frac_elev"] >= CHIP_WIDE:
        c = "chip-wide"
    elif conc >= CONC or (elev.sum() <= 2 and (elev.sum() == 1 or elev[[h, p]].all())):
        c = "measure" if d_time > d_space else "data"
    else:
        c = "extended"
    return c, f


# Validation on simulated events on the Willow chain (paper Table II, chain row)
def _sim(args):
    """One simulated chain shot with an impact, a measure-qubit fault or a data-qubit fault."""
    from .willow_deltaf import MQ, DQ, NS, ROUNDS, T0, circuit, event_probs
    kind, i = args
    rng = np.random.default_rng(10_000 * ["extended", "measure", "data"].index(kind) + i)
    p_m = np.zeros((ROUNDS, NS)); p_d = np.zeros((ROUNDS, len(DQ)))
    if kind == "extended":
        x0, y0 = rng.uniform(MQ.min(0), MQ.max(0))
        p_m, p_d = event_probs(x0, y0, rng.uniform(0.3, 1.5), rng.choice([1.5, 3.0]), 0.0)
    elif kind == "measure":
        p_m[T0:, rng.integers(NS)] = rng.uniform(0.03, 0.2)
    else:
        p_d[T0:, rng.integers(1, len(DQ) - 1)] = rng.uniform(0.02, 0.1)
    s = circuit(p_m, p_d).compile_detector_sampler(seed=int(rng.integers(2**31))).sample(1)[0].reshape(ROUNDS, NS)
    return kind, s


def validate(n=60):
    """Classify n simulated events of each kind; returns {true class: {assigned class: count}}."""
    from .willow_deltaf import NS, T0, circuit, ROUNDS, DQ
    z = np.zeros((ROUNDS, NS)), np.zeros((ROUNDS, len(DQ)))
    null = circuit(*z).compile_detector_sampler(seed=7).sample(60).reshape(60, ROUNDS, NS)
    bg = [x[1:T0 + 250] for x in null[:6]]
    wins = np.array([x[s0:s0 + WIN].mean(0) for x in null for s0 in (1, 99)])
    sd, b0 = wins.std(0), wins.mean(0)
    pairs = [(j, j + 1) for j in range(NS - 1)]
    jobs = [(k, i) for k in ("extended", "measure", "data") for i in range(n)]
    with Pool(min(30, os.cpu_count())) as pool:
        sims = pool.map(_sim, jobs)
    conf = {}
    for kind, s in sims:
        c, _ = classify(s[T0:T0 + WIN], bg, pairs, sd=sd, b=b0)
        conf.setdefault(kind, {}).setdefault(c, 0)
        conf[kind][c] += 1
    return conf


def willow_d29():
    """Classify every real d=29 event whose raw shots were kept by willow_scan."""
    from .willow_physics import bits, trace3
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))["events"]
    pairs = [(j, j + 1) for j in range(27)]
    events_by_block = {}
    for e in ev:
        events_by_block.setdefault(e["block"], []).append(e)
    rows = []
    for e in ev:
        d = np.load(os.path.join(ROOT, f"data/willow_scan/{e['block']}.npz"))
        raw, idx = d["raw"], list(d["raw_idx"])
        pk = e["shot"]
        if not all(s in idx for s in (pk - 3, pk - 2, pk - 1, pk, pk + 1)):
            continue
        B3, t0, _ = trace3(e, raw, idx)
        bg = [bits(raw[idx.index(s)]) for s in (pk - 3, pk - 2)]
        # Empirical null: spread of the per-shot rate over quiet shots within +-2000 shots of the
        # event (other events masked), scaled from a 1002-cycle shot to the WIN-cycle window.
        site = d["site"].astype(float) / 1002
        lo, hi = max(0, pk - 2000), min(len(site), pk + 2000)
        quiet = np.ones(hi - lo, bool)
        for o in events_by_block[e["block"]]:
            quiet[max(0, o["first"] - 5 - lo):max(0, o["last"] + 6 - lo)] = False
        q = site[lo:hi][quiet]
        sd = q.std(0) * np.sqrt(1002 / WIN)
        c, f = classify(B3[t0:t0 + WIN], bg, pairs, sd=sd, b=q.mean(0))
        rows.append(dict(block=e["block"], shot=pk, z=e["z_total"], cls=c, **f))
    return rows


def main():
    conf = validate(12 if os.environ.get("SEISMO_QUICK") == "1" else 60)
    L = ["A. validation on the simulated Willow d=29 chain (true class -> assigned class)"]
    for k, v in conf.items():
        L.append(f"  {k:>14}: " + ", ".join(f"{c} {m}" for c, m in sorted(v.items(), key=lambda x: -x[1])))
    rows = willow_d29()
    L.append(f"\nB. Willow d=29 events ({len(rows)} with raw data)")
    for thr, name in ((17, "large (z >= 17)"), (0, "all")):
        rs = [r for r in rows if r["z"] >= thr]
        cnt = {}
        for r in rs:
            cnt[r["cls"]] = cnt.get(r["cls"], 0) + 1
        L.append(f"  {name}: " + ", ".join(f"{c} {m}" for c, m in sorted(cnt.items(), key=lambda x: -x[1])))
    L.append(f"\n  {'event':>12} {'z':>5} {'class':>14} {'elev':>5} {'conc':>5} {'d_time':>7} {'d_space':>7} {'hot':>4}")
    for r in sorted(rows, key=lambda r: -r["z"]):
        L.append(f"  {r['block'] + ':' + str(r['shot']):>12} {r['z']:>5.1f} {r['cls']:>14} {r['frac_elev']:>5.2f} "
                 f"{r['conc']:>5.2f} {r['d_time']:>+7.3f} {r['d_space']:>+7.3f} {r['hot']:>4}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/taxonomy_willow_d29.txt"), "w").write(txt)
    json.dump(dict(validation=conf, events=rows), open(os.path.join(ROOT, "results/taxonomy_willow_d29.json"), "w"),
              default=float)


if __name__ == "__main__":
    main()
