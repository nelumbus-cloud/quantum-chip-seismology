# How recent QEC and correlated-error papers tell their story

A paragraph-by-paragraph reading of 16 papers, made to use as a reference for our draft. It goes
deeper than the flow review of 2026-12-04 in COLLAB.md and does not repeat its points (Part 4 says
where the two agree). Each paragraph is reduced to its **move**: the one job it does for the
story.

## 1. Corpus

| # | arXiv | Paper (short) | Venue / type | Why it is here |
|---|---|---|---|---|
| 1 | 2104.05219 | McEwen+, *Resolving catastrophic error bursts from cosmic rays* | Nat. Phys. letter | Defines the problem we work on; closest in story |
| 2 | 2408.13687 | Google, *QEC below the surface code threshold* (Willow) | Nature | Source of our d=29 data; house style for Google QEC |
| 3 | 2611.21578 | Google (Eickbusch+), *Resolving and suppressing temporally correlated noise in QEC* | arXiv, Nov 2026 | **Newest and closest: Willow, syndrome bursts, a radiation-limited floor. Not cited by us yet** |
| 4 | 2402.03208 | Harrington+, *Synchronous detection of cosmic rays and correlated errors* | Nat. Commun. | A long-form (PR-style) story about one measured rate |
| 5 | 2402.04245 | Li+, *Cosmic-ray-induced correlated errors in a superconducting qubit array* | Nat. Commun. | A new detection modality, then a classification by source |
| 6 | 2402.15644 | McEwen+, *Resisting high-energy impact events through gap engineering* | PRX Quantum-style | Why Willow bursts look different; the gap-engineering story |
| 7 | 2207.06431 | Google, *Suppressing quantum errors by scaling a surface code logical qubit* | Nature | Our 2022 data; the background-in-intro model |
| 8 | 2102.06132 | Google, *Exponential suppression of bit or phase errors* | Nature | First "detection-event correlations as diagnostics" story |
| 9 | 2012.06029 | Wilen+, *Correlated charge noise and relaxation errors* | Nature | "Qubits as sensors" framing (qubits as electrometers) |
| 10 | 2001.09190 | Vepsäläinen+, *Impact of ionizing radiation on qubit coherence* | Nature | One sentence per paragraph; a model-then-validate story |
| 11 | 2203.16488 | Xu+, *Distributed QEC for chip-level catastrophic errors* | PRL | A theory/architecture paper in PRL format |
| 12 | 2501.00331 | Suzuki+, *Q3DE* | arXiv/ISCA-style | **Anomaly detection from syndromes alone**: our nearest method precursor |
| 13 | 2310.05900 | Bausch+, *Learning to decode the surface code* (AlphaQubit) | Nature | How a **method** paper leads with hardware data |
| 14 | 2211.09116 | Sivak+, *Real-time QEC beyond break-even* | Nature | Characterizing a process from its syndrome record |
| 15 | 2312.03982 | Bluvstein+, *Logical quantum processor* | Nature | Pure Nature-style intro (4 short paragraphs) |
| 16 | 2012.06137 | Martinis, *Saving superconducting processors from ... gamma and cosmic rays* | npj QI | A single-author model paper with an explicit roadmap |

Sources were read in full (LaTeX). Paper 1 was read as PDF text.

---

## 2. Paragraph-by-paragraph: the seven closest exemplars

### 2.1 McEwen 2021, *Resolving catastrophic error bursts* (paper 1): the story we extend

**Abstract (one paragraph, 9 sentences):**
1. *Premise:* "Scalable quantum computing can become a reality with error correction, provided coherent qubits can be constructed in large arrays."
2. *The assumption:* errors must be "small and sufficiently uncorrelated".
3. *The violation:* "energetic impacts ... violate both of these assumptions."
4. *Mechanism in one sentence:* ionization, then phonons, then quasiparticles, then decoherence.
5. *Gap:* radiation has been identified as an error source, "but lacking a measurement technique able to resolve a single event in detail, the effect ... remains an open question."
6. *What is required:* "operating large numbers of qubits at the same rapid timescales as in error correction".
7. *"Here, we directly observe..."*, followed by the method in one clause.
8. *Findings:* "track the events from their initial localised impact to high error rates across the chip."
9. *Why it matters:* "highlight the necessity of mitigation".

**Intro (one long paragraph):**
- Quantum states are fragile; QEC makes this "an especially daunting task".
- Correlated events are "a recipe for logical faults".
- Radiation is everywhere: muons and gammas, with keV–MeV deposits against µeV qubit energies.
- Mechanism in detail.
- Prior observations exist only in "specialized devices".
- **"However, observing these discrete events in detail presents a challenge in metrology."**
- What one would need to measure.
- "Here, we directly measure...".

**Results:** four short movements, each opened by a transition sentence:
- "In order to measure these events in detail, we must rapidly identify correlated errors" (method as the answer to a need);
- "To understand the arrival rate and uniformity..., we now deploy";
- "**We now turn to** experiments with higher time resolutions";
- "One key signature of a quasiparticle poisoning event is...".

**Conclusion (2 paragraphs):**
- "We have shown direct measurements of widespread, long-lived and highly detrimental correlated events ..., presenting an existential challenge to QEC";
- "Our results provide a natural explanation for" earlier observations;
- relevance to other platforms;
- mitigation;
- "We hope that our work spurs research into...".

> **Lesson:** the gap is framed as a *metrology* problem ("lacking a measurement technique able to
> resolve a single event"). That is exactly our gap, one level up: they added a measurement; we
> show the code's own syndromes are the measurement.

### 2.2 Google 2024, *QEC below the surface code threshold* (paper 2): house style for the data we use

**Abstract:**
- promise;
- condition ("only occurs if the physical error rate is below a critical threshold");
- "In this work, we present", with headline numbers;
- secondary results (real-time decoding);
- **the limit as a finding** ("rare correlated events occurring approximately once every hour");
- one-line significance.

**Intro (3 paragraphs):**

| ¶ | Move | First words |
|---|---|---|
| 1 | Why QC → why fragile → how far off → QEC as the answer, with the condition | "Quantum computing promises..." |
| 2 | **Requirements beyond the headline metric** (stability, correlated errors, real-time decoding) | "Although achieving below-threshold physical error rates is itself a formidable challenge..." |
| 3 | "In this work, we realize..." **with every headline number** | "In this work, we..." |

**Results:** 4 sections. Every section title states what is done, and every section opens by linking to the one before:
- **A Surface code memory below threshold.**
  - "We begin with results from our 105-qubit processor."
  - Each later paragraph opens on one figure panel: "From surface code data, we can characterize...", "We characterize our surface code logical performance by...", "Furthermore, we simulate...".
- **Logical error sensitivity.** "**Equipped with** below-threshold logical qubits, **we can now probe**..."
- **Probing the ultra-low error regime.**
  - Opens: "**Despite** realizing below-threshold surface codes, orders of magnitude remain..."
  - Then states the prior problem from their own earlier work: "high-energy impact events occurred approximately once every 10 seconds".
  - In paragraph 4, "**When we examine the detection patterns for these high-distance logical failures, we observe two different failure modes**": they classify from detection patterns, one sentence per mode.
- **Real-time decoding.** "**In addition to** a high-fidelity processor, FTQC **also requires**...".

**Outlook (5 paragraphs):**
1. Restate the main result, with no new numbers.
2. "Our error-corrected processors **also** demonstrate other key advances".
3. "**Even so, many challenges remain**": the limits, with a concrete extrapolation.
4. "**However**, QEC also provides us exponential leverage": a positive counterweight.
5. "The purpose of QEC is to enable large scale quantum algorithms": the big-picture close.

> **Lesson:**
> - Limits get their own paragraph *and are followed by a counterweight paragraph*, so the paper
>   does not end on limits.
> - Interpretations are tagged with "We attribute X to Y" (8 times in this paper), which keeps
>   observation and interpretation visibly separate.

### 2.3 Google 2026 (Eickbusch+), *Resolving and suppressing temporally correlated noise* (paper 3): closest new work

**Abstract:**
- the gap in standard benchmarks ("standard logical memory experiments primarily probe spatial faults");
- "Here, we use ... to realize and scale" a new tool;
- result with number;
- "By extending ..., **we uncover**" a correlated error;
- "We fully capture this effect with a parameter-free model";
- fix with number;
- the floor that remains is "**limited by ionizing radiation error bursts**".

**Intro (4 framing paragraphs, then setup):**

| ¶ | Move |
|---|---|
| 1 | The standard benchmark (memory) and why it is not enough; "It is thus crucial to benchmark, model, and suppress all physical error mechanisms" |
| 2 | Spatial vs temporal sensitivity. "Importantly, uncovering any low-probability correlated errors now (an example being high energy events) will allow for hardware mitigation before scaling up" |
| 3 | The tool (stability experiment) and why it is the right lens |
| 4 | "In this work, we..." with every number, and the tool used "**as a metrology tool, uncovering low-probability temporally correlated errors**" |
| 5–9 | Setup inside the intro: how the tool works, how it was run, first data, the two features of the data, "two regimes" |

**Results:** "Behavior in the Pauli regime", then "Behavior and modeling in the correlated error regime", then "Mitigating ... via walking", then "Adaptive stopping with decoder confidence". Each title names a regime or an action.
- Results report events **flagged from syndrome bursts** and check them against raw data-qubit readout: "out of N=21 flagged events, a majority (52%) terminate with the flagged data qubit in |3⟩".
- The walking floor is traced to one burst: "limited by ionizing radiation bursts [McEwen 2022, 2024; Kurilovich 2026]".
- Their supplement uses a **causal syndrome-burst indicator** to gate adaptive stopping.

**Conclusion (4 paragraphs):**
- restate;
- the physics found;
- the trade-off of the fix;
- a field-level claim: "memory experiments alone are not sufficient...".

> **Why it matters for us:**
> - It is Google using syndromes as a *metrology tool* to find a correlated error mechanism and
>   to check flagged events against raw readout. That is the same move as our Sec. IV D.
> - It must be cited in Related Work and in the d=29 section. It frames our contribution as
>   general: localization and classification of *any* event, across public datasets.
> - It also confirms that the Willow floor is set by radiation bursts, which supports our
>   framing.

### 2.4 Harrington+ 2024, *Synchronous detection of cosmic rays* (paper 4): long-form, one rate

**Intro (5 paragraphs):**

| ¶ | Move |
|---|---|
| 1 | The environment: radiation is everywhere (cosmogenic, terrestrial), with fluxes |
| 2 | Mechanism in 3 sentences |
| 3 | What groups worldwide have shown, as a compact literature paragraph |
| 4 | **Explicit gap:** "While this body of work is consistent with..., **to our knowledge, it has not been shown explicitly that** environmental ionizing radiation ... is a source of chip-scale qubit errors. Moreover, the relative contribution ... is unknown." |
| 5 | "In this work, we explicitly identified and quantified..." with method and result numbers |

**Results:** the section titles form the argument:
- "Experimental setup";
- "Cosmic-ray coincidence identification" (is it real?);
- "The rate of qubit relaxation events from cosmic rays" (how often?);
- "Severity of spatiotemporal correlations from cosmic rays" (how bad?).

**Conclusion (5 paragraphs):**
- "We have shown that cosmic rays cause superconducting qubit errors";
- then four paragraphs on implications, one per mitigation route: shielding, radiation hardening, tertiary effects, **QEC tailored to detect and accommodate correlated errors**.

> **Lesson:**
> - The Results titles are the questions a skeptic asks, in order: *is it real → how often → how
>   bad*. Our hardware section can follow the same arc: *what is it → how often → where and what
>   mechanism*.
> - The explicit "to our knowledge, it has not been shown" sentence is a clean gap statement.

### 2.5 Li+ 2024, *Cosmic-ray-induced correlated errors* (paper 5): new modality, then classify by source

**Intro (3 paragraphs):**
1. QEC needs uncorrelated errors.
2. What is known (QP bursts from muons and γ).
3. "Here, we present..." with all key findings, including a *comparison with Google* ("QPs in our case decay two to three orders of magnitude faster compared to the case in Google's experiment ... We attribute this to...").

**Results:** a plain linear walk:
- device;
- the measurement primitive (charge-parity jump);
- the event signal;
- validating the detector by injection ("we use an injection qubit to produce nonequilibrium QPs");
- coincidence with muon detectors;
- separating sources (muon vs γ, with a Pb shield on/off);
- dynamics;
- mechanism.

**Discussion:**
- a two-sentence restatement;
- rates against QEC requirements;
- "has the potential for application in cosmic-ray and dark matter particle detection".

> **Lesson:**
> - Validation by **injection** sits in the main Results and comes *before* the hardware claim
>   that depends on it, exactly as our injection-validated classifier should.
> - Ending with "this detector could also serve X" widens the impact without new results.

### 2.6 McEwen+ 2024, *Resisting high-energy impact events through gap engineering* (paper 6)

**Intro (4 paragraphs):**
1. "Scalable ... computing is achievable ..., provided the hardware satisfies key underlying assumptions. One such assumption is the absence of any substantial source of correlated error."
2. Prior mitigation is insufficient: "none have yet demonstrated total suppression".
3. Background on the technique (gap engineering).
4. "Here, we investigate..." with the result.

**Results:**
- the physics of the technique (subsections);
- the device;
- a single-event close-up ("Fig. shows the time series data around a single impact event... we see that the event affects only the weakly gap engineered qubits");
- then the statistics;
- then a second probe (optical illumination).

**Conclusion (4 short paragraphs):**
- "We have demonstrated...";
- "this technique **also opens new avenues** for measurement";
- "**That said**, suppression of the QP population itself remains important" (the limits);
- a one-sentence forward close: "Future QEC experiments protected from the error floor due to impact events are now free to demonstrate...".

> **Lesson:**
> - One *exemplar event* is shown in detail before the statistics. Readers grasp one event, then
>   believe the ensemble.
> - The closing sentence returns to the field's goal.

### 2.7 AlphaQubit 2023, *Learning to decode the surface code* (paper 13): a method paper that leads with hardware

**Abstract:**
- "we present a [method]...";
- "**Our decoder outperforms ... on real-world data from Google's Sycamore**";
- "On distances up to 11, the decoder maintains its advantage on **simulated** data with realistic noise".

**Hardware comes first; simulation extends it.** The intro has background subsections:
- "Context and background";
- "QEC with machine learning", which is the related work, 2 paragraphs;
- then "In this work, we push the boundary of...".

The method section is 3 paragraphs in the main text; everything else is in Methods.

> **Lesson for a method paper like ours:** state the hardware result first in the abstract and
> the "In this work" paragraph, and present simulation as the evidence that the method is trustworthy
> and as its extension. Our abstract currently puts simulation accuracy before hardware.

---

## 3. Patterns across the 16 papers

### 3.1 Abstract: the sentence sequence nearly everyone uses
1. **Premise** (QEC works *if* errors are small and uncorrelated). Used in 1, 2, 5, 6, 7, 11, 12, 16.
2. **Violation or obstacle** (impacts, correlated events). Used in 1, 5, 6, 11, 12, 16.
3. **Gap** (cannot yet measure, resolve or quantify X). Used in 1, 3, 4, 10.
4. **"Here, we ..."** plus the approach in one clause. Used in all 16.
5. **Findings, one sentence each, with a number.** Used in 2, 3, 4, 5, 6, 11, 12, 13.
6. **Limit stated as a result** (2: "rare correlated events ... once every hour"; 3: "limited by ionizing radiation error bursts").
7. **One-line significance.** Used in all.

Median length is about 180–230 words. None use parentheticals like "(as the raw outcomes show)".
They nest at most one subordinate clause per finding.

### 3.2 Introduction: 3–5 paragraphs, fixed moves

| Move | Typical words | Papers |
|---|---|---|
| A. Promise and premise | "QEC ... provided/only if/assuming" | all |
| B. What breaks it | "However, ... violate", "One such assumption is..." | 1, 5, 6, 7, 12, 16 |
| C. What is known (compact literature) | "Several groups ... have studied" | 4, 5, 13 |
| D. **Gap, stated as one sentence** | "to our knowledge, it has not been shown", "lacking a measurement technique", "remains an open question" | 1, 4, 6, 10 |
| E. "In this work / Here, we..." **with headline numbers** | "In this work, we realize ..., reaching X" | all |
| F. (PR/long form only) Roadmap | "Section 1 reviews..." | 12, 16 |

- Nature-style papers merge C into A/B and have **no roadmap**.
- PR-style papers (4, 11, 12, 16) keep a short roadmap. Ours is fine for PR Applied but should be 2 lines.
- **Background lives inside the intro** in Google papers (7, 8): 3 paragraphs on surface code, measure qubits and decoders between the motivation and the device. Long-form papers (12, 13) give it a separate "Background" section with **≤3 short subsections**.

### 3.3 Results: how paragraphs are built
- **Section titles name what is measured or claimed** ("Logical error sensitivity", "The rate of ... from cosmic rays", "Severity of spatiotemporal correlations"). They are never method names.
- **Every section opens by linking to the one before:**
  - "Equipped with...";
  - "Despite...";
  - "Having established that on average the errors are mostly well-behaved, we now highlight a different kind of error correlation" (paper 8);
  - "We now turn to...";
  - "In addition to...".
- **One paragraph ≈ one figure panel.** The topic sentence says what the panel shows. Numbers follow. The last sentence interprets, usually tagged "We attribute this to...".
- **An exemplar event before the ensemble** (papers 1, 5, 6, 14).
- **Validation before the claim that depends on it** (injection in 5; a model-vs-data check in 2, 3, 7, 8).
- **Comparison with prior work at the point of the result**, not in Discussion (5: "two to three orders of magnitude faster compared to the case in Google's experiment").

### 3.4 Discussion or Outlook: 3–5 paragraphs, fixed order
1. **Restate** in one paragraph, without repeating abstract numbers ("We have shown that...").
2. **Implications and what else it enables** ("also opens new avenues", "Our results provide a natural explanation for...").
3. **Limits** ("Even so, many challenges remain", "That said, ...").
4. **Counterweight or forward path** ("However, ... also provides leverage", mitigation routes).
5. **Closing line returning to the field's goal** ("Future QEC experiments ... are now free to...", "The purpose of QEC is to enable large scale quantum algorithms").

**No paper ends on its limits, and none introduces a new quantitative result in the Discussion.**

### 3.5 Titles
- **Gerund plus finding** is the dominant form: *Resolving catastrophic error bursts...*, *Suppressing quantum errors by scaling...*, *Resisting high-energy impact events through gap engineering*, *Resolving and suppressing temporally correlated noise...*, *Learning to decode...*.
- **"Name: description"** for method or architecture papers: *Q3DE: A fault-tolerant ... architecture for multi-bit burst errors by cosmic rays*.
- Ours was *Quantum chip seismology: locating and classifying correlated errors from the syndromes of a running quantum processor* (the second form). It is now *Quantum chip seismology: syndromes of error correction locate and classify correlated errors in quantum processors*, a finding title in the first form that keeps the name.
- A gerund title is closer to the Google house style. The coauthor raised the same point, so it is the user's call.

### 3.6 Vocabulary the field uses (Google and McEwen line)

| Concept | Field term | Our draft |
|---|---|---|
| radiation event on chip | **high-energy impact event**, impact event, error burst | "impact" ×64 (good), "substrate event" ×2, "high-energy" ×0 |
| the parity comparison | **detector**, **detection event**, detection probability | "check" ×100, "detection event" ×20 |
| one QEC period | **cycle** (error-correction cycle); AlphaQubit: "round means the same as cycle" | "round" ×102, "cycle" ×24, mixed |
| ancilla | **measure qubit** | measure qubit ×27, ancilla ×1 (good) |
| failure mode language | "error floor", "failure mode", "correlated error bursts" | mostly aligned |

Recommendation:
- Use "high-energy impact event" once in the intro, then "impact".
- Keep "check" but define it once as a stabilizer measurement and its detector.
- Pick **one** of round or cycle. "Cycle" matches the Google data papers we analyze; if we keep "round", say once that a round is one error-correction cycle.

---

## 4. Our draft against these patterns, paragraph by paragraph

Points already in the coauthor's 2026-12-04 review are marked **[C]** and only cross-referenced.
I agree with all of them.

### Abstract (224 words: length fine)

| Sentence | Move | Verdict |
|---|---|---|
| "Rare correlated error events ... set the error floor ..., and diagnosing them has required dedicated sensors." | premise + violation + gap in one | Good, but it packs 3 moves. Split: premise/violation, then gap. |
| "We show that the syndromes ... form a sensor array ..., much as a seismometer network..." | "Here, we" | Good, and the analogy earns its place here. |
| "Treating event diagnosis as a statistical inverse problem, we locate events to about one qubit spacing, ... including events generated by phonon transport and ... frequency shifts" | method + **simulation** result | **Move after the hardware findings**, or cut to a clause (AlphaQubit pattern, §2.7). Readers of a hardware-data abstract want the hardware result first. |
| "Applied to public data ..., ... two hundred times rarer ... four outlier qubits" | findings | Good. Give "two hundred times" its bound ("at least 45×"), or keep it for the body. |
| "They also recover the rare correlated events, about one per hour, reported to limit a distance-29 repetition code." | finding linked to prior work | Good, the strongest hook. |
| "These events switch on abruptly, decay ..., spread ..., and, as the raw measurement outcomes show, appear as symmetric measurement errors...: the signature of an impact that shifts qubit frequencies..." | mechanism | **Too long** (4 findings plus an aside plus an interpretation in one sentence). Split into one sentence of observation and one of interpretation. Remove the parenthetical **[C]**. |
| "Error correction can double as continuous diagnostics of the chip it runs on." | significance | Good. |

### Introduction (5 paragraphs; the moves match the field)

| ¶ | Our move | Field move | Suggestion |
|---|---|---|---|
| 1 | Premise + what breaks it + "still set the error floor ... d=29" | A + B | Good. Use "high-energy impact events" here **[C]**. |
| 2 | Known approaches all need added hardware; syndromes are unused for single events | C + D | Good, and the gap sentence is clean. Add the Google stability paper (paper 3) and Q3DE (paper 12) here. Both use syndrome bursts, so the gap becomes "flag, but not locate or classify". That is more precise and harder to attack. |
| 3 | Seismology analogy + single-qubit fingerprints + "a tiled chip is a detector array" | (no direct analogue; closest is Wilen's "qubits as electrometers") | Keep the analogy. Move the fingerprint sentences to Background **[C]**. |
| 4 | "We build..., establish..., apply..." + simulation + three hardware findings + decoding | E | Lead with hardware findings, then simulation as support. Add **numbers** (the field puts headline numbers here: 1 spacing, ≥45×/~210×, 4 qubits, 6 events). Drop "(as the raw outcomes show)" **[C]**. |
| 5 | Roadmap | F (PR only) | Fine for PR Applied. Keep to 2 lines. |

### Background (Sec. II)
- Matches the long-form pattern (Q3DE, AlphaQubit: a separate Background section with short subsections).
- Folding Related Work into intro ¶2 **[C]** matches Google style. Keeping it as a short subsection matches AlphaQubit and Q3DE. Either is standard.
- **Must add** paper 3 (Google, Nov 2026) and Q3DE as the nearest syndrome-based work.

### Method (Sec. III)
- Eight subsections before any result is the main departure from every paper read.
- Even the method-first papers (AlphaQubit, Q3DE) keep 3–5 paragraphs of method in the main text and push the rest to Methods or appendices **[C]**.

### Results (Sec. IV): titles and opening sentences

| Section | Our opening | Field pattern | Suggestion |
|---|---|---|---|
| A Locating an event | "We first test the locator in circuit-level simulations..." | "We begin with..." | Good. |
| B Robustness | "Real events are not radial, depolarizing steps. We therefore test..." | "Despite / Equipped with" link | Good: a natural linking opener. |
| C Two generations | "On hardware the first question is what kind of event each burst ... is." | question-led (Harrington) | Good. Follow the Harrington arc: *what is it* (classification + injection validation) → *how often* (rates) → *how it changed* (2022 vs Willow). Show **one exemplar event per class** before Table/Fig (paper 6 pattern). |
| D d=29 events | "The d=29 code ... reaches a logical error floor that its authors attribute to rare correlated events..." | "Despite realizing below-threshold codes, orders of magnitude remain..." (paper 2) | Strong opener. Cite paper 3 here as independent support ("also limited by ionizing radiation bursts"). Use "We attribute..." for each interpretive step to keep observation and interpretation visibly apart. |
| E Event-aware decoding | "A located event tells the decoder which qubits were noisy and when." | "In addition to..." | Moving it before the hardware sections **[C]** gives the arc *simulation → hardware → strongest result*. |

Paragraph construction within Results:
- Ours already uses "one paragraph ≈ one figure panel" in IV A–B.
- In IV C–D several paragraphs carry 2–3 findings. Split them so each topic sentence is one claim, as Google does.

### Discussion (Sec. V)

| ¶ | Ours | Field order | Fix |
|---|---|---|---|
| 1 | Restates the three findings with numbers | 1. Restate | Cut to one sentence of restatement and no numbers **[C]**. |
| 2 | Cost (µs per round, minutes per event) + maps | 2. Implications | Move the cost numbers to Results **[C]**. Keep here only "cheap enough to run beside a decoder". |
| 3 | Limits | 3. Limits | Good, and honest. |
| — | (missing) | 4. Counterweight | Add 2–3 sentences: as codes grow, every patch adds stations; denser codes or surface codes on Willow-class chips would localize all events; the analysis needs no device access. |
| — | (missing) | 5. Closing line | Return to the seismology picture and the field's goal **[C]**. |

### Terminology fixes (from §3.6)
- "substrate event" → "impact event" (2 places);
- add "high-energy impact event" once;
- choose round or cycle;
- define "check" once.

---

## 5. One-page template distilled from the corpus

```
ABSTRACT  premise → violation → gap → "Here we" → hardware findings (1 sentence each, numbers)
          → method support (1 clause) → limit-as-finding (optional) → significance (1 line)

INTRO ¶1  promise + the assumption QEC needs + what breaks it (cite McEwen 2022, Google 2024)
      ¶2  what is known; how it is measured today; GAP in one sentence
      ¶3  the idea (seismology), in plain words, pointing to Fig. 1
      ¶4  "In this work..." headline numbers, hardware first
      ¶5  (PR only) 2-line roadmap

BACKGROUND  ≤3 short subsections; related work either here or in Intro ¶2

METHOD      3–5 paragraphs in main text; derivations to appendix

RESULTS     section title = what is shown; opener links to previous section;
            one paragraph per panel: claim → numbers → "We attribute..."
            exemplar event → ensemble; validation → claim; comparison to prior work in place

DISCUSSION  restate (1 ¶, no new numbers) → implications → limits ("That said...")
            → counterweight/forward path → one closing sentence on the field's goal
```
