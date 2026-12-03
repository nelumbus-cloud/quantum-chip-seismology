# QEC chip seismology

**Idea.** A running surface code measures syndromes all the time, and today they are used only to
correct errors. Particle impacts (cosmic-ray muons, radioactivity) send phonon bursts through the
substrate. These temporarily raise error rates in a pattern that depends on where the hit landed.
We run error correction backwards: from the detection events alone, we

1. **locate each impact** (position, onset round, strength), so every QEC computer is also a free
   particle detector;
2. **image the substrate** from many impacts: a susceptibility map (phonon traps, defective
   regions) and the positions of radioactive hotspots, like seismic tomography;
3. **feed the location back into the decoder** by reweighting the detector error model (DEM)
   around the burst.

**Novelty check (Dec 2026).** Prior work detects bursts by syndrome-rate thresholds
(arXiv 2405.00146; McEwen et al. 2021), correlates them with separate muon detectors
(2402.04245, 2402.03208), or models phonon spread forward (2402.15471). We found no work that
inverts syndromes to locate impacts or to image the chip.

## Code

| file | what |
|---|---|
| `forward.py` | impact → space-time depolarizing field (exp or power-law footprint, optional susceptibility map χ) → stim surface-code circuit |
| `inverse.py` | maximum-likelihood locator. `StepLocator` is the fast aggregated-binomial form for step-like bursts (τ ≫ window, the realistic regime) |
| `exp1_localize.py` | first feasibility test (exponential footprint, short bursts) |
| `exp2_detect.py` | detection thresholds calibrated on no-impact shots (FAR 1%); localization; footprint-model mismatch |
| `exp3_tomography.py` | **main result**: recover a hidden χ map and a hidden radioactive source from an impact stream; baseline = naive centroid |
| `exp5_array.py` | **chip tiled with 3×3 patches (d=7) on one substrate**: joint localization across patches vs central patch only; hidden source placed in a gap between patches |
| `crb.py`, `exp6_crb.py` | Fisher information / Cramér–Rao bounds: p0 scaling, code distance, arrays, muon-track resolvability |
| `exp4_decode.py` | burst-aware decoding: baseline DEM vs a DEM reweighted from the located impact vs the true-impact oracle |

Run from the repo root:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.seismo.exp2_detect     # ~minutes on 30 cores
```

Results are written to `results/`.

## Status

- **exp1 (done, early model).** Strong bursts are located to about 1 qubit spacing at d=13,
  2–3× better than the centroid. The threshold was uncalibrated, so false alarms were 7–38%;
  this is fixed in exp2.
- **exp2 (done, `results/exp2_detect.txt`).** Realistic regime: power-law footprint, step bursts,
  impacts anywhere on a substrate one patch-width larger than the code, false-alarm rate 1%.
  - *Impacts on the patch:* median localization error is 1.1–1.5 qubit spacings at amplitude 0.1,
    and onset round is within ±1 in about 70% of cases.
  - *Detection:* P(detect) is 0.65–0.97 at amplitude 0.1 and about 0.3–0.4 at 0.02.
  - *Footprint-model mismatch* (fit exponential, truth power-law) barely hurts: 1.1–1.7 spacings.
  - *Caveats:*
    - The impact region scales with d, so larger d has more distant (weaker) impacts. That is why
      P(detect) falls with d. Fix: use a fixed substrate size.
    - Impacts off the patch are poorly localized (median overall error 2–4.5 spacings).
- **exp3 (done, `results/exp3_tomography.txt`).** d=11, 600 impacts, hidden χ map and hidden source.
  - **Susceptibility map recovered.** The log-correlation between recovered and true χ is 0.59
    with 25 events, 0.74 with 100 and 0.80 with 600, and it rises over the alternating iterations.
  - Region-level classification is still weak: phonon-trap recall is about 0.6.
  - **Source localization failed.** The error is 7.8 qubit spacings, against 9.5 for the centroid.
    The source sits off the patch, at (30, 4) with the patch spanning [0, 22], and off-patch
    impacts are poorly localized (see exp2).
    - *Fix:* tile several patches so the area being imaged is covered. This matches a real
      large-scale machine.
- **exp4 (done, `results/exp4_decode.txt`, paired McNemar tests in the commit message).**
  - **d=11, bursts ≥ 0.05:** logical error rate falls from **9.2% (static DEM) to 6.3%** (seismic
    reweighting from the shot's own syndrome), a 32% relative reduction, paired p = 0.003. The
    true-impact oracle reaches 5.9%, so seismic decoding recovers about 90% of the achievable
    gain.
  - **d=7: no significant gain,** and the oracle doesn't help either. The bursts cover the whole
    small patch, so there is no local structure to exploit.
  - The "gap closed" column in the old txt is broken when the denominator is about 0; this is
    fixed for future runs.

- **exp5 (done, `results/exp5_array.txt`).** 3×3 array of d=7 patches, fixed chip size,
  false-alarm rate 1%. The same impacts are located from all patches jointly vs the central
  patch alone.
  - **Localization, all impacts:** P(detect) is 0.91 vs 0.34, and the median error is
    **1.4 vs 5.9 qubit spacings**.
  - **Impacts in gaps between patches:** 1.4 spacings. **Impacts in the chip margin:**
    2.4 spacings, vs 15 for a single patch.
  - **Hidden radioactive source** (in a gap, no patch above it): error **0.8 spacings after
    25 impacts and 0.22 after 400**, vs about 9 for a single patch. This fixes the exp3 failure:
    tiling solves the off-patch problem.
  - Runtime was 89 min on a shared machine (heavy contention).

- **exp6 (done, `results/exp6_crb.txt`).** Cramér–Rao bounds.
  - *Near-optimal estimator:* 3×3 array CRB 1.44 vs exp5 empirical 1.42; single d=11 patch
    0.86 vs 1.22 (n=8).
  - *Lower p0 helps mostly weak bursts:* amp 0.01 goes 6.1 → 3.1 spacings from p0 = 3e-3 to 1e-4.
  - *Array coverage:* the median CRB over the chip is 5.9 for 1×1, 2.8 for 2×2, 1.4 for 3×3 and
    1.1 for 4×4.
  - *Muon tracks:* single-event elongation is NOT resolvable at realistic zenith angles (needs
    more than ~75° at λ = 6). This drops single-event track reconstruction; a population-level
    version stays open.

## Open issues and next steps

- Use a physically grounded footprint (G4CMP phonon simulation, as in 2402.15471) in place of the
  power-law stand-in.
- Rounds are about 1 µs and phonons cross a chip in about 2 µs, so onset-time differences are
  barely resolvable. Localization currently relies on the spatial amplitude profile.
- Extend beyond the memory experiment to lattice-surgery workloads and qLDPC codes.
