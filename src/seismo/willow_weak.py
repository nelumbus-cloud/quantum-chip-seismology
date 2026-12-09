"""Are the 17 weaker extended Willow d=29 events (8-15 sigma) like the six large ones? (paper App. C 7)

Pooled tests, using the same per-event quantities as willow_physics for the large events:
  1. cross-fold: mean excess on chain-distant but 2D-near checks vs chain-distant, 2D-far checks;
  2. (error type is not tested here: the raw coincidence ratio is diluted by the event's own
     marginals and is not comparable to the detrended covariances of the large-event analysis);
  3. spatial spread: hottest check of each event, tested against a uniform distribution (repeats at
     one check would point to a faulty qubit rather than impacts);
  4. decay: whether the post-onset trace is better fit by a decay than by an on/off boxcar.
Event-level bootstrap gives 95% intervals for pooled ratios.

Run:  .venv/bin/python -m src.seismo.willow_weak    -> results/willow_weak.{txt,json}
"""
from __future__ import annotations

import json
import os

import numpy as np
from scipy.stats import chisquare

from .willow_physics import N_SITE, SCAN, Z_BIG, bits, coincidences, fit_decay, trace3

ROOT = os.path.join(os.path.dirname(__file__), "../..")


def one(e, xy):
    """Per-event quantities of one weaker event (cross-fold excess, hottest check, decay fit)."""
    d = np.load(os.path.join(SCAN, f"{e['block']}.npz"))
    raw, idx = d["raw"], list(d["raw_idx"])
    pk = e["shot"]
    if not all(s in idx for s in (pk - 3, pk - 2, pk - 1, pk)):
        return None
    B3, t0, base_site = trace3(e, raw, idx)
    pre = [bits(raw[idx.index(s)]) for s in range(pk - 3, pk - 1) if s in idx]
    w = B3[t0:t0 + 300]
    sp, spe, tl, tle = coincidences(w)
    bs = [coincidences(b) for b in pre]
    exc = w.mean(0) - base_site
    h = int(np.argmax(exc))
    d2 = np.hypot(*(xy - xy[h]).T)
    dc = np.abs(np.arange(N_SITE) - h).astype(float)
    fold, far = (dc >= 5) & (d2 <= 2.0), (dc >= 5) & (d2 > 4.0)
    y = B3[t0:].sum(1).astype(float)
    fits = fit_decay(y, float(base_site.sum()), np.arange(len(y), dtype=float))
    return dict(event=f"{e['block']}:{pk}", z=e["z_total"], hot=h,
                fold=float(exc[fold].mean()) if fold.any() else np.nan,
                far=float(exc[far].mean()) if far.any() else np.nan,
                time=tl / tle, time_base=sum(c[2] for c in bs) / max(sum(c[3] for c in bs), 1e-9),
                space=sp / spe, space_base=sum(c[0] for c in bs) / max(sum(c[1] for c in bs), 1e-9),
                dll_box=float(fits["recomb"][0] - fits["boxcar"][0]))


def main():
    ev = json.load(open(os.path.join(ROOT, "results/willow_events.json")))
    xy = np.array(ev["site_xy"])
    tax = json.load(open(os.path.join(ROOT, "results/taxonomy_willow_d29.json")))["events"]
    ext = {(t["block"], t["shot"]) for t in tax if t["cls"] == "extended"}
    groups = {"large": [], "weak": []}
    for e in ev["events"]:
        if (e["block"], e["shot"]) in ext:
            r = one(e, xy)
            if r:
                groups["large" if e["z_total"] >= Z_BIG else "weak"].append(r)
    rng = np.random.default_rng(0)
    L = ["Weaker (8-15 sigma) vs large (>=17 sigma) extended events on the Willow d=29 chain"]
    for g, R in groups.items():
        f = np.array([r["fold"] for r in R]); a = np.array([r["far"] for r in R])
        ok = np.isfinite(f) & np.isfinite(a)
        f, a = f[ok], a[ok]
        boot = [f[i].mean() / a[i].mean() for i in (rng.integers(len(f), size=len(f)) for _ in range(5000))
                if a[i].mean() > 0]
        hot = np.bincount([r["hot"] for r in R], minlength=N_SITE)
        L += [f"\n  {g}: n = {len(R)} (z {min(r['z'] for r in R):.1f}-{max(r['z'] for r in R):.1f})",
              f"    cross-fold: near/far excess {f.mean() / a.mean():.2f} [95% {np.percentile(boot, 2.5):.2f}, "
              f"{np.percentile(boot, 97.5):.2f}]; events with near > far: {int((f > a).sum())}/{len(f)}",
              f"    hottest check: {len(set(r['hot'] for r in R))} distinct of {len(R)}; most repeated {hot.max()}x; "
              f"uniformity p = {chisquare(hot).pvalue:.2f}",
              f"    decay preferred over on/off boxcar: {sum(r['dll_box'] > 0 for r in R)}/{len(R)}"]
    txt = "\n".join(L)
    print(txt)
    open(os.path.join(ROOT, "results/willow_weak.txt"), "w").write(txt)
    json.dump(groups, open(os.path.join(ROOT, "results/willow_weak.json"), "w"))


if __name__ == "__main__":
    main()
