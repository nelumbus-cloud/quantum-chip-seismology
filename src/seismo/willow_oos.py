"""Chronological out-of-sample test on real Willow d=29 events: does a chip-response map learned from
EARLY events predict LATER ones?

Model: per-site counts in the event's peak shot, q_j = b_j + (1 - 2 b_j) min(0.5, s chi_j F(|r_j - r0|; lam)),
power-law F. chi (per measure qubit, geometric mean fixed to 1, ridge penalty on log chi) is learned on
footprint-like events (>= 20% of sites elevated, hottest site < 40% of the excess) from blocks < SPLIT
(both bases; blocks are acquired sequentially), alternating per-event fits and per-site chi updates.
Test: every footprint-like event from blocks >= SPLIT is refitted (x0, y0, lam, s free) with chi = 1 and
with the learned chi (no parameters learned on the test events). Reports per-event delta log-likelihood,
sign test, and the gain scaled by the overdispersion phi (quasi-likelihood). Controls: chi with its site
labels permuted (same values, wrong places), and the reverse split (learn late, test early).

Run:  .venv/bin/python -m src.seismo.willow_oos
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import binomtest

ROOT = os.path.join(os.path.dirname(__file__), "../..")
SCAN = os.path.join(ROOT, "data/willow_scan")
N = 1002
SPLIT = 50
RIDGE = 2.0
LAMS = (0.7, 1.0, 1.5, 2.0, 3.0, 4.5, 6.0, 9.0, 12.0)
SG = np.geomspace(0.003, 0.5, 40)


def load():
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    xy = np.array(ev["site_xy"])
    out, cache = [], {}
    for e in ev["events"]:
        if e["frac_sites_elevated"] < 0.2 or e["hot_frac"] >= 0.4:
            continue
        if e["block"] not in cache:
            cache[e["block"]] = np.load(os.path.join(SCAN, f"{e['block']}.npz"))["site"].astype(float)
        site = cache[e["block"]]
        pk = e["shot"]
        lo, hi = max(0, pk - 2001), min(len(site), pk + 2001)
        quiet = np.setdiff1d(np.arange(lo, hi), np.arange(e["first"] - 5, e["last"] + 6))
        out.append(dict(block=e["block"], idx=int(e["block"][2:]), c=site[pk], b=np.clip(site[quiet].mean(0) / N, 1e-4, .5)))
    return xy, out


def geometry(xy):
    lo, hi = xy.min(0) - 2, xy.max(0) + 2
    X, Y = np.meshgrid(np.arange(lo[0], hi[0] + 1e-9, 0.5), np.arange(lo[1], hi[1] + 1e-9, 0.5), indexing="ij")
    gx, gy = X.ravel(), Y.ravel()
    D = np.hypot(xy[None, :, 0] - gx[:, None], xy[None, :, 1] - gy[:, None])
    return gx, gy, np.concatenate([1 / (1 + (D / l) ** 2) for l in LAMS])


def best_fit(c, b, G, chi):
    """max over (geometry row, s) of the binomial log-likelihood; returns (ll, row, s)."""
    Gc = G * chi[None]
    best = (-np.inf, 0, 0.0)
    for s in SG:
        q = np.clip(b + (1 - 2 * b) * np.minimum(0.5, s * Gc), 1e-9, 1 - 1e-9)
        ll = (c * np.log(q) + (N - c) * np.log(1 - q)).sum(1)
        k = int(ll.argmax())
        if ll[k] > best[0]:
            best = (float(ll[k]), k, float(s))
    return best


def learn_chi(evs, G, n_site, iters=6):
    chi = np.ones(n_site)
    for _ in range(iters):
        fits = [best_fit(e["c"], e["b"], G, chi) for e in evs]
        new = np.empty(n_site)
        for j in range(n_site):
            def nll(lc):
                tot = RIDGE * lc ** 2
                for e, (_, k, s) in zip(evs, fits):
                    q = np.clip(e["b"][j] + (1 - 2 * e["b"][j]) * min(0.5, s * np.exp(lc) * G[k, j]), 1e-9, 1 - 1e-9)
                    tot -= e["c"][j] * np.log(q) + (N - e["c"][j]) * np.log(1 - q)
                return tot
            new[j] = minimize_scalar(nll, bounds=(-3, 3), method="bounded").x
        chi = np.exp(new - new.mean())
    return chi


def phi_of(c, b, G, chi, k, s):
    q = b + (1 - 2 * b) * np.minimum(0.5, s * G[k] * chi)
    return float((((c - N * q) ** 2) / (N * q * (1 - q))).sum() / (len(c) - 4))


def evaluate(train, test, G, n_site, rng):
    chi = learn_chi(train, G, n_site)
    perm = chi[rng.permutation(n_site)]
    rows = []
    for e in test:
        l1, k1, s1 = best_fit(e["c"], e["b"], G, np.ones(n_site))
        lc, _, _ = best_fit(e["c"], e["b"], G, chi)
        lp, _, _ = best_fit(e["c"], e["b"], G, perm)
        rows.append((lc - l1, lp - l1, phi_of(e["c"], e["b"], G, np.ones(n_site), k1, s1)))
    return chi, np.array(rows)


def summary(tag, ntr, R):
    d, dp, phi = R[:, 0], R[:, 1], R[:, 2]
    k = int((d > 0).sum())
    kp = int((dp > 0).sum())
    return (f"{tag}: train {ntr} events, test {len(R)}; learned chi improves {k}/{len(R)} test events "
            f"(sign test p = {binomtest(k, len(R), 0.5, 'greater').pvalue:.3g}); total dLL {d.sum():.1f}, "
            f"quasi-LL (dLL/phi) {np.sum(d / np.maximum(phi, 1)):.1f}; permuted-chi control: {kp}/{len(R)} improved, "
            f"total dLL {dp.sum():.1f}")


def main():
    xy, evs = load()
    gx, gy, G = geometry(xy)
    rng = np.random.default_rng(0)
    early = [e for e in evs if e["idx"] < SPLIT]
    late = [e for e in evs if e["idx"] >= SPLIT]
    L = [f"footprint-like events: {len(evs)} ({len(early)} in blocks < {SPLIT}, {len(late)} later); ridge {RIDGE} on log chi"]
    chi, R = evaluate(early, late, G, len(xy), rng)
    L.append(summary("forward (learn early, test late)", len(early), R))
    chi_r, Rr = evaluate(late, early, G, len(xy), rng)
    L.append(summary("reverse (learn late, test early)", len(late), Rr))
    L.append("learned chi (early): " + " ".join(f"{v:.2f}" for v in chi))
    L.append("learned chi (late):  " + " ".join(f"{v:.2f}" for v in chi_r))
    L.append(f"correlation of the two independently learned chi maps (log): {np.corrcoef(np.log(chi), np.log(chi_r))[0, 1]:.2f}")
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_oos.txt"), "w").write(txt)
    json.dump(dict(chi_early=chi.tolist(), chi_late=chi_r.tolist(), forward=R.tolist(), reverse=Rr.tolist()),
              open(os.path.join(ROOT, "results/willow_oos.json"), "w"))


if __name__ == "__main__":
    main()
