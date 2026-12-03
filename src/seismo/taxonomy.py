"""One event taxonomy for all datasets, from syndromes alone.

Classes:
  extended       a correlated event spread over several checks with a spatial profile (impact-like)
  chip-wide      nearly every check elevated (an extent label; physically a footprint wider than the code)
  unresolved     no check individually elevated (too weak to classify)
  measure-qubit  one check elevated, errors time-like (the same check flips in consecutive rounds)
  data-qubit     the checks sharing one data qubit elevated together, errors space-like (co-firing)

Features of an event window W (rounds x checks, after onset) against background windows:
  excess per check e_j = mean W_j - b_j and its z-score; elevated = z > Z_EL and e_j > E_MIN;
  concentration = share of the excess on clearly raised checks (z > 2) carried by the hottest check
  plus its hottest data-qubit partner (a check that shares a data qubit with it);
  at the hottest check h, after per-check detrending (31-round moving average):
  d_time = change of lag-1 self covariance, d_space = change of covariance with that partner.
Rules (fixed before looking at real events; validated on simulation by `validate`):
  frac elevated >= CHIP_WIDE                    -> chip-wide
  concentration >= CONC, or at most the hottest check and its data-qubit partner elevated
                                                -> single-qubit: measure if d_time > d_space else data
  otherwise                                     -> extended

`classify` is generic: it takes the data-qubit adjacency (pairs of checks sharing a data qubit),
so the same function applies to repetition chains and surface-code patches.

Run:  .venv/bin/python -m src.seismo.taxonomy            (validation on the Willow chain + all d=29 events)
"""
from __future__ import annotations

import json
import os
from multiprocessing import Pool

import numpy as np
from scipy.ndimage import uniform_filter1d

ROOT = os.path.join(os.path.dirname(__file__), "../..")
Z_EL, E_MIN, CHIP_WIDE, CONC, WIN = 4.0, 0.01, 0.9, 0.6, 300


def _detr(B):
    B = B.astype(float)
    return B - uniform_filter1d(B, 31, axis=0, mode="nearest")


def classify(W, bg, pairs, sd=None, b=None):
    """W: event window (rounds x checks); bg: list of background windows (same layout);
    pairs: list of (i, j) checks sharing a data qubit; sd: EMPIRICAL standard deviation of each
    check's window-mean rate over quiet windows of the same length (binomial SDs are far too small
    on real data, where rounds are correlated and rates drift); b: background rate per check
    (default: from bg). Returns (class, features)."""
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


# ---------------------------------------------------------------- validation on the Willow chain
def _sim(args):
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
        # empirical null from per-shot counts of quiet shots of the same block (+-2000 shots), scaled
        # from a 1,002-round shot to the WIN-round window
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
