# Quantum Chip Seismology: project status

> A self-contained brief: the idea, the model, the results, the novelty and the plan for the
> paper. It assumes no other document. **If you are reading this cold (human or AI), please
> stress-test it.** §7 lists the questions we most want answered.

## 1. The idea

A fault-tolerant quantum computer measures error syndromes on every logical patch about every
microsecond and uses them only for decoding. When energy is deposited in a superconducting chip
(a cosmic-ray muon, a gamma or alpha from nearby material), phonons spread through the substrate,
create quasiparticles and cause a **burst of errors centred near the impact**, lasting far longer
than one QEC round.

We read the syndrome stream **as a seismometer network** (each check a pixel, each patch a
station, the tiled chip the network) and solve the inverse problem *syndromes → physical event*:
1. **Locate** each event (position, onset round, strength, footprint size).
2. **Find hotspots**: radioactive contamination or a deliberate fault-injection source, from the
   spatial statistics of many events.
3. **Characterize the substrate** from the event stream.
4. **Decode better** during a burst (a downstream use).

No extra hardware: the sensor is the error correction the machine already runs.
**Framing:** in-situ statistical fault diagnostics and forensics for large-scale QEC.

## 2. Why it matters, and the main threat

- Correlated bursts are a known limit on fault tolerance. Knowing *where* and *how strong* beats
  knowing *that*.
- Substrates, packaging and phonon-mitigation structures could be monitored continuously, for free.
- Sensing improves with scale and qubit quality (R3, R4); impact rate grows with chip area.

**The threat: gap engineering** strongly suppresses quasiparticle bursts (one study: essentially
none left; another: ~5× fewer). Our answers:
- **Gap engineering removes T1 bursts, not impacts.** On a gap-engineered Willow array, impacts
  still raise the quasiparticle density near junctions; this shifts qubit frequencies down by up to
  ~3 MHz for ~1 ms (non-exponential recovery from x² recombination) and causes **correlated phase
  errors**, while T1 bursts last only ~10 µs (Kurilovich et al., *PRX* 2026). That work, using
  dedicated monitor qubits with interleaved Ramsey sequences, offers these phase bursts as a
  plausible origin of the repetition code's "about once per hour" error floor. They also show that
  better dynamical decoupling in the QEC circuit suppresses these phase errors.
- **So what survives gap engineering plus decoupling?** Echoes cancel idle phase, not
  frequency-shift errors during two-qubit gates, drive detuning or readout detuning at 1–3 MHz
  shifts, nor residual T1 degradation; and whatever correlated mechanism sets the floor at
  10⁻¹⁰–10⁻¹² on 10³–10⁵-qubit chips will sit near any detection threshold and need in-situ
  attribution. The method is general **spatiotemporal fault forensics** (radiation, TLS
  cascades, contamination, control faults, crosstalk injection, fabrication defects);
  quasiparticle bursts are the richest testbed, not the premise.
- **Measured on newer hardware (R11, R12):** frequent extended bursts are gone, but the rare large
  events remain. From **syndromes alone** we find them in public data at the reported rate, with
  abrupt onset, ~1 ms decay and, mostly, a localized footprint, and we separate them from pinned
  single-qubit faults. This is the monitor-qubit measurement done with no monitor qubits.
- **The response is dense, so localization survives:** phase bursts hit all qubits near the
  epicentre, not only junctions where gap engineering failed, so the footprint stays smooth.
- **Sensitivity grows as background falls:** A_min ∝ √p0 for weak bursts (R4 measures 2× from
  p0 = 3×10⁻³ to 10⁻³), until a counting floor is reached.
- **Gap engineering is fabricated, so it varies.** A susceptibility map built from bursts is an
  in-situ **map of where gap engineering failed**, which quiet-time noise maps cannot see.
- The target is **any spatially correlated burst** (radiation, TLS or charge jumps, control
  faults, crosstalk injection), not only quasiparticle bursts. Many platforms are not
  gap-engineered.

## 3. The model

- **Hardware:** rotated surface-code memory, circuit-level noise p0 = 10⁻³ unless stated.
  Positions in data-qubit spacings. A chip is a grid of distance-d patches with 2-spacing gaps;
  patches are coupled only through the substrate.
- **Burst (forward):** after onset t₀, each qubit gets extra depolarizing probability
  `A · χ(r_q) · F(|r_q − r₀|) · exp(−(t − t₀)/τ)`. F is power-law `1/(1 + (r/λ)²)` or exponential,
  λ ≈ 3 spacings, which corresponds to a phonon-trapped chip (untrapped chips give chip-wide
  footprints; R10). τ ≈ 10⁴ rounds, so within a window a burst is a step. χ is a **local gain**,
  not a transport model: it cannot represent shadowing by a trap, so substrate maps are
  flat-fielding, not tomography.
- **Inverse:** maximum likelihood over position, onset, strength and λ; for step bursts the
  sufficient statistic is per-check firing counts after onset. The likelihood is **composite**
  (detectors are not conditionally independent), so detection thresholds are always set
  **empirically on burst-free data at 1% false-alarm rate**, and bounds need a sandwich check.
- **Circularity:** R1–R7 invert the same model family that generated the data. R8, R11 and R12
  are real data; R9 uses a physical transport model the locator does not contain.

## 4. Results (simulation unless stated)

| # | Result | Evidence |
|---|---|---|
| **R1** | **Impacts located from syndromes alone to ~1 spacing.** | Single patch, A = 0.1: median error 1.1–1.5 spacings, onset ±1 round in ~70%, 2–4× better than the syndrome centroid. Wrong footprint family: 1.1–1.7. Off-patch impacts: 2–4.5. |
| **R2** | **The naive independent-detector CRB is ~1.4× too optimistic; the locator reaches 1.1–1.4× of its own asymptotic (sandwich) precision. This is not a fundamental limit (§6 audit).** | Syndrome detectors are correlated, so the independent-detector CRB is optimistic. Godambe (sandwich) bound from 200 full circuit-level shots at each of six fixed impacts (3×3 d=7 chip, A = 0.1, onset known to the bound): score covariance J vs expected Fisher H gives a **variance inflation of 1.8–2.2** (RMS bound ×1.3–1.5). With the observed Hessian (valid under misspecification) the interior bound is 0.79–0.96 and RMSE/bound 1.07–1.28. Interior impacts (patch centre, edge, gap, gap crossing): model-Fisher sandwich bound 0.73–0.85 spacings, achieved RMSE 0.86–1.17 (median 0.71–0.90), **RMSE / sandwich = 1.17–1.38**, bias ≤ 0.17 spacings, even though the locator also searches the onset. Margin impact: bound 2.68, RMSE 2.55, bias 1.1 spacings (inward shrinkage of a bounded estimator). An earlier "1.42 vs CRB 1.44" compared a median with an RMS bound over different impacts and is withdrawn; per-event comparison over random impacts with the naive bound gave 1.5–2× plus a heavy tail of mislocations (the array-test events include weak impacts). |
| **R3** | **A tiled chip is a detector array.** | 3×3 array of d=7 patches vs one patch, same impacts: detection 91% vs 34%, median error **1.4 vs 5.9**; impacts in gaps: 1.4. CRB: 5.9 (1 patch), 2.8 (2×2), 1.4 (3×3), 1.1 (4×4). |
| **R4** | **Better qubits, better detectors (weak bursts).** | p0 3×10⁻³ → 10⁻⁴: CRB at A = 0.01 falls 6.1 → 3.1; at A = 0.1 only 1.03 → 0.87. |
| **R5** | **Flat-fielding of susceptibility works.** | d=11 patch, hidden χ stripe and disk: recovered map correlates 0.59 / 0.74 / 0.80 with truth after 25 / 100 / 600 impacts. Not tomography (§3). |
| **R6** | **Forensics: the array detects and pins a weak source; a single patch cannot locate it.** | Source in a gap between patches over a uniform impact background; scan likelihood-ratio test, 1% false-alarm rate. **Array, 90% detection:** 20% source fraction after 100 impacts, 10% after 500, 5% after 1,000 (~0.5–3 h on an unmitigated chip); located to **0.5 spacings**. Single patch: 2–5× more impacts, cannot locate (~8). 1–2% sources not reliably detected within 2,000. *Caveats:* uniform null not yet efficiency-weighted; null must be built end-to-end through the locator. Only emitters close to the chip (packaging, surface α/β) give compact clusters. |
| **R7** | **Burst-aware decoding helps modestly.** | Pre-registered, d=11, 12,000 shots: logical error 7.11% → 6.48% (**−8.8%, 95% CI 2.9–14.6%, p = 0.003**); perfect impact knowledge only reaches −12%. Downstream use, not a headline. **Neighbour-informed decoding** (locating from all patches to decode one) is negative: no gain over the local locator, because the oracle itself gains nothing when the burst covers the patch for the whole shot. |
| **R8** | **Real 2022 hardware data has localizable bursts.** | Public 2022 superconducting QEC data (pre gap engineering), shots in acquisition order. d=25 repetition code: 4 bursts, 3 impact-like at distinct positions; surface codes (d=3, 5): 44 bursts in 39 of 130 runs. Shuffling shot order removes all bursts. Likelihood locator: 21 of 47 bursts detected shot by shot, per-shot and joint fits agree to 0.56 chip units. *Caveats:* no ground truth; bursts last ~200 shots, so this validates localization, not onset; one noisy site gives a heavy null tail. |
| **R9** | **Survives physics it was not built for.** | Impacts from a 2D phonon/quasiparticle transport model (reflecting edges, absorbing traps, x² recombination, T1-like errors), inverted with the unchanged locator. 3×3 array: median error **1.33** (homogeneous), **1.35** (trap stripe shadowing), **1.26** (3:1 anisotropy) spacings; REI-style centroid **6.4–7.4**. Onset ±2 rounds for ~80%. Detection 32–38% (many weak impacts). |
| **R10** | **Footprint scale is a resolution-vs-coverage trade-off; single-qubit faults barely trigger.** | Fixed deposited energy (peak ∝ 1/λ²): median error 0.61 / 0.70 / 1.35 / 2.4 / 5.4 / 8.7 spacings for λ = 0.75 / 1.5 / 3 / 6 / 12 / 24, detection falling to 59% and 21% for chip-wide footprints. Sweet spot: phonon-trapped chips (λ ≈ 1.5–3). Leakage-like and TLS-like single-qubit faults fire the footprint detector only 2–6% of the time (1% on clean data). |
| **R11** | **The hourly events on gap-engineered hardware, from syndromes alone: found, timed, mostly localized.** | Public Willow-generation d=29 repetition code (28 measure qubits snaking over a 2D grid), **2×10¹⁰ cycles**. **Rate:** 6 large events (≥17σ), **one per 3.3×10⁹ cycles vs the reported ~3×10⁹**. **Time:** four of six switch on abruptly at a definite round inside a shot (detections ×3–5 within a few rounds); X_16 switches on in the gap between two shots and Z_90 near the end of the preceding shot (corrected: a single change-point fit had placed their onsets mid-decay); all decay over ~1–1.5 ms, continuing smoothly across shot boundaries, so the gap between shots is short. One event (X_38) shows a brief precursor rise at the end of the preceding shot. Lead figure drafted (event map on the chip plus three-shot traces). **Space:** 5 of 6 fit a centred footprint far better than a uniform rise (log-likelihood gain 500–940); centres differ, except **two events in different blocks at the same position**; the largest is effectively chip-wide. No logical failure of the full chain. A separate population of ~40 weaker events includes one qubit misbehaving repeatedly (TLS-like), which the spatial model separates. Independent analysis of the same data (Arms et al. 2025) flags 23 radiation-like events with a looser threshold (~4× Google's count) but fits no positions or onsets. **Position uncertainty** (profile likelihood inflated by the measured overdispersion, χ²/dof 5–29): 68% radius 0.25–0.6 qubit pitches for three events, 1.4–4.8 for the other three; the two same-position events (both Z basis) are 0.56 pitches apart, within errors. **Geometry control:** 1,000 uniform synthetic events on the exact chain coordinates show no estimator attractor there (fitted-centre density 0.9–1.2× the true density; 1.1–1.75× at the other event positions). But with six events, two landing within ~0.6–1 pitch of each other by chance has probability ~10–30%, so the repeat is **not significant** on its own. Exact test: drawing 6 fitted centres from the geometry-control null, a pair this close occurs with p = 0.15. Out-of-sample stacking (coordinate fixed from the two large events, tested on the 43 weaker events): 7 within 1.5 pitches vs 3.0 expected (p = 0.03) but 1 vs 1.4 within 1.0 and 8 vs 5.3 within 2.0, so not robust across radii; treated as a **candidate**, not a source. **Onset vs tail** (corrected onsets): refitting each event from its first 150 rounds and from its weak tail (≥ 400 rounds later), 4 of 6 agree within 0.8 pitches; X_16 shifts 1.7 (≈ 1.2× its 68% radius) and Z_90's weak tail drifts 3.4 towards the chain's edge, while its onset fit stays at the repeated position; the fitted footprint broadens in the tail in 4 of 6 (λ 1.5–3 → 2–6), as expected from spreading quasiparticles. Wrapping bias is not expected anyway: 3 MHz over the 74 ns Hadamard interval is ≤ 1.4 rad. **Physics fingerprints:** (i) **decay** is smooth, not on/off: from the corrected onsets, a boxcar (TLS- or control-like) fits far worse in all six (Δlog L 40–526); recombination-type 1/(1 + t/t_rec) and exponential are not distinguished (scales 190–1,100 rounds); (ii) **cross-fold test:** in all six events, checks far apart along the chain but physically close to the hottest check rise 1.5–7× more than chain-distant, physically distant checks, so the events live in the plane, not along the chain; (iii) **error type:** after removing the decay envelope (per-check 31-round moving average), the excess residual covariance is almost entirely **time-like** (lag-1 on the same check doubles, 0.23 → 0.41–0.58 per round, with corrected onsets) with no **space-like** excess (data-qubit errors), and no positive lag-2, i.e. memoryless per-round flips rather than latching readout or leakage. (iv) **basis:** large events 4 X / 2 Z, and the two Z-basis events also last ~1 ms. (iii) and (iv) have one explanation: in this circuit the **measure qubits** sit in superposition for 74 ns between their two Hadamards, so a frequency shift dephases them and appears as a measurement-type flip in **both** bases; the data qubits are immune in the Z basis (Kurilovich et al., App. H, attribute the Z-basis bursts to exactly this; the time-like reading is our inference from their circuit). (v) **link function:** a saturating coherent-phase response sin²(φ·F/2), with the centre phase bounded by the physical maximum (3 MHz × 74 ns ≈ 1.4 rad), improves the fits modestly and moves the centres by ≤ 1.1 pitches, within the quoted errors, so positions do not hinge on the depolarizing link. *Caveats:* sparse 1D sampling of the plane; likelihood gains are composite and uncalibrated; the scalar overdispersion inflation assumes homogeneous misspecification (per-check bootstrap or beta-binomial pending). |
| **R12** | **On newer hardware, frequent extended bursts are gone; pinned single-qubit hot spots remain.** | Public Willow-generation 105-qubit surface-code data (21M shots), identical scan to the 2022 data. Similar rate per shot (5.6 vs 6.6 per million), different events: 2022 bursts light ~75% of a patch at a new place each time (21 hottest sites in 43 bursts); Willow events touch 1–4 checks and mostly land on **three sites** (one hosts 47 of 118). Shuffle control: 0 bursts. Dataset spans under an hour, so it cannot contain R11's events. **With R11:** extended QP bursts suppressed, leaving recurrent single-qubit faults and rare large localized events, which syndromes alone separate and locate. **Which qubits:** for each recurring hot check, the burst's same-check lag-1 covariance (measure-qubit fault) vs its co-firing with the checks sharing a data qubit (data-qubit fault) identifies **one faulty measure qubit and two faulty data qubits, which explain 92 of the 118 events**; each recurs in every patch that contains it (d = 3, 5, 7; X and Z), i.e. a persistent device fault. |
| **R13** | **The locator survives the actual Willow burst physics, and that physics reproduces the real events' fingerprint.** | Simulated on the real d=29 chain coordinates: frequency-shift bursts δf(r, t) = δf₀ /(1 + (r/λ)²)/(1 + t/t_rec) dephase the measure qubits in the 74 ns between Hadamards (flip probability sin²(θ/2), which **wraps** past θ = π into a hollow-core footprint); data qubits dephase only through imperfect decoupling (leakage fraction ε). Background tuned to the real data (null detector rate 0.047; detrended space / time covariance +0.27 / +0.22 vs real +0.26 / +0.23). Inverted with the **unchanged** depolarizing-footprint locator, 60 events per cell. **Localization:** median error 0.2–0.9 pitches for peak phase up to 1.5π (both footprint sizes, both ε); it degrades only when a broad footprint wraps far past π (2.5π, λ = 3: 1.9 pitches, fitted footprint inflated to λ ≈ 9), the volcano bias, mapping where the proxy breaks. **Fingerprint:** with ε = 0 the simulated excess is purely **time-like** (space −0.01 to −0.25, time +0.2 to +0.5 per round), as in all six real events (space −0.05 to +0.07, time +0.24 to +0.44); ε = 0.1 already produces a clear space-like excess (+0.08 to +0.28) not seen in the data, so **decoupling suppresses data-qubit dephasing to < 10% of the idle phase** on this device. **Amplitude:** the real rate increases (×2–4.7) correspond to a peak phase of ~0.5–1π in the 74 ns window, i.e. shifts of ~3–7 MHz, at or above the ≤ 3 MHz Kurilovich et al. report; so either other circuit windows (e.g. CZ gates) also convert frequency shifts into errors, or these hourly events are larger than their typical bursts. *Caveats:* Pauli-twirled (stochastic) rather than coherent errors; one decay law; onset known in the fit. |
| **R14** | **Chronological out-of-sample on real Willow events: a stable per-qubit response map, but no significant predictive gain yet.** | 33 footprint-like events (11 in the first half of the acquisition, 22 in the second). A per-measure-qubit response map χ (ridge-penalized, mean fixed) learned on one half and frozen, then every event of the other half refitted with χ = 1 vs the learned χ (no parameters learned on the test events). **Forward** (learn early, test late): learned χ helps 13 of 22 events (sign test p = 0.26), total Δlog L +7 (≈ 0 after overdispersion scaling). **Reverse:** 6 of 11 (p = 0.5). **But the two independently learned maps agree** (correlation of log χ across the 28 qubits r = 0.55, p ≈ 0.003), with the same high-response qubits (chain positions 10–11 and 26–27) and the same low ones (21–23) in both halves, and the learned map with its qubit labels permuted is strongly rejected on held-out events (Δlog L −257 and −300). So the chip has a reproducible response structure, but 33 events are too few for it to beat a flat map out of sample. *Next:* more events (a looser threshold, as in Arms et al., or the coauthor's 105-qubit data); test whether χ tracks qubit frequency or gap asymmetry if those are published. |
| **R15** | **One taxonomy from syndromes alone, validated by injection, applied to all real datasets.** | Classes: *measure* (one faulty measure qubit: its check flips in consecutive rounds), *data* (one faulty data qubit: the checks sharing it co-fire), *two-fault* (two single-qubit clusters), *extended* (≥ 3 elevated checks no single qubit explains: impact-like; *chip-wide* if ≥ 90% of checks), *unresolved* (no check individually elevated). Culprit type from the hot check's lag-1 self-covariance vs its co-firing with a data qubit's checks. Elevation is judged against an **empirical null** (spread over quiet windows of the same data), since binomial errors are far too small on overdispersed real syndromes. **Validation by injection:** on the simulated Willow chain, injected impacts (R13 frequency-shift model) → extended 56/60 (11 of them chip-wide); measure faults → measure 56/60; data faults → data 33/60, unresolved 27 (the weakest); **single faults never extended (0/120)**; on quiet real Willow-105 shots (injected): impacts → extended 100% on d = 5/7 (57–67% at the weakest), single faults → correct 92–100%, never extended; d = 3 is too small to separate impacts from two faults. **Real events:** Willow d=29 (48): **all 6 large events extended**, plus 17 weaker extended, 11 data (mostly one data qubit, recurring over blocks Z_89–Z_97), 9 measure, 5 unresolved. Willow-105 (379 candidates at z > 5): 132 measure, 234 data, 13 two-fault, **0 extended** (≈ 0.7 large events expected in its 2.4×10⁹ cycles, so consistent with R11). 2022 Sycamore (1.1×10⁸ cycles, z > 5): 11 extended (d = 5 and d = 25 only; 10 of 12 strong events there), 33 two-fault (d = 3 patches, where events light all 8 checks), 4 measure, 4 data; single faults never extended in the 2022 injection control, weak impacts read as single-qubit, so 2022 extended counts are lower bounds. **Extended events per cycle: ~1e-7 (2022) vs ~1e-9 (Willow), about 100× fewer; the 105Q data would hold ~200 at the 2022 rate and hold 0.** |
| **N1** | **Negative: single-muon tracks are not resolvable.** | The ~3-spacing footprint swamps track elongation except beyond ~75° zenith. |

## 5. Prior work and our boundary

| Prior work | Our boundary |
|---|---|
| In-situ QEC characterization: Combes et al. 2014 (arXiv 1405.5656); Fowler et al. 2014; Kelly et al. *PRA* 2016; Wagner et al. *PRL* 2023; Gicev et al. *PRR* 2024 | They estimate static or drifting channels; we invert **transient events** and aggregate them. |
| **Valenti et al., *PRB* 113, 174504 (2026)**, "Seismometry of radiation-induced quasiparticle bursts in superconducting devices" (arXiv 2505.04902) | **Direct naming precedent.** Six same-chip resonators read out with nanosecond multiplexing form an "on-chip seismic array" that locates impacts from phonon time-of-flight differences and measures a millimetric decay length. Dedicated sensors and arrival-time triangulation; ours is footprint inversion of microsecond QEC syndromes with no added hardware, aggregated across events. Must be cited up front. |
| Yang et al. 2026 (arXiv 2602.23544); De Dominicis et al. 2026 (arXiv 2609.35850); Harrington et al. *Nat. Commun.* (2025) | Qubits and MKIDs as particle detectors with high time resolution, measured efficiency and energy threshold; muon coincidences with correlated errors. Ground truth and detector-physics anchors; none uses QEC syndromes. |
| SuperCDMS phonon position reconstruction (arXiv 1405.4215, 1611.04083) | Methodological ancestor; our sensors are dense, binary and free. |
| McEwen et al. *Nat. Phys.* 2022; Wilen et al. *Nature* 2021; Thorbeck et al. *PRX Quantum* 2023 | Characterize bursts and charge jumps; no inversion. |
| Orrell & Loer *PRApplied* 16, 024025 (2021); Fink et al. SQUAT *PRApplied* 22, 054009 (2024); Harrington et al. 2024 (scintillators) | Added sensors. We use none, locate events and do forensics. |
| McEwen et al. *PRL* 2024 (gap engineering); Google Willow (2024/25); Marchegiani et al. *PRX Quantum* 2022 | The threat (§2); motivates the gap-engineering failure map. |
| **Kurilovich et al., *PRX* 16, 021025 (2026)** (arXiv 2506.18228) | **Physical ground truth for R11:** impacts on gap-engineered Willow cause ~1 ms phase-error bursts via QP frequency shifts, measured with interleaved monitor qubits. We recover the same events, timescale and epicentres **from QEC syndromes alone**, with fitted positions and onsets. |
| **Arms et al. 2025** (arXiv 2512.10814), DEM estimation on Willow | Same public datasets: detector error models, long-range correlated measurement errors on the 105-qubit chip, ~4× more radiation-like events than reported (looser threshold). Flags events; no parametric localization, onset, uncertainty or cross-event inference. |
| Loer et al. *JINST* 19, P09001 (2024); *PRX Quantum* 5, 040323 (2024) | Radiation budget of qubit packaging and energy-deposition spectra: grounds contamination forensics (second paper). |
| Google *Nature* 2021 (p_ij correlation matrices); Varbanov et al. 2020, Miao et al. 2023 (leakage detection) | Pairwise statistics and per-qubit flags; no event position, onset, strength or cross-event inference. |
| Q3DE (MICRO 2022); burst thresholds treated as erasures; AlphaQubit (*Nature* 2024) | Detection or implicit adaptation for decoding; no localization or forensics. |
| Vallero et al. 2025, REI (arXiv 2506.16834) | **Closest localization:** rule-based centroid, no likelihood or reported accuracy. Our baseline (5× worse in R9). |
| **Celi et al. 2026** (arXiv 2604.13176) | **Closest on localization:** binomial likelihood fits plus G4CMP phonon simulation reconstruct the vertex and energy of single impacts, and QP parameters are proposed for materials QA. Uses dedicated T1 witness qubits (five long-recovery fixed-frequency transmons), not QEC, and needs slow T1 recovery, which gap engineering removes. We need no witnesses and work from a running code on gap-engineered hardware. |
| McJunkin et al. 2026 (arXiv 2603.13124); Li et al. *Nat. Commun.* 16, 4677 (2025) | Ground truth: accelerator-delivered impacts on demand; muon-tagged cosmic-ray bursts with in-fridge muon detectors. Natural benchmarks for our locator. |
| Tan, Pattison, McEwen & Preskill, *PRA* 113, 022450 (2026); Nho et al. *PRL* 136, 050601 (2026) | Burst vs sustainable thresholds of the surface code (localized vs chip-wide bursts sit in different regimes); recovery of gap-engineered transmons (only ~5× fewer bursts, slow phonon thermalization). |
| van der Meer et al. 2026 (arXiv 2606.07377) | Coherent vs stochastic error injection on a repetition code: the predicted difference was not seen in hardware (frequency drift makes coherent errors look stochastic), which supports a stochastic forward model as a working approximation. |
| Hoyt et al. 2026 (arXiv 2609.29018) | Syndrome "surprisal" against a stationary detector model for postselection under drifting and correlated noise, on Google and IBM data. Event flagging; no localization. |
| Nayak et al. 2026 (arXiv 2603.18231) | **Closest overall:** QP density field for decoding. No parametric localization, accuracy, cross-event or source finding; stronger decoding than ours. |
| Crosstalk fault injection (Ash-Saki 2020; QubitHammer, arXiv 2504.07875; Mehra & Kalev 2026) | They attack or defend; nobody localizes the injector from syndromes. Multi-tenant QEC chips do not exist yet, so forensics is motivated first by hardware QA and contamination. |
| Braun et al. 2008 (arXiv 0801.1604, IceCube); Kulldorff 1997 | Statistical template for our forensics test. |

## 6. Paper 1: the story, and what is out of scope

**One claim.** *The syndromes of a running QEC code are a calibrated, zero-overhead sensor array:
from them alone one can locate, time and diagnose the correlated error events that limit current
hardware, which until now required dedicated sensors (monitor qubits, witness qubits, resonator
arrays, scintillators).*

**Working title:** *Quantum chip seismology: diagnosing correlated errors from the syndromes of a
running quantum processor.*

**Arc and evidence** (each figure answers one question a reader will ask):
1. *Can syndromes locate an event, and how well?* Calibrated likelihood inversion: ~1 spacing,
   within 1.1–1.4× of the estimator's asymptotic (sandwich) precision; a tiled chip is a detector array (R1, R2, R3, with R4 as
   one sentence). **Fig. 2.**
2. *Does it survive real physics it was not built for?* Phonon/quasiparticle transport with traps
   and anisotropy (R9); Willow's actual mechanism, frequency-shift dephasing with phase wrapping
   (R13); footprint-scale trade-off and single-qubit faults (R10). **Fig. 3.**
3. *What does it see on real hardware?* Three datasets, one pipeline, one taxonomy (footprint
   event / single measure-qubit fault / single data-qubit fault / chip-wide):
   - 2022 Sycamore: extended bursts light 60–100% of a patch; at least 1e-7 per cycle (R8, R15);
   - Willow 105-qubit: 0 extended among 379 events, where the 2022 rate predicts ~200; most events
     are four faulty qubits (78% of single-qubit events), each identified as a measure or a data qubit (R12, R15);
   - Willow d=29: the hourly events, found at the reported rate, timed, localized, and consistent
     with measure-qubit dephasing, whose fingerprint simulation reproduces, with a bound on
     decoupling leakage (R11, R13). Extended events here are 1.2e-9 per cycle, ~90× fewer than in
     2022. **Fig. 5 (hourly events) and Fig. 4 (taxonomy).**
4. *What is it good for?* Decoding with the located event (R7): a short results section with
   Table 3, framed as a modest bonus. One discussion paragraph covers forensics (R6) and the
   per-qubit response map (R14). Real-time feasibility gets one sentence: counting costs 4 µs per
   round in Python, and the inversion takes minutes per event, offline.

**Evidence map** (what carries the story, and where it sits in the paper):

| Claim | Strongest evidence | In the paper |
|---|---|---|
| Syndromes locate events about as well as the estimator's own large-sample precision allows (simulation) | Sandwich variance vs achieved error at six positions, 200 circuit-level shots each: 1.17–1.38× (model Fisher), 1.07–1.28× (observed Hessian) (R2). Not a fundamental limit; see the audit below | Fig. 2a |
| A tiled chip is a detector array | Same impacts, one patch vs nine: detection 34 → 91%, median 5.9 → 1.4; gap impacts 4.5 → 1.4 (R3) | Fig. 2b |
| Survives unmodelled physics | Transport model with traps/anisotropy, 5× better than a centroid (R9); frequency-shift phase sweep on the real chain (R13); footprint-scale trade-off (R10) | Fig. 3a–c |
| Impacts vs faulty qubits, from syndromes | Injection-validated classifier with an empirical null; single faults never called extended (0/120 chain, 0% patches, both generations) (R15) | Table 1 |
| The event population changed between generations | Extended events per cycle, 95% Poisson CIs: 2022 (distance-5 and distance-25 codes, where impacts are classifiable) 2.6e-7 [1.3e-7, 4.7e-7]; Willow d=29 1.15e-9 [0.73e-9, 1.7e-9]; ratio ~230× [100, 490] (~90× if all 2022 cycles are the denominator). Willow-105: 0 extended in 379 (~200 expected at the 2022 rate) (R8, R12, R15) | Table 2, Fig. 4 |
| Most Willow-105 events are four faulty qubits | Masking those qubits' checks removes 95% of their 287 events (a random mask of the same size removes 4%); each recurs in every patch containing it; three are steady within runs, one switches on and off (R12, R15) | Sec. 4.3 |
| The hourly events: found, timed, localized | Rate equal to the reported one; shot-resolved onsets and ms decay; 68% regions (R11) | Fig. 5a–b |
| They live in the chip plane | Cross-fold test, all six events (R11) | Fig. 5d |
| The error type points to measure-qubit dephasing (amplitude needs larger shifts than reported) | Real events sit in the simulated measure-qubit-dephasing cloud, not the data-qubit one; decoupling leakage < 10% (R11, R13) | Fig. 5c |
| The located event is useful | Pre-registered two-pass decoding: −7.9% (d=7, p = 2e-5) and −8.8% (d=11, p = 0.003), 73–80% of the oracle gain (R7) | Sec. 4.5, Table 3 |
| Uses (one paragraph) | Source forensics (R6), stable response map (R14) | Discussion |

**Remaining work for Paper 1 (finite):**
- [x] Analyses: R11 with corrected onsets; R15 classifier with empirical null on all three datasets
      (2022 row done, with injection control); decoding payoff (R7) and latency.
- [x] Figures 1–5 and Tables 1–3, all in the shared style.
- [x] Manuscript: full draft in *Physical Review Applied* format (REVTeX 4.2, two-column,
      12 pages), with BibTeX references.
- [x] Venue: arXiv first, then *Physical Review Applied* on the subscription (no-fee) route;
      *PR A* or *Quantum* (fee waiver) as backups. No budget for open-access fees.
- [x] Observed-Hessian sandwich check: the bound is 8–14% looser and the locator is within
      1.07–1.28× of it (model Fisher: 1.17–1.38×). The abstract keeps the conservative 1.2–1.4×.
- [x] References: 32 entries, all verified against arXiv or publisher records; vallero2025 and
      nayak2026 are now published (Adv. Quantum Technol.; ISIT 2026).
- [x] "Relation to prior work" paragraph at the end of the introduction (in-situ QEC
      characterization, per-qubit flags, burst-aware decoding, added sensors, SuperCDMS ancestry).
- [x] Methods updated for the sandwich bound, R13 and the classifier; text and Fig. 4 agree on
      four recurring faulty qubits.
- [x] Fig. 5 (hourly events) decluttered for two-column print: events numbered 1–6, 2×2 grid.
- [ ] Before arXiv: authors and affiliations, an arXiv endorsement for quant-ph, a final
      read-through, and the arXiv bundle (tex, figure PDFs, main.bbl).

**Claims audit (a skeptical-referee pass over the draft's 13 claims).** It keeps observation,
inference, physical explanation and causal identification apart. The three claims most at risk
as written:
1. *The bound.* The sandwich H⁻¹JH⁻¹ is the asymptotic covariance of our own composite-likelihood
   estimator. It is **not** a fundamental limit: the true-model Cramér–Rao bound can only be
   tighter. "Within 1.1–1.4× of the sandwich bound" shows the estimator reaches its own
   large-sample precision, not that it is near the best any method could do.
2. *"Calibrated."* No held-out goodness of fit (χ²/dof is 5–29 on real events) and no coverage
   test of the 68%/95% position regions yet. The word needs a coverage test, a definition, or
   removal.
3. *"Dephasing of the measure qubits."* Syndromes identify measurement-type errors on measure
   qubits. Dephasing between the Hadamards, readout error and decay during readout give the same
   time-like, both-basis signature. Naming dephasing relies on the published frequency-shift
   physics, not on the syndromes.

Smaller points:
- "About one qubit spacing" holds in simulation only; real-event regions are wider.
- "The events that limit the repetition code" is the original authors' finding; none of the six
  caused a logical failure in this data.
- All the analysis is retrospective. Real time is argued from cost (a few µs per round to count
  detections; minutes per event to invert), not demonstrated.

**Open decision: how much more before arXiv.**

| Option | Content | Cost |
|---|---|---|
| **A. Wording only** | Narrow each claim to what is shown, and add the rate CIs | No new runs |
| **B. A + cheap tests** (leaning) | Coverage of the 68%/95% position regions on synthetic events with known truth; one common detection threshold for the 2022 vs Willow rate comparison; a "loudest check" localization baseline. The faulty-qubit masking and persistence checks are already done | About a day |
| **C. B + larger runs** | Sandwich over several amplitudes and background rates, plus a true-model (full error-model) information estimate, to support any "near the fundamental limit" claim; measured array-size scaling (2×2, 4×4); formal onset and anisotropic-footprint fits; a table of mechanism signatures (data X/Z, measure dephasing, readout, leakage, T1) | Several days of cluster time |

Both authors lean towards B. C items would wait for referees.

**Out of scope for Paper 1** (not pursued further now):
- Forensics upgrade (amplitude-weighted unbinned likelihood, CUSUM, χ-vs-source attractor test,
  mBq sensitivity): a second paper.
- Transmission tomography of uninstrumented gaps: a third paper.
- Neighbour-informed decoding (negative), muon tracks (N1), early warning, active probing,
  calorimetry, qLDPC apertures, cross-cryostat coincidences.
- Matching Arms et al.'s event list; CZ-gate sensitivity; fitting δf₀ per real event; more events
  for R14: only if a referee asks.

**Abstract (as in the draft).** Correlated error events limit current quantum error correction,
but diagnosing them has required dedicated sensors. We show that the syndromes a running code
already measures form a calibrated sensor array for its chip. Casting event diagnosis as a
statistical inverse problem, we locate events to about one qubit spacing, within 1.2–1.4× of the
sandwich-corrected Cramér–Rao bound, with accuracy improving with array size. The estimator
survives physics it does not model, including phonon/quasiparticle transport with traps and the
coherent, phase-wrapping frequency-shift errors of gap-engineered qubits. We apply the same
pipeline to public data from two generations of superconducting processors. Extended bursts,
frequent on 2022 hardware, are nearly a hundred times rarer per cycle on the newer generation, and
most of its remaining events trace to a few faulty qubits that the syndromes identify. Without
monitor qubits, we also recover the rare hourly events that limit its repetition code: they switch
on abruptly, decay within about a millisecond and are mostly localized in the chip plane. Their
error type is consistent with dephasing of the measure qubits, and a simulation of the device's
frequency-shift mechanism reproduces it. Error correction can double as continuous, hardware-free
chip diagnostics.

## 7. Questions for a reader

1. **Option A, B or C (§6)?** Is B enough for a first submission to *Physical Review Applied*,
   or would a referee insist on a C item, especially a true-model information estimate for the
   accuracy claim?
2. With an overdispersed real-event fit (χ²/dof 5–29), what is the right way to make and check
   position regions: quasi-likelihood scaling (what we do), a per-check random effect, or
   coverage calibrated on injected events?
3. Can syndromes alone separate dephasing between the Hadamards from readout error or decay during
   readout, for example through the both-basis signature, the onset shape or the amplitude? Or is
   "measurement-type errors on measure qubits" the honest ceiling?
4. With six large events, what is the strongest physics claim the Willow data supports, and what
   would a hardware team most want from it?
5. Is footprint inversion of syndromes distinct enough from arrival-time seismometry with
   resonator arrays (Valenti et al.) and likelihood reconstruction with witness qubits (Celi et
   al.) to keep "seismology" in the title? The closest syndrome-based localization (Vallero et
   al., a rule-based centroid) is 5× worse in our transport-model test.
6. Prior work we may still be missing.
