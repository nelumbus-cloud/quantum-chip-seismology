# Narrative Review & Literature Audit (`collab` branch)

This note documents a tight literature review, sentence-level prose audit, and narrative-reasoning pass over `paper/main.tex`, `paper/method.tex`, and `paper/refs.bib` on the `collab` branch. It complements `paper/NARRATIVE_REFERENCE.md` (which captured the earlier 16-paper structural benchmark) by auditing the current manuscript text directly.

---

## 1. Tight Literature & Citation Audit

Across `paper/main.tex`, `paper/method.tex`, `paper/appendix.tex`, and `paper/refs.bib`, **60 of 62** bibliography entries are cited, with **0 missing keys**.

### How the four literature clusters work in the narrative

1. **Radiation & quasiparticle metrology (added hardware)** — `vepsalainen2020`, `cardani2021`, `martinis2021`, `wilen2021`, `mcewen2022`, `kurilovich2026`, `celi2026`, `valenti2026`, `harrington2025`, `li2025`, `binney2026`, `orrell2021`, `fink2024squat`, `mcjunkin2026`.
   - *Narrative role:* Establishes both the threat (cosmic-ray/gamma impacts break QEC's independence premise) and the metrology gap in Intro ¶2: every existing localization or tagging technique adds qubits, resonators, scintillators, or accelerometers *alongside* the code rather than reading *through* the code.
   - *Sharpness check:* Grouping `kurilovich2026` (monitor qubits), `celi2026` (witness qubits), `valenti2026` (resonator-array seismometry), `harrington2025` / `li2025` (scintillator coincidences), and `binney2026` (accelerometer-paired relaxation) cleanly separates physical sensing modalities before contrasting them with syndrome-only inference.

2. **Gap engineering, phonon traps & burst physics** — `mcewen2024gap`, `pinckney2026`, `nho2026`, `iaia2022`, `kurilovich2026`, `google2024below`, `eickbusch2026`, `viola1998`, `blais2021`.
   - *Narrative role:* Explains *why* Willow bursts look different from 2022 Sycamore bursts (Background ¶2) and anchors the physical interpretation of the distance-29 hourly events (Results §IV.E: measure-qubit dephasing during the 74 ns Hadamard window, dynamical decoupling on data qubits, and dispersive readout shifts).
   - *Sharpness check:* `eickbusch2026` is placed right at the end of Intro ¶1 alongside `google2024below`, establishing that even on Willow, radiation bursts set the lowest error floor in both repetition-code memory and surface-code stability experiments.

3. **Syndrome-based characterization & burst-adaptive decoding** — `arms2025`, `combes2014`, `fowler2014`, `kelly2016`, `wagner2023`, `gicev2024`, `takou2026`, `hoyt2026`, `varbanov2020`, `miao2023`, `suzuki2022q3de`, `bausch2024`, `nayak2026`, `vallero2025`, `tetrisq2026`, `baity2026`, `tan2026`, `xu2022`.
   - *Narrative role:* Intro ¶3 draws a tight boundary around existing syndrome-only methods: they fit aggregate detector error models, estimate logical error rates, detect drift, flag intervals, or adapt decoders, whereas *none* reconstructs an individual event's position, onset, strength, footprint, and class (impact vs. single-qubit fault).
   - *Downstream payoff:* `suzuki2022q3de` and `nayak2026` are tested directly via two-pass reweighting in §IV.C (`sec:payoff`), and `tetrisq2026`, `baity2026`, `tan2026`, `xu2022` are cited in Discussion as downstream consumers of calibrated event regions.

4. **Statistical & seismological foundations** — `allen1978`, `supercdms_pos`, `lindsay1988`, `varin2011`, `white1982`, `self1987`, `davies1987`, `mcnemar1947`, `stim`, `pymatching`, `g4cmp`.
   - *Narrative role:* `supercdms_pos` and `allen1978` ground the seismology analogy in cryogenic particle detection and automated seismic triggering; `lindsay1988`, `varin2011`, `white1982`, `self1987`, and `davies1987` justify why Wilks' theorem fails and why the Godambe sandwich covariance is required under circuit-level detector correlations.

### Uncited entries in `paper/refs.bib`

Two entries in `refs.bib` are currently uncited anywhere in `main.tex`, `method.tex`, or `appendix.tex`:
- `yang2026` (*High-temporal-resolution measurements of the impacts of ionizing radiation on superconducting qubits*, arXiv:2602.23544) — if relevant as an added-hardware time-resolution reference, it could be cited in Intro ¶2; otherwise it can be pruned from `refs.bib`.
- `vandermeer2026` (*Coherent versus stochastic error injection on a repetition-code logical qubit in superconducting hardware*, arXiv:2606.07377) — currently unused; prune if not needed.

---

## 2. Awkward Phrases, Sentences & Edits Applied

| Location | Original phrasing | Issue | Revised phrasing |
|---|---|---|---|
| **Abstract** | *"make errors that recur for many cycles"* | Flat verb ("make errors") | *"produce errors that recur over many cycles"* |
| **Abstract** | *"the locator reaches about one qubit spacing"* | Unclear metric ("reaches" distance) | *"the locator achieves a median error of about one qubit spacing"* |
| **Abstract** | *"Counting only bursts..., they are at least 45 times rarer"* | Dangling participle ("Counting..., they are") | *"When counting only bursts..., such bursts are at least 45 times rarer"* |
| **Abstract** | *"symmetric measurement errors of the measure qubits"* | Repetitive ("measurement ... measure") | *"appears in both the syndromes and raw outcomes as symmetric measurement errors"* |
| **Intro ¶2** | *"measured today with hardware added for the purpose"* | Stilted phrasing | *"Measuring correlated events currently requires dedicated hardware."* |
| **Intro ¶2** | *"tell radiation from cryostat vibration"* | Slightly informal ("tell X from Y") | *"distinguish radiation from cryostat vibration"* |
| **Intro ¶2** | *"observes the chip beside the code"* | Awkward preposition ("beside") | *"observes the chip alongside the code"* |
| **Intro ¶3** | *"None of them reconstructs a single event"* | Ambiguous antecedent ("them") | *"None of these methods reconstructs an individual event"* |
| **Intro ¶4** | *"recovers these parameters, shown by the plus sign"* | Dangling modifier | *"recovers these parameters, marked by the plus sign"* |
| **Intro ¶5** | *"On codes of distance $\ge 5$"* | Inconsistent with *"distance-$\ge 5$ codes"* | *"On distance-$\ge 5$ codes"* |
| **Intro ¶6** | *"were added for the measurement"* | Clunky phrasing | *"were added specifically for diagnostics"* |
| **Background ¶1** | *"protects against only bit flips or only phase flips"* | Wordy ("only ... or only ...") | *"protects only against bit flips or phase flips"* |
| **Background ¶2** | *"makes errors that recur ... makes its own check fire ... makes the checks ... fire"* | Triple repetition of "makes" | *"produces errors that recur ... causes its own check to fire ... causes the checks ... to fire"* |
| **Method (opening)** | *"as seismology does when it triggers on a signal, discriminates the kind of event and inverts"* | Wordy clause chain | *"mirroring seismology: triggering on a signal, discriminating the event type, and inverting"* |
| **Method (opening)** | *"which says how an event raises ... which turns those error rates"* | Informal verbs ("says", "turns") | *"which specifies how an event raises ... which maps those error rates"* |
| **Method §III.A** | *"The exponential is the phenomenological profile ... The power law has the $r^{-2}$ tail"* | Choppy back-to-back sentences | *"The exponential follows the phenomenological profile of earlier burst studies, whereas the power law captures the $r^{-2}$ tail..."* |
| **Method §III.E** | *"two features name the culprit"* | Slightly colloquial for PR Applied | *"two features identify the faulty qubit"* |
| **Results §IV.A** | *"At five fixed positions inside the array, on patches, on their edges, ... the locator, which also searches over the onset, reaches"* | Over-nested commas | Em-dashes + parentheses: *"At five fixed positions inside the array---on patches, on their edges, in the gaps between them and at gap crossings---the locator (which also searches over onset) reaches"* |
| **Results §IV.A** | *"which are over detected events"* | Preposition awkwardness | *"which condition on detected events"* |
| **Results §IV.B** | *"Fitting data drawn from the fitted model"* | Tongue-twister ("Fitting ... fitted") | *"Testing on data drawn from the fitted model"* |
| **Results §IV.B** | *"harder to detect, 32--38\\%"* | Missing noun phrase | *"harder to detect, with detection probabilities of 32--38\\%"* |
| **Results §IV.C** | *"can go to the decoder or to the operator, and the second gains more"* | Vague ("go to", "the second") | *"can inform either the decoder or the operator, and the operator gains more"* |
| **Results §IV.C** | *"run beside a decoder"* | Awkward preposition | *"run alongside a decoder"* |
| **Results §IV.D** | *"Shots are stored in acquisition order, which the 105-qubit release does not state but its temporal correlations support, so..."* | Run-on relative clause | Em-dash parenthetical: *"Shots are stored in acquisition order---unstated in the 105-qubit release, but supported by its temporal correlations---so..."* |
| **Results §IV.D** | *"Four outlier qubits cause ... and four qubits account for 78\\%"* | Redundant "four qubits" | *"Most correlated events on the 105-qubit Willow chip trace back to four outlier qubits. Nearly all candidates are single-qubit faults, and those four qubits account for 78\\%..."* |
| **Results §IV.E** | *"as the end of this section explains, and their role in the floor rests on that attribution"* | Defensive/clunky aside | *"(as explained at the end of this section), so their link to the error floor rests on that rate and attribution"* |
| **Results §IV.E** | *"with known positions and deliberately unmodeled physics into quiet shots of the same data, with a spread of..."* | Overloaded "with ... with ..." | Em-dash list: *"into quiet shots of the same data---incorporating unmodeled physics such as per-qubit response spread, 3:1 anisotropy and phase wrapping---and fit them identically to the real events."* |
| **Results §IV.E** | *"as $T_1$ decay during readout produces"* | Ungrammatical ending | *"as expected from $T_1$ decay during readout"* |
| **Results §IV.E** | *"that have both groups of the chip-plane test"* | Opaque internal jargon | *"where both near and far check groups exist"* |
| **Discussion ¶1** | *"they measure how ... name the outlier qubits"* | Syndromes as active agent | *"they reveal how ... pinpoint the outlier qubits"* |
| **Discussion ¶2** | *"which the release does not state but their temporal correlations support"* | Unmatched verb/pronoun | *"---an assumption not stated in the release, but supported by its temporal correlations."* |

---

## 3. Narrative Reasoning Across Sections

- **Abstract:** Flows cleanly from premise → threat → hardware gap → seismology thesis → simulation accuracy → hardware generation comparison → distance-29 hourly-event physics → closing takeaway. Fixing the dangling participle and the "measurement/measure" repetition removes the two speed bumps in the second half.
- **Introduction:** Follows the 6-paragraph PR Applied / Google QEC arc:
  1. Premise + correlated-error threat (`google2024below`, `eickbusch2026`).
  2. Added-hardware metrology gap (`kurilovich2026`, `celi2026`, `valenti2026`, `harrington2025`, `li2025`, `binney2026`).
  3. Syndrome-only prior art (`arms2025`–`nayak2026`) and the precise reconstruction gap.
  4. Seismology analogy anchored to Fig. 1.
  5. Method + simulation headline numbers.
  6. Hardware headline numbers + roadmap.
- **Background:** Sets up terminology (*cycle*, *check*, *detector*, *detection event*, *space-like* vs. *time-like*) and physical origins (radiation + gap engineering vs. single-qubit faults) with zero overlap with Intro.
- **Method:** Structured cleanly in five short subsections (Forward model → Likelihood → Locator & GLRT → Cramér–Rao & Godambe sandwich precision → Classifier), keeping heavy derivations in the Appendix.
- **Results:** Moves logically from controlled validation (§IV.A accuracy & sandwich precision → §IV.B unmodeled transport & phase-wrapping physics → §IV.C decoding ceiling vs. operator chip maps) to two-generation hardware taxonomy (§IV.D) and the deepest physical case study (§IV.E distance-29 hourly events).
- **Discussion:** Follows the five-move close: restatement without new numbers → actionable remedies & downstream consumers → honest limits (sparse 1D chain, overdispersion $\chi^2/\mathrm{dof}=5\text{--}29$, 105-qubit shot-window limits) → forward counterweight (denser 2D surface codes + accelerator/muon ground truth) → closing metaphor returning to the seismometer picture.

---

## 4. Follow-Up Fixes (from Peer Review of Pass 1)

1. **`culprit` definition (`paper/method.tex` §III.E):** Restored and explicitly defined `\emph{culprit}` (*"two features identify the \emph{culprit}, the single qubit that best explains the excess"*) so downstream references in `method.tex` and Appendix A.6 remain defined and accurate for impacts as well as single-qubit faults.
2. **Repetition-code ambiguity (`paper/main.tex` Background ¶1):** Changed *"protects only against bit flips or phase flips"* to *"protects against either bit flips or phase flips, not both"*.
3. **Abstract localization range (`paper/main.tex` Abstract):** Changed *"achieves a median error of about one qubit spacing"* to *"locates impacts to about 1--1.4 qubit spacings"* so it covers both fixed-position (0.7--0.9 median / 0.9--1.2 RMS) and full-array (1.4 median) results.
4. **No em-dash or parenthetical interrupters (`paper/main.tex` §IV.A, §IV.D, §IV.E, Discussion):** Replaced all four em-dash asides and the parenthetical aside with clean, standalone sentences to match Manoj's writing guidelines in `COLLAB.md`.

---

## 5. *Physical Review Applied* Community Prose Benchmark & Pass-2 Edits

To align the remaining prose with APS applied-physics conventions, we compared the manuscript against four recent superconducting-QEC and correlated-error papers: Binney et al. (*Phys. Rev. Appl.* 2026), Kurilovich et al. (*Phys. Rev. X* 2026), McEwen et al. (*Phys. Rev. Lett.* 2024), and Quantum Parity Detectors (*arXiv:2405.17192*).

### Community conventions observed
- **Direct declarative openings:** Paragraphs lead with the physical observation in plain subject–verb–object form, without rhetorical buildup.
- **Non-anthropomorphic data verbs:** Authors reserve active judgment verbs for researchers (*"We attribute"*, *"We observe"*) and use neutral recording/identification verbs for measurements.
- **Inline physical caveats:** Short qualifiers sit directly next to the measurement they guard rather than being deferred solely to the Discussion.
- **Consistent domain terminology:** Standard terms (`measurement errors`, `cycle`, `check`, `gap engineering`) stay uniform across the main text and appendices.

### Pass-2 edits applied (`paper/main.tex` and `paper/appendix.tex`)

| Location | Original phrasing | Issue | Revised phrasing |
|---|---|---|---|
| **Main §IV.D** | *"The syndromes thus name the qubits"* | Anthropomorphic/informal verb ("name") | *"The syndromes thus identify the qubits"* |
| **Main §IV.E** | *"The syndromes see every event, with where it occurs..."* | Anthropomorphic verb ("see") + awkward "with where" | *"The syndromes record every event, capturing where it occurs..."* |
| **Appendix A.5** | *"The method is cheap."* | Colloquial register for *PR Applied* | *"The computational overhead is low."* |
| **Appendix A.6** | *"which happened for no real event"* | Informal phrasing | *"which did not occur in the hardware data"* |
| **Appendix B.3** | *"can tell apart"* / *"cannot be told apart"* | Informal phrasing (twice) | *"can distinguish"* / *"cannot be distinguished"* |
| **Appendix C.5** | *"measurement-type errors"* | Terminology drift vs. `main.tex` | *"measurement errors"* |
| **Appendix D.1** | *"decoder gets wrong"* | Colloquial phrasing | *"decoder misdecodes"* |

---

## 6. Pass-3 Organization, Terminology, Clutter & Figure Visibility Audit

### Text, acronym & float fixes applied
- **Dead acronyms removed:** Dropped unused `(QEC)` (`main.tex` §I) and `(EM)` (`appendix.tex` §D.2).
- **Acronyms expanded on first use:** `controlled-$Z$ (CZ)` (`main.tex` §II), `root-mean-square (RMS)` (`method.tex` §III.D), and `95\% confidence intervals (CI)` (`main.tex` Table I caption).
- **Community-term glosses added:** Defined code distance $d$, *shot*, and the *check* vs. *detector* distinction in §II (`main.tex`); glossed *"lag-2 correlation two cycles apart"* in §IV.E; replaced Intro jargon *"composite-likelihood"* and *"sandwich precision"* with plain phrasing (reserving formal definitions for §III.D).
- **Clutter & layout fixes:** Moved Fig. 3 (`fig:robust`) to the top of §IV.B so it lands on p. 6 instead of drifting to p. 7; trimmed Fig. 5's caption from 208 words to ~130 words; removed the last two semicolons in Tables I and II captions. Recompiled `paper/main.pdf` cleanly (18 pages, 748,898 bytes).

### Figure visibility review (for plotting scripts)
- **Fig. 1 (`fig1_concept.pdf`):** Bottom descenders of *"excess detection probability"* on the colorbar label are slightly clipped at the PDF boundary; x-axis *"QEC cycle"* can be simplified to *"cycle"*.
- **Fig. 5 (`willow_lead_figure.pdf`):** In panel (c), *"+10% data-qubit dephasing"* overlaps the bottom axis spine and has low contrast against the pale green cloud (nudge upward and tint dark green); in panel (a), label `6` touches the chain near $(3,5)$ and the nested dashed 68% circles for events `4` and `5` crowd the upper chain.
- **Fig. 4 (`fig5_taxonomy.pdf`):** In panel (b), the *"100 events"* size-key circle nearly touches the *"data qubit"* legend row; in panel (a), a subtle vertical divider between `2022` and `Willow` would sharpen the generation split.
- **Minor consistency polish:** Fig. 2a legend *"locator RMSE"* vs. x-axis *"RMS position error"*; Fig. 3b `$\lambda=3$` label color (dark blue) vs. its light-blue curve; Fig. 6a *"amp"* → *"amplitude"*; Fig. 7c stacking of filled (large) bars on open (weaker) bars could use a tiny legend or caption note.



