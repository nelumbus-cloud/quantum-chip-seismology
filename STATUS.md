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
bursts, there is nothing to invert. Our answers:
- **Bursts have not gone away on the newest hardware.** Google's Willow processor (2024) reports
  that its logical performance is limited by rare correlated error events roughly **once per
  hour**, whose **origin is not yet understood**. A locator that returns position, onset,
  footprint and strength per event is a direct tool for diagnosing exactly these events
  (radiation, TLS, control faults and other causes have different spatial and temporal
  signatures). We do not assume they are radiation.
- **Sensitivity grows as qubits improve.** The weakest detectable burst falls with the background
  error rate; R4 measures about 2× for weak bursts from p0 = 3×10⁻³ to 10⁻³. A simple
  signal-to-noise estimate (excess counts over a √p0 background) suggests A_min ∝ √p0, i.e.
  about 5× lower from 3×10⁻³ to 10⁻⁴, and integrating over a longer burst tail adds more
  (√(window ratio)). This holds only while the burst is weak relative to the background. Once
  p0 falls below the burst amplitude, sensitivity hits a counting floor set by the number of
  detectors and rounds, so the √p0 gain saturates. To be checked with the CRB.
- **Newer hardware, measured (R11, R12).** Frequent extended bursts are indeed gone on the newer
  generation; frequent events are now single faulty qubits at pinned sites. **We found the hourly
  events in public data (R11).** In the released Willow-generation
  distance-29 repetition-code run (2×10¹⁰ cycles) we find six large events at exactly the
  reported rate. Each has an abrupt onset and millisecond decay, and five of six have a
  localized footprint, so natural correlated events persist on this hardware generation and are
  sensable and locatable from syndromes alone. *Still to establish:* whether this device is
  gap-engineered, and the physical cause.
- **Area grows with scale.** The impact rate scales with substrate area, so wafer-scale chips see
  100–1000× more impacts than today's.
- **Gap engineering is fabricated, so it varies.** Junctions whose gap asymmetry came out weak
  look normal in quiet-time T1 but light up during impacts. A susceptibility map (R5) built from
  bursts is therefore an **in-situ map of where gap engineering failed**, which quiet-time noise
  maps cannot see. This turns the threat into a use.
- Bursts from non-quasiparticle mechanisms (TLS scrambling, charge jumps) are not removed by gap
  engineering, and many platforms are not gap-engineered.
- *Active* probing does not depend on natural bursts (§9). It is **not** the main line: injecting
  pulses breaks the passive, zero-overhead premise and cannot detect contamination or
  injected faults. It stays a bring-up and calibration mode (breaking the χ-vs-strength
  degeneracy). We broaden the target from quasiparticle bursts to **any spatially correlated
  burst**: residual radiation, charge/TLS jumps, control faults, crosstalk injection.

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
  power-law `1/(1 + (r/λ)²)` or exponential. *Physical meaning:* with qubit spacings of order a
  millimetre, a 3-spacing footprint corresponds to a **phonon-trapped (e.g., backside-metallized)
  chip**. On an untrapped substrate phonons reverberate across the die and the footprint is
  chip-wide. This is a trade-off, not a free parameter: traps sharpen the point-spread function
  but fewer patches see each event. We are measuring it directly (footprint sweep at fixed
  deposited energy).
- **Duration τ:** real bursts last ~10⁴ rounds, so within our 20-round windows a burst is a
  *step*: on after onset, constant thereafter.
- **Susceptibility χ(r):** a **local multiplicative gain at each qubit**. It is 1 by default,
  below 1 at a "phonon trap" and above 1 at a "defect".
  - **Important limitation:** this is *not* a transport model. A real phonon trap absorbs phonons
    in transit and shadows qubits beyond it. A local gain cannot represent that: an impact on one
    side of a trap affects the far side exactly as if the trap were absent. The substrate results
    below are therefore **site calibration ("flat-fielding")**, not tomography.
- **Not modelled yet:** ballistic phonon focusing along crystal axes (caustics), substrate
  depth, finite propagation delay across a large array (a few rounds across several cm), drift,
  leakage spreading through two-qubit gates.

**Observation and inverse model.**
- Each detector, a stabilizer comparison between consecutive rounds, fires with probability
  `background + strength × footprint at that detector`. The footprint is switched on after the
  onset.
- The background per detector is measured on burst-free data.
- We fit position, onset, strength and footprint length by **maximum likelihood**. For step
  bursts this reduces exactly to per-check counts of firings after the onset, which is fast.
- **This is a composite (pseudo-)likelihood.** Detectors are not conditionally independent: one
  data-qubit error flips up to four detectors, and a measurement error flips two consecutive
  rounds. Point estimates stay consistent, but the inverse Fisher information is not guaranteed
  to be the true bound. Our data are always simulated with full circuit-level correlations, so
  empirical errors are honest; the Godambe (sandwich) variance is the right check on R2.
- **Detection** uses the likelihood ratio against "no impact". Composite likelihood ratios do not
  follow χ² null distributions, and the position search adds a look-elsewhere effect, so the
  threshold is always set **empirically** on burst-free data, at a **1% false-alarm rate**.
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
| **R2** | **The estimator is near-optimal for this model.** | The Cramér–Rao bound (CRB) matches what we achieve on a multi-patch chip (1.44 vs 1.42 spacings median). Single patch: within ~1.4× of the bound, on a small sample. *Caveat:* the bound is computed from the independent-detector likelihood, while the data carry full circuit correlations; the agreement is empirical, and a sandwich-variance check is pending. |
| **R3** | **A tiled chip is a detector array; sensing improves with array size.** | 3×3 array of distance-7 patches vs one patch, same impacts: detection 91% vs 34%, median error **1.4 vs 5.9** spacings. Impacts in gaps between patches: 1.4. Chip-median CRB: 5.9 (1 patch), 2.8 (2×2), 1.4 (3×3), 1.1 (4×4). |
| **R4** | **Better qubits make better detectors, mostly for weak bursts.** | Lowering p0 from 3×10⁻³ to 10⁻⁴ halves the CRB for weak bursts (A = 0.01: 6.1 → 3.1 spacings) and barely changes strong ones (A = 0.1: 1.03 → 0.87). |
| **R5** | **Flat-fielding of local susceptibility works (not tomography).** | Single distance-11 patch, hidden χ map with a low-χ stripe and a high-χ disk: the recovered map correlates with the truth at 0.59 (25 impacts), 0.74 (100) and 0.80 (600). Region classification is still coarse. Caveat: see §3. A local high-χ "defect" may already be visible in quiet-time syndrome statistics. |
| **R6** | **A hidden source can be located, without background clutter so far.** | A 3×3 array with 40% of impacts clustered around a source in a gap between patches, with no patch above it: located to **0.8 spacings from 25 impacts and 0.22 from 400**. A single patch cannot (~9). **Not yet tested:** a realistic uniform background with a weak source, minimum detectable activity. Physical regime: only emitters very close to the chip (interposer or packaging, or surface α/β) give compact clusters. Ambient gammas have cm-scale mean free paths in Si and look uniform. |
| **R6b** | **Forensics against background clutter: the array detects and pins a weak source; a single patch cannot locate it.** | A source in a gap between patches on top of a uniform impact background, with a scan test (likelihood ratio for uniform + cluster vs uniform, maximized over position and width; threshold from background-only streams at **1% false-alarm rate**). Detection and localization errors are resampled per chip region from the measured pipeline (R3). **Array, 90% detection:** a source contributing 20% as many impacts as the background is caught after 100 impacts, 10% after 500, 5% after 1,000. Once detected, the source is located to **0.5 spacings**. **Single patch:** needs 2–5× more impacts and **cannot locate** the source (error ~8 spacings); it only senses a rate excess. **1–2% sources:** not reliably detected within 2,000 impacts (36% at 2% and 2,000). *For scale:* an unmitigated chip of this size sees roughly 0.1–0.5 impacts/s, so 1,000 impacts is about 0.5–3 hours. *Caveats:* the null density is uniform, not yet weighted by position-dependent detection efficiency; errors are resampled per region from a few hundred measured events, which misses position-dependent locator bias (e.g., pull toward patches) that can create spurious density peaks. The full version must build the null by pushing uniform synthetic impacts end-to-end through the locator. |
| **R9** | **The locator survives physics it was not built for (non-circular test).** | Impacts generated by a 2D phonon/quasiparticle transport model: phonons diffuse with reflecting chip edges and are absorbed in transit by traps; quasiparticles diffuse, recombine (x², so non-exponential decay) and are trapped; errors are T1-like (biased toward Z, plus readout flips), not depolarizing. Inverted with the **unchanged** parametric locator (radial footprint, step in time, depolarizing). 3×3 array, 240 impacts per substrate, 1% false-alarm rate. **Median error among detections:** homogeneous 1.33 spacings; **with an absorbing trap stripe in a gap** (shadowing) 1.35; **anisotropic phonon transport (3:1)** 1.26. 90th percentile about 3 spacings for both non-radial cases. **REI-style centroid on the same events: 6.4–7.4 spacings** (5× worse). Onset within ±2 rounds for ~80%. *Caveats:* detection fraction is 32–38%, set by the amplitude range drawn (many impacts are weak); the homogeneous case uses a footprint scale inside the locator's grid, so the trap and anisotropic cases are the real test. |
| **R10** | **Footprint scale is a resolution-vs-coverage trade-off; single-qubit faults barely trigger the detector.** | 3×3 array, 150 impacts per footprint scale at **fixed deposited energy** (peak ∝ 1/λ²), 1% false-alarm rate. Median error: λ = 0.75 spacings → 0.61 (but only 1.1 patches see the event, 77% detected); λ = 1.5 → 0.70 (98% detected); 3 → 1.35; 6 → 2.4; **chip-wide footprints (12–24 spacings) → 5.4–8.7 spacings, with detection falling to 59% and 21%**. The sweet spot is a phonon-trapped chip with footprints of 1.5–3 spacings; on an untrapped chip, localization degrades sharply. **Single-qubit faults** (leakage-like 5-round decays and persistent TLS-like faults, 100 each): the footprint detector fires on only **2–6%** of them (against 1% on clean data). Unlike a rate threshold, the spatial likelihood mostly ignores them. *Caveat:* leakage spreading through two-qubit gates is not modelled. |
| **R11** | **The unexplained hourly events on newer hardware: found, timed and mostly localized (first pass).** | Public Willow-generation data: a distance-29 repetition code (28 measure qubits snaking over a 2D grid), 200 sequential blocks, **2×10¹⁰ QEC cycles**, scanned shot by shot for bursts in detector activity. **Rate:** 6 large events (≥17σ above a rolling baseline), i.e. **one per 3.3×10⁹ cycles, matching the reported "about once per hour" (3×10⁹ cycles)**. **Time:** each switches on abruptly at a definite round inside a shot (e.g., round 120 of 1,000; the rate jumps 2.5–3.5×) and decays over ~1–2 shots (~1–2 ms). **Space:** each raises 46–96% of the chain's checks, but **5 of 6 are fitted far better by a centred footprint than by a uniform chip-wide rise** (log-likelihood gains 500–940), with the hottest checks surrounding the fitted centre; centres are at different places on the chip, with **two events (in different blocks) at the same position**. The largest event is centred on the chain's middle with a broad footprint, i.e. effectively chip-wide. None caused a logical failure of the full distance-29 chain. **A separate population** of ~40 weaker events includes a single qubit that misbehaved repeatedly over two consecutive blocks (≥12 flagged shots, ~45% of the excess on one check, single-qubit model nearly as good as the footprint): a TLS-like or telegraph fault, which the spatial model separates from footprint events. *Caveats:* a repetition chain samples the plane sparsely; likelihood values are composite and uncalibrated; positions not yet given uncertainties; no ground truth on the physical cause. Abrupt onset, millisecond decay and a localized footprint are the signature of an energy deposit, but radiation is not established. |
| **R12** | **On newer hardware the frequent extended bursts are gone; what remains is pinned single-qubit hot spots plus the rare large events.** | Public Willow-generation 105-qubit surface-code data (distances 3–7, 420 runs, 21M shots), put through the **identical** burst scan as the 2022 Sycamore surface-code data. Similar burst rate per shot (5.6 vs 6.6 per million), but a different kind of event. **Sycamore 2022:** a burst lights up ~75% of a patch, at a different place each time (21 distinct hottest sites in 43 bursts), which is the substrate-impact picture. **Willow:** events touch only 1–4 checks (~17% of a patch), and **most land on the same three sites** (one site hosts 47 of 118), recurring every few thousand shots within a run. That is the signature of individual faulty qubits (TLS/telegraph or leakage), not impacts. Shuffled-order control: no bursts in either. *Caveat:* acquisition order is not documented for this dataset; temporal autocorrelation indicates it is preserved. The dataset spans well under an hour, so it cannot contain the rare large events of R11. **Together, R11 and R12** say that on this generation the frequent, extended quasiparticle bursts are suppressed (consistent with gap engineering), leaving two populations that syndromes alone can separate and locate: recurrent single-qubit fault sites, and rare (~hourly) large events with abrupt onset and a localized footprint. |
| **R7** | **Burst-aware decoding helps, but modestly.** | **Pre-registered replication** (distance 11, A ≥ 0.05, 12,000 shots, one-sided exact paired test): logical error rate 7.11% → 6.48% when the decoder is reweighted around the impact located from the same shot, a **relative reduction of 8.8% (95% CI 2.9–14.6%), p = 0.003**. Perfect knowledge of the impact only reaches 6.25% (−12%), so the seismic decoder closes 73% of the possible gain: the locator is not the bottleneck, the channel's ceiling is. Distance 7: 7.9% (p = 2×10⁻⁵). Distance 15: underpowered. An earlier, smaller run (750 shots) suggested ~30%; that was an upward fluctuation. Decoding is therefore a downstream use, not a headline. |
| **R8** | **Real hardware data contains localizable bursts (first pass).** | A public 2022 superconducting-processor QEC dataset (before gap engineering), with shots in acquisition order, so a burst appears as consecutive high-activity shots decaying over ~200 shots. **Distance-25 repetition code** (500k shots): 4 bursts, 3 impact-like, whose fitted footprint centres are at **distinct positions**, one inside the array and two off it. **Surface-code runs** (distances 3 and 5): 44 bursts in 39 of 130 runs, a rate consistent with the repetition code. **Control:** shuffling shot order removes all bursts. Within a shot, bursts are step-like, as our model assumes. **Full likelihood locator on all 47 real bursts** (thresholds at 1% false-alarm rate from quiet shots): 21 are detected shot by shot (≥20% of their first 100 shots), and for these the per-shot median and the joint fit agree to a median of 0.56 chip units. The largest repetition-code event is detected in 92% of its shots, at the same place as the earlier least-squares fit. *Caveats:* no ground truth, so validation is internal consistency plus the shuffle control. The hardware null has a heavy tail, mostly from one noisy site, so per-site overdispersion needs modelling. The 2022 surface-code patches overlap, giving weak multi-patch coverage. The shot rate is inferred. Since a burst lasts ~200 shots, it is already on at round 0 in nearly every affected shot, so R8 validates **spatial localization under a persistent elevated error rate**, not onset estimation. The noisy site motivates an explicit single-qubit-fault model (leakage, TLS jumps) so that a one-qubit anomaly is not mistaken for a multi-qubit footprint. |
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
| **Orrell & Loer, *PRApplied* 16, 024025 (2021)** (arXiv 2012.12423), sensor-assisted fault mitigation | Dedicated radiation sensors (e.g., TES) near qubits flag runs hit by radiation; shown for a 3-qubit bit-flip code | Closest in spirit. It needs **added hardware** and flags events. We use **no sensors**, locate events and aggregate them into forensics and maps. |
| **Fink et al., SQUAT, *PRApplied* 22, 054009 (2024)** (arXiv 2310.01345); Linehan, Kurinsky et al. (G4CMP for qubit chips) | Transmon-based phonon sensors; phonon/QP simulation of qubit chips | Purpose-built detectors and forward simulation. We repurpose computing qubits and invert. G4CMP is our route to a stronger non-circular test. |
| Crosstalk fault injection: Ash-Saki et al. 2020; QubitHammer (arXiv 2504.07875) and follow-ups | Adversarial co-tenants inject errors via crosstalk or pulses | They attack; nobody localizes the injector from syndromes. Motivates the forensics claim. |
| Google Quantum AI, *Nature* 2021 (repetition-code error-correlation matrices p_ij from syndromes); Varbanov et al., *npj QI* 2020 and Miao et al., *Nat. Phys.* 2023 (leakage detection from syndromes) | Standard syndrome-based tools for spotting correlated errors and leakage | Pairwise statistics and per-qubit flags. No event-level position, onset or strength; no cross-event inference. Leakage detection is the tool we need to separate one-qubit faults from footprints. |
| Bausch et al., *Nature* 2024 (AlphaQubit) and time-varying / recurrent decoders | Neural decoders that adapt implicitly to bursts | Adapt for decoding only; no calibrated physical coordinates, uncertainties, maps or forensics. |
| Marchegiani, Amico & Catelani, *PRX Quantum* 3, 040338 (2022) and follow-ups | Theory of quasiparticles in gap-asymmetric junctions | Explains when gap engineering works per junction; motivates the "gap-engineering failure map". |
| Braun et al. 2008 (arXiv 0801.1604, IceCube/neutrino point sources); Kulldorff 1997 (spatial scan statistic) | Unbinned point-source likelihood with per-event errors and energy; scan statistics | The statistical template for our forensics test (§6, claim 1). |
| Suzuki et al., **Q3DE** (MICRO 2022) | Region-level burst detection from syndromes, code deformation, decoder rollback | No precise localization, nothing across events. |
| Vallero et al. 2025, **REI** (arXiv 2506.16834) | Rule-based per-event detector: thresholded per-qubit rates → weighted centroid + radius → syndrome-flip decoding | **Closest to our localization.** No likelihood, no reported accuracy, no onset or strength, nothing across events. We now run a REI-style centroid as a baseline. |
| Nayak et al. 2026 (arXiv 2603.18231) | A per-qubit quasiparticle density field (diffusion dynamics) estimated jointly with decoding by variational EM or a Kalman filter. Strong decoding gains. | **Closest overall.** A field estimated for decoding: no parametric localization, no accuracy, nothing across events, no source finding, no cross-patch study. Their decoding is stronger than our reweighting. |
| Burst detection by syndrome-rate thresholds (magic-state factories; in-situ benchmarking) | Detect a burst and treat it as an erasure | Detection only. |
| Iaia et al. 2022; Martinis 2021; G4CMP phonon/QP simulation | Downconversion; forward physics | Forward only. A source of non-circular test data for us. |

## 6. Novelty claims, as they stand now

1. **Source localization and fault-injection forensics from QEC data.** *High.* It holds up
   against background clutter down to ~5% source fraction (R6b), and only an array can locate the
   source. Next version: an **unbinned point-source likelihood** in the IceCube style, using each
   event's estimated position, its own localization covariance (gap and edge events are much less
   certain) and its **amplitude**; a background density built end-to-end through the locator; a
   Monte Carlo trials factor. Plus a spatialized sequential (CUSUM) version for sudden-onset
   injection. The amplitude term is what makes contamination realistic: a surface alpha
   (~5 MeV) deposits ~25× more than a minimum-ionizing muon, so an amplitude cut removes most
   background and raises a ~0.1%-level contaminant to the detectable regime. *Rates to verify
   against assay data before quoting.*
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

Later reviews added:
- **One identity, not two.** The brief straddled device physics and computer systems. The
  unifying frame is **in-situ statistical fault diagnostics and forensics for large-scale QEC**.
  Real-time telemetry becomes a short feasibility calculation; decoding gains become a downstream
  use, not a headline (others already decode through bursts well).
- **Statistics:** the likelihood is composite (§3), so bounds need a sandwich check and thresholds
  must be empirical. The forensics null must be built end-to-end through the locator.
- **Physics:** the footprint scale encodes a phonon-trap trade-off; single-qubit faults
  (leakage, TLS) must be rejected explicitly; caustics, substrate depth and propagation delay
  are the next non-circular stressors.
- **The knockout result** is either a discovery on newer hardware (the unexplained hourly events)
  or transmission tomography of an absorber in an uninstrumented gap (§10).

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

**Framing:** in-situ statistical fault diagnostics and forensics for large-scale QEC.
**Working title:** *Quantum chip seismology: locating, classifying and tracing correlated faults
with the syndromes of a running quantum computer.*

**The two candidate knockout results** (either would carry the paper):
1. **Discovery on newer hardware: first pass done (R11).** The hourly events are found, timed
   and mostly localized. To finish: position uncertainties, the X- and Z-basis comparison, a
   check of whether centres line up with control or readout lines, and whether the device is
   gap-engineered. A full figure (event maps on the chip, onset traces) is the paper's lead
   figure.
2. **Transmission tomography of an uninstrumented gap.** Reconstruct a hidden phonon absorber in
   the empty gap between patches from syndromes on either side, validated on independent physics
   (3D ballistic + diffusive phonons). This is the figure that makes it seismology rather than
   calibration.
Also strong with the 2022 data in hand: **chronological out-of-sample prediction**: fit the chip
response and noisy-site model on the first half of the real bursts and show a significant
likelihood gain on the second half.

**Draft abstract.** Fault-tolerant quantum computers measure error syndromes continuously but use
them only for decoding. We show that these syndromes form a dense sensor network for the chip.
Treating correlated error bursts as seismic events, we cast their localization as a calibrated
statistical inverse problem. We reach about one-qubit-spacing accuracy, close to the Cramér–Rao
bound, improving with array size and qubit quality. The accuracy holds on data from a physical
phonon/quasiparticle transport model the estimator does not contain, where a centroid baseline
is about 5× worse. Aggregating events, a tiled chip detects and locates a weak localized source
(a contaminant or an injected fault) against background, even between logical patches, which a
single patch cannot do. On public QEC data from a recent superconducting processor, the same estimator
recovers the rare, unexplained correlated events at their reported rate of about one per hour,
and shows that they switch on abruptly, decay within milliseconds and are mostly spatially
localized, while separating them from single-qubit faults. Error correction can double as continuous,
hardware-free chip telemetry.

**What the paper needs: the core evidence.**
1. **A non-circular forward model:** first version done (R9): accuracy holds under trap shadowing,
   anisotropy, recombination and T1-like noise. Full G4CMP-based simulation would strengthen this
   further, as would χ tomography (R5) tested on the same transport data.
2. **Baselines:** a REI-style centroid for localization; Nayak-style field estimation for
   decoding.
3. **Forensics with background clutter:** first pass done (R6b). Next: an efficiency-weighted
   GLRT, per-event localization covariance, weaker sources (0.5–2%), and a sequential version for
   sudden-onset injection.
4. **Neighbour-informed decoding by impact geometry**, as a downstream use only.
5. **Real data:** the full likelihood locator on real bursts (first pass done, R8); next,
   per-event CRB ellipses and a model for noisy sites.
6. **Feasibility of real-time use (short).** The step-burst statistics are per-check counts of
   firings after onset, so a streaming accumulator plus a coarse matched filter can run beside the
   decoder and emit a few bytes per event; the full likelihood, forensics and maps run offline.
   One paragraph and one number (latency per event), not a systems contribution.
7. **Single-qubit fault rejection and the footprint-scale trade-off:** done (R10).

**Figures:** concept; localization accuracy vs CRB; array scaling; forensics detection curves;
decoding by geometry; real-data bursts.

**What would make it definitive:**
- **Out-of-sample prediction on real hardware:** split real bursts chronologically, infer a chip
  response map from the first half, and show a significant likelihood gain on the unseen second
  half. Contrast pre- and post-gap-engineering devices.
- Transmission tomography validated on independent physics.

## 11. Questions for a reader

1. **The hourly events:** given a distance-29 repetition chain snaking over a 2D grid, what
   spatial and temporal signatures would best separate a substrate impact from a control-line
   fault, a TLS jump or a chip-wide event? What would convince a hardware team?
2. **Sparse susceptibility:** if gap engineering works on most junctions (near-zero response) and
   only a few defective ones light up, the smooth footprint needed to locate the event is lost.
   What minimum response of "good" qubits keeps joint recovery of event position and χ map
   identifiable, and is there a better estimator for that regime?
3. **Transmission tomography:** what is the simplest absorber geometry and impact statistics that
   would make a gap absorber identifiable, and what regularization would a geophysicist use here?
4. **Contamination budget:** what are realistic assay-level alpha emissivities for qubit
   packaging (bumps, interposers, epoxies), so the amplitude-gated forensics claim can be quoted
   in hours of operation?
5. **Prior work we may still be missing**, especially 2025–2026 analyses of correlated events on
   gap-engineered hardware and QEC-based detection of crosstalk attacks.
