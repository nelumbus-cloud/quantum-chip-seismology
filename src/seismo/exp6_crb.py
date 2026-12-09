"""Cramer-Rao bounds on the impact position (paper Fig. 6, App. A 3).

  A. background error rate p0: does a quieter chip locate better? (d = 11, impacts uniform on the patch)
  B. code distance d: impact at the patch center and median over the patch
  C. arrays of n x n distance-7 patches: median bound over impacts uniform on the chip

Bounds are converted from chip coordinates to qubit spacings (divided by 2).

Run:  .venv/bin/python -m src.seismo.exp6_crb      -> results/exp6_crb.{txt,json}
"""
from __future__ import annotations

import json
import os

import numpy as np

from .crb import pos_rms_crb, site_background, tile

LAM = 6.0       # footprint length (chip coordinates, i.e. 3 qubit spacings)
N_POST = 10     # post-onset cycles per site
KAPPA = 3.0     # event strength in detector units per unit of depolarizing amplitude: s = KAPPA * amp


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    out, L = {}, []
    rng = np.random.default_rng(0)

    # A: background error rate
    L.append("A. CRB on RMS position error (qubit spacings) vs physical error rate p0; d=11, "
             "impact uniform on patch, 10 post-onset rounds")
    L.append(f"{'p0':>7} {'mean bg rate':>12} | " + " ".join(f"{'amp=' + str(a):>10}" for a in (0.01, 0.02, 0.05, 0.1)))
    out["A"] = []
    pts = rng.uniform(0, 22, (100, 2))
    for p0 in (1e-4, 3e-4, 1e-3, 3e-3):
        sites, b = site_background(11, p0)
        row = []
        for a in (0.01, 0.02, 0.05, 0.1):
            v = np.median([pos_rms_crb(sites, b, N_POST, (x, y, KAPPA * a, LAM)) / 2 for x, y in pts])
            row.append(v)
        out["A"].append(dict(p0=p0, bg=float(b.mean()), crb=row))
        L.append(f"{p0:>7.0e} {b.mean():>12.4f} | " + " ".join(f"{v:>10.3f}" for v in row))

    # B: code distance
    L.append("\nB. CRB (spacings) vs code distance, p0=1e-3, amp=0.05; impact at patch centre / median over patch")
    out["B"] = []
    for d in (5, 7, 9, 11, 15, 21):
        sites, b = site_background(d, 1e-3)
        c = pos_rms_crb(sites, b, N_POST, (d, d, KAPPA * 0.05, LAM)) / 2
        m = np.median([pos_rms_crb(sites, b, N_POST, (x, y, KAPPA * 0.05, LAM)) / 2
                       for x, y in rng.uniform(0, 2 * d, (60, 2))])
        out["B"].append(dict(d=d, centre=c, median=m))
        L.append(f"  d={d:>2}: centre {c:.3f}   median over patch {m:.3f}")

    # C: arrays of patches (pitch = patch width 14 + gap 4)
    L.append("\nC. arrays of d=7 patches (gap 4), p0=1e-3, amp=0.05; impacts uniform over array area + margin 6")
    sites7, b7 = site_background(7, 1e-3)
    out["C"] = []
    pitch = 14 + 4.0
    for n in (1, 2, 3, 4, 5):
        S, B = tile(sites7, b7, [(i * pitch, j * pitch) for i in range(n) for j in range(n)])
        lo, hi = -6.0, n * pitch - 4 + 6
        v = np.array([pos_rms_crb(S, B, N_POST, (x, y, KAPPA * 0.05, LAM)) / 2
                      for x, y in rng.uniform(lo, hi, (150, 2))])
        out["C"].append(dict(n=n, median=float(np.median(v)), p90=float(np.percentile(v, 90)),
                             frac_below_1=float(np.mean(v < 1))))
        L.append(f"  {n}x{n} ({n * n * 2 * 7 * 7 - n * n} qubits): median {np.median(v):.3f}  p90 "
                 f"{np.percentile(v, 90):.3f}  fraction of chip with CRB<1 spacing {np.mean(v < 1):.2f}")

    s = "\n".join(L)
    print(s)
    open(f"{root}/exp6_crb.txt", "w").write(s)
    json.dump(out, open(f"{root}/exp6_crb.json", "w"), default=float, indent=1)


if __name__ == "__main__":
    main()
