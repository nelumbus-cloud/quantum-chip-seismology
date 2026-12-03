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
| **R5. Substrate *flat-fielding* works; true tomography not yet shown.** | With a hidden map containing a phonon-trap stripe and a defective region, the recovered susceptibility map correlates with the truth at 0.59 (25 impacts), 0.74 (100) and 0.80 (600). Real chips see thousands of impacts per day. Region-level classification is still coarse. **Limitation (from external review):** the model is a *local per-qubit gain* χ(x). A real phonon trap is an absorber in the transport, casting a *shadow* on the far side, and a local gain cannot represent that. This is site calibration, not tomography. A defective region may also already show up in quiet-time syndrome statistics. See §6, transmission tomography. |
| **R6. Radioactive sources can be located (no background clutter yet).** | A hidden source placed in a gap between patches, with no patch above it, is recovered to **0.8 spacings from 25 impacts and 0.22 from 400** on a multi-patch chip. A single patch cannot do it (~9 spacings). **Missing:** a realistic uniform background of cosmic and ambient events, minimum detectable source activity, and the physical regime (only near-chip or surface α/β emitters produce compact clusters; ambient gammas have cm-scale mean free paths in Si). |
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
| Phonon/quasiparticle simulations (G4CMP-based); phonon downconversion (Iaia et al., *Nat. Commun.* 2022; Martinis, *npj QI* 2021) | Forward physics and mitigation | Forward direction only. Useful to us as a realistic simulator. |
| **McEwen et al., *PRL* 2024, gap engineering** (arXiv 2402.15644); Willow (Google, *Nature* 2024/25) | Gap engineering suppresses QP-induced bursts: "essentially no bursts detected" in that work; a 2025 Yale study reports ~5× fewer | **The biggest threat to our premise** (see §8): on gap-engineered chips, impacts may no longer produce syndrome bursts. |
| **Combes et al. 2014**, "In-situ characterization of quantum devices with error correction" (arXiv 1405.5656); Fowler et al. 2014 (arXiv 1405.1454); Kelly et al., *PRA* 2016 (in-situ calibration during repetitive error detection); Wagner et al., *PRL* 2023 (Pauli channels from syndromes) | **The conceptual lineage:** syndromes as a continuous in-situ diagnostic | Static or slowly drifting *noise-channel* estimation. **Our boundary: inversion of transient physical events**, and imaging the substrate from them. We must cite this line and draw the boundary explicitly. |
| **SuperCDMS phonon-based position reconstruction** (e.g., Anderson et al., *J. Low Temp. Phys.* 2014, arXiv 1405.4215; SNOLAB low-mass detector design, arXiv 1611.04083) | Cryogenic dark-matter detectors have reconstructed (x, y) impact positions from sparse phonon sensors on Si/Ge crystals for ~20 years, including to fiducialize surface contamination | **We must cite this as the methodological ancestor.** Our twist: the "phonon sensors" are stabilizer checks of a running computer, they are dense, and the readout is binary syndrome data. |
| Harrington et al. 2024 (arXiv 2402.03208) | External scintillators in coincidence with a qubit array, tagging muons vs local radioactivity | External detectors; our method needs none. Natural ground truth for validation. |
| Vepsäläinen et al., *Nature* 2020; Cardani et al., *Nat. Commun.* 2021 (underground) | Environmental radioactivity limits coherence | Motivates source finding and particle ID; no localization. |
| Qubit-based phonon/particle sensors (e.g., a quasiparticle-amplifying transmon; *citation unverified*) | Dedicated qubit sensors | Purpose-built sensors, not a running computer's QEC. |

## 5. Novelty claims, ranked by how defensible we think they are

1. **Radioactive-source localization and fault-injection forensics from QEC data.** *High, once
   tested against realistic background clutter* (a scan statistic, minimum detectable activity).
2. **Substrate imaging from an impact stream.** *Medium as currently modelled (flat-fielding).
   High if upgraded to transmission tomography* (imaging absorbers in transport, including in
   gaps with no qubits) **and** validated on a forward simulator different from the inverse model.
3. **The multi-patch chip as a detector array**, with sensing that improves as machines grow
   (R3, R4) and a Cramér–Rao bound backing it. *Medium-high.*
4. **Calibrated parametric localization with reported accuracy and a near-optimal estimator**
   (R1, R2). *Medium-high:* REI does centroids without accuracy; Nayak et al. estimate a field.
5. **Neighbour-informed decoding** (in progress). *Medium if it works:* no burst-aware decoder we
   know of uses other patches' syndromes.
6. **Burst-aware decoding as such** (R7). *Low:* Q3DE, REI and Nayak et al. all have versions,
   and Nayak's gains are larger. It appears in the paper only as a downstream use.

**Framing we intend to use (revised after review):** *"Quantum chip seismology."* Each stabilizer is a pixel, each logical patch is a seismometer *station*, and the chip is the *network*. Our resolution is sub-logical-qubit, about one data-qubit spacing. Earlier wording: *"Error correction as an imaging system."* Prior work asks "how do
we survive bursts?". We ask "what do bursts tell us about the machine?", and show that the answer
gets better as machines scale.

## 6. Candidate angles not yet pursued (open to critique)

- **Earthquake early warning.** *(Demoted after review: acoustic phonons cross 1 cm of Si in ~1.2–1.7 µs, about one QEC round and faster than decoding latency. Only viable for >5 cm wafer-scale chips or for protecting long operations during the 100–500 µs quasiparticle recovery tail.)* Phonons travel at ~km/s across centimetre-scale chips, so distant
  patches are hit several rounds after near ones. Detect the leading edge and protect far patches
  *before* the burst arrives: pause lattice surgery, delay non-Clifford gates, pre-weight decoders.
- **Population-level muon physics.** *(Demoted after review: sub-millimetre tracks in a 0.5 mm wafer are swamped by Si(100) crystalline phonon focusing.)* Single tracks are unresolvable (N1), but the information on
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
- **Forensics (promoted: the strongest angle per review).** Pose source finding as a
  Neyman–Pearson / space-time *scan test*: a stationary uniform Poisson background (cosmic and
  ambient) vs a localized excess (an accidental hot contaminant, or a deliberate fault-injection
  attack on a cloud QPU). Minimal demonstration: time to detection at 1% false-alarm rate vs
  signal-to-background ratio, for an array vs a single patch.
- **Transmission (ray-path) tomography: real seismology.** Replace the local gain χ(x) with a
  source-receiver model, where the attenuation between impact and qubit integrates an absorption
  field α along the path. This can image a phonon trap **inside a gap with no qubits**, using
  impacts on one side and patches on the other, like cross-well seismic tomography or CT. Fitting
  footprint orientation could separate anisotropic ballistic phonon transport (Si(100) phonon
  focusing) from isotropic diffusive quasiparticle transport.
- **In-situ calorimetry and particle ID.** Unfold the burst-strength spectrum, corrected for
  position-dependent efficiency, with standard regularized unfolding. Vertical muons give a Landau
  peak (~150–200 keV in 0.5 mm Si), gammas a Compton continuum, surface ²¹⁰Po alphas a ~5.3 MeV
  line. Output: what fraction of the error floor is muons (needs underground or veto), gammas
  (needs shielding) or alphas (needs cleaner packaging).
- **Active seismology ("thumper truck").** Inject controlled phonon/QP probes at known positions
  and times (high-power readout pulses, flux-line heating, local microwave bursts) to calibrate the
  substrate response. This breaks the susceptibility-vs-energy degeneracy, and it **survives gap
  engineering**, since the probe strength is under our control.
- **qLDPC codes as coded-aperture imaging.** Non-local checks multiplex distant regions, so an
  impact gives a sparse, non-local syndrome signature, like a coded-aperture telescope. Code
  locality trades spatial resolution against compressed-sensing coverage.

## 7. Path to a full paper

**Working title options**
- **Preferred:** *"Quantum Chip Seismology: Zero-Overhead Fault Telemetry, Substrate
  Diagnostics, and Cross-Patch Decoding from QEC Syndromes"* (systems venue)
- Journal variant: *"Quantum chip seismology: imaging superconducting substrates with the
  syndromes of a running quantum computer"*
- *(Dropped: "Every logical qubit is a pixel". It undersells the resolution, because each
  stabilizer is a pixel and each patch is a station.)*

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

**Must-do before the ACM QCS submission (from external review; cut speculative angles for QCS)**
- [ ] **Non-circular footprint robustness:** generate data with a 2D phonon/QP
      diffusion–absorption PDE (G4CMP if time allows) and invert with our parametric model.
      This addresses the inverse-crime objection.
- [ ] **Direct baselines:** REI-style centroid localization; Nayak-style field estimation for
      decoding.
- [ ] **Background-cluttered source finding (forensics scan test):** time to detection vs
      signal-to-background ratio; minimum detectable activity.
- [ ] **Neighbour-informed decoding stratified by impact geometry** (inside / gap / grazing).
      The gain is expected only where the target patch sees just the tail.

**Must-do before submission (general)**
- [ ] Finish multi-patch tomography and neighbour-informed decoding (in progress).
- [ ] **Burst-model robustness:** repeat key results with physically simulated footprints
      (phonon/quasiparticle transport) or several distinct burst models. Reviewers will attack
      this first.
- [ ] **Direct baselines:** compare localization with REI-style centroids and decoding with
      Nayak-style field estimation, not only with naive centroids and static decoders.
- [ ] Analytic or semi-analytic form of the Cramér–Rao scaling law.
- [ ] Sensitivity to layout (gap size, margins), burst duration and drift.

**Would lift it to a top journal**
- [ ] **Out-of-sample prediction on real hardware:** split real bursts chronologically into
      halves A and B, infer a chip response, attenuation or recovery map from A, and show a
      significant likelihood gain predicting the unseen footprints in B. Contrast a pre- and a
      post-gap-engineering device.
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

- **Gap engineering may remove the signal (the top threat).** On gap-engineered chips, impacts
  may no longer cause syndrome bursts (McEwen et al. 2024 report essentially none; others report
  ~5× fewer). Possible answers:
  1. Impact rate scales with substrate area: wafer-scale machines see 100–1000× more impacts.
  2. R4: better qubits recover sensitivity to the weaker residual bursts.
  3. Non-gap-engineered platforms and other qubit modalities.
  4. *Measuring how well gap engineering works* is itself a use case.
  5. Active seismology, which does not depend on natural bursts.

  We need a quantitative answer, ideally on a gap-engineered dataset.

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
