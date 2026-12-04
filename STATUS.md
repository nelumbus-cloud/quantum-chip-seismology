# Quantum Chip Seismology: project status

> A self-contained brief: the idea, the model, the results, prior work and the paper. It assumes
> no other document. **If you are reading this cold (human or AI), please stress-test it.** §7
> lists the questions we most want answered.

## 1. The idea

A quantum error-correcting (QEC) code measures syndromes on every logical patch about every
microsecond and uses them only for decoding. When energy is deposited in a superconducting chip
(a cosmic-ray muon, or a gamma or alpha from nearby material), phonons spread through the
substrate, create quasiparticles and cause a **burst of errors centred near the impact**, lasting
far longer than one QEC round. Faulty qubits and other device defects also produce correlated
error patterns.

We read the syndrome stream **as a sensor network**: each check is a pixel, each patch a station,
and the tiled chip the array. We solve the inverse problem *syndromes → event*: the position,
onset, strength and footprint of each event, and whether it is an impact or a single faulty
qubit. **No extra hardware:** the sensor is the error correction the machine already runs.

## 2. Why it matters, and the main threat

- Correlated events are the known limit on QEC at scale. Diagnosing them has so far required
  added hardware: monitor qubits, witness qubits, resonator arrays or scintillators.
- **Threat: gap engineering** suppresses quasiparticle T1 bursts. But impacts on gap-engineered
  chips still shift qubit frequencies (up to ~3 MHz for ~1 ms), causing correlated phase errors.
  Kurilovich et al. (*PRX* 2026) measured this with dedicated monitor qubits and proposed it as
  the origin of the "about once per hour" error floor of Google's distance-29 repetition code.
  We recover those events from syndromes alone (R11).
- The method targets any spatially correlated event (radiation, TLS or charge jumps, control
  faults, defects), not only quasiparticle bursts.

## 3. The model

- **Forward:** after onset t₀, each qubit gets extra error probability A·χ(r)·F(|r − r₀|), with a
  power-law footprint F = 1/(1 + (r/λ)²) and λ ≈ 3 qubit spacings. Bursts last ~10⁴ rounds, so
  within a window a burst is a step. χ is a local per-qubit gain (flat-fielding), not transport.
- **Inverse:** maximum likelihood over position, onset, strength and λ. The sufficient statistic
  is per-check counts after onset. The likelihood treats detectors as independent binomials, so it
  is a **composite** likelihood: its uncertainty needs the sandwich (Godambe) form H⁻¹JH⁻¹, and
  detection thresholds are set empirically on burst-free data (1% false-alarm rate).
- **Circularity:** R1–R7 invert the model family that generated the data. R9 uses a physical
  transport model the locator does not contain; R8, R11, R12 and R15 use real hardware data.
- **Hardware in simulation:** rotated surface-code memory with circuit-level noise p0 = 10⁻³;
  a chip is a grid of distance-d patches separated by 2-spacing gaps.

## 4. Results (simulation unless stated)

| # | Result | Evidence |
|---|---|---|
| **R1** | **Impacts located from syndromes alone to ~1 spacing (simulation).** | Single patch, A = 0.1: median error 1.1–1.5 spacings, onset ±1 round in ~70%, 2–4× better than the syndrome centroid. On a 3×3 chip, the loudest check (the naive estimate) has median error 3.9 spacings (p90 16) and detects 38% of impacts, vs 1.4 (p90 3.8) and 91% for the locator, which is closer on 84% of events. Wrong footprint family: 1.1–1.7. |
| **R2** | **The locator reaches 1.1–1.4× of its own asymptotic (sandwich) precision; the naive CRB is too optimistic. Not a fundamental limit (§6).** | Six fixed impacts on a 3×3 chip of distance-7 patches, 200 circuit-level shots each. Detector correlations inflate the position variance 1.8–2.2× over the naive CRB. Interior impacts: sandwich precision 0.73–0.85 spacings (model Fisher information) or 0.79–0.96 (observed Hessian, valid under misspecification); achieved RMS error 0.86–1.17, i.e. 1.17–1.38× or 1.07–1.28× that precision; bias ≤ 0.17. Impacts outside the array: inward bias ~1 spacing. |
| **R3** | **A tiled chip is a detector array.** | 3×3 array vs one patch, same impacts: detection 91% vs 34%; median error 1.4 vs 5.9 spacings; impacts in gaps between patches 1.4 vs 4.5. Sandwich precision vs array size: 5.9 (1 patch), 1.4 (3×3), 1.1 (4×4). |
| **R7** | **Decoding with the located event helps modestly.** | Pre-registered, fresh seeds: logical error of burst-hit shots −7.9% (d=7, p = 2×10⁻⁵) and −8.8% (d=11, primary, 95% CI 2.9–14.6%, p = 0.003), which is 73–80% of the gain from knowing the true impact. The ceiling is low because a whole-shot burst leaves little to reweight; locating from neighbouring patches does not help. |
| **R8** | **2022 hardware (no gap engineering) has frequent, localizable bursts (real data).** | Public 2022 surface- and repetition-code data, shots in acquisition order. Bursts light 60–100% of a patch's checks at a new place each time; shuffling the shot order removes them all. Per-shot and joint fits agree to ~0.6 chip units. |
| **R9** | **Survives physics it was not built for.** | Impacts from a 2D phonon/quasiparticle transport model (traps, shadowing, 3:1 anisotropy, x² recombination, T1-like errors), inverted with the unchanged locator on a 3×3 array: median error 1.26–1.35 spacings, vs 6.4–7.4 for a rule-based centroid. |
| **R10** | **Footprint scale is a resolution vs coverage trade-off.** | At fixed energy: median error 0.6 (λ = 0.75) to 8.7 spacings (λ = 24, chip-wide), detection falling to 21%. Phonon-trapped chips (λ ≈ 1.5–3) are the sweet spot. Single-qubit faults trigger the footprint detector only 2–6% of the time. |
| **R11** | **The hourly events of a gap-engineered chip, from syndromes alone (real data).** | Public Willow-generation distance-29 repetition code (28 measure qubits snaking over a 2D grid), 2×10¹⁰ cycles. **Rate:** 6 large events, one per 3.3×10⁹ cycles, matching the reported ~one per hour. **Time:** four switch on abruptly inside a shot, two at or just before a shot boundary; all decay smoothly over ~1–1.5 ms (an on/off boxcar is rejected in all six). **Space:** 5 of 6 fit a centred footprint far better than a uniform rise. **Position regions, calibrated:** 1,500 events with known positions and deliberately unmodelled physics (per-qubit response spread, 3:1 anisotropy, phase wrapping) injected onto real quiet shots and refitted exactly like the real events. Overdispersion-inflated quasi-likelihood regions are overconfident (nominal 68% covers the truth in 16–43%), because the error is dominated by bias from footprint shape, not noise. No single effect drives it: nominal 68% coverage is 43% with the exact footprint, 33% with response spread alone, 30% with wrapping alone, 21% with anisotropy alone. The regions are therefore stated as empirically calibrated localization envelopes under this ensemble, not confidence regions. Injection errors: median 0.3–1.4 pitches, 90th percentile 1.2–3.5. Thresholds calibrated on the pooled injections (Δ2logL/φ ≤ 14.1 / 47.7 instead of 2.30 / 5.99; coverage 50–85% / 86–100% per variant) give 68% radii of 0.8, 1.8 and 3.3 pitches for three events; the other three (8–11) are not localizable by the sparse chain. Jackknife: leaving out any single check or adjacent pair never moves a centre outside its region. Two events sit at the same position, but chance coincidence is p = 0.15 against a geometry-control null, so this is not significant. **Cross-fold test:** in all six, checks far apart along the chain but physically close rise 1.5–7× more than checks far in both senses, so the events have two-dimensional structure in the chip plane, not along the code (three are localized, see above). Measurement-type errors alone do not flip the repetition code's logical observable, consistent with no logical failure; attributing the code's error floor to such events is Kurilovich et al.'s claim, not ours. **Error type:** after detrending, the excess is purely time-like (same check, consecutive rounds; lag-1 covariance 0.23 → 0.41–0.58) with no space-like (data-qubit) excess, in both X- and Z-basis runs. In this circuit the measure qubits sit in superposition for 74 ns between Hadamards, so frequency shifts dephase them in both bases. **Readout direction (raw outcomes):** in quiet shots 1→0 deviations are 1.7× more common than 0→1 (readout decay); during the events the excess is symmetric in all six (ratio 0.79–1.40, mean 0.94; per-event 95% intervals within 0.5–2.2, while decay would leave no 0→1 excess), so decay during readout is ruled out. **Mechanism-signature table** (circuit simulation of each candidate on one measure qubit, data qubit or CZ): data-qubit errors give a space-like excess, decay during readout 1→0 only, measure leakage 0→1 only with a lag-2 correlation, CZ detuning a space-like part (~0.23 of the time-like one). The events show none of these. Left: dephasing between the Hadamards and symmetric readout misassignment, which have identical syndrome and raw-outcome signatures; only phase wrapping, a coherent effect, would separate them. No event caused a logical failure of the full chain. |
| **R12** | **Most Willow 105-qubit events are four faulty qubits (real data).** | Public Willow 105-qubit surface-code data, 2.4×10⁹ cycles, 379 candidate events: 0 impact-like. One measure and three data qubits account for 287 events (78% of single-qubit events), each recurring in every patch that contains it. Masking their checks removes 95% of those events; a random mask of the same size removes 4%. Three are steady within runs; one switches on and off. |
| **R13** | **The locator survives Willow's actual burst physics, which reproduces the real events' error type.** | Frequency-shift bursts simulated on the real distance-29 chain: measure qubits dephase between Hadamards, with flip probability sin²(θ/2), which wraps past π into a hollow-core footprint; data qubits dephase only through imperfect decoupling (fraction ε). Background tuned to the real data. The unchanged locator reaches 0.2–0.9 pitches for peak phase up to 1.5π. With ε = 0 the excess is purely time-like, as in all six real events; ε = 0.1 already gives a space-like excess the data do not show, so **decoupling leakage < 10%**. **Amplitude tension:** the real rate increases need ~0.5–1π per cycle (~3–7 MHz), at or above the ≤ 3 MHz reported, so other circuit windows also convert shifts into errors, or these events are larger than typical. |
| **R15** | **One event classification across two hardware generations, validated by injection (real data).** | Classes: *extended* (impact-like), *measure* (one faulty measure qubit, time-like), *data* (one faulty data qubit, space-like), *two-fault*, *unresolved*. Elevation is judged against an empirical null from quiet windows of the same data, since binomial errors are far too small on real syndromes. **Validation:** single faults are never called extended (0/120 on the simulated chain; 0% on injected real distance-5/7 data of both generations). Impacts are called extended 93% (chain) and 82–100% (patches at amplitude ≥ 0.05). Weak impacts can read as single-qubit, so extended counts are lower bounds. Distance-3 patches cannot separate an impact from two faults. **Counts:** 2022: 11 extended (6 on d=5, 4 on d=25, 1 on d=3, the last not counted in rates), 33 two-fault (d=3). Willow 105-qubit: 0 extended in 379. Willow d=29: all 6 large events extended, 23 extended in total. **Denominators:** distance-3 patches cannot yield *extended*, so only distance ≥ 5 cycles count: 2022 4.2×10⁷ cycles (10 extended), Willow 105-qubit 8.5×10⁸ (0), Willow d=29 2×10¹⁰ (23). **Rates (95% Poisson CIs):** 2022 2.4×10⁻⁷ [1.2, 4.4]×10⁻⁷ per patch-cycle vs Willow d=29 1.15×10⁻⁹ [0.73, 1.7]×10⁻⁹: **~210× fewer per cycle, ~240× per qubit-cycle**. Willow 105-qubit: < 4.3×10⁻⁹ (upper edge of the two-sided 95% interval). Expected in the 105-qubit d ≥ 5 exposure: ~204 at the 2022 rate, ~1.0 at the d=29 rate (P(0) = 0.38; large events 0.26, P(0) = 0.77). The zero rules out the 2022 rate and is consistent with d=29. **Common physical threshold** (impact-like = at least half the patch's checks with per-round excess ≥ a, above both generations' noise floors): at a = 0.035 / 0.04 / 0.05, 2022 has 10 / 8 / 5 events, Willow 105-qubit 0 where 204 / 163 / 102 are expected; Exact conditional Poisson test, two-sided 95% lower bound on the ratio: 45× / 35× / 19×. The d=29 chain is not yet on this common scale. **Six large and 17 weaker:** the six large d=29 events are ≥ 17σ (next 15σ); 17 weaker extended events (8–15σ, 11–32% of checks lit vs 32–71%) are counted but not analyzed one by one. |
| Others | Not in Paper 1. | R4: lower background improves sensitivity to weak bursts. R5: a per-qubit susceptibility map is recoverable (r = 0.6–0.8 with truth). R6: an array detects and pins a weak contamination source (0.5 spacings) where one patch cannot. R14: per-qubit response maps learned from two halves of the real events agree (r = 0.55, p ≈ 0.003), but too few events to beat a flat map out of sample. N1: single-muon tracks are not resolvable. |

## 5. Prior work and our boundary

| Prior work | Our boundary |
|---|---|
| In-situ QEC characterization: Combes 2014; Fowler 2014; Kelly *PRA* 2016; Wagner *PRL* 2023; Gicev *PRR* 2024. Pairwise and per-qubit flags: Google *Nature* 2021; leakage detection (Varbanov 2020, Miao 2023) | They estimate static or drifting channels or flag qubits; we invert **transient events** with position, onset and uncertainty. |
| **Arms et al. 2025** (arXiv 2512.10814); **Hoyt et al. 2026** (arXiv 2609.29018); Takou et al. 2026 (arXiv 2606.11496) | Same or similar public data: error-model estimation, anomaly flagging, decoder-model compatibility, logical-error estimation from syndromes. No localization, timing or classification of events. |
| **Vallero et al.**, *Adv. Quantum Technol.* 2026 (REI) | **Closest syndrome-based localization:** a rule-based centroid with no likelihood or accuracy. 5× worse than ours in R9. |
| **Celi et al. 2026** (arXiv 2604.13176) | Likelihood reconstruction of impact vertex and energy, but with dedicated witness qubits and slow T1 recovery, which gap engineering removes. |
| **Binney et al.**, *PR Applied* 26, 024025 (2026) | Tell radiation from pulse-tube vibration errors by temporal, spatial and spectral features, in dedicated relaxation measurements with an accelerometer. Active, dedicated runs; ours is passive, from a running code's syndromes. |
| **Valenti et al.**, *PRB* 113, 174504 (2026) | **Naming precedent ("seismometry"):** an on-chip resonator array locating impacts from phonon arrival times. Added sensors; ours is footprint inversion of syndromes. |
| **Kurilovich et al.**, *PRX* 16, 021025 (2026) | Ground truth for R11: phase-error bursts on gap-engineered Willow, measured with monitor qubits. We recover the events from syndromes alone. |
| Added sensors: Orrell & Loer *PRApplied* 2021; SQUAT *PRApplied* 2024; Harrington *Nat. Commun.* 2025; Li *Nat. Commun.* 2025. Ancestor: SuperCDMS phonon position reconstruction (Anderson, *JLTP* 2014) | We use no added hardware. |
| Burst-aware decoding: Q3DE (MICRO 2022); AlphaQubit (*Nature* 2024); Nayak et al. (ISIT 2026). Burst thresholds and mitigation: Tan, Pattison, McEwen & Preskill (*PRA* 2026); Baity et al. 2026; TETRIS-Q (Vallero et al. 2026, tiling plus phonon barriers) | They use or assume event knowledge; they do not localize. |
| van der Meer et al. 2026 (arXiv 2606.07377) | Coherent and stochastic injected errors look alike on hardware, which supports our stochastic forward model. |
| McEwen *Nat. Phys.* 2022; Wilen *Nature* 2021; McEwen *PRL* 2024 and Pinckney et al. 2026 (gap engineering); Nho et al. *PRL* 2026 (gap engineering gives only ~5× fewer bursts: slow phonon thermalization); Iaia *Nat. Commun.* 2022 (phonon traps); Yang et al. 2026 (µs-resolved impacts); Google *Nature* 2025 (Willow) | Characterize bursts and their suppression; no inversion. |
| Composite likelihood: Lindsay 1988; Varin, Reid & Firth, *Stat. Sin.* 2011. Phonon Monte Carlo: G4CMP (*NIM A* 2023) | Statistical basis of R2; our transport test (R9) is a reduced model, not full phonon Monte Carlo. |

## 6. Paper 1

**Claim.** *The syndromes of a running QEC code form a sensor array: from them alone one can
locate, time and classify the correlated error events that limit current hardware, which until
now required dedicated sensors.*

**Title:** *Quantum chip seismology: diagnosing correlated errors from the syndromes of a running
quantum processor.* Target: arXiv, then *Physical Review Applied* (no-fee route).

**Arc** (one question per figure):
1. *How well can syndromes locate an event?* ~1 spacing in simulation, at 1.1–1.4× of the
   estimator's asymptotic precision; a tiled chip is a detector array (R1–R3). **Fig. 2.**
2. *Does it survive physics it does not model?* Transport with traps and anisotropy (R9),
   Willow's frequency-shift mechanism (R13), footprint scale (R10). **Fig. 3.**
3. *Impacts or faulty qubits, across generations?* One validated classifier: ~210× fewer
   impact-like events per cycle on Willow than on 2022 hardware; most Willow-105 events are four
   faulty qubits (R8, R12, R15). **Tables 1–2, Fig. 4.**
4. *The hourly events, from syndromes alone:* rate, onsets, ms decay, calibrated position envelopes, in the chip
   plane, time-like error type matching the frequency-shift simulation (R11, R13). **Fig. 5.**
5. *Useful?* Decoding with the located event: −8 to −9% logical error, a modest bonus (R7).
   **Table 3.** Real time is argued from cost (µs per round to count; minutes per event to invert).

**Draft status:** complete in *Physical Review Applied* format (14 pages, 5 figures, 3 tables,
43 verified references, prior-work paragraph). Left: authors and affiliations, an arXiv
endorsement, a final read-through, and the open decision below.

**Claims audit** (a skeptical-referee pass). The three claims most at risk as written:
1. *The bound.* The sandwich H⁻¹JH⁻¹ is the asymptotic covariance of our own composite-likelihood
   estimator, not a fundamental limit; the true-model Cramér–Rao bound can only be tighter. Being
   within 1.1–1.4× of it shows the estimator reaches its own precision, not near-optimality.
2. *"Calibrated."* **Update:** the coverage test is done (R11). Nominal regions were overconfident;
   they are now empirically calibrated envelopes, and only three of six real events are localized.
3. *"Dephasing of the measure qubits."* Syndromes identify measurement-type errors on measure
   qubits. **Update:** raw outcomes show the event errors are symmetric (1→0 vs 0→1), which rules out
   decay during readout (R11). The mechanism-signature table also excludes data-qubit errors, leakage and CZ detuning.
   Dephasing between the Hadamards and symmetric readout error remain indistinguishable;
   naming dephasing relies on the published physics.

Also: "~1 spacing" holds in simulation only; "the events that limit the repetition code" is the
original authors' finding (none of the six caused a logical failure here); all analysis is
retrospective.

**From an external critique (checked against our analysis):**
4. *Rate denominators.* **Resolved (R15):** distance ≥ 5 cycles only; ~204 expected. The draft's "~200 expected in the 105-qubit data" used the all-cycles 2022
   rate (~1×10⁻⁷); the classifiable-code rate (2.6×10⁻⁷) gives ~620. Neither is right as it
   stands: distance-3 patches cannot yield the *extended* label, so the expectation must use only
   the 105-qubit data's distance-5/7 cycles, with the denominator (patch-cycles) stated.
5. *Willow-105 vs Willow d=29 are consistent.* **Resolved (R15):** with distance ≥ 5 cycles only,
   the d=29 rate expects ~1.0 extended events (P(0) = 0.38). The zero rules out the 2022 rate,
   not the d=29 rate.
6. *What the ~210× measures.* It is the drop in the **syndrome-detectable** extended-event rate,
   not in the impact flux: gap engineering raises the energy an impact needs to become visible, and
   the 2022 and Willow geometries differ (2D patches vs a 1D chain over a 2D grid). Report per-area
   rates alongside per-cycle rates.
7. *Latency.* Inversion takes minutes, so R7 is not a real-time decoder. Frame the paper as
   µs-latency online detection plus offline diagnostics, and R7 as a post-hoc estimate of what
   localization could give a decoder if inversion were made fast.
8. *Where χ²/dof 5–29 comes from.* It is computed over space only (28 per-check counts integrated
   over the shot, 24 degrees of freedom), so the unmodelled decay is not the cause. Candidates are
   per-qubit response differences (R14 shows they are real), spatial correlations and phase
   wrapping. A leave-one-check-out jackknife will show whether single checks drive the positions.
9. *The amplitude tension (R13) is a clue.* Needing 3–7 MHz in the 74 ns window suggests another
   circuit element (dispersive-shift readout error, CZ-gate detuning) also contributes to the
   time-like excess. This supports wording claim 3 as "measurement-type errors".

**Decision: how much more before arXiv** (B chosen, now done).

| Option | Content | Cost |
|---|---|---|
| **A. Wording only** | Narrow each claim to what is shown; add the rate CIs | No new runs |
| **B. A + cheap tests** (chosen, plus the mechanism table from C) | Coverage of the 68%/95% position regions on synthetic events with known truth; one common detection threshold for the 2022 vs Willow rates; a "loudest check" localization baseline | About a day |
| **C. B + larger runs** | A true-model information estimate (for any "near the fundamental limit" claim); sandwich over several amplitudes and backgrounds; measured array-size scaling; formal onset and anisotropic-footprint fits; a table of mechanism signatures (data X/Z, measure dephasing, readout, leakage, T1) | Several days of cluster time |

**Plan (option B plus one item from C):**
- [done] Coverage on injected events (regions recalibrated) and jackknife (R11).
- [done] Readout-direction test on raw outcomes: decay during readout ruled out (R11).
- [done] Denominators (distance ≥ 5), per-qubit-cycle rates and a common physical threshold (R15);
  the d=29 chain is not yet on the common scale.
- [done] A "loudest check" localization baseline (R1).
- [done] A mechanism-signature table from circuit analysis (R11): data X/Z errors, dephasing between the
  Hadamards, readout assignment error, decay during readout (asymmetric 1→0; tested on raw outcomes and ruled out, R11), leakage (multi-round lag), with the
  partial discriminants (outcome symmetry, onset shape, re-brightening after phase wrapping).
- [not run] Extra discriminants written but not yet run (the public archive returned server errors): raw outcome inversion (p > ½ is impossible for symmetric readout error), 1→0/0→1 symmetry in wing vs core checks, early-half vs late-half footprint centre.
- [done] Wording: the bound is the estimator's own asymptotic precision; "measurement-type errors on
  measure qubits", with dephasing as the interpretation supported by Kurilovich et al.;
  "syndrome-detectable" rates; online detection plus offline diagnostics; "seismology"
  explicitly contrasted with Valenti et al.'s arrival-time seismometry (active sensors vs passive
  footprint inversion).
- No true-model information bound unless a referee asks.

**Out of scope for Paper 1:** source forensics (a second paper); tomography of uninstrumented gaps
(a third); neighbour-informed decoding (negative); muon tracks; early warning; active probing.

## 7. Questions for a reader

1. Given R7, R11, R12 and R15 together, what is the main value of this work to a hardware team,
   and how should the paper order its claims?
2. Is the evidence in R11 (cross-fold test, readout direction, calibrated envelopes, jackknife)
   enough to support "mostly localized in the chip plane" and "measurement-type errors on measure
   qubits", or does either claim still overreach?
3. The six large Willow d=29 events are ≥17σ (the next is 15σ); 17 weaker extended events
   (8–15σ, 11–32% of checks lit) are counted but not analyzed one by one. Is that a gap a
   referee would press?
4. Is anything in §6 still missing for a first submission to *Physical Review Applied*?
