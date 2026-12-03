# Quantum Chip Seismology: project status, novelty, and path to a paper

> A self-contained brief on the current state of a research project: the idea, the model, the
> results, where the novelty is, what we have already set aside, and the plan for the paper. It
> contains no implementation details and assumes no other document. **If you are an AI agent or a
> colleague reading this cold, please stress-test it.** §11 lists the questions we most want
> answered.

---

## 1. The idea

A fault-tolerant quantum computer measures error syndromes on every logical patch, roughly every
microsecond, and today uses them only for decoding. When an ionizing particle (a cosmic-ray muon,
or a gamma or alpha from radioactive material) hits a superconducting chip, the deposited energy
spreads through the substrate as phonons. The phonons create quasiparticles, and those cause a
**burst of errors centred near the impact**, which lasts much longer than one QEC round.

We read the syndrome stream **as a seismometer network** and solve the inverse problem:
*syndromes → physical event*.

- Each stabilizer check is a pixel.
- Each logical patch is a seismometer station.
- The tiled chip is the network.

From this we aim to:
1. **Locate** each impact (position, onset round, strength).
2. **Find radioactive hotspots, or deliberate fault-injection sources**, from the spatial
   statistics of many impacts.
3. **Characterize the substrate** from the stream of impacts (see §3 for what our current model
   can and cannot represent).
4. **Decode better** during a burst, using what neighbouring patches saw.

No extra hardware is needed. The sensor is the error correction the machine already runs.

## 2. Why it matters, and the main threat to the premise

- **Radiation is a known limit on fault tolerance.** Bursts are correlated errors that QEC is not
  designed for. Knowing *where* and *how strong* each burst is beats knowing only *that* one
  happened.
- **Free, continuous diagnostics.** Substrates, packaging contamination and phonon-mitigation
  structures are normally characterized with dedicated sensors or test chips. A running machine
  could monitor them as a by-product of computing.
- **Sensing improves with scale.** More patches give denser coverage, and better qubits lower the
  background (results R3 and R4).

**The threat: gap engineering.** Engineering different superconducting gaps across the Josephson
junctions strongly suppresses quasiparticle-induced bursts. One study reports essentially no
bursts detected afterwards; another reports about 5× fewer. If impacts stop producing syndrome
bursts, there is nothing to invert. Our candidate answers, none yet quantified:
- The impact rate scales with substrate area, so wafer-scale chips see 100–1000× more impacts.
- Lower physical error rates make weaker residual bursts detectable (R4).
- Many platforms are not gap-engineered.
- Measuring how well gap engineering works is itself a use.
- *Active* probing does not depend on natural bursts (§9).

## 3. The model (what the simulations assume)

**Hardware abstraction.**
- Rotated surface-code memory, simulated at circuit level with uniform physical error rate
  p0 = 10⁻³ unless stated.
- Positions are measured in **data-qubit spacings**.
- A multi-patch chip is a grid of distance-d patches separated by gaps of 2 spacings, with a
  margin of 3 spacings around the array. One impact affects all patches through the shared
  substrate.
- Patches are independent codes; only the substrate couples them.

**Burst (forward) model.** An impact at position r₀, onset round t₀ and amplitude A adds to each
qubit q, in every round after onset, an extra depolarizing probability

  `A · χ(r_q) · F(|r_q − r₀|) · exp(−(t − t₀)/τ)`, capped at 0.5.

- **Footprint F:** a radially symmetric decay with a length scale of about 3 spacings, either
  power-law `1/(1 + (r/λ)²)` or exponential.
- **Duration τ:** real bursts last ~10⁴ rounds, so within our 20-round windows a burst is a
  *step*: on after onset, constant thereafter.
- **Susceptibility χ(r):** a **local multiplicative gain at each qubit**. It is 1 by default,
  below 1 at a "phonon trap" and above 1 at a "defect".
  - **Important limitation:** this is *not* a transport model. A real phonon trap absorbs phonons
    in transit and shadows qubits beyond it. A local gain cannot represent that: an impact on one
    side of a trap affects the far side exactly as if the trap were absent. The substrate results
    below are therefore **site calibration ("flat-fielding")**, not tomography.
- **Not modelled yet:** ballistic phonon focusing along crystal axes, finite propagation delay,
  path attenuation, drift, leakage, defect fluctuations.

**Observation and inverse model.**
- Each detector, a stabilizer comparison between consecutive rounds, fires with probability
  `background + strength × footprint at that detector`. The footprint is switched on after the
  onset.
- The background per detector is measured on burst-free data.
- We fit position, onset, strength and footprint length by **maximum likelihood**. For step
  bursts this reduces exactly to per-check counts of firings after the onset, which is fast.
- **Detection** uses the likelihood ratio against "no impact", with the threshold set on
  burst-free data at a **1% false-alarm rate**.
- **Substrate maps:** alternate between locating all impacts given χ and fitting χ per check
  given the impacts. χ is only identifiable up to a global scale.
- **Source finding:** fit a "uniform background plus one Gaussian cluster" mixture to the located
  impact positions.

**Circularity caveat.** In R1–R7 the data were generated with the same family of model we invert,
the "inverse crime". The exceptions are a mismatch test (generate with a power-law footprint,
invert with an exponential one), the real-data first pass (R8), and the physics-based test R9,
where data come from a transport model the locator does not contain.

## 4. Results (simulation unless stated)

| # | Result | Evidence |
|---|---|---|
| **R1** | **Impacts can be located from syndromes alone to about one spacing.** | Single patch, impacts over the patch: median error 1.1–1.5 spacings at A = 0.1, onset within ±1 round in ~70% of cases, 2–4× better than the naive centroid of syndrome activity. Inverting with the wrong footprint family barely hurts (1.1–1.7). Impacts off the patch: 2–4.5 spacings. |
| **R2** | **The estimator is near-optimal for this model.** | The Cramér–Rao bound (CRB) matches what we achieve on a multi-patch chip (1.44 vs 1.42 spacings median). Single patch: within ~1.4× of the bound, on a small sample. |
| **R3** | **A tiled chip is a detector array; sensing improves with array size.** | 3×3 array of distance-7 patches vs one patch, same impacts: detection 91% vs 34%, median error **1.4 vs 5.9** spacings. Impacts in gaps between patches: 1.4. Chip-median CRB: 5.9 (1 patch), 2.8 (2×2), 1.4 (3×3), 1.1 (4×4). |
| **R4** | **Better qubits make better detectors, mostly for weak bursts.** | Lowering p0 from 3×10⁻³ to 10⁻⁴ halves the CRB for weak bursts (A = 0.01: 6.1 → 3.1 spacings) and barely changes strong ones (A = 0.1: 1.03 → 0.87). |
| **R5** | **Flat-fielding of local susceptibility works (not tomography).** | Single distance-11 patch, hidden χ map with a low-χ stripe and a high-χ disk: the recovered map correlates with the truth at 0.59 (25 impacts), 0.74 (100) and 0.80 (600). Region classification is still coarse. Caveat: see §3. A local high-χ "defect" may already be visible in quiet-time syndrome statistics. |
| **R6** | **A hidden source can be located, without background clutter so far.** | A 3×3 array with 40% of impacts clustered around a source in a gap between patches, with no patch above it: located to **0.8 spacings from 25 impacts and 0.22 from 400**. A single patch cannot (~9). **Not yet tested:** a realistic uniform background with a weak source, minimum detectable activity. Physical regime: only emitters very close to the chip (interposer or packaging, or surface α/β) give compact clusters. Ambient gammas have cm-scale mean free paths in Si and look uniform. |
| **R6b** | **Forensics against background clutter: the array detects and pins a weak source; a single patch cannot locate it.** | A source in a gap between patches on top of a uniform impact background, with a scan test (likelihood ratio for uniform + cluster vs uniform, maximized over position and width; threshold from background-only streams at **1% false-alarm rate**). Detection and localization errors are resampled per chip region from the measured pipeline (R3). **Array, 90% detection:** a source contributing 20% as many impacts as the background is caught after 100 impacts, 10% after 500, 5% after 1,000. Once detected, the source is located to **0.5 spacings**. **Single patch:** needs 2–5× more impacts and **cannot locate** the source (error ~8 spacings); it only senses a rate excess. **1–2% sources:** not reliably detected within 2,000 impacts (36% at 2% and 2,000). *For scale:* an unmitigated chip of this size sees roughly 0.1–0.5 impacts/s, so 1,000 impacts is about 0.5–3 hours. *Caveats:* the null density is uniform, not yet weighted by position-dependent detection efficiency (which should raise power); errors are resampled from a few hundred measured events. |
| **R9** | **The locator survives physics it was not built for (non-circular test).** | Impacts generated by a 2D phonon/quasiparticle transport model: phonons diffuse with reflecting chip edges and are absorbed in transit by traps; quasiparticles diffuse, recombine (x², so non-exponential decay) and are trapped; errors are T1-like (biased toward Z, plus readout flips), not depolarizing. Inverted with the **unchanged** parametric locator (radial footprint, step in time, depolarizing). 3×3 array, 240 impacts per substrate, 1% false-alarm rate. **Median error among detections:** homogeneous 1.33 spacings; **with an absorbing trap stripe in a gap** (shadowing) 1.35; **anisotropic phonon transport (3:1)** 1.26. 90th percentile about 3 spacings for both non-radial cases. **REI-style centroid on the same events: 6.4–7.4 spacings** (5× worse). Onset within ±2 rounds for ~80%. *Caveats:* detection fraction is 32–38%, set by the amplitude range drawn (many impacts are weak); the homogeneous case uses a footprint scale inside the locator's grid, so the trap and anisotropic cases are the real test. |
| **R7** | **Burst-aware decoding helps at larger distance.** | Distance 11, A ≥ 0.05: logical error rate falls from 9.2% to 6.3% when the decoder is reweighted around the impact located from the same shot (paired test p = 0.003). Perfect knowledge of the impact gives 5.9%. Distance 7: no gain even with perfect knowledge, because the burst covers the whole patch. A pre-registered replication with ~4× more shots and distance 15 is running. |
| **R8** | **Real hardware data contains localizable bursts (first pass).** | A public 2022 superconducting-processor QEC dataset (before gap engineering), with shots in acquisition order, so a burst appears as consecutive high-activity shots decaying over ~200 shots. **Distance-25 repetition code** (500k shots): 4 bursts, 3 impact-like, whose fitted footprint centres are at **distinct positions**, one inside the array and two off it. **Surface-code runs** (distances 3 and 5): 44 bursts in 39 of 130 runs, a rate consistent with the repetition code. **Control:** shuffling shot order removes all bursts. Within a shot, bursts are step-like, as our model assumes. *Caveats:* coarse least-squares fits, not yet the full likelihood; the shot rate is inferred. |
| **N1** | **Negative result: single-event muon tracks are not resolvable.** | An inclined muon should elongate the footprint, but the CRB shows the ~3-spacing footprint swamps the track. Elongation becomes resolvable only beyond ~75° zenith, where muons are rare. |

**In progress:**
- Tomography and source finding on the full 3×3 array, with a REI-style baseline (see §5) run on
  the same events.
- **Neighbour-informed decoding:** decoding one patch with the impact located from *all*
  patches, broken down by impact geometry (inside, grazing, near, far).
- On real data: the full likelihood locator on the real bursts; burst maps from surface-code
  patches at different chip positions.

## 5. Prior work and our boundary

| Prior work | What it does | Our boundary |
|---|---|---|
| **Combes et al. 2014** (arXiv 1405.5656); Fowler et al. 2014 (arXiv 1405.1454); Kelly et al., *PRA* 2016; Wagner et al., *PRL* 2023 | The conceptual lineage: syndromes as an in-situ diagnostic, estimating static or slowly drifting error channels | We invert **transient physical events** (location, onset, strength) and build on them. This is not channel estimation. |
| Gicev et al., *PRR* 2024 | Static, spatially inhomogeneous noise from syndrome statistics | Static noise. Our events are transient. |
| **SuperCDMS phonon position reconstruction** (e.g., Anderson et al., *JLTP* 2014, arXiv 1405.4215; arXiv 1611.04083) | Two decades of locating impacts in cryogenic Si/Ge crystals from a few phonon sensors, including to reject surface contamination | **The methodological ancestor.** Our sensors are the stabilizer checks of a running computer: dense, binary, and free. |
| McEwen et al., *Nat. Phys.* 2022 | Observes bursts, their spatial spread and ms-scale decay | Characterization only, no inversion. |
| Wilen et al., *Nature* 2021; Thorbeck et al., *PRX Quantum* 2023 | Correlated charge jumps and relaxation from impacts | Charge-jump magnitudes are stated to be unable to triangulate impacts. We use error rates. |
| Harrington et al. 2024 (arXiv 2402.03208) | External scintillators in coincidence with a qubit array | Needs external detectors. A natural ground truth for us. |
| Vepsäläinen et al., *Nature* 2020; Cardani et al., *Nat. Commun.* 2021 | Environmental radioactivity limits coherence | Motivation for source finding and particle ID. |
| **McEwen et al., *PRL* 2024 (gap engineering)**; Google Willow (2024/25) | Suppress quasiparticle bursts | The main threat (§2). |
| Suzuki et al., **Q3DE** (MICRO 2022) | Region-level burst detection from syndromes, code deformation, decoder rollback | No precise localization, nothing across events. |
| Vallero et al. 2025, **REI** (arXiv 2506.16834) | Rule-based per-event detector: thresholded per-qubit rates → weighted centroid + radius → syndrome-flip decoding | **Closest to our localization.** No likelihood, no reported accuracy, no onset or strength, nothing across events. We now run a REI-style centroid as a baseline. |
| Nayak et al. 2026 (arXiv 2603.18231) | A per-qubit quasiparticle density field (diffusion dynamics) estimated jointly with decoding by variational EM or a Kalman filter. Strong decoding gains. | **Closest overall.** A field estimated for decoding: no parametric localization, no accuracy, nothing across events, no source finding, no cross-patch study. Their decoding is stronger than our reweighting. |
| Burst detection by syndrome-rate thresholds (magic-state factories; in-situ benchmarking) | Detect a burst and treat it as an erasure | Detection only. |
| Iaia et al. 2022; Martinis 2021; G4CMP phonon/QP simulation | Downconversion; forward physics | Forward only. A source of non-circular test data for us. |

## 6. Novelty claims, as they stand now

1. **Source localization and fault-injection forensics from QEC data.** *High.* It holds up
   against background clutter down to ~5% source fraction (R6b), and only an array can locate the
   source. Open: efficiency-weighted statistic, weaker sources, a sequential (onset) version for
   deliberate injection.
2. **A tiled chip as an impact-detector array, with a CRB-backed scaling law** (R2–R4).
   *Medium-high.*
3. **Calibrated parametric localization with reported accuracy, near-optimal** (R1, R2).
   *Medium-high.* Must beat REI-style centroids head-to-head, and must be clearly separated from
   SuperCDMS-style reconstruction (different sensors, density and readout).
4. **Substrate imaging.** *Medium as currently modelled (flat-fielding).* It becomes *high* if
   upgraded to transmission tomography (§9) and validated on data from a different physical
   simulator.
5. **Neighbour-informed decoding.** *Medium, if the stratified result shows a gain* for grazing
   and gap impacts.
6. **Burst-aware decoding per se.** *Low.* Q3DE, REI and Nayak et al. have versions. It appears
   only as a downstream use.

## 7. What an external review changed

A cold-read review of an earlier version of this brief led to these changes:
- **Accepted:** R5 is flat-fielding, not tomography. R6 lacks background clutter. All results
  except R8 risk the inverse crime. The prior-work map was missing the in-situ QEC
  characterization lineage, SuperCDMS position reconstruction, gap engineering and the
  radioactivity literature (now in §5). Gap engineering is the main threat (§2).
- **Accepted, and the plan changed:** forensics as a scan test is now the lead novelty direction
  (first pass R6b). The non-circular forward model is done (R9) and the REI baseline is on every
  localization result; Nayak baselines and decoding stratified by impact geometry are next.
- **Title:** "Quantum Chip Seismology". Each stabilizer is a pixel, each patch is a station.

## 8. Directions considered and set aside

- **Earthquake early warning** (detect the wave at near patches, protect far ones). Phonons cross
  1 cm of Si in ~1.2–1.7 µs, about one QEC round and faster than decoding latency. It is viable
  only for >5 cm chips, or for protecting long operations during the 100–500 µs recovery tail.
- **Muon zenith-angle physics** (single-event or population-level). Tracks are sub-millimetre in
  a 0.5 mm wafer (N1), and crystalline phonon focusing would swamp any geometric elongation.

## 9. Open directions (candidates beyond the first paper)

- **Transmission ("ray-path") tomography: the real seismology.** Replace the local gain with a
  source-to-receiver model in which an absorption field attenuates phonons along the path from
  impact to qubit. This can image an absorber **inside a gap with no qubits**, using impacts on
  one side and patches on the other, like cross-well seismic tomography or CT.
- **Phonon-focusing anisotropy.** Fit footprint orientation to separate anisotropic ballistic
  transport (crystal-axis caustics) from isotropic diffusive quasiparticle transport.
- **In-situ calorimetry and particle ID.** Unfold the burst-strength spectrum, corrected for
  position-dependent efficiency, into components: muons (a Landau peak, ~150–200 keV in 0.5 mm
  Si), gammas (a Compton continuum) and surface alphas (a ~5.3 MeV line). This tells engineers
  whether their error floor needs an underground site, shielding or cleaner packaging.
- **Active seismology ("thumper truck").** Inject controlled phonon/QP probes at known positions
  and times (high-power readout or flux-line pulses) to calibrate the substrate response and break
  the χ-vs-strength degeneracy. This **survives gap engineering**, because the probe strength is
  under our control.
- **qLDPC codes as coded apertures.** Non-local checks multiplex distant regions, like a
  coded-aperture telescope, trading spatial resolution for coverage.
- **Sentinel layout co-design.** Cheap detection-only codes in the gaps; the qubit cost of a given
  localization accuracy.
- **Distributed machines.** Coincident bursts across cryostats (cosmic air showers) as correlated
  faults across modules.

## 10. Path to a paper

**Working title (systems framing):** *Quantum Chip Seismology: Zero-Overhead Fault Telemetry,
Substrate Diagnostics, and Cross-Patch Decoding from QEC Syndromes.*
**Journal variant:** *Quantum chip seismology: imaging superconducting substrates with the
syndromes of a running quantum computer.*

**Draft abstract.** Fault-tolerant quantum computers measure error syndromes continuously but use
them only for decoding. We show that these syndromes form a dense sensor network for the chip.
Treating radiation-induced error bursts as seismic events, we cast impact localization as a
calibrated statistical inverse problem. We reach about one-qubit-spacing accuracy, close to the
Cramér–Rao bound, and the accuracy improves with array size and qubit quality. Aggregating
impacts, we locate localized radiation sources, including between logical patches and against
background, and we show that information from neighbouring patches improves decoding during
bursts. We find burst signatures in public QEC data from a superconducting processor. Error
correction can double as continuous, hardware-free chip telemetry.

**What the paper needs: the core evidence.**
1. **A non-circular forward model:** first version done (R9): accuracy holds under trap shadowing,
   anisotropy, recombination and T1-like noise. Full G4CMP-based simulation would strengthen this
   further, as would χ tomography (R5) tested on the same transport data.
2. **Baselines:** a REI-style centroid for localization; Nayak-style field estimation for
   decoding.
3. **Forensics with background clutter:** first pass done (R6b). Next: an efficiency-weighted
   GLRT, per-event localization covariance, weaker sources (0.5–2%), and a sequential version for
   sudden-onset injection.
4. **Neighbour-informed decoding by impact geometry.**
5. **Real data:** the full likelihood locator on real bursts.

**Figures:** concept; localization accuracy vs CRB; array scaling; forensics detection curves;
decoding by geometry; real-data bursts.

**What would make it definitive:**
- **Out-of-sample prediction on real hardware:** split real bursts chronologically, infer a chip
  response map from the first half, and show a significant likelihood gain on the unseen second
  half. Contrast pre- and post-gap-engineering devices.
- Transmission tomography validated on independent physics.

## 11. Questions for a reader

1. **The gap-engineering threat:** is there a quantitative argument, or a dataset, that settles
   whether natural-burst sensing survives on gap-engineered chips? Is active seismology the
   right pivot if not?
2. **Forensics:** what is the right scan statistic (space-time Kulldorff scan, a likelihood ratio
   with an unknown source position), and what realistic source-to-background ratios should we
   test (e.g., ²¹⁰Pb in solder bumps or an interposer vs the muon flux)?
3. **Non-circular validation:** R9 uses 2D diffusion with traps, anisotropy, recombination and
   T1-like errors. What would a skeptical device physicist still demand short of G4CMP: 3D
   substrate depth, ballistic phonon focusing caustics, time-resolved downconversion?
4. **Prior work we may still be missing**, especially 2025–2026 preprints on localizing impacts
   from QEC data or qubit error rates with reported accuracy.
5. **Which single result would most raise the paper's ceiling?**
