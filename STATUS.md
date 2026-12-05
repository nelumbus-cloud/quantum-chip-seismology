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
  within a window a burst is a step. χ is a local per-qubit gain (flat-fielding), not transport. F is a smooth single-scale
  surrogate, not a transport law; R9 and R13 test the estimator against physics it does not contain.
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
| **R1** | **Impacts located from syndromes alone to ~1 spacing (simulation).** | Single patch, A = 0.1: median error 1.1–1.5 spacings, onset ±1 round in ~70%, 2–4× better than the syndrome centroid; wrong footprint family 1.1–1.7. On a 3×3 chip the loudest check (the naive estimate) has median error 3.9 spacings (p90 16) and detects 38% of impacts, vs 1.4 (p90 3.8) and 91% for the locator. |
| **R2** | **The locator reaches 1.1–1.4× of its own asymptotic (sandwich) precision.** | 3×3 chip of distance-7 patches, six impact positions, 200 circuit-level shots each. Detector correlations inflate the position variance 1.8–2.2× over the naive CRB. Interior impacts: sandwich precision 0.73–0.85 spacings (model Fisher) or 0.79–0.96 (observed Hessian); achieved RMS 1.17–1.38× or 1.07–1.28× that; bias ≤ 0.17. Outside the array: inward bias ~1 spacing. This is the estimator's own precision, not a fundamental limit. |
| **R3** | **A tiled chip is a detector array.** | 3×3 array vs one patch: detection 91% vs 34%; median error 1.4 vs 5.9 spacings; in the gaps 1.4 vs 4.5. Predicted error (median independent-detector CRB over the chip) 5.9 (1 patch), 1.4 (3×3), 1.1 (4×4). |
| **R7** | **Decoding with the located event: a low ceiling.** | Pre-registered: logical error of burst-hit shots −7.9% (d=7, p = 2×10⁻⁵) and −8.8% (d=11, 95% CI 2.9–14.6%), 73–80% of the gain from knowing the true impact. A whole-shot burst leaves little to reweight. Inversion takes minutes offline (unoptimised grid search), so this is a ceiling estimate, not a real-time decoder. |
| **R8** | **2022 hardware has frequent, localizable bursts (real data).** | Bursts light 60–100% of a patch's checks at a new place each time; shuffling the shot order removes them all. |
| **R9** | **Survives physics it was not built for.** | Impacts from a 2D phonon/quasiparticle transport model (traps, 3:1 anisotropy, recombination), inverted with the unchanged locator: median error 1.26–1.35 spacings vs 6.4–7.4 for a rule-based centroid. |
| **R10** | **Footprint scale trades resolution for coverage.** | Median error 0.6 (λ = 0.75) to 8.7 spacings (λ = 24); single-qubit faults trigger the footprint detector 2–6% of the time. |
| **R11** | **The hourly events of a gap-engineered chip, from syndromes alone (real data).** | See §4.1. |
| **R12** | **Most Willow 105-qubit events are four faulty qubits (real data).** | 2.4×10⁹ cycles, 379 candidates, 0 impact-like. One measure and three data qubits account for 78% of single-qubit events, each recurring in every patch that contains it; masking their checks removes 95% of those events (a random mask: 4%). One switches on and off. |
| **R13** | **Willow's burst physics, simulated on the real chain, reproduces the events' error type.** | Measure qubits dephase between Hadamards (outcome flip sin²(φ/2); the detector rate ½sin²φ peaks at φ = π/2 and goes dark at π); data qubits only through imperfect decoupling (ε). The unchanged locator reaches 0.3–1.0 pitches for peak phase up to π, twice the device's largest, and degrades beyond π for broad footprints. ε = 0 gives a purely time-like excess, as observed; ε = 0.1 already gives a space-like excess the data lack. **Amplitude tension:** the observed rates need ~3–7 MHz in the 74 ns window, at or above the ≤ 3 MHz reported, so the readout window likely contributes too. |
| **R15** | **One event classification across two hardware generations (real data).** | See §4.2. |
| Others | Not in Paper 1. | Lower background improves sensitivity; a per-qubit susceptibility map is recoverable (r = 0.6–0.8); an array pins a weak contamination source; per-qubit response maps from two halves of the real events agree (r = 0.55) but do not beat a flat map out of sample; single-muon tracks are not resolvable. |

### 4.1 R11: the hourly Willow events (public distance-29 repetition code, 28 measure qubits snaking over a 2D grid, 2×10¹⁰ cycles)

- **Rate:** 6 large events (≥ 17σ; the next is 15σ), one per 3.3×10⁹ cycles, matching the reported
  ~one per hour. 17 weaker extended events (8–15σ) bring the total to 23.
- **Time:** four switch on abruptly inside a shot, two at or just before a shot boundary; all decay
  over ~1–1.5 ms (an on/off boxcar is rejected in all six).
- **Chip plane:** in all six, checks far apart along the chain but physically close rise 1.5–7×
  more than checks far in both senses, so the events are two-dimensional, not artefacts of the code.
- **Position:** nominal quasi-likelihood regions were overconfident. On 1,500 events injected onto
  real quiet shots with unmodelled physics, nominal 68% regions covered the truth in 16–43%. No
  single effect drives this: 43% with the exact footprint, 33% response spread, 30% phase
  wrapping, 21% anisotropy. Thresholds calibrated on the pooled injections give empirically
  calibrated localization envelopes (not confidence regions): 68% radii 0.8, 1.8 and 3.3 pitches
  for three events; the other three (8–11) are not localizable by the sparse chain. Leaving out any
  check or adjacent pair never moves a centre outside its envelope. Two events share a position
  (chance p = 0.15).
- **Error type:** after detrending, the excess is purely time-like (same check, consecutive rounds),
  with no space-like (data-qubit) part, in both X- and Z-basis runs.
- **Readout direction (raw outcomes):** in quiet shots 1→0 deviations are 1.7× more common than
  0→1 (readout decay). During the events the excess is symmetric in all six (ratio 0.79–1.40, mean
  0.94; per-event 95% intervals within 0.5–2.2), so decay during readout is ruled out.
- **Mechanism-signature table** (circuit simulation of each candidate): data-qubit errors give a
  space-like excess, readout decay 1→0 only, measure leakage 0→1 only with a two-round lag, CZ
  detuning a space-like part (~0.23 of the time-like one). The events show none of these. Left:
  dephasing between the Hadamards and symmetric readout misassignment, which share syndrome and
  raw-outcome signatures. The flip direction is symmetric in the weakly hit checks too (ratio
  0.99, vs 1.07 in the hottest checks). Raw outcomes cannot test for over-rotation (p > ½), because
  background data-qubit flips change a check's ideal outcome mid-shot.
- **Early vs late:** centres fitted to the first and second 500 rounds after onset agree within the
  envelope for five events; one (Z_90) moves 3.4 pitches against a 1.8-pitch envelope, as a footprint
  that changes shape while decaying (e.g. phase wrapping filling in) would.
- **Weaker events, pooled:** the 17 weaker extended events behave like the six large ones: chip-plane
  signature in 15 of 16 (pooled near/far excess 9.8, 95% CI 4–49), decay rather than on/off in 17 of
  17, hottest checks spread over 11 different checks (uniformity p = 0.16; no check more than 3×).
  Their error type is not tested individually.
- **Logical failures:** none of the six caused one. Measurement-type errors alone do not flip the
  repetition code's logical; attributing the code's error floor to such events is Kurilovich et
  al.'s claim, not ours.

### 4.2 R15: one classification across generations

- **Classes:** *extended* (impact-like), *measure*, *data*, *two-fault*, *unresolved*, judged
  against an empirical null from quiet windows of the same data.
- **Validation:** single faults are never called extended (0/120 on the simulated chain; 0% on
  injected real distance-5/7 data of both generations); impacts are called extended 93% (chain) and
  82–100% (patches, amplitude ≥ 0.05). Distance-3 patches cannot tell an impact from two faults, so
  only distance ≥ 5 counts.
- **Counts and exposure (distance ≥ 5):** 2022: 10 extended in 4.2×10⁷ cycles (6 on d=5, 4 on d=25;
  one more on d=3 is not counted). Willow 105-qubit: 0 in 8.5×10⁸. Willow d=29: 23 in 2×10¹⁰.
- **Rates:** 2022 2.4×10⁻⁷ [1.2, 4.4]×10⁻⁷ per cycle vs Willow d=29 1.15×10⁻⁹ [0.73, 1.7]×10⁻⁹:
  **~210× fewer per cycle, ~240× per qubit-cycle** (95% Poisson intervals, two-sided). Willow
  105-qubit < 4.3×10⁻⁹. This is the drop in the **syndrome-detectable** rate, not in impact flux.
- **Consistency:** in the 105-qubit exposure, the 2022 rate predicts ~204 events, the d=29 rate ~1.0
  (P(0) = 0.38). The zero rules out the first and is consistent with the second.
- **Common physical threshold** (at least half of a patch's checks with per-round excess ≥ a, above
  both noise floors): at a = 0.035 / 0.04 / 0.05, 2022 has 10 / 8 / 5 events, the 105-qubit data 0
  where 204 / 163 / 102 are expected. Exact conditional Poisson test, two-sided 95% lower bound on
  the ratio: 45× / 34× / 18× (lower bounds rounded down). The d=29 chain is not on this common scale.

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
quantum processor.* Target: arXiv, then *Physical Review Applied*.

**Arc** (one question per figure):
1. *How well can syndromes locate an event?* R1–R3. **Fig. 2.**
2. *Does it survive physics it does not model?* R9, R10, R13. **Fig. 3.**
3. *Impacts or faulty qubits, across generations?* R8, R12, R15. **Tables 1–2, Fig. 4.**
4. *The hourly events, from syndromes alone.* R11, R13. **Fig. 5.**
5. *Useful for decoding?* A low ceiling (R7). **Table 3.**

The introduction leads with passive chip diagnostics (impacts vs faulty qubits, across
generations); decoding is presented as a bounded ceiling study.

**Draft:** complete in *Physical Review Applied* format (14 pages, 5 figures, 3 tables, 43
verified references). All hardware data are public.

**Where the claims stop:**
- The sandwich precision is the estimator's own asymptotic covariance, not a fundamental limit.
- "~1 spacing" is a simulation result; on the real chain, three of six events are localized.
- Syndromes identify measurement-type errors on measure qubits; naming dephasing (rather than
  symmetric readout error) relies on the published device physics.
- The rate drop is in the syndrome-detectable rate, and the 2022 rate is a lower bound because of
  its higher background.
- Attributing the repetition code's error floor to these events is the original authors' claim.
- All analysis is retrospective; inversion runs offline.

**Remaining:** authors and affiliations, an arXiv endorsement, a final read-through.

**Out of scope for Paper 1:** source forensics; tomography of uninstrumented gaps;
neighbour-informed decoding (negative); muon tracks; early warning; active probing.

## 7. Questions for a reader

1. Does any claim in the paper, as summarized here, still overreach the evidence?
2. Is the cross-generation comparison (R15) convincing given the different geometries (2D patches
   vs a 1D chain over a 2D grid) and that the d=29 chain is not on the common threshold?
3. Is there any data-level way, beyond phase wrapping, to tell dephasing between the Hadamards from
   symmetric readout misassignment in public syndrome and raw-outcome data?
4. What would a *Physical Review Applied* referee most likely reject outright?
