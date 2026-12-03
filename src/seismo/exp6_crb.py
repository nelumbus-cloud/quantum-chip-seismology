"""Experiment 6: Cramer-Rao bounds on what syndromes can reveal about impacts.

  A. physical error rate p0: does a better (lower-noise) QEC machine make a better detector?
  B. code distance d (single patch, impact at centre / random on patch)
  C. multi-patch arrays (n x n patches of d=7, fixed patch pitch): CRB over impacts uniform on chip
  D. muon tracks: is the elongation of an inclined muon's footprint resolvable? CRB on projected
     length L and azimuth phi, converted to zenith angle for a substrate of thickness h and qubit
     pitch P (stated assumptions).

Run:  .venv/bin/python -m src.seismo.exp6_crb
"""
from __future__ import annotations

import json
import os

import numpy as np

from .crb import crb, fisher, g_line, pos_rms_crb, site_background, tile

LAM, N_POST, KAPPA = 6.0, 10, 3.0    # footprint length (coord units); post-onset rounds; s = KAPPA * amp
H_MM, PITCHES_MM = 0.525, (0.5, 1.0)  # substrate thickness; data-qubit pitch (data spacing = 2 coord units)


def main():
    root = os.path.join(os.path.dirname(__file__), "../../results")
    out, L = {}, []
    rng = np.random.default_rng(0)

    # ---- A: p0 scaling -------------------------------------------------------------------------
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

    # ---- B: code distance ------------------------------------------------------------------------
    L.append("\nB. CRB (spacings) vs code distance, p0=1e-3, amp=0.05; impact at patch centre / median over patch")
    out["B"] = []
    for d in (5, 7, 9, 11, 15, 21):
        sites, b = site_background(d, 1e-3)
        c = pos_rms_crb(sites, b, N_POST, (d, d, KAPPA * 0.05, LAM)) / 2
        m = np.median([pos_rms_crb(sites, b, N_POST, (x, y, KAPPA * 0.05, LAM)) / 2
                       for x, y in rng.uniform(0, 2 * d, (60, 2))])
        out["B"].append(dict(d=d, centre=c, median=m))
        L.append(f"  d={d:>2}: centre {c:.3f}   median over patch {m:.3f}")

    # ---- C: arrays -------------------------------------------------------------------------------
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

    # ---- D: muon tracks --------------------------------------------------------------------------
    L.append("\nD. muon track elongation: CRB on projected length L and azimuth phi (line source, 6 params)")
    L.append("   geometry: L_coord = 2 * h * tan(zenith) / pitch, h = 0.525 mm substrate")
    out["D"] = []
    for label, S, B, c in (("single d=11", *site_background(11, 1e-3), (11.0, 11.0)),
                           ("3x3 array d=7", *tile(sites7, b7, [(i * pitch, j * pitch) for i in range(3) for j in range(3)]), (25.0, 25.0))):
        for a in (0.05, 0.1, 0.3):
            for Lc in (1.0, 2.0, 4.0, 8.0, 12.0):
                F = fisher(S, B, N_POST, (c[0], c[1], 0.4, Lc, KAPPA * a, LAM), g_line)
                C = crb(F, [2, 3])
                sL, sphi = float(np.sqrt(C[1, 1])), float(np.degrees(np.sqrt(C[0, 0])))
                out["D"].append(dict(layout=label, amp=a, L=Lc, sigma_L=sL, sigma_phi_deg=sphi))
                zen = {P: float(np.degrees(np.arctan(Lc * P / (2 * H_MM)))) for P in PITCHES_MM}
                L.append(f"  {label:>14} amp={a:<4} L={Lc:>4} (zenith {zen[0.5]:>4.0f}° @0.5mm pitch, "
                         f"{zen[1.0]:>4.0f}° @1mm) sigma_L {sL:>7.2f}  L/sigma_L {Lc / sL:>6.2f}  sigma_phi {sphi:>7.1f}°")
    s = "\n".join(L)
    print(s)
    open(f"{root}/exp6_crb.txt", "w").write(s)
    json.dump(out, open(f"{root}/exp6_crb.json", "w"), default=float, indent=1)


if __name__ == "__main__":
    main()
