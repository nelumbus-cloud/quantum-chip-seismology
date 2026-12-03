# QEC Chip Seismology: project status, novelty, and path to a full paper

> A self-contained brief on the idea, what has been shown, where the novelty is, and what is left
> before a full paper. It contains no implementation details. **If you are an AI agent or a
> colleague reading this cold, please challenge it.** Tell us which prior work we are missing,
> which claims are weaker than we think, and which angles would make the paper sharper. §9 lists
> the questions.

---

## 1. The idea in one paragraph

A fault-tolerant quantum computer measures error syndromes on every logical patch about every
microsecond. Today those measurements have one use: decoding. When an ionizing particle (a
cosmic-ray muon, or a gamma from radioactive contamination) hits a superconducting chip, the
deposited energy spreads as phonons, breaks Cooper pairs, and causes a **spatially structured
burst** of errors centred near the impact. We read the syndrome stream **as a seismometer
network**. By solving the inverse problem *syndromes → physical event*, the quantum computer
becomes a detector and an imager of its own substrate:

1. **Locate** every impact in space and time, and estimate its strength.
2. **Image** static substrate properties from the stream of impacts: fragile regions, and how well
   phonon traps work. This is the same principle as seismic tomography of the Earth's interior.
3. **Find radioactive contamination** from the spatial statistics of impacts (in-situ radio-assay).
4. **Use the result downstream:** decode the affected patches better, with information from
   neighbouring patches.

No extra hardware is needed. The sensor is the error-correction process the machine runs anyway.

## 2. Why it matters

- **Radiation is a limit on fault tolerance.** Impact bursts cause correlated errors that error
  correction is not designed for. Knowing *where* and *how strong* each burst is beats knowing
  only *that* it happened.
- **Chip diagnostics for free.** Fabs and labs characterize substrates and phonon-mitigation
  structures with dedicated test chips and sensors. We show that a running quantum computer can
  map them in situ, continuously, as a by-product of computing.
- **Bigger machines are better sensors.** Detection and localization improve as more patches tile
  the chip and as qubits get better. The capability grows with the technology roadmap; it does not
  fight it.

## 3. What has been shown (all in simulation)

Setting: rotated surface-code memory with circuit-level noise. Particle bursts raise local error
rates with a footprint a few qubit spacings wide that decays with distance, and they persist for
many rounds. Detection thresholds are calibrated on burst-free data at a 1% false-alarm rate.
Accuracy is quoted in data-qubit spacings.

| Result | Evidence |
|---|---|
| **R1. Impacts can be located from syndromes alone, to about one qubit spacing.** | One patch, impacts over the patch: median error 1.1–1.5 spacings at moderate burst strength, with the onset round recovered to ±1 in ~70% of cases. This is 2–4× better than the naive centroid of syndrome activity. Fitting the wrong burst-shape family barely hurts. |
| **R2. The estimator is near-optimal.** | The Cramér–Rao bound for the same observation model matches what we achieve on a multi-patch chip (1.44 vs 1.42 spacings median). Single-patch estimates are within ~1.4× of the bound. |
| **R3. A multi-patch chip is a detector array, and sensing improves with machine size.** | A chip tiled with 3×3 distance-7 patches, compared with one patch on the same impacts: detection 91% vs 34%, median error **1.4 vs 5.9** spacings. Impacts in the gaps between patches are located to 1.4. Chip-wide theoretical accuracy improves from 5.9 spacings (1 patch) to 2.8 (2×2), 1.4 (3×3) and 1.1 (4×4). |
| **R4. Better qubits make better detectors, mostly for weak events.** | Lowering the physical error rate from 3×10⁻³ to 10⁻⁴ halves the best achievable error for weak bursts (6.1 → 3.1 spacings) but barely changes strong ones (1.03 → 0.87). Weak events are the majority in a falling energy spectrum. |
| **R5. Substrate tomography works.** | With a hidden map containing a phonon-trap stripe and a defective region, the recovered susceptibility map correlates with the truth at 0.59 (25 impacts), 0.74 (100) and 0.80 (600). Real chips see thousands of impacts per day. Region-level classification is still coarse. |
| **R6. Radioactive sources can be located.** | A hidden source placed in a gap between patches, with no patch above it, is recovered to **0.8 spacings from 25 impacts and 0.22 from 400** on a multi-patch chip. A single patch cannot do it (~9 spacings). |
| **R7. Burst-aware decoding helps at larger distance.** | Distance 11, moderate-to-strong bursts: logical error rate falls from 9.2% to 6.3% when the decoder is reweighted around the impact located from the same shot (paired test p = 0.003). Perfect knowledge of the impact gives 5.9%, so we capture ~90% of the possible gain. At distance 7 there is no gain even with perfect knowledge, because the burst covers the whole patch. |
| **R8. Real hardware data contains localizable bursts (first pass).** | In a public 2022 superconducting-processor QEC dataset (before gap engineering), shots are in acquisition order, so impacts appear as runs of high-activity shots that decay over ~200 shots. **Distance-25 repetition code** (500k shots): 4 bursts, 3 impact-like, whose fitted footprint centres sit at **distinct positions**, one inside the array and two off it. **Surface-code runs** (distances 3 and 5): 44 bursts in 39 of 130 runs, a rate consistent with the repetition code. **Control:** shuffling shot order removes every burst. Within one shot, bursts are step-like, which is the regime our locator assumes. *Caveats:* the fit so far is aggregated least squares, not the full single-shot likelihood; the shot rate is inferred, not measured. |
| **N1. Negative result: single-event muon tracks are not resolvable.** | A muon crossing the substrate at an angle should leave an elongated footprint. The Cramér–Rao analysis shows the phonon footprint is wider than the track for realistic zenith angles, so elongation is resolvable only beyond ~75°, where muons are rare. This saved us building a reconstruction that could not work. |

**In progress:**
- Running the full likelihood locator on the real bursts, and building per-run site maps from
  surface-code patches at different chip positions (real-data multi-patch coverage).
- A pre-registered replication of the decoding gain (R7) with ~4× more shots and distance 15.
- Tomography and source-finding on the full multi-patch chip.
- **Neighbour-informed decoding:** decoding one patch using the burst located from *all* patches'
  syndromes, compared with its own syndromes alone and with perfect knowledge.

## 4. Closest prior work, and how we differ

| Prior work | What it does | What it does not do (our gap) |
|---|---|---|
| McEwen et al., *Nat. Phys.* 2022, catastrophic error bursts from cosmic rays | Observes bursts and measures their spread and decay | Treats bursts as a phenomenon to characterize, not as data to invert |
| Wilen et al., *Nature* 2021; Thorbeck et al., *PRX Quantum* 2023 | Correlated charge jumps and relaxation from muons and gammas | Thorbeck et al. state that charge-jump magnitudes **cannot** triangulate impacts. We go through error rates and syndromes instead. |
| Suzuki et al., **Q3DE** (MICRO 2022) | Detects bursts from syndrome anomalies, deforms the code, rolls back the decoder | Works at region level for mitigation. No precise localization, nothing across events, no imaging. |
| Vallero et al. 2025, **REI** (arXiv 2506.16834) | A rule-based detector per event: thresholded per-qubit rates → weighted centroid + heuristic radius → syndrome-flip decoding | **Closest to our localization.** No likelihood model, no reported accuracy, no onset or energy estimate, no use of many events, no imaging. Its multi-patch study does not localize. |
| Nayak et al. 2026, **iterative decoding under radiation noise** (arXiv 2603.18231) | Estimates a per-qubit quasiparticle-density field with diffusion dynamics, jointly with decoding (variational EM or Kalman filter). Strong decoding gains. | **Closest overall.** A non-parametric field for decoding: no impact localization, no accuracy reported, no combining of events, no substrate imaging, no source finding, no cross-patch study. Mentions "diagnostic information" as future potential only. |
| Burst detection by syndrome-rate thresholds (magic-state factories; in-situ benchmarking) | Detects a burst and treats it as an erasure | Detection only |
| Gicev et al., *PRR* 2024 (syndrome-based error structure) | Reveals *static* spatially inhomogeneous noise from syndromes | Static noise, not impact-driven substrate response |
| Syndrome fingerprinting of quantum processors | Identifies the device from syndrome statistics | The same "syndromes leak information" spirit, with a different goal |
| Phonon/quasiparticle simulations (G4CMP-based); phonon downconversion and gap engineering | Forward physics and mitigation | Forward direction only. Useful to us as a realistic simulator. |

## 5. Novelty claims, ranked by how defensible we think they are

1. **Substrate tomography from an impact stream.** Static chip maps inferred from many impacts.
   *High:* no method exists, and one paper only names the possibility.
2. **Radioactive-source localization from QEC data.** *High.*
3. **The multi-patch chip as a detector array**, with sensing that improves as machines grow
   (R3, R4) and a Cramér–Rao bound backing it. *Medium-high.*
4. **Calibrated parametric localization with reported accuracy and a near-optimal estimator**
   (R1, R2). *Medium-high:* REI does centroids without accuracy; Nayak et al. estimate a field.
5. **Neighbour-informed decoding** (in progress). *Medium if it works:* no burst-aware decoder we
   know of uses other patches' syndromes.
6. **Burst-aware decoding as such** (R7). *Low:* Q3DE, REI and Nayak et al. all have versions,
   and Nayak's gains are larger. It appears in the paper only as a downstream use.

**Framing we intend to use:** *"Error correction as an imaging system."* Prior work asks "how do
we survive bursts?". We ask "what do bursts tell us about the machine?", and show that the answer
gets better as machines scale.

## 6. Candidate angles not yet pursued (open to critique)

- **Earthquake early warning.** Phonons travel at ~km/s across centimetre-scale chips, so distant
  patches are hit several rounds after near ones. Detect the leading edge and protect far patches
  *before* the burst arrives: pause lattice surgery, delay non-Clifford gates, pre-weight decoders.
- **Population-level muon physics.** Single tracks are unresolvable (N1), but the information on
  elongation adds up over thousands of events. Can the *distribution* of elongations recover the
  cos²θ zenith spectrum, a physics "smoking gun" on real data? Are there better observables, such
  as early-time ballistic caustics or onset ordering?
- **Sentinel layout co-design.** Treat patch placement as sensor-network design: cheap "sentinel"
  codes in gaps, with the qubit cost of a given localization accuracy.
- **The datacenter as an air-shower array.** Coincident bursts across cryostats in one facility
  would detect cosmic-ray air showers. This matters for distributed fault tolerance, where faults
  correlated across modules break independence assumptions.
- **Blind in-situ materials metrology.** Infer the burst footprint itself (phonon attenuation
  length, quasiparticle diffusion, recovery-time maps) with no dedicated sensors.
- **Forensics.** Tell natural radiation from a deliberate fault-injection source (fixed position,
  anomalous rate or spectrum).

## 7. Path to a full paper

**Working title options**
- *"Every logical qubit is a pixel: quantum error correction as an in-situ particle detector and
  substrate imager"*
- *"Quantum chip seismology: imaging superconducting substrates with the syndromes of a running
  quantum computer"*

**Draft abstract (to sharpen).** Fault-tolerant quantum computers measure error syndromes
continuously, but use them only for decoding. We show that the same syndromes form a dense sensor
network for the chip. Treating radiation-induced error bursts as seismic events, we cast impact
localization as a calibrated statistical inverse problem and reach about one-qubit-spacing
accuracy, close to the Cramér–Rao bound. Accuracy improves with array size and qubit quality.
Aggregating impacts, we reconstruct substrate susceptibility maps and locate a hidden radioactive
source to a fraction of a qubit spacing, including where no logical patch sits directly above it.
Finally, burst information from neighbouring patches improves decoding. Error correction can thus
double as continuous, hardware-free chip diagnostics.

**Planned paper structure**
1. Introduction: radiation and fault tolerance; the inversion idea; contributions.
2. Model: burst physics, the syndrome observation model, identifiability.
3. Localization: the estimator, calibration, accuracy, Cramér–Rao bound, scaling with array size
   and noise.
4. Imaging: substrate tomography and source localization from impact streams.
5. Using it: neighbour-informed and burst-aware decoding.
6. Limits: what is *not* resolvable (single muon tracks), footprint-model robustness.
7. Discussion: real-hardware deployment, early warning, scaling to large machines.

**Planned figures**
1. Concept: an impact on a tiled chip → syndrome burst → inferred location and substrate map.
2. Localization accuracy vs burst strength and code distance, with the Cramér–Rao bound overlaid.
3. Array scaling: single patch vs tiled chip; accuracy maps across the chip, including gaps and
   edges.
4. Tomography: the hidden vs recovered substrate map as impacts accumulate.
5. Source finding: recovered source position vs number of impacts, array vs single patch.
6. Decoding: logical error rate for static / own-patch / neighbour-informed / perfect-knowledge
   decoding.

**Must-do before submission**
- [ ] Finish multi-patch tomography and neighbour-informed decoding (in progress).
- [ ] **Burst-model robustness:** repeat key results with physically simulated footprints
      (phonon/quasiparticle transport) or several distinct burst models. Reviewers will attack
      this first.
- [ ] **Direct baselines:** compare localization with REI-style centroids and decoding with
      Nayak-style field estimation, not only with naive centroids and static decoders.
- [ ] Analytic or semi-analytic form of the Cramér–Rao scaling law.
- [ ] Sensitivity to layout (gap size, margins), burst duration and drift.

**Would lift it to a top journal**
- [~] **Real-hardware validation:** bursts were found and coarsely localized in public data
      (R8). Still to do: full single-shot likelihood localization on real events; real-data
      multi-patch maps; a newer gap-engineered dataset with independently reported bursts as
      ground truth.
- [ ] One of the new angles in §6 working, especially early warning or population-level muon
      physics.

**Target venues and timeline**
- **ACM QCS 2027** (SIGARCH Quantum Computing and Systems; fault-tolerance track): abstract
  mid-January 2027, full paper about one week later, 10 pages. *Primary near-term target.*
- **LIFT 2027** (fault-tolerance meeting): abstract around mid-December 2026, for a talk.
  *Optional flag-planting.*
- **IEEE Quantum Week (QCE) 2027:** expected spring 2027 deadline. *Backup.*
- **PRX Quantum / npj Quantum Information:** the journal version once real-data validation and
  realistic footprints are in.

## 8. Known weaknesses and threats to validity

- **Footprint realism.** The burst shape is phenomenological. Robustness so far: fitting the wrong
  family barely hurt in one test.
- **Mostly simulation.** Real-data evidence is so far a first pass (R8). Real devices add drift, leakage, defect fluctuations and non-burst
  correlated noise, which may mimic or mask bursts.
- **Timing.** Microsecond rounds against microsecond phonon transit mean onset-time differences are
  barely resolvable today. Localization relies on spatial amplitude.
- **Identifiability.** Substrate susceptibility and burst strength trade off globally (maps are
  relative), and maps and impact positions are confounded with few events.
- **Scope.** Only memory experiments so far. Lattice surgery, magic-state factories and qLDPC codes
  are untested.
- **Small distances.** At distance 7, bursts cover the whole patch, so decoding gains vanish.
  Sensing still works on arrays.

## 9. What we want from a reader

1. **Missing prior work.** Anything that locates radiation impacts from QEC syndromes or qubit
   error rates *with reported accuracy*, builds chip maps from many events, localizes radioactive
   contamination in cryogenic devices, or reconstructs muon angles from qubit arrays. Exact titles
   or arXiv IDs, please.
2. **The weakest novelty claim**, and how a skeptical reviewer would attack it.
3. **The angle in §6 that is most surprising and still defensible**, and the minimal demonstration.
4. **An angle we have not considered.** Analogies from seismology, medical imaging, particle
   physics, astronomy, sensor networks, inverse problems or information theory are welcome.
5. **The single result that would make this a top-journal paper**, not a solid conference paper.
6. **The framing:** is "error correction as an imaging system" the strongest story, or is there a
   better headline?
