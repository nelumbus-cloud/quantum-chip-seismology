# QEC Chip Seismology: status and novelty discussion

> **Purpose of this document.** This is a self-contained brief on a research project in progress.
> It states the idea, what has been done, the closest prior work, where we think the novelty is,
> and where we are unsure. If you are an AI agent or a colleague reading this cold, your job is to
> **challenge the novelty**. Tell us which prior work we are missing, which claims are weaker than
> we think, and which new angles would make the contribution sharper or more surprising. The
> checklist at the end says what kind of feedback helps most.

---

## 1. One-paragraph pitch

A fault-tolerant quantum computer measures stabilizer syndromes every ~1 µs on every patch. Today
those measurements are used for one thing: decoding. When an ionizing particle (cosmic-ray muon,
gamma from radioactive contamination) hits a superconducting chip, it deposits energy that spreads
as phonons and creates quasiparticles. Error rates then rise in a **spatially structured burst**
centred near the impact. We treat the syndrome stream as a **seismometer network**. We solve the
inverse problem, *syndromes → physical event parameters*. From that we
(i) locate each impact in space and time and estimate its strength;
(ii) aggregate many impacts to **image static properties of the substrate**, such as where it is
fragile or where phonon traps work, like seismic tomography;
(iii) find **radioactive hotspots** from the spatial statistics of impacts; and
(iv) feed the located event back into the decoder.
None of this needs extra hardware: the sensor is the error-correction process itself.

## 2. Method (as currently implemented)

**Forward model.**
- **Burst.** An impact at position r0, onset round t0 and amplitude A raises the depolarizing
  probability of qubit q to `p0 + min(0.5, χ(r_q) · A · F(|r_q − r0|; λ) · exp(−(t − t0)/τ))`.
  - F is either an exponential or a power-law footprint, `(1 + (r/λ)²)⁻¹`.
  - χ is the substrate susceptibility map. It is 1 by default, below 1 under a phonon trap and
    above 1 in a defective region.
  - Real bursts relax over ~10⁴ rounds, so in a 20-round window τ ≫ window: a step.
- **Circuit.** Rotated surface-code memory circuits with uniform circuit-level noise p0 = 10⁻³ are
  simulated with Stim. Burst noise is injected as per-round, per-qubit DEPOLARIZE1.
- **Multi-patch chips.** These are modelled as several patches at offsets on one shared substrate.
  One impact affects all patches.

**Inverse model.**
- **Likelihood.** Detector k fires with probability `q_k = b_k + (1 − 2b_k) · s · w_k · g_k(θ)`.
  - b_k is the background rate, from calibration shots.
  - g_k is the footprint at that detector, switched on for rounds after onset.
  - w_k is a site susceptibility weight.
  - s is the fitted strength.
- **Fit.** Maximum likelihood over θ = (x0, y0, t0, s, λ): a grid search with Newton steps on s.
- **Fast form for step bursts.** The likelihood depends on the data only through, for each
  stabilizer site, the count of firings after onset. This gives an aggregated binomial model that
  is about 20–40× faster.
- **Detection.** The detection statistic is the log-likelihood ratio against "no impact". The
  threshold is calibrated on no-impact shots at a false-alarm rate (FAR) of 1%.
- **Tomography.** Alternating maximization: locate all events given χ, then fit χ per site by
  binomial MLE given the events, then repeat. The scale is fixed by setting median χ = 1.
- **Source finding.** EM fit of a uniform-plus-Gaussian mixture to the located impact positions.
- **Decoding.** Rebuild the detector error model from the *located* impact (two-pass:
  locate → reweight → MWPM). Compare against the static model and the true-impact oracle.

## 3. Results so far (all simulation)

| # | Setting | Result |
|---|---|---|
| 1 | One patch, d = 5–13; exponential footprint; no calibration | Strong bursts are localized to ~0.9 qubit spacings at d = 13, vs 3.6 for a naive centroid of detection events. |
| 2 | One patch, d = 7–15; power-law step bursts; impacts anywhere on a larger substrate; FAR 1% | Impacts over the patch: median error 1.1–1.5 spacings at A = 0.1, and onset within ±1 round in ~70% of cases. Fitting the wrong footprint family barely hurts (1.1–1.7). Impacts off the patch: 2–4.5 spacings. P(detect) is 0.65–0.97 at A = 0.1 and 0.3–0.4 at A = 0.02. |
| 3 | One patch, d = 11; 600 impacts; hidden χ map (a trap stripe at 0.3 and a defect disk at 2.5); hidden source off the patch | χ recovered with log-correlation 0.59 after 25 events, 0.74 after 100 and 0.80 after 600. Region classification is weak (trap recall ~0.6). **Source not found** (7.8 spacings), because it sits off the patch. |
| 4 | Burst-aware decoding, d = 7 and 11 | At d = 11 with A ≥ 0.05 (750 paired shots), logical error rate falls from **9.2% to 6.3%**: paired McNemar p = 0.003, against an oracle at 5.9%, so ~90% of the achievable gain. At d = 7, no gain even for the oracle, because bursts cover the whole patch. |
| 5 | Chip with a 3×3 array of d = 7 patches on a shared substrate, fixed chip size, FAR 1% | Joint localization vs central patch only, on the same impacts: P(detect) 0.91 vs 0.34, median error **1.4 vs 5.9** spacings. In gaps between patches, 1.4; in the chip margin, 2.4 vs 15. A hidden source in an inter-patch gap is recovered to **0.81 spacings from 25 impacts and 0.22 from 400**, vs ~9 for one patch. |

| 6 | Fisher information / Cramér–Rao bounds (CRB) on the same observation model | **Our estimator is near-optimal.** On the 3×3 array, the CRB median is 1.44 spacings against an empirical 1.42; on a single d = 11 patch, 0.86 against 1.22, though only 8 events were compared. **Better qubits make better detectors, mainly for weak events.** From p0 = 3×10⁻³ to 10⁻⁴ the CRB halves for weak bursts (A = 0.01: 6.1 → 3.1 spacings) but barely changes for strong ones (A = 0.1: 1.03 → 0.87). A single patch saturates near 0.8 spacings at its centre. **Arrays matter for coverage**: the median CRB over the chip is 5.9 for 1 patch, 2.8 for 2×2, 1.4 for 3×3 and 1.1 for 4×4. **Single-event muon-track elongation is not resolvable** at realistic angles. A footprint of 3 qubit spacings blurs the track, so the projected length is resolvable at 1σ only beyond ~75° zenith (0.5 mm pitch, 525 µm substrate). Even very sharp footprints need more than 60°. |

**Main empirical message so far:** sensing gets *better* as the machine gets *bigger*. A chip
tiled with logical patches behaves as a dense detector array for its own substrate.

## 4. Closest prior work and how we differ

| Work | What it does | Difference from ours |
|---|---|---|
| McEwen et al., *Nat. Phys.* 2022, "Resolving catastrophic error bursts from cosmic rays in large arrays of superconducting qubits" | Observes bursts and measures their spatial spread and ~ms decay with qubit arrays | Characterizes bursts. No inverse problem on QEC syndromes. |
| Wilen et al., *Nature* 2021, correlated charge noise (arXiv 2012.06029); Thorbeck et al., *PRX Quantum* 2023 | Correlated charge jumps and T1 drops from muons and gammas | Thorbeck et al. state that offset-charge jump magnitudes **cannot** triangulate the impact location. Our route goes through error rates and syndromes, not charge. |
| Suzuki et al., **Q3DE**, MICRO 2022 (arXiv 2501.00331) | Anomaly detection from syndrome values, dynamic code deformation, decoder rollback | Region-level detection for mitigation. No precise parametric localization, no accumulation across events, no substrate imaging. **Overlaps with our decoding result.** |
| Vallero et al. 2025, "Radiation-Induced Fault Detection…" (REI, arXiv 2506.16834) | Rule-based: thresholded per-qubit defect rates → weighted centroid + heuristic radius → flip syndromes in that area before MWPM ("RadMatching", ~20–25% gain) | **Closest to our localization.** It works per event with a centroid at qubit resolution, has no likelihood model, no energy or onset estimate, no reported localization accuracy, no inference across events, and its 4-patch study does not localize. |
| Nayak et al. 2026, "Iterative decoding of stabilizer codes under radiation-induced correlated noise" (arXiv 2603.18231) | A latent QP-density field with Laplacian diffusion dynamics, estimated by variational EM (BP-OSD E-step) or an extended Kalman filter, *jointly with decoding*. Surface d = 7 and BB [[72,12,6]]. Large decoding gains (uniform 0.28 → 0.12 vs genie 0.09). | **Closest overall.** They estimate a non-parametric per-qubit density field for decoding. They report no impact localization, accuracy or source parameters, and do no inference across events or chip imaging. The abstract only *mentions* "diagnostic information relevant to device characterization, shielding, and chip design" without a method. Their decoding results are stronger than our MWPM reweighting. |
| Chadwick et al. 2024, burst errors in magic-state factories (arXiv 2405.00146); in-situ benchmarking (arXiv 2601.21472) | Detect bursts by syndrome-rate thresholds and treat them as erasures or resets | Detection only. |
| Gicev et al., *PRR* 2024, "Quantum computer error structure probed by QEC syndrome measurements" (arXiv 2310.12448) | Uses syndrome statistics to reveal *static* spatially inhomogeneous and biased noise | Maps static noise, not impact-driven substrate response. |
| Syndrome fingerprinting of QPUs (arXiv 2506.16614) | Identifies hardware from syndrome statistics | The same "syndromes leak information" spirit, with a different target. |
| Phonon / QP forward models (G4CMP, arXiv 2402.15471); phonon downconversion; gap engineering | Forward physics and mitigation | Forward direction only. Useful as our realistic simulator. |
| Qubit-based particle and dark-matter detectors | Dedicated qubit sensors | Purpose-built sensors, not a computer's own QEC. |

## 5. Our novelty claims (ranked by our confidence)

1. **Syndrome-based impact *localization* as a calibrated statistical inverse problem.** An
   explicit likelihood, a false-alarm-controlled detection statistic, and reported localization
   accuracy below one qubit spacing. *Confidence: medium-high.* REI does centroids without
   accuracy reporting; Nayak et al. estimate a field.
2. **Inference across events: substrate tomography from a stream of impacts.** Static
   susceptibility maps and phonon-trap efficacy. *Confidence: high.* We have found no method;
   Nayak et al. only gesture at it.
3. **Radioactive-source localization ("in-situ radio-assay") from impact statistics.**
   *Confidence: high.*
4. **Scaling with array size: the multi-patch chip as a detector array** (1.4 vs 5.9 spacings;
   a source between patches found to 0.2 spacings). *Confidence: medium-high.*
5. Burst-aware decoding: *Confidence: low as a standalone claim.* Q3DE, REI and Nayak et al. all
   do versions of it, and Nayak's is stronger. We plan to present it only as a downstream use.

## 6. Candidate new novelty angles (not yet done; we want critique)

- **A. Muon *track* reconstruction and the cos²θ test.** *(CRB update: single-event tracks are NOT resolvable at realistic zenith angles, because the phonon footprint is wider than the track. What survives is a **population-level** version: the per-event information on elongation is small but adds up across thousands of events per day, so the *distribution* of elongation, and hence the zenith spectrum, may still be measurable. Is there a smarter observable, such as early-time ballistic caustics or onset-time ordering along the track?)* A muon crossing the substrate at zenith
  angle θ deposits energy along a line, so the footprint becomes *elongated*. Fit a line source
  (position, azimuth, projected length) and recover the zenith-angle distribution of
  through-going events. A cos²θ law would be a physics "smoking gun" that the syndrome stream sees
  real cosmic rays, and it is testable on real data. Separating muons (tracks) from gammas (point
  deposits) gives particle identification from QEC data.
- **B. Earthquake early warning for quantum computers.** Phonons travel at ~km/s, and wafer-scale
  chips span several cm, so far patches get affected several QEC rounds after near ones. Detect the
  "P-wave" at near patches and protect far ones *before* the burst arrives: pause lattice surgery
  or magic-state injection, pre-weight decoders, delay non-Clifford gates. Needs a propagating-front
  forward model.
- **C. A sensing-information scaling law (Cramér–Rao bound).** *(Partly done; see result 6. What remains is an analytic form of the scaling law.)* Derive the Fisher information about
  impact parameters carried by syndromes, as a function of patch density, code distance, p0 and
  footprint size. Conjecture: information grows with covered area and with 1/p0. *Better qubits
  make better detectors*, so a quantum computer's sensing ability improves as it moves further
  below threshold. This would turn the empirical results into a theorem-backed law.
- **D. Sentinel patches and seismometer-network design.** Treat layout as an optimal
  sensor-placement problem. Cheap "sentinel" codes, such as repetition codes or idle patches in
  gaps, could maximize sensing at minimal qubit cost, co-designed with the logical layout.
  Question: what is the qubit overhead of a given localization accuracy?
- **E. The datacenter as an air-shower array.** Extensive cosmic-ray air showers hit several
  cryostats at once. Coincident bursts across QPUs in one facility would detect air showers, and
  they matter for distributed QEC, where correlated faults across modules break independence
  assumptions.
- **F. Blind in-situ materials metrology.** Learn the footprint kernel itself (blind
  deconvolution): the phonon attenuation length, QP diffusion constant and recovery-time map τ(r).
  This would measure substrate physics with no dedicated sensors. A τ map would show
  phonon-trap efficacy directly.
- **G. Rare-event physics with large machines.** A million-qubit machine running QEC for years is
  a large-area, continuously monitored, low-threshold detector. Is there a background-limited
  physics use, such as a dark-matter-scattering energy spectrum or a radioactivity census? This is
  probably a stretch, but it is worth one paragraph.
- **H. Forensics and security.** Distinguish natural radiation from deliberate fault injection
  (an attacker's source has a fixed position and an anomalous rate or spectrum). Localization
  gives provenance.

## 7. Known weaknesses and threats to validity

- **Footprint realism.** The burst model is a phenomenological stand-in. It needs a G4CMP-style
  phonon/QP simulation, or robustness across several physical models. Fitting the wrong family
  was benign in one test.
- **Simulation only.** Real hardware has drift, leakage, TLS defects and correlated non-burst
  noise that could mimic or mask bursts. Public surface-code datasets may contain burst events
  (one decoder-benchmarking study on recent public data notes detector structure "consistent with
  radiation events"). Validating on real data is the key upgrade.
- **Timing.** Rounds last ~1 µs and phonons cross a chip in ~µs, so onset differences are barely
  resolvable at today's chip sizes. Localization currently relies on the spatial amplitude
  profile.
- **Identifiability.** χ and burst strength trade off globally, so χ is only recoverable up to
  scale. With few events, χ and the impact positions are confounded.
- **Decoding baseline.** The comparison is against static-model MWPM. It should be compared with
  Nayak et al. (variational EM / EKF) and with REI's RadMatching.
- **Memory experiments only.** Lattice surgery, magic-state factories and qLDPC codes are not yet
  tested.
- **Patch layout.** Gaps and margins are arbitrary choices. There is no sensitivity study yet.

## 8. What we want from a reader

Please answer, as concretely as you can:

1. **What prior work are we missing?** Especially anything that (a) locates radiation impacts
   from QEC syndromes or qubit error rates with reported accuracy, (b) accumulates events to map
   chip properties, (c) localizes radioactive contamination in cryogenic quantum devices, or
   (d) reconstructs muon tracks or angles from qubit arrays. Give exact titles or arXiv IDs if you
   can.
2. **Which novelty claim is weakest**, and how would a skeptical reviewer attack it?
3. **Which angle in §6 is the most surprising and defensible**, and what is the minimal experiment
   that demonstrates it?
4. **What new angle have we not thought of?** Cross-disciplinary analogies are welcome: seismology,
   medical imaging, particle physics, astronomy, sensor networks, inverse problems, information
   theory.
5. **Which single result would make this a top-venue paper** (PRX Quantum / npj QI /
   Nature-family), not a solid conference paper?
