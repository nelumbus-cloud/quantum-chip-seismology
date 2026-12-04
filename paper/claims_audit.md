# Paper 1: claims vs evidence (audit, 2026-12-03, babbage side)

This checks the draft (`paper/main.tex`, PR Applied version) against a claim-by-claim evidence
standard: for each of the paper's 13 claims, what a skeptical referee would need to see. The
standard keeps four levels of evidence apart: **observation**, **inference**, **physical
explanation** and **causal identification**.

Status key: **OK**, established as written · **PARTIAL**, evidence exists but is narrower than
the wording · **GAP**, missing · **WORDING**, fixable by rewording alone.

## Summary

| # | Claim | Status | Cheapest fix |
|---|---|---|---|
| 1 | Disturbances are identifiable from syndromes | PARTIAL | State the identifiability conditions and degeneracies we already know (χ·s scale; λ–s trade-off; off-array distance; τ not estimated) |
| 2 | Syndromes are a *calibrated* sensor array | **GAP** | Coverage test of the position regions; held-out goodness of fit; or drop "calibrated" |
| 3 | Localization to ~1 qubit spacing | PARTIAL / WORDING | Say "in simulation"; real data have no ground truth (R8 and R11 are internal consistency) |
| 4 | Within 1.2–1.4× of the "sandwich-corrected CRB" | **WORDING (conceptual)** | The sandwich is the asymptotic covariance of *our* estimator, not a fundamental bound. Rename it, or add the true-model bound |
| 5 | Accuracy improves with array size | PARTIAL | Empirical errors exist only for 1 vs 9 patches; the CRB covers 1, 4, 9, 16 |
| 6 | Robust to physical misspecification | MOSTLY OK | Add bias and coverage, not only median error |
| 7 | Extended events ~100× rarer per cycle | PARTIAL | Add Poisson CIs and the ratio CI (below); per-time and per-area caveats |
| 8 | Persistent faulty qubits identified | MOSTLY OK | Exclusion test (mask their checks, rescan); split by acquisition time |
| 9 | Rare logic-limiting events recovered without monitor qubits | PARTIAL / WORDING | "Limit" comes from Google's paper; in this data none caused a logical failure (R11) |
| 10 | Abrupt onset, ms decay, mostly localized | MOSTLY OK | Anisotropy not tested; τ population is n = 6 |
| 11 | Consistent with measure-qubit dephasing | **WORDING** | Syndromes identify *measurement-type errors on measure qubits*. Dephasing, readout error and T1 during readout give the same signature |
| 12 | Frequency-shift mechanism reproduces the signatures | PARTIAL | Reproduces the error-type fingerprint, not the amplitude (needs θ above the physical 0.45π); no held-out prediction |
| 13 | QEC as continuous, hardware-free diagnostics | WORDING | Everything is offline and retrospective; real time is prospective (4 µs/round counting only) |

The three that a referee is most likely to reject as written are **4, 2 and 11**. All three can
be fixed mainly by rewording, plus one inexpensive analysis (coverage) for 2.

---

## Claim-by-claim

### 1. Identifiability — PARTIAL
**Have:**
- the forward model (Methods, Eq. forward) and the observation model (XOR composition);
- the Fisher information and CRB (exp6, Methods sec:crb);
- impacts vs single-qubit faults are distinguishable, validated by injection (Table 1);
- the effects of background p0 (R4), position (patch, gap, margin), heterogeneous χ (exp3,
  exp8) and footprint scale (exp12, R10);
- limits: off-array distance is poorly constrained, broad footprints fail (exp12), single-muon
  tracks are not resolvable (N1).

**Missing:**
- an explicit statement of the conditions and degeneracies:
  - only χ·s is identifiable, not each separately (stated in Methods sec:population);
  - λ and s trade off at fixed energy;
  - the decay τ is not estimated by the step locator (fixed at 1e4 in most experiments);
  - onset only to ±1 round (R1).
- **Action:** one paragraph in Methods, "What is and is not identifiable", collecting these.
  No new runs.

### 2. Calibrated sensor array — GAP
**Have:**
- per-channel baselines b_k from quiet shots;
- thresholds and κ calibrated on data separate from evaluation (null and calibration seeds in
  exp4_confirm; per-run quiet shots in R8);
- R14 chronological split: the learned response map is reproducible (r = 0.55) but does not
  predict better than a flat map.

**Missing:**
- **Predicted vs observed probabilities on held-out data.** The opposite is on record: the
  binomial model is overdispersed on real events (χ²/dof 5–29).
- **Empirical coverage of confidence regions:**
  - the quasi-likelihood regions (Δ2ℓ ≤ 2.30φ) are never checked for coverage;
  - the geometry control tests bias, not coverage.
- **Action:**
  - (a) run the d=29 region construction on the 1000 synthetic geometry-control events and on
    injected frequency-shift events, and report the fraction whose truth falls inside the 68%
    and 95% regions;
  - (b) either define "calibrated" (per-channel baselines plus validated thresholds and
    regions), or drop the word from the abstract.

### 3. Localization ~1 spacing — PARTIAL / WORDING
**Have:**
- ground truth in simulation only: exp1, exp5, exp11 (PDE), willow_deltaf;
- dependence on strength (R1 bins), footprint (exp12), background (R4) and position (patch,
  edge, gap, crossing, margin);
- baselines: syndrome centroid (2–4× worse) and REI centroid (5× worse);
- source vs footprint: in exp11's trap case the footprint is shadowed, yet the error is measured
  to the true impact position (1.35 spacings).

**Missing:**
- real-data ground truth: R8 and R11 are internal consistency only;
- a maximum-response estimator as a baseline;
- full error distributions (mostly medians and RMSE; p90 is reported for some).
- **Action:**
  - write "in simulation" wherever the paper says it locates to about one spacing;
  - add error CDFs to the SI;
  - add the argmax-check baseline (cheap).

### 4. "Within 1.2–1.4× of the sandwich-corrected Cramér–Rao bound" — WORDING (conceptual)
- The sandwich H⁻¹JH⁻¹ is the **asymptotic covariance of the composite-likelihood (M-)
  estimator itself**. It is not a lower bound on all estimators.
- The fundamental bound is the CRB of the *true* correlated syndrome distribution. Because the
  composite score discards correlations, the true Fisher information is at least the Godambe
  information, so **the true CRB is at most the sandwich**.
- Achieving 1.2–1.4× of the sandwich therefore means that our estimator nearly reaches **its
  own large-sample precision**. It does not mean the estimator is near the fundamental limit.
- The comparison also uses only one regime: amplitude 0.1, λ = 6, d = 7, onset known in the
  bound but free in the locator.
- **Actions:**
  - (a) reword everywhere ("within 1.2–1.4× of the estimator's asymptotic (sandwich) variance",
    or "of the composite-likelihood efficiency bound");
  - (b) to claim near-fundamental precision, estimate the true-model information (for example
    the full detector error model's Fisher information by simulation) and show the gap;
  - (c) sweep strength and noise (exp13 with 3 amplitudes × 2 p0);
  - (d) wait for the observed-Hessian rerun.

### 5. Array-size scaling — PARTIAL
**Have:** the CRB vs array size: 5.9, 2.8, 1.4 and 1.1 spacings for 1, 2×2, 3×3 and 4×4
patches (R3).

**Missing:**
- empirical errors beyond 1 vs 9 patches;
- a scaling law (for example CRB ∝ 1/√(sensors in footprint) once the footprint is covered);
- density vs coverage separated.
- **Action:** exp5 at 2×2 and 4×4 (cluster, a few hours each). Fit the scaling and show where it
  saturates (1.4 → 1.1 already shows diminishing returns).

### 6. Robustness to misspecification — MOSTLY OK
**Have:**
- the PDE model with phonon diffusion, reflecting edges, absorbing traps, anisotropy, QP
  diffusion and recombination (exp11);
- frequency shifts with phase wrapping (willow_deltaf);
- no retuning;
- failure regimes: broad footprints, far past wrapping.

**Missing:** bias and coverage (only median errors are reported); detection sensitivity under
the PDE model. **Action:** report bias vectors and the 68%-region coverage from the same runs.

### 7. ~100× rarer per cycle — PARTIAL
**Rates with 95% Poisson intervals** (computed for this audit):
- **2022, d=5 + d=25 runs only** (where impacts are classifiable): 10–11 extended in
  4.2e7 cycles, **2.6e-7 [1.3e-7, 4.7e-7]**.
  - Over all 1.1e8 cycles (as in the draft) the rate is ≥ 1e-7, a lower bound because d=3
    cannot separate impacts.
- **Willow d=29**: 23 extended in 2e10 cycles, **1.15e-9 [0.73e-9, 1.7e-9]**.
- **Ratio:** about **230× [100, 490]** with the d=5/d=25 denominator, or ~90× with the
  all-cycles denominator.
  - Both support "about two orders of magnitude".
  - The CIs should be in the paper.
  - The d=3-dominated denominator understates the 2022 rate.

**Missing:**
- **The definitions differ.** The same features are used, but the decision rules differ (patch
  rule vs chain rule), and so do the scan thresholds (2022: run-level z > 5 or 8; d=29: Manoj's
  block-level z ≥ 8).
- **Per time:** both cycles are ~1 µs, but shot overheads differ.
- **Per area:** 2022 patches cover less of the chip than the d=29 chain, so per area the ratio
  is *larger*.
- **Sensitivity.** The injection control shows Willow's classifier is more sensitive, which
  argues against a sensitivity artefact. Detection sensitivity of the two count scans is not
  compared.
- **Action:** add the CIs and both denominators; one sentence each on time and area; run both
  scans at one common threshold.

### 8. Persistent faulty qubits — MOSTLY OK
**Have:**
- the criterion: time-like self-covariance (measure qubit) vs space-like co-firing (data
  qubit), validated by injection;
- recurrence across independent runs and patches: each of the top four qubits appears in every
  patch that contains it (7/7, 6/6, 4/4, 5/5);
- they account for 78% of single-qubit events.

**Missing:**
- **The exclusion test:** mask those qubits' checks and rescan. The predicted outcome is that the
  single-qubit event count drops by ~78% while the rest is unchanged.
- **Persistence over time:** split each run into first and second halves by shot index.
- **Independent characterization:** Google's per-qubit T1 and readout maps for that chip, if
  published in the Nature SI.
- **Action:** the first two are cheap on babbage (minutes). Keep "spatially associated with",
  not "caused by".

### 9. Rare events recovered without monitor qubits — PARTIAL / WORDING
**Have:**
- a blind scan using syndromes only;
- the rate matches Google's report (6 large events, 1 per 3.3e9 cycles);
- abrupt onset and ms decay match Kurilovich's monitor-qubit measurement.

**Missing:**
- **Association with logical failure.** R11 states **no logical failure of the full d=29 chain**
  in these events. "The rare hourly events that limit its repetition code" relies on Google's
  statement, not on our data.
- **False-alarm rate of the d=29 scan:** a shuffled or burst-excised control.
- **Event-by-event cross-match** with Arms et al.'s 23 flagged events.
- **Action:** reword ("the rare events reported to set the error floor of its repetition
  code"). Quantify the logical error rate in and out of event windows (where predicted logical
  flips exist), and cross-match with Arms et al. if their list is public.

### 10. Spatiotemporal structure — MOSTLY OK
**Have:**
- per-event onset at round level from three-shot traces;
- decay models compared: a boxcar is strongly disfavoured (Δlog L 34–276); recombination vs
  exponential is not distinguished;
- the geometry control (no estimator attractor) and the cross-fold test (in-plane, not along the
  chain);
- position regions.

**Missing:**
- onset-time uncertainty;
- an abrupt vs gradual-onset model comparison (claimed, but not as a formal test);
- multi-exponential decay;
- anisotropy;
- the τ distribution with n = 6.
- **Action:** a formal onset-model comparison; anisotropic footprint fits on the 3 best events.

### 11. Measure-qubit dephasing — WORDING
- **The evidence:**
  - the excess is time-like (lag-1 self-covariance doubles);
  - there is no space-like excess and no lag-2;
  - it appears in both bases.
- This rules out data-qubit errors and latching leakage.
- **It does not separate** dephasing between the Hadamards from **readout error** or **T1
  during measurement** of the measure qubit: all three are memoryless measurement-type flips in
  both bases.
- The dephasing reading comes from Kurilovich's physics, not from the syndromes.
- **Action:** say "consistent with measurement-type errors on the measure qubits, which the
  frequency-shift (dephasing) mechanism of Ref. [Kurilovich] predicts". Add a short table of
  mechanisms and their syndrome signatures (data X/Z, measure dephasing, readout, leakage, T1)
  showing which are distinguishable.

### 12. Frequency-shift mechanism reproduces the signatures — PARTIAL
**Have:**
- δf → phase → sin²(θ/2), with wrapping;
- data-qubit idle phase with a DD factor ε;
- the real chain coordinates;
- the time-like vs space-like fingerprint is reproduced at ε = 0 and excluded at ε = 0.1.

**Missing:**
- **Amplitude.** Matching it needs θ ≈ 0.5–1π, above the physical ≲ 0.45π. This is said in the
  text, so the claim is "sufficient in kind, not in magnitude".
- **Held-out predictive agreement:** temporal profile and spatial distribution, not only
  covariances.
- **The parameters were chosen** (θ, λ, ε, t_rec), so flexibility is not quantified.
- **Action:** keep the softened wording; add one held-out observable (for example the predicted
  decay shape vs the observed one).

### 13. Continuous, hardware-free diagnostics — WORDING
**Have:**
- no extra qubits or circuit changes;
- blind scans over full continuous datasets (d=29: 100 blocks, hours of operation);
- two processor generations and three code types;
- counting cost of 4 µs per round; inversion takes minutes per event, offline.

**Missing:** real-time operation, latency of detection-to-report, and stability monitoring over
days.

**Action:** in the abstract, change "can double as continuous, hardware-free chip diagnostics"
to "can double as hardware-free chip diagnostics: shown here retrospectively, with real-time
counting cheap enough to run beside the decoder".

---

## Suggested order of work

1. **Wording, no new runs** (claims 3, 4, 9, 11, 13 and the "calibrated" in 2): one pass on
   the abstract, introduction and results.
2. **Cheap analyses** (babbage, under a day):
   - rate CIs and both denominators (7, numbers above);
   - the exclusion test and time split for faulty qubits (8);
   - coverage of the d=29 position regions on synthetic events (2), which needs Manoj's
     `willow_uncert` geometry-control events.
3. **Larger:**
   - exp13 strength and noise sweep, plus a true-model information estimate (4);
   - exp5 at 2×2 and 4×4 (5);
   - formal onset and anisotropy fits (10);
   - the mechanism-signature table (11).
