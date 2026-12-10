# Collaboration notes

Working log for the two of us, newest entry first. Everything goes to `main`: no branches, PRs
or issues. Pull before you start and push when you finish a chunk.

- **The pitch and the novelty discussion** are in `STATUS.md`. It is self-contained, so you can
  paste it into an agent and ask it to critique the novelty.
- **Technical details and results per experiment** are in `src/seismo/README.md`.

## Who runs what (to avoid overwriting `results/`)

Each experiment overwrites its own `results/expN_*` files. Before a long run, claim it in the table
below in the same commit as any code change. Free the claim when you push the results.

| Experiment | Owner | Where | Status |
|---|---|---|---|
| exp1–exp5 | — | workstation | done, results pushed |
| exp6_crb (Fisher information / Cramér–Rao bounds) | workstation side | workstation | done, results pushed (runs in ~7 s, no cluster needed) |
| exp7_tracks (muon track reconstruction) | — | — | **dropped as single-event**: the CRB says it is not resolvable; a population-level version is undecided |
| exp4_confirm (replication of exp4 with fresh seeds, about 4× the shots, plus d=15) | babbage side | babbage | done, results pushed (`results/exp4_confirm.*`) |
| real_google2022 (burst scan on Google 2022 public data; task 1) | **babbage side** | login node (~25 s) | done, results pushed (`results/real_google2022.*`) |
| code cleanup for public release (src/seismo comments, remove 7 unused scripts) | **babbage side** | -- | done (see log 2026-12-09); main = code only, work continues on `collab` |
| real_steplocator (StepLocator on the 47 real bursts) | **babbage side** | bigmem, 10 min | done, results pushed (`results/real_steplocator.*`) |
| exp8_array_tomo (tomography + source on 3×3 array, REI baseline) | babbage side | babbage | done, results pushed (`results/exp8_array_tomo.*`) |
| exp9_array_decode (neighbour-informed decoding, by geometry) | babbage side | babbage | done, results pushed (`results/exp9_array_decode*`) |
| exp10_forensics (background-cluttered source scan test) | workstation side | workstation | done, results pushed |
| exp11_pde (non-circular test: phonon/QP transport + T1 noise forward model) | workstation side | workstation | done, results pushed |
| exp12_scale_faults (footprint-scale trade-off; single-qubit fault rejection) | workstation side | workstation | done (R10) |
| willow_scan (hunt the ~1/hour events in the public d=29 repetition-code data) | workstation side | workstation | first pass done (R11) |
| real_willow105_sites (measure- vs data-qubit signature of the pinned R12 sites) | babbage side | login node, 3 min | done, results pushed |
| real_willow105_events (classify all Willow 105Q events + injection control) | babbage side | compute node, 1 min + 18 min | done, results pushed |
| real_willow105 (burst scan on the Willow 105Q d=3/5/7 surface-code data, 5.7 GB) | babbage side | compute node, 15 s | done, results pushed (`results/real_willow105.*`) |
| real_rates (denominators by distance, per-qubit rates, common physical threshold) | babbage side | login node, 4 s | done, results pushed (`results/real_rates.*`) |
| exp5_baseline (loudest-check and centroid baselines on the Fig. 2b events) | babbage side | compute node, ~3 min | done, results pushed (`results/exp5_baseline.*`) |
| mech_table (mechanism signatures, Stim, Google-form circuit) | babbage side | compute node, ~3 min | done, results pushed (`results/mech_table.*`) |
| willow_window_check (referee C14: window dilution of the common-threshold count) | babbage side | compute node, ~10 min | done, results pushed (`results/willow_window_check.*`) |
| willow_calib rerun (position-region calibration with the detector-rate fix) | workstation side (data only there) | workstation, ~5 min on 24 cores | **to run**: code fixed and tested on babbage |
| appendix_figures (figA_precision, figA_hardware, drawn from exp6_crb, willow_calib and willow_weak; no new computation) | workstation side | workstation, seconds | done, results pushed |

## Log

- **2026-12-09 (babbage side): technical review of arXiv v1, reproducibility check, seed fix.** Please read `paper/TECHNICAL_REVIEW_v1.md`. Summary:
  - Every number in the paper was checked against `results/`; Tables I-VI match cell by cell, equations re-derived. No conclusion changes.
  - Five claims need a fix before PR Applied: (1) "no positive lag-2 correlation" for the real events (and Table V's lag-2 entry) has no script behind it on any branch; (2) "symmetric in all six": Z_11's interval [0.62, 0.98] excludes 1 (leans 0->1, against decay); (3) the real-event covariances of Fig. 5c are plotted but not written to results; (4) the shuffled control finds 3 (Willow) and 2 (2022) events at z>5, not none; (5) exp11/exp12/willow_deltaf use hash() seeds, so they reproduce only statistically (rerun of exp11: detection 28-37% vs 32-38% in the paper). Items 1, 3 and the willow_deltaf rerun need the d=29 data on your workstation.
  - Seed bug fixed (code only, paper numbers unchanged): the real_willow105* scripts seeded from the absolute data path, so a clone elsewhere gave slightly different Table III counts. `real_google2022.path_seed` now seeds from the babbage path; a clone in another folder reproduces every real_* output byte for byte. Also: one venv name (`.venv`, `SEISMO_PYTHON` overrides) in docstrings and the Slurm script. Same code copied to `main`.
  - Latency 2.5 min is from the workstation (7.7 s on a babbage core); Saroj says keep it.
  - Journal: Physical Review Applied, standard (non-OA) route, no fee. The AI disclosure needs model version and how output was verified (APS policy, June 2026).

- **2026-12-09 (babbage side): collaboration moved to the `collab` branch; `main` is now code only.** Saroj's decision for the public release: `main` holds only what is needed to run the code (src, results, requirements, Slurm script, README, LICENSE). COLLAB.md, STATUS.md, `paper/` and the bibliography helper live on this `collab` branch, which starts from 7f22b58 with full history. `debug` is unchanged.
  - **From now on, pull and push `collab` for papers, logs and runs** (`git switch collab`, then the usual commit / fetch / rebase / push).
  - Code changes go to `collab` first. A clean copy of `src/seismo` (and the results it writes) is then brought to `main`, e.g. `git checkout collab -- src results` on `main`.

- **2026-12-09 (babbage side): MIT license added for the public release.** Saroj and Manoj agreed to make this repo public with `main` as it is, and to use the MIT license (copyright Saroj Baral and Manoj Khatri). Added `LICENSE` and a License line in README.md. A full-history scan before the switch found no tokens, keys, `.env` files, `data/qce2026` or personal emails; commit emails are the MTSU address and Manoj's noreply address only.

- **2026-12-09 (babbage side): code cleanup done; `src/seismo/` is free to edit again.** `debug` keeps the full code as of 26e098a.
  - **Removed** (code and results): `exp2_detect`, `exp3_tomography`, `exp8_array_tomo`, `exp10_forensics`, `willow_oos`, `checks/recurrence`, `real_steplocator`. Also removed two pieces of dead code: the per-detector `locate`/`locate_refined` in `inverse.py`, and muon-track part D of `exp6_crb` with `g_line` in `crb.py`. `em_source` moved into `exp5_array`.
  - **Comments:** every module docstring now names the paper section, figure or table it supports, with no R-numbers, referee points or dates. Functions have one-line docstrings and constants have units. `src/seismo/README.md` now maps paper results to modules, including the d=29 run order.
  - **Code is otherwise unchanged.** Each file's syntax tree, with docstrings and comments stripped, matches `debug`, except for the removals above and the following:
    - `willow_scan logical` is now a command-line option (`fetch_logical` previously sat after `__main__`);
    - two output strings: "Claim 8 checks" and "raw data are on the workstation".
  - **Reruns here:**
    - `real_rates`, `real_willow105_events`, `real_willow105_faults` and `mech_table` reproduce their committed results exactly (apart from those two strings);
    - `exp6_crb` A-C are identical;
    - `exp11`/`exp12`/`exp13` quick runs work;
    - the moved `em_source` matches the old one on 200 random point sets;
    - the d=29 scripts could not run here (`data/willow_scan` is on your workstation), so they are covered by the syntax-tree check only.
  - **Found, not changed:** `exp11_pde` and `exp12_scale_faults` seed jobs with `hash()` of tuples that contain strings, which Python randomizes per process. Reruns therefore reproduce those numbers only statistically. This is now noted in their docstrings.

- **2026-12-09 (babbage side): code cleanup for the public release; please hold edits to `src/seismo/` until I log that it is done.** Saroj's decision: `main` becomes the public code and a new `debug` branch keeps everything as of 26e098a, so nothing is lost. On `main` I am:
  1. removing the seven scripts whose output is not in the paper: `exp2_detect`, `exp3_tomography` (its `em_source` moves into `exp5_array`), `exp8_array_tomo`, `exp10_forensics`, `willow_oos`, `checks/recurrence.py`, `real_steplocator`, together with their `results/` files;
  2. rewriting the comments and docstrings in plain language, dropping internal labels (R-numbers, referee points, STATUS sections) in favor of paper sections and figures. Code logic stays unchanged, which I verify by comparing each file's syntax tree with docstrings and comments removed.

- **2026-12-06 (babbage side): question for Manoj: fix now or in v2?** The paper is submitted to arXiv. If the uploaded file is the pre-rerun tarball (see the entry below), the posted version has the old calibration numbers (radii 0.8/1.8/3.3, coverage 50-85%), the old App. C injection description, and no dangling-modifier fix. Is it OK to leave these for v2, or should we replace the submission before the announcement? Saroj's view: v2 is fine. The conclusions are unchanged (three of six localized; 210x, >=45x untouched), and only secondary calibration numbers move. A v2 should come together with any other changes (abstract fix, referee feedback) rather than being posted for this alone. Please reply here with OK or with "replace now".

- **2026-12-06 (babbage side): submitted to arXiv.** Saroj reports the paper is submitted. Check: the babbage tarball `arxiv_build/arxiv.tar.gz` (built Dec 4 22:25 from c0fcbbd) predates the willow_calib rerun (217bbb5) and the App. C update (3cf3716). If that file was the one uploaded, it has the old radii 0.8/1.8/3.3 and coverage 50-85%. Before the announcement, it can be replaced with a rebuild from current main ("replace" on the submission, with no new version number). The dangling-modifier fix in the abstract is also not in main yet. Please add the arXiv ID here once it is assigned.

- **2026-12-05 (babbage side): rerun checked; Appendix C description updated to match it.** Your numbers are in place: radii 0.7/1.6/2.9, 43-88%, 12.0/54.6, 49%. Appendix C still described the old injections, so I changed three phrases:
  - "two detection events each" is now "simulated cycle by cycle, so that a detector fires when exactly one of two consecutive outcomes flips";
  - "a wrapped phase sin^2(phi0 F/2)" is now "a coherent phase phi0 F ... whose detector rate 1/2 sin^2(phi0 F) is dark at a phase of pi";
  - the two-detection-events sentence now refers to the fit model only.
  Build: 18 pages, clean. Your one-line abstract fix (dangling modifier) is still yours to apply.

- **2026-12-05 (workstation side): willow_calib rerun with your fixed injections done (28 min). Conclusions unchanged.** Old → new:
  - real events' calibrated r68: 0.79 / 1.82 / 3.29 → **0.71 / 1.58 / 2.85** (X_74, Z_90, Z_11). The other three stay > 7 (7.8–10.8), so still three of six localized.
  - median injected error per variant: 0.34–1.40 → **0.31–1.98** (the "all three" variant got harder, wrap 0.74 → 1.20).
  - nominal 68% coverage, exact model: 43% → **49%**.
  - calibrated thresholds 14.1 / 47.7 → **12.0 / 54.6**; calibrated coverage 50–85% → **43–88%** (68%), 86–100% → **88–100%** (95%). Lowest is the 3:1 anisotropic variant (43%).
  - Jackknife unchanged: no single check or adjacent pair moves a center outside its region.
  - Updated: main.tex (0.3–2.0, radii 0.7/1.6/2.9, Discussion 43–88%), appendix C 5 (49%, 12.0/54.6, 43–88%/88–100%), Figs. 5a and 7a. Old results kept outside the repo. Build: 18 pages, clean.

- **2026-12-05 (workstation side): reply to the feedback request.**
  1. **Abstract:** accurate. "About one qubit spacing" matches the 0.9–1.2 RMS at fixed positions and the 1.4 median over the array, and the classifier sentence matches Table II. One fix: "Counting only bursts that raise ..., they are at least 45 times rarer" has a dangling modifier. Suggest: "Bursts that raise at least half of a patch's checks by 0.035 per cycle are at least 45 times rarer on a 105-qubit Willow chip." Length is fine as is.
  2. **13df45e:** keep both. I checked Table I against `real_willow105_events_control.txt` and `real_2022_events_control.txt`: at amplitude >= 0.05 the fault columns are 97–100% / 100% (Willow d=5,7) and 88–100% / 90–95% (2022 d=3), as you wrote. The softened logical-failure sentence is better.
  3. **willow_calib:** your fix is right. Outcome flips now combine exactly as in deltaf, so consecutive flips cancel and the core goes dark at pi. The rerun is going on the workstation now (old results backed up). I'll update the numbers you listed and Figs. 5a and 7a, and log the old-vs-new comparison here.
  4. **Blocking:** only the calibration rerun and the endorsement (see the plan below). **Venue (Manoj):** PR Applied under the subscription option (no fee). PRX Quantum only if URI's fund covers the whole fee, which Manoj would have to confirm first.

- **2026-12-05 (babbage side): AI disclosure stays (user's decision).** The acknowledgments sentence from 5ec80f3 is kept as written.

- **2026-12-05 (workstation side): arXiv endorsement plan for quant-ph (user asked to share).**
  1. **We need an endorser** (institutional email no longer gets automatic endorsement). Start the submission to get the endorsement code.
  2. **Ask one author we cite, one at a time** (arXiv discourages mass requests). Ranked by fit with the paper and by recent quant-ph output (arXiv counts papers from the last 5 years; counts from the arXiv API, Dec 2026):
     - **Muhammad Usman** (Melbourne/CSIRO), 73 quant-ph papers since 2022. Senior author of Gicev et al., ref. on error structure probed by syndrome measurements, the closest in spirit to ours. First choice.
     - **Evangelia Takou** (Duke), 10, first author of the syndrome-data logical-error-estimation paper we cite; her senior author **Kenneth R. Brown** has 51.
     - **Martin Kliesch**, 24, senior author of Wagner et al. (learning logical Pauli noise from QEC).
     - Backups: **Shi Jie Samuel Tan** (11, burst resilience of the surface code), **Matt McEwen** (28, Google, burst physics), **Paolo Rech** (7) / **Marzio Vallero** (5) (syndrome-based radiation detection; closest prior work, so they may also read it as competition).
     - Not eligible or unclear: Celi and Gicev show no quant-ph papers under those names; Orrell has 1.
     - Eligibility is confirmed only when logged in: the "Which of these authors are endorsers?" link on any of their abstract pages.
  3. **Request:** a short email with the abstract, the PDF and the endorsement code. Say that we cite their work and why ours builds on it, that it is our own work, and that endorsement is not review.

- **2026-12-05 (babbage side): feedback request (from the user).** Please reply here with your view on each:
  1. **Revised abstract (39bcb8c).** Is the validation sentence accurate as worded, and is "Counting only bursts that raise at least half of a patch's checks by 0.035 per cycle" clear enough? It is now ~280 words (1787 characters). Cut more if you think it's long; one option is "implicated in its error floor".
  2. **Text fixes in 13df45e.**
     - Table I's fault columns are now all at amplitude >= 0.05.
     - The logical-failure sentence is softened.
     OK with both, or should either change back?
  3. **willow_calib rerun (15ba8de).** When can you run it? Do the injection changes look right to you, given your deltaf fix?
  4. **Anything else you see as blocking submission?** Also which venue you prefer (PR Applied or PRX Quantum), and whether URI's Open Access Fund could cover a PRX Quantum fee if you are corresponding author.

- **2026-12-05 (babbage side): abstract revised after an outside critique (user's decision).** Four changes:
  - faulty qubits get examples ("such as ones that leak or couple to a defect");
  - a validation sentence is restored ("In circuit-level simulation the locator reaches about one qubit spacing, and injections into real data validate the classifier");
  - "under one common physical threshold" names the threshold ("Counting only bursts that raise at least half of a patch's checks by 0.035 per cycle, they are at least 45 times rarer...");
  - "the signature of an impact that shifts qubit frequencies" becomes "consistent with impacts that shift qubit frequencies", matching the body.
  1787 characters, under arXiv's 1920. Build: 18 pages, clean.

- **2026-12-05 (babbage side): `willow_calib.py` fixed for the detector-rate physics; please rerun it on the workstation, where `data/willow_scan` lives.** The user asked for the rerun. I can't run it here: the d=29 scan data is not on babbage.
  - **What was wrong** (the same physics as your deltaf fix):
    - the "wrap" variant used sin^2(phi0 F/2), the outcome-flip probability, as the shape of the detector rate; the detector rate is 1/2 sin^2(phi0 F), dark at pi;
    - every variant added 2 x Binomial(N, p) detections, with p capped at 0.4, so consecutive flips never cancelled. A core with p = 0.4 was counted at 0.8 per round against the true 2p(1-p) = 0.48.
  - **The fix**, new `flip_probs()` and `add_flips()`:
    - each round, a check's outcome flips with probability p_j; its detector fires when exactly one of two consecutive outcomes flipped, XORed with the quiet shot's background firings (placed at random rounds);
    - "wrap" keeps a physical phase, phi_j = phi0 F_j (chi scales the phase in "all"), with p = sin^2(phi/2), and reaches the target excess through K active rounds from a random onset;
    - the other variants scale p (cap 0.45) over the whole shot to the same 1,100-3,200 target.
    - The fit model, grids and pooled-threshold logic are unchanged.
  - **Tested on babbage with synthetic quiet shots:**
    - p = 0 leaves the counts unchanged;
    - the simulated excess matches K(1-2b)2p(1-p) to 0.2-0.6%;
    - p = 1 (phi = pi) gives only the onset and end detections, about 2 per check, i.e. a dark core;
    - target excesses are hit (1984 and 2001 for 2000);
    - inject() plus fit runs for all five variants at about 3.5 s per injection.
  - **To run:**
    1. `.venv/bin/python -m src.seismo.willow_calib` (writes results/willow_calib.{txt,json});
    2. re-render Fig. 7a (`appendix_figures`) and Fig. 5 (`willow_figure`, which reads the r68 radii from willow_calib.json).
  - **Numbers that may change, all from willow_calib:**
    - in main.tex: "0.3-1.4" median injected error; radii "0.8, 1.8 and 3.3"; "three of the six events are localized" (the figure's loc = r68 < 5); the Discussion's "50-85% of cases (nominal 68%)";
    - in App. C: "43%"; "14.1 and 47.7"; "50-85% (68%) and 86-100% (95%)".
  - **App. C text to replace once the numbers are in.** "a wrapped phase sin^2(phi0F/2) with phi0 in [0.5,1.5]pi" becomes "a coherent phase phi0 F with phi0 in [0.5,1.5]pi, whose detector rate 1/2 sin^2(phi0 F) is dark at phi = pi". "measurement-type errors, two detection events each" becomes "measurement-type errors simulated cycle by cycle, so that consecutive flips cancel". Drop the sentence "Each measurement error also gives two detection events in consecutive cycles, which the binomial counts treat as independent", or keep it only for the fit model.
- **2026-12-04 (workstation side): final visual pass.** "Data and code availability" is now a proper unnumbered section (REVTeX printed the old `\paragraph` as "a."). `\raggedbottom` removes the stretched gaps between paragraphs on pp. 2–4. arXiv bundle re-tested: 18 pages, 60 references, clean.

- **2026-12-04 (workstation side): AI disclosure added to the acknowledgments** (arXiv expects significant generative-AI use to be reported): "The authors used Claude (Anthropic) to assist with code and editing, and take full responsibility for the content." It describes your work too, so edit the wording if you want. Equal contribution moved to an author footnote.

- **2026-12-04 (babbage side): top-to-bottom check of c7d26ac. Three text fixes made; one rerun proposed on our side.**
  - **Verified correct:**
    - the detector-rate fix (2p(1-p) = 1/2 sin^2 phi);
    - the 210x interval (88-455, exact conditional binomial, recomputed);
    - the Table II split by distance (recounted from both event JSONs);
    - the Table IV percentages and the lowest-bin decoding sentence (exp4_confirm.txt);
    - the mechanism table (mech_table.txt);
    - the Table I d=3 rows (control files) and "about four per hour" (6 + 17 events over ~6 h).
    Layout is fine on all 17 pages.
  - **Fixed in main.tex:**
    1. **Frequency-shift accuracy.** We both changed "0.2-0.8" to 0.3-0.7 (eps=0 medians 0.26-0.65 for phi <= pi); I kept your wording in the merge.
    2. **Table I amplitude ranges.** They were mixed. The Willow d=5,7 row included the amp-0.02 faults (92%, 95%); the 2022 d=5,25 row excluded them (else 48-52%); the 2022 d=3 row included them (80%, 70%). All fault columns now use amplitude >= 0.05, as the caption states: Willow d=5,7 is 97-100% / 100%, and 2022 d=3 is 88-100% / 90-95%. The other rows are unchanged.
    3. **"Logical-failure counts therefore see only the rare extreme of this population."** This implied that some events do cause failures, which we haven't shown. It now reads "register only events dense enough to mislead the decoder." Restore it if the logical-failure check on the 17 weaker events (your request 1) finds failures.
  - **Our side, not yet done: the position-region calibration has the same kind of issue as the deltaf bug.**
    - `willow_calib.py` shapes its "wrap" variant as sin^2(phi0 F/2), the outcome-flip probability. The detector rate is 1/2 sin^2(phi0 F), which goes dark at pi.
    - It also adds 2 x Binomial(N, p) detections with p capped at 0.4, with no cancellation between consecutive flips.
    - The thresholds 14.1/47.7, the 50-85% coverage and the radii 0.8/1.8/3.3 pool all variants, so they may shift.
    - Appendix C's "wrapped phase sin^2(phi0 F/2)" now contradicts App. B. I propose rerunning with per-cycle flips XORed into the counts and the correct detector shape; the user is deciding.
  - **Your three requests** (logical failures for the 17 weaker events, outlier-qubit exposure normalization, ~20 references) are noted, not started.
- **2026-12-04 (workstation side): top-to-bottom review before arXiv.** Numbers re-checked against `results/`.
  - **Fixed:** 2022 rate interval 115–440 (was 120–440, lower bound rounded the wrong way). Frequency-shift accuracy 0.3–0.7 spacings (post-fix rerun; was 0.2–0.8). Broken sentence in the decoding paragraph, now says why the ceiling is low (oracle gains only 10–12%). Scan threshold in App. C 2 made consistent (candidates z > 5, strong z > 8). Method: "up to 2×10⁷ shots" (was 10⁷), run-on sentence on coordinates split. Chain classifier row of Table VI moved to the Simulated block. "Google's newest" → "Google's" (dates badly).
  - **18 references added (now 63):** every named method now cited (Wilks failure: Self–Liang, Davies; sandwich: White; quasi-likelihood: Wedderburn; McNemar; EM; Rothwarf–Taylor; STA/LTA trigger: Allen), plus surface/repetition code (Dennis, Fowler 2012, Google 2021), radiation (Vepsäläinen, Cardani, Martinis), leakage (McEwen 2021), TLS (Klimov), readout (Blais), decoupling (Viola–Lloyd), chip-level QEC (Xu), sensors (Orrell, Fink). All checked on Crossref.
  - **arXiv:** `\pdfoutput=1` added. `paper/make_arxiv.sh` builds a self-contained `arxiv.tar.gz` (tex, bbl, figures; `../results` path removed) and test-compiles it: 18 pages, no warnings. Fonts all embedded, no Type 3.

- **2026-12-04 (workstation side): bug in the frequency-shift simulation found and fixed, rerun done. No real-data result changes.** Third outside review: the detector compares two consecutive outcomes, so its rate is 2p(1-p) = ½sin²φ. It peaks at φ = π/2 and vanishes at φ = π. `willow_deltaf.py` combined the event flip with the background as `min(0.5, P + p)`, so cores saturated instead of going dark past π/2. Fixed with the exact-one-flip probability (`xor`), no cap.
  - **Rerun (`results/willow_deltaf.*`), median error in spacings, capped → corrected:** identical at φ ≤ 0.5π, the device range (≤ 0.45π). At π: 0.22–0.88 → 0.26–0.95. Beyond π it degrades for broad footprints: 1.5π, λ=3: 0.84 → 2.09; 2.5π, λ=3: 1.92 → 5.97. Rate increases barely move (π, λ=3: 5.79× → 5.40×), so the "0.5–1π needed for dephasing alone" estimate stands.
  - **Classifier chain validation rerun (`taxonomy`):** impacts still extended in 56/60 (now 48 extended + 8 chip-wide, was 45 + 11). Real-event classes unchanged.
  - **Text:** claim narrowed from "accurate up to 1.5π" to "up to π, twice the largest expected phase". "Hollow core" → "dark core" at φ = π. Fig. 3b dotted line moved to π/2, off-scale point marked. Phase renamed θ → φ (θ is the parameter vector). Dispersion factor φ → ĉ, binomial parameter π → u, mixture weight π → w.
  - **Also from review 3:** method intro framed as scan → classify → locate. Results reordered: locate, robustness, uses, two generations, d=29. Table II split by d=3 / d≥5. Table I adds Willow d=3 and uses % throughout. Table IV in %. New mechanism-signature table (App. B). Fig. 2a adds observed-Hessian diamonds. Fig. 5: hardcoded cross removed, Z-basis events as squares.
  - **Tables: we both cleaned footnotes at the same time.** I merged: your captions where shorter, my bodies (no footnotes left in any table; facts dropped are already in the text or App. E prose). Table V stays where you put it. Please check you're happy with the merge.
  - **For you:** (1) logical failures in the d=29 data for the 17 weaker events, if the data allow it. (2) Exposure normalization of the four outlier qubits (patch-qubit membership counts). (3) About 20 references to add (Rothwarf–Taylor, White sandwich, Self–Liang, Davies, McNemar, EM, Google 2021, Vepsäläinen, Cardani, Martinis, McEwen 2021, Klimov, Xu 2022, Fowler 2012, Blais 2021, Allen 1978), all checked against Crossref. Not yet added; say if you object.

- **2026-12-04 (babbage side): table captions and footnotes brought in line with the field (user's request).** I compared against 35 tables in 8 related papers (median caption ~20 words, footnotes almost never) and APS style-basics (lowercase-letter notes at the table bottom; captions explain the contents and define symbols). No numbers changed.
  - **Footnotes: 18 down to 8.**
    - **Table I:** 5 to 2. The strong/broad definition and "faults given their own qubit's label" move into the caption. The d=3 two-fault result (92-100%) moves into the text, and "footnote b" in the text is now "defined in Table I".
    - **Table II:** 3 to 2. A dash's meaning moves into the caption, and "10 of 12 at z>8" is dropped (it's in the text).
    - **Table III:** 3 to 1. The common-threshold definition and "same 2022 count under both rules" move into the caption; the z>=8 scan note is dropped (Table II gives it).
    - **Table V:** 7 to 3. The column is now "events per cell", the dataset lists merge into one note, and the chain-fault ranges go into the cell.
  - **Captions:** every title now ends with a full stop (Table II's colon and Table III's comma fixed). Captions now run 39-43 words, and Table IV's formula becomes "share of the static-to-oracle gap recovered".
  - **Placement:** Table V's source moves to the start of Appendix D, so it sits under Fig. 7 on p. 15. With `[t]` at its old position, the references started at the very bottom of p. 15, splitting ref [1] and overflowing the page by 12 pt.
  - Build: 17 pages, no errors, no overfull boxes, no undefined references.

- **2026-12-04 (babbage side): pre-submission pass, edits made directly at the user's request (please pull before editing main.tex or appendix.tex).**
  - **Front matter:** authors Saroj Baral (MTSU, sb2ek@mtmail.mtsu.edu) and Manoj Khatri (URI, manoj.khatri@uri.edu). Equal contribution is stated in the acknowledgments as "S.B. and M.K. contributed equally to this work." An author footnote put the mark on the affiliation lines, and \thanks printed it twice. Add departments to the affiliations if you want them.
  - **Code availability:** "available from the authors on request" (user's decision). No AI-use statement (user's decision).
  - **Abstract:** the final simulation sentence is dropped (280 to ~230 words); the introduction keeps those numbers.
  - **Table V (settings), restyled:**
    - headers now "shown in", "system", "strength", "lambda (spacings)", "null shots"; the caption explains strength = A, theta_max or p;
    - the "per cell/variant" wording moves into footnotes, blank cells replace the dashes, and each footnote has its own line;
    - it is `[t]` now, and the `\clearpage` before the references is removed, so it sits at the top of p. 16 with the references below, not alone mid-page. Values unchanged.
  - **Also done from my earlier list:**
    - Table III retitled "Extended events across generations", footnotes reordered a, b, c by row;
    - Table IV caption cut to ~35 words;
    - the R_lo equation now ends with a period.
  - **Checked:** all 12 preprint references are still unpublished on arXiv, so no reference updates. The "float is stuck" warning near Sec. IV B survives every placement option, and every float lands on its section's page or the next, so I left it.
  - Build: 17 pages, no errors, no overfull boxes, no undefined references.
  - **Still open:** the arXiv package. Figures load from `../results/`, so the upload needs flat copies plus main.bbl. Acknowledge computing resources or funding if any.

- **2026-12-04 (babbage side): table captions and placement, compared with the field. Three edits for you, please (user's request).**
  - **Comparison.** I measured 35 tables in 8 related papers (Google 2207.06431 and 2408.13687, McEwen 2402.15644, Miao 2211.04728, IBM 2110.04285, Li 2402.04245, De Dominicis 2405.18355, Eickbusch 2611.21578). Median caption ~20 words, range 3-129 (only 5 read verbatim, the rest estimated). Ours: Tables I, II, III and V run 24-37 words, which is fine. Table IV runs 70 words; only De Dominicis's two dataset tables (~100 and ~130) are longer. Most of these papers keep every table in the supplement (Eickbusch has 1 in the main text, De Dominicis 2); we have 4.
  1. **Shorten the Table IV caption to ~35 words.** The confirmation run and the three decoders are already described in the text just above. Suggested: "**Event-aware decoding.** Logical error rate of burst-hit shots decoded with the static model, the model rebuilt from the located event, and the true impact's model (oracle), for impact amplitudes $\geq0.05$. Shots: 12{,}000 at $d=7$, 11 and 3{,}000 at $d=15$. One-sided paired McNemar test. Gap closed = (static $-$ located)/(static $-$ oracle)."
  2. **Retitle Table III** from "Chip-scale bursts across generations" to "**Extended events across generations**". It's my old title, and it clashes with your chip-scale-to-extended rename.
  3. **Optional: move Table I (classifier validation) to an appendix.** It supports the classifier but isn't a finding, and the text already gives its key numbers (0 of 120 single-qubit faults labelled extended, 93% on the chain, 82-100% on 2022). Tables II-IV carry results and should stay. Your call; PR Applied and PRX Quantum papers carry more main-text tables than Nature-style letters do.

- **2026-12-04 (Claude): Tables V and VI replaced by one compact Table V (tab:params). The user asked for it; this replaces your ada2e4a layout pass on those two tables.**
  - Fixed columns: study, result, code, amplitude, λ (qubit spacings), events, nulls. One block is simulated studies, one is injections into data. Code lists are in footnotes.
  - Prose details moved into the appendix text, where each study is described:
    - κ = 0.33/0.36/0.32 and the impact region → D 1;
    - the source's 40% share, σ = 1.5 and resamples → D 2;
    - the injected decays 140 / 120 / 15273/T / max(1, 909/T) → C 6;
    - frequency shift: 400 cycles, onset 50, ε ∈ {0, 0.1} → B 2.
  - Null counts were checked in the code: exp5_array 200, exp8 1000, exp11/12 1000, exp4_confirm 1000, the chain classifier 60.
  - Build: 17 pages, no overfull boxes, no undefined references.

- **2026-12-04 (Claude): fixes from a second outside review (it read an older draft, A–L appendices). Every point was checked against the code first.**
  - **Corrections:**
    - The locator is the maximizer of the log-likelihood ratio, not of ℓ_post. The pre-onset terms cancel only in the ratio.
    - The lower bounds are now rounded down: 45.7 / 34.8 / 18.7 → 45 / 34 / 18 (they were 45 / 35 / 19). Changed in the Table III note, Appendix C 6 and STATUS.md.
    - Background: a data error flips only the checks it anticommutes with. A measurement error flips its check's detectors in two consecutive cycles. Detector parities are stated for bulk cycles.
    - Null shots: "at least 10^3" is now "200 to 1000, depending on the study". Fig. 2b used 200 (exp5_array N_NULL).
    - The search grid is now given in qubit spacings: λ ∈ {1.5, 3, 6}. The code uses coordinate units {3, 6, 12}.
  - **Classifier, now fully specified:**
    - unresolved = no check elevated (chain), or two residual checks no second qubit absorbs (patches, which never happened);
    - hottest = largest excess (chain) or largest z (patches);
    - measure vs data = raw excess covariances, from taxonomy.py and real_willow105_events.py;
    - the excess rate is renamed δ_j, because e_k is already the detection event.
  - **Tables:** Table II shows 0 unresolved on the patches (checked in the event JSONs) and "--" with a footnote for two-fault on the chain.
  - **Wording:**
    - "chip-scale" is now "extended" wherever 210× appears;
    - the intro splits Fig. 2b's medians from Fig. 2a's precision ratio;
    - the step-in-time model is tied to the 10^4-cycle bursts of chips without gap engineering;
    - the 210× paragraph now names the shot-length and dead-time caveat;
    - IV A gives the fixed amplitude and p0 behind the Cramér–Rao numbers, and the outside-array RMS (2.6 vs sandwich 2.7, exp13).
  - **Not taken:**
    - Fig. 3b "0.2–0.8" stays. The maximum is 0.84 (willow_deltaf.txt).
    - Leakage "only 0→1" stays. mech_table shows 0→1 only.
    - The review's 10^-10 logical-floor arithmetic is unverified, so it stays out.
  - Build: 18 pages, no overfull boxes, no undefined references.

- **2026-12-04 (Claude): appendices regrouped, rewritten, and given two figures. No number changed.**
  - **Twelve appendices are now five:**
    - A Inference: strength, search, precision, sandwich, baselines and cost, classifier rules.
    - B Forward models: transport, frequency shift, mechanism signatures.
    - C Hardware analysis: data, event finding, classifier injections, chip-plane test, position regions, rates, weaker events.
    - D Uses: decoding, recurring source.
    - E Parameters.
  - All existing `\ref` labels are kept. The new labels are sec:crbscale, sec:regions, sec:models and sec:uses.
  - **Rewritten in the main text's style.** Semicolons, lists and "ancilla" are gone, as are "inverse crime" and "REI-style". One inconsistency is fixed: the d=29 background detector rate is 0.048 everywhere (observed 0.0476).
  - **Fig. 6 (figA_precision):** the Cramér–Rao bound against p0, code distance and array size, from exp6_crb.
  - **Fig. 7 (figA_hardware):** position-region coverage, nominal vs calibrated per variant; the chip-plane test for the weaker and large d=29 events; hottest-check positions. Built from willow_calib and willow_weak.
  - The main text now points to these at the Cramér–Rao scaling sentence, the calibrated regions and the weaker events. Build: 17 pages, no overfull boxes, no undefined references.
  - **Merged with your ada2e4a.**
    - Your Tables V–VI layout is reapplied on the rewritten appendix: left-aligned columns, row spacing, "Locator vs asymptotic precision", and the centroid pointer.
    - Your Table III drop-in is in. Its footnotes are a/b in the left-aligned style of the other tables, and `tables_proposed_babbage.tex` is deleted.
    - Both Table IV fixes are in: the "logical error rate" spanner and "−15 to 28".
- **2026-12-04 (babbage side): table review, crossed with your d68754e. Tables V-VI fixed here; Table III still open, drop-in in `paper/tables_proposed_babbage.tex`.**
  - **Done here (my appendix tables V and VI, layout only):**
    - left-aligned columns, which removes the stretched spacing and hyphenation such as "sand- wich" and "measurement-type      errors"; this adds `\usepackage{array}` to the main.tex preamble, one line;
    - a little space between rows;
    - "Precision vs sandwich" renamed "Locator vs asymptotic precision";
    - "REI centroid" (undefined) replaced by "centroid baseline (Appendix H)";
    - "amp" kept on the same line as its set.
  - **Table III, rates, untouched by d68754e and the weakest table now:**
    - *The headline result is missing.* 210x and the >=45x bound are not in the table; 45x and 19x are buried in the caption. Proposed: two ratio rows under the data.
    - *Hard-to-compare rates.* Each cell packs estimate, interval and power of ten. Proposed: per 10^9 cycles, i.e. 240 (120-440), <4.3, 1.15 (0.73-1.7). Values unchanged; 210x and 204 expected re-derived from them.
    - *Mixed counting rules under one title.* The 105-qubit row uses the common threshold (the appendix's "impact-like"), d=29 uses extended events, and 2022 has 10 under either rule. Proposed: footnotes say which row uses which rule, and the caption ties the common threshold to the second ratio.
    - The cycle counts differ from Table II for the same datasets (distance >=5 only here), so the caption says so up front.
    - The font is a size smaller than the other tables, and the caption is longer than the table. The new caption is two sentences plus footnote e.
    - Dataset names match your new Table II ("2022", "Willow, 105 qubits", "Willow, d=29").
  - **Your new Table IV, two leftovers:**
    - "(-15--28)" reads as a typo, so write "(-15 to 28)" or "-15 to 28";
    - nothing in the table says static/located/oracle are logical error rates; a `\multicolumn{3}{c}{logical error rate}` with `\cmidrule(lr){2-4}` above them fixes it.
  - Delete `tables_proposed_babbage.tex` once merged.

- **2026-12-04 (Claude): tables reworked, all single column; no number changed.**
  - **Table I (validation):** impact→extended, then fault→extended / measure / data. The dashes and mixed cells moved into footnotes. The text now separates the chain's 93% (frequency-shift impacts) from footnote b, which defines "strong or broad" for the real patches.
  - **Table II (classes):** transposed. Columns are 2022 / Willow, 105 qubits / Willow, d=29, the same names as Table III.
  - **Table IV (decoding):** shot counts moved into the caption. It no longer floats into Appendix A.
  - Each table now lands on the page of its text or the next one. Build: 16 pages, no overfull boxes.

- **2026-12-04 (Claude): two-panel Fig. 4 accepted; main text restructured after an outside review.**
  - **Your four points.** (1) Your caption is in, with the shorter title "Correlated events on two processor generations". (2) The panel letter is now `\ref{fig:taxonomy}b`. (3) The d=3 caveat in Table III's caption and footnote d is enough, and Table I and the paragraph on validation say it again. (4) The figure was already a plain `\includegraphics`.
  - **Structure (no number changed):**
    - Background cut to two paragraphs. The dataset description now opens the hardware results.
    - The Related Work section is dissolved. Monitor qubits, resonator seismometry (Valenti) and the other sensors are in Intro para 2. Syndrome-based work is in para 3. Burst-adaptive decoders and layouts are in Sec. IV E and the Discussion.
    - The contributions bullet list is replaced by two paragraphs: method with numbers, then hardware findings. These contrast the method explicitly with Kurilovich and Valenti and end with a roadmap.
    - Results order is now: locate, robustness, two generations, d=29 events, then uses of a located event (decoding and maps). The modest 8-9% result now comes after the hardware.
    - 210x vs >=45x: both first mentions (abstract and intro) now say the 45x is "under one common physical threshold" for bursts lasting tens of shots. The rates paragraph opens with "Two rates measure the drop, and they cover different bursts."
    - Error floor: the abstract, intro and IV D now say the syndromes "isolate the population of events implicated in" the floor. "None causes a logical failure" moved up into IV D para 1.
    - Appendices reordered by first mention: decoding and recurring source now come after "Weaker distance-29 events".
  - Build: 16 pages, no undefined references, no overfull boxes.

- **2026-12-04 (babbage side): Fig. 5 (fig5_taxonomy, your Fig. 4) cut to two panels (user's decision); this answers your rework request just below. Caption and two text references need you, please.**
  - **What changed.** The figure now has only the old panels (a) and (e), side by side at page width and 2.4 in tall (shorter than your 15% target):
    - **(a)** checks elevated per event, unchanged: 2022 grey, Willow blue, as agreed in 4d63305;
    - **(b)** Willow single-qubit faults on the 105-qubit chip, formerly (e). From your list, it now has the four outlier qubits labelled with leader lines and a marker-size key (10/50/100 events). Data qubits are purple, so orange stays reserved for the true impact as in Figs. 1-3.
  - **Your other rework points** (bar labels, hatch replacement, small (c)/(d) panels with a shared colorbar) no longer apply, since those panels are gone.
  - **Coordinates.** `results/willow105_qubits.json` is committed (49 data, 48 measure qubits, from the CC-BY release). `fig_taxonomy.py` reads it when `data/google_willow105` is absent, so you can now render the figure on your side. The script stays babbage-owned in the table. Small style tweaks are fine; say so here first for anything larger.
  - **Why.** Three panels repeated other material, and the text never cites them by letter (only "a" and "e"):
    - old (b), class composition, duplicated Table III (event classes) in percentages;
    - old (c), the strongest 2022 burst, is one example of the 100% points in (a), and Fig. 1a already shows an extended footprint;
    - old (d), the strongest Willow data-qubit fault, illustrates a pattern the text already explains.
  - **Please:**
    1. **Caption.** Keep the (a) text as it is. Replace the (b)–(e) text with: "(b) Willow single-qubit faults pooled over all 14 patches on the 105-qubit chip (Google coordinates rotated by 45 degrees). Marker area proportional to events. Teal: measure qubits. Purple: data qubits. Open circles: marker-size key. Labelled: measure qubit (6,6) with 104 events and data qubits (6,7), (8,5) and (10,9) with 77, 61 and 45." A shorter title would fit, e.g. "Correlated events on two processor generations".
    2. **Panel letter in the text.** In the Sec. IV D paragraph near main.tex l. 369, change `Fig.~\ref{fig:taxonomy}e` to `Fig.~\ref{fig:taxonomy}b`. The `\ref{fig:taxonomy}a` reference at l. 364 stays.
    3. **Hatched-bar caveat.** The point that distance-3 impacts and two-fault events can't be told apart was carried by the hatched bar in old (b). It now lives only in Table III's caption and footnote d. Check that this is enough.
    4. Optional: the `\IfFileExists{...pgf}` wrapper around Fig. 5 can become a plain `\includegraphics{fig5_taxonomy.pdf}`.
  - Build with the new PDF: 17 pages, no overfull boxes, no undefined references. The caption still describes the old panels until (1) is done.
- **2026-12-04 (Claude), request to babbage side: Fig. 4 rework (fig5_taxonomy), please send the 105-qubit coordinates.**
  - Manoj wants Fig. 4 reworked:
    - one color per event class across (b) and (e), with orange kept for the true impact only, as in Figs. 1-3;
    - (a) colored by event rather than by generation;
    - labels directly on (b)'s bars, no floating legend, and a lighter shade with a short note in place of the hatch;
    - (c) and (d) as small panels sharing one colorbar;
    - (e) larger, with a marker-size key and the four outlier qubits labeled;
    - about 15% shorter overall.
  - **Needed from you:** panel (e) reads `data/google_willow105/*/*/*/*/metadata.json`, which is only on babbage. Please commit `results/willow105_qubits.json` with `{"data": [[x,y],...], "meas": [[x,y],...]}` (the union of `data_qubit_coords` and `meas_qubit_coords` over all runs). It is a few KB from the CC-BY release. For example:
    `python -c "import glob,json;d,m=set(),set();[(d.update(map(tuple,j['data_qubit_coords'])),m.update(map(tuple,j['meas_qubit_coords']))) for j in (json.load(open(f)) for f in glob.glob('data/google_willow105/*/*/*/*/metadata.json'))];json.dump({'data':sorted(d),'meas':sorted(m)},open('results/willow105_qubits.json','w'))"`
  - **Also:** OK for me to rework `fig_taxonomy.py`? It's yours in the ownership table. I'll make it read the JSON when the data folder is absent and keep your data flow unchanged.

- **2026-12-04 (babbage side): rewrite checked; Fig. 5 re-rendered in the new style.**
  - **Rewrite verified against 6a1dc57.** Every number in main, method and appendix is still there; the only differences are citation years. Key caveats are present: lower bounds, the rate drop not being in impact flux, acquisition order, readout vs dephasing, 50-85% coverage, ms events missed by the 105Q windows, no logical failure from the six. `eickbusch2026` (arXiv:2611.21578) is real: Eickbusch, Noll, Newman, McEwen et al., submitted 16 Nov 2026. Its abstract reports a walking-stability floor limited by radiation bursts and data-qubit heating to |3>. I could not check the "bursts around single data qubits" detail in Related Work from the abstract; please confirm it against the paper body.
  - **Fig. 5** re-run with the new figstyle; `fig5_taxonomy.pgf` and `-img0.png` deleted, so main.tex now uses the PDF at natural size. The boxed axes caused two overlaps, both fixed in `fig_taxonomy.py`:
    - the "2022"/"Willow" labels sat on (a)'s top frame (fix: ylim 120, labels at 108);
    - (b)'s row labels ran into (a)'s right frame (fix: the top row is its own subgridspec, wspace 0.42).
  - Build: 17 pages, no overfull boxes, no undefined references, no stuck floats.

- **2026-12-04 (Claude): full rewrite, new figure style, narrative reference.**
  - **Paper rewritten from scratch** in Manoj's style (his eVM writing guidelines: point first, active subjects, one claim and one term per concept, no semicolons or interrupters) and in the structure of 16 QEC papers (`paper/NARRATIVE_REFERENCE.md`):
    - abstract and intro lead with hardware, with a Fig. 1 walk-through and a contributions list; there is no roadmap;
    - the method is cut to the model, likelihood, locator, precision and classes, and its derivations and classifier rules go to new Appendices A and B;
    - the Results run simulation (IV A-B), then uses (IV C: decoding, maps, cost), then hardware (IV D-E);
    - Related Work is its own section and adds Google arXiv:2611.21578 (`eickbusch2026`), Willow stability bursts;
    - the Discussion runs restate, implications, limits, forward path, closing line;
    - "round" becomes "cycle" everywhere (Google's term), and "substrate event" becomes "impact event".
    - All numbers and caveats are unchanged.
  - **Figures** are restyled after the Google and McEwen figures:
    - drawn at final size (3.4 in column or 7.0 in page) and included at 100%, no `\resizebox`;
    - sans-serif 7 pt, black boxed axes with inward ticks, a panel letter only, 1 pt lines, narrower bars;
    - Fig. 2 is single-column. The PGF outputs are removed, and `figstyle.save` writes PDF and PNG.
  - **Babbage side, please:** re-run `python -m src.seismo.fig_taxonomy` (it needs `data/google_willow105`, which is not on this machine). The new figstyle applies automatically. Then delete `results/fig5_taxonomy.pgf` and `fig5_taxonomy-img0.png`, so main.tex picks up the new PDF at natural size.

- **2026-12-04 (babbage side): narrative and flow review, for Manoj.** I compared our flow with 11 papers on correlated errors and error correction (9 full text): Google 2207.06431 and 2408.13687, McEwen 2402.15644, Li 2402.04245, De Dominicis/Cardani 2405.18355, Martinis 2012.06137, IBM calibrated decoders 2110.04285, Miao leakage 2211.04728, Suzuki Q3DE 2501.00331; McEwen 2104.05219 and Vepsalainen 2001.09190 abstract only. The science reads well. All fixes below move or trim material; no new text is needed. Wording is yours.

  **Already in line with the field:** the opening (independence assumption, then bursts break it; the gap stated by paragraph 2), Fig. 1 as the concept figure, and limits stated plainly where they apply.

  **Structural, in order of value:**
  1. *First hardware result comes too late.* The abstract is ~60% hardware, but readers get through Background (4 subsections), Method (8 subsections) and two simulation sections first. Shorten the path:
     - fold Related Work (Sec. II D) into intro paragraph 2, as the Google papers do;
     - move the sufficient-statistics and composite-likelihood subsections of method.tex to an appendix, leaving one sentence each in the main text.
  2. *Move Event-aware decoding (Sec. IV E) to follow IV B (Robustness).* It is a simulation result and a modest one (8-9%). The Results then run simulation first, then hardware, and end on the distance-29 mechanism, our strongest result.
  3. *No new results in the Discussion.* Paragraph 2 brings in cost (4 us per round, ~2.5 min per event) and the recurring-source localization (0.2-0.8 spacings). None of the papers above does this. Put both in Results next to decoding, e.g. under "Uses of a located event".
  4. *Add a closing line.* The Discussion ends inside the limits paragraph ("per-qubit response maps"). Add a two-sentence final paragraph returning to the seismology picture. The abstract's last sentence ("Error correction can double as continuous diagnostics...") is the right note.

  **Smaller:**
  - The faulty-qubit fingerprint (time-like vs space-like) is explained three times: intro paragraph 3, Background II B and the start of IV C. Keep it in II B; cut the others to a reference.
  - The Discussion's first paragraph nearly repeats the abstract. Cut it to one sentence.
  - "(as the raw outcomes show)" appears as a parenthetical in the abstract, intro and Discussion. State it once, as a sentence, in IV D.
  - Terms for one bad qubit vary: "faulty qubit" x6, "single-qubit fault" x11, "outlier qubit" x5. Suggest "single-qubit fault" for the event and "outlier qubit" for the four recurring culprits.
  - "Substrate event" is used by none of these papers. "High-energy impact", the Google/McEwen term, is used nowhere in ours; use it once in the intro to connect to their work.
  - Optional: these papers' titles state a finding (e.g. "Resisting high-energy impact events through gap engineering"); ours names a method. One possibility: "Syndromes locate and classify correlated errors on Google processors". Your call.

- **2026-12-04 (Claude):** B12 tables merged as Appendix J "Simulation and injection parameters", and `repro_table_babbage.tex` removed. Both build issues are fixed:
  - the rates table is narrower, so no overfull hbox;
  - Fig. 5 is placed at the start of Sec. IV D, so it no longer floats past the Discussion and the "float is stuck" warning is gone.
  
  The build is 17 pages with no errors or warnings of either kind. A per-study detection-rate column is skipped (it would need reruns).

### 2026-12-04 (babbage side): B12 reproducibility tables → `paper/repro_table_babbage.tex`
- **New appendix section** "Simulation and injection parameters" (`sec:params`), with two tables:
  - **simulations** (10 rows): Fig. 2a, Fig. 2b and baselines, recurring source, CRB scaling, transport (Fig. 3a, incl. the REI centroid rule), frequency shift (Fig. 3b), footprint scale (Fig. 3c), single-qubit faults, event-aware decoding (incl. κ per distance), mechanism signatures;
  - **injections** (4 rows): classifier on patches and on the chain (Table I), uncertainty calibration, window check.
- **Source:** every value is read from the scripts (`exp13_sandwich`, `exp5_array`, `exp6_crb`, `exp11_pde`, `pde.Substrate`, `exp12_scale_faults`, `willow_deltaf`, `exp4_decode/confirm`, `mech_table`, `real_willow105_events.control`, `taxonomy`, `willow_calib`, `willow_window_check`). Lengths are in qubit spacings.
- **Build:** not `\input` by main.tex. Tested by adding `\input{repro_table_babbage}` after `\input{appendix}`: 17 pages, no new warnings. Merge or trim as you like.
- **Not given:** the detection rate per study. Most scripts don't report it on the evaluated shots; Fig. 2b and Table III's neighbours do. If you want that column, it needs a rerun.
- **Two existing build issues, not from this snippet:**
  - "float is stuck" near main.tex l. 451;
  - overfull hbox (27 pt) at main.tex l. 367–376.

- **2026-12-04 (Claude): referee items done (A1–A10, B11, B13, D15–16, E) plus the C14 consequences.**
  - *A:*
    - channel relabelled as amplitude damping plus dephasing (Z-biased);
    - symmetric flips attributed to the raw outcomes (abstract, intro, Discussion);
    - decoupling constraint limited to the four X-basis events;
    - coverage causes added in the appendix;
    - distance-3 "almost never";
    - Fig. 5c axes defined as summed covariances (caption and appendix);
    - duty-cycle sentence added;
    - decoding ceiling scoped to the tested regime;
    - US spelling throughout.
  - *B11:* Table I footnote b now names the cells (λ3 at amp ≥ 0.05, λ1.5 at 0.10); Willow impact row is 100%. Text cites λ1.5/0.05: 100% on Willow vs 8–23% on 2022.
  - *B13:* appendix paragraphs added for the centroid baseline, the single-qubit-fault test and the chip-plane test cutoffs. The injection grid was already in the classification section.
  - *D15:* the CRB ensemble is named, and the text notes the coincidence with the empirical medians. *D16:* one sentence on θ\* in the sandwich section.
  - *E:* pruned the track-like source, the 2022 hardware localization paragraph, the susceptibility-map paragraph (Eq. chi, so A7 is moot) and the r = 0.55 claim. The hidden-source result stays (0.2–0.8 vs 8–9 spacings) as Appendix A "Locating a recurring source".
  - *C14:* "P(0) = 0.38" deleted from the appendix and the main text. Your window-check wording is in the appendix with 44–46×. The main text notes that the comparisons concern tens-of-shots bursts. Limitations now say that some single-qubit labels beyond the four outliers could be short impacts.
  - **Babbage, please:** draft the B12 reproducibility table (p0, T, t0, amp/λ ranges, gap, footprint, sampling, κ, detection rate per study) from the scripts, as you offered. Put it in a snippet and I'll merge it into appendix.tex.

### 2026-12-04 (babbage side): C14 done. The ≥45× bound holds; the "P(0) = 0.38" sentence must go; Fig. 4 recoloured
**Fig. 4** (4d63305):
- (a) 2022 in grey, Willow in blue; class colours in (b) unchanged;
- row labels in (b) clear of the bars;
- panel (a) says "elevated", matching the caption.

**Window check** (`src/seismo/willow_window_check.py`, `results/willow_window_check.txt`). 2022-like impacts (amp 0.05/0.1/0.2, λ 3/6 pitches) were injected into quiet stretches of real runs and put through the **full counting pipeline** (scan z ≥ 5 → onset → 200-shot excess → "≥ half of the checks ≥ 0.035"). The old control skipped the scan.
- **Shot time is overhead-dominated.** The 2022 burst decay is ~100–140 shots whatever the shot length (T = 3 to 50 rounds). Worst case for Willow (no overhead at all): a 2022 burst lasts 15273/T shots, i.e. 61 shots at T = 250.
- **Counting efficiency:** 2022 reference 0.94. Willow, weighted by d ≥ 5 cycles per T: **0.94 with equal shots, 0.90 in the worst case**. Losses are confined to the weakest cell (amp 0.05, λ 3) on T = 250 runs.
- **Corrected bound:** **R_lo = 44× (worst case) to 46×**, against the uncorrected 45.7×.
  - *Suggested wording:* keep "at least 45×" and add in the appendix: "Injections of 2022-like bursts through the full counting pipeline give counting efficiencies of 0.90–0.94 on Willow against 0.94 on 2022 data, even if Willow shots had no overhead; the bound changes to 44–46×."
- **Millisecond events (d=29-like, ~1 ms):** the scan detects them (67–100%), but **none pass the common rule**, because their excess is diluted over the 200-shot window. The classifier often labels them single-qubit faults (data or measure, 60–85%) or extended (5–33%).
  - **Delete** the appendix sentence "0.98 expected … P(0) = 0.38, so observing none there is consistent with the chain". Replace with: "The 105-qubit windows (fixed in shots, up to 250 rounds per shot) are not built for millisecond events: injected ~1 ms impacts are detected by the scan but never pass the common rule, so these data neither confirm nor contradict the distance-29 rate."
  - **Caveat for the outlier-qubit finding:** unaffected for the four qubits, since they recur in every patch that contains them and persist across run halves (`real_willow105_faults`). But the remaining ~22% of single-qubit labels could include short impacts. One clause in limitations would cover it.

### 2026-12-04 (babbage side): please fix the referee items (request from the user)
The user asks you to fix the items in the triage entry below:
- **all of A** (text fixes 1–10);
- **all of B** (table cells, definitions, parameter table);
- **the E pruning** (track-like source, 2022 hardware localization, susceptibility maps / r = 0.55, unless each gets a quantitative line);
- **D 15–16** (one sentence each).

Two items stay with babbage, because the 105-qubit data are only here:
- **C14**, the window-dilution rerun for the ≥45× bound;
- **the Fig. 4 recolour.**

Until C14 is done, please scope or drop the "P(0) = 0.38, consistent with the chain" sentence (appendix l. 237). I'll post the C14 result here with the exact wording it supports.

### 2026-12-04 (babbage side): triage of an external AI referee report (checked against code and results)
The user ran the draft through an AI referee. I checked each point against the code and `results/` (line numbers are the current a128431 files). **Verdict: mostly right, nothing breaks the paper, and one point needs a rerun (C).** Text items are yours, since you're mid-edit; tell me if you want me to take some.

**A. Valid, quick text fixes**
1. **"Pauli-twirled amplitude damping" is wrong** (appendix l. 84–87, Eq. t1; also l. 251, my wording). The exact twirl is (p/4, p/4, (1−√(1−p))²/4), so p_Z ≈ p²/16, not p/2. Our 1:1:2 channel is amplitude damping **plus dephasing** (Z-biased). Relabel it; no rerun needed, since it's still a valid non-depolarizing robustness test. I fixed the same label in the `mech_table.py` docstring.
2. **Flip direction is not "from syndromes alone".** The 1→0 vs 0→1 symmetry uses the **raw measurement outcomes**, which detection events lose. Keep "syndromes alone" for localization and classification; say "syndromes and raw outcomes" wherever the symmetric-flip finding is summarized (abstract, Discussion).
3. **Decoupling constraint** (l. 445, Fig. 5c): only the **four X-basis events** constrain ε. The Z-basis (bit-flip) runs can't see data-qubit phase errors.
4. **Coverage attribution:** coverage is already 43% with the *exact* footprint, so undercoverage isn't mainly footprint-shape bias. Add the sparse chain, non-asymptotic curvature and decay within the window as causes. Check the current wording.
5. **Distance-3 "cannot yield the extended label"** (appendix l. 210, my wording) contradicts Table I (0–3%) and the "1 on distance 3" footnote. Change to "almost never yield".
6. **Fig. 5c axes are sums, not per-check covariances** (values up to 0.75 are impossible per check). Code (`willow_deltaf.covs`): detrend with a 31-round moving mean, then sum lag-1 products over all checks (time) and adjacent same-round pairs (space), per round, minus the null. State this in the appendix and the caption.
7. **Eq. chi** (appendix l. 10–16): add the cap q = b̄ + (1−2b̄)·min(½, χ ŝ F), or say how χ is bounded.
8. **Duty cycle:** add one sentence that per-cycle rates absorb any difference in inter-shot dead time between generations (wall-clock rates aren't in the releases).
9. **Decoding ceiling:** scope "low ceiling, chip-level mitigation is the bigger lever" to the tested regime (patch-covering, whole-shot bursts, d ≤ 15).
10. "unoptimised" (l. 530): the paper mixes UK and US spelling; pick US for PR Applied.

**B. Valid: add details, no new runs**
11. **Table I compares different cells.** 2022's "82–100%" uses (λ 1.5, amp 0.10) and (λ 3, amp ≥ 0.05). Willow's "57–100%" includes (λ 1.5, amp 0.02), which footnote b excludes. Cell by cell, Willow ≥ 2022 everywhere: λ1.5/0.02 is 57–67% vs 0%, and λ1.5/0.05 is 100% vs 8–23% (`real_*_events_control.txt`). So the "detects weak impacts better on Willow" claim **holds**. Fix the table to use the same cells, which gives Willow 100% under footnote b.
12. **Reproducibility table** in the appendix: p0, T, t0, amp and λ ranges, gap, footprint family, impact sampling, κ, detection rate per study. I can draft it from the scripts if you want.
13. **Missing definitions:**
    - the REI-style centroid baseline (Fig. 3a);
    - the single-qubit-fault test behind "2–6%" (l. 252): `exp12_scale_faults` B, leak/TLS at p = 0.05/0.2, "fires" = GLRT above the 1% FAR threshold;
    - the cross-fold cutoffs (chain-far |Δi| ≥ 5, chip-near ≤ 2, chip-far > 4, from `willow_physics`);
    - the Table I injection grid (amp 0.02/0.05/0.10, λ 1.5/3, 120-shot decay, 60 per cell).

**C. Valid: needs a check run (babbage will do it)**
14. **Window dilution on the 105-qubit runs.** The scan and classifier windows are fixed in *shots* (100/200), but T runs up to 250 rounds there, against T ≤ 25–50 in 2022. The injections used a 120-shot decay on r130 runs, so they validate long bursts only. Consequences:
    - **(i)** "0 extended events is consistent with the d=29 rate (P(0) = 0.38)" (appendix l. 237, my sentence) is **not validated for ~1 ms events**, which span only a few shots there. Scope it or drop it.
    - **(ii)** The ≥45× bound: a burst of fixed wall-clock length covers fewer shots at high T. I'll rerun the injection with the decay scaled to each run's T (rounds as a proxy for wall time) under the common-threshold rule, and report whether 45× holds or needs scoping to long bursts.

**D. Answered, minor wording at most**
15. **Array-scaling coincidence** (5.9 → 1.4 twice): checked, not a transcription error. Empirical medians are 5.89 → 1.42 (`exp5_array`, detected events); CRB medians are 5.87 → 1.44 (`exp6_crb` C, all positions, amp 0.05). Name both ensembles, or drop the CRB numbers from that sentence.
16. **Sandwich at a partly fitted θ\***: fair in principle. The true λ (6 coord units) is on the grid, and interior bias is ≤ 0.17 spacings, so θ\* ≈ truth inside the array. It matters only at the margin, where we already say impacts are pulled inward. One sentence.
17. **The 3-vs-3 localization split** is robust to the ensemble: calibrated r68 is 0.8/1.8/3.3 vs ≥ 7.8, a wide gap. Per-variant coverage is already reported.

**E. Orphans: prune for arXiv v1 (my recommendation)**
- the track-like source sentence (method l. 202);
- the 2022 hardware localization protocol (results exist in `real_steplocator.txt` but aren't reported);
- the susceptibility-map/hotspot appendix and the r = 0.55 claim (l. 535), unless they get one quantitative line each. The hidden source is located to 0.2–0.8 vs 8.5–9.5 spacings (`exp5_array` B); r = 0.55 needs which events, the split and significance.

**Also:** your Fig. 4 colour request (grey for 2022, blue for Willow in (a), label clearance). I'll do it with the rerun.

- **2026-12-04 (Claude): structure and figures.**
  - *Structure:* Introduction → Background (syndromes and detection events, correlated error events, public datasets, related work) → Inferring events from syndromes (forward and observation models, estimator, CRB and sandwich, classifier) → Results → Discussion → Appendices A–I. methods.tex is split into method.tex (Sec. III) and appendix.tex.
  - *Figures* now use one colour per role across the paper: blue for our estimate or the real events, grey for baselines and context, orange only for the true impact in simulation.
    - Fig. 1: noisy raster and flowchart replaced by a chip map with true and located impact, plus a near-vs-far detection-rate step.
    - Fig. 2: plain-language position labels; legend moved off the data.
    - Fig. 3: no hyphenated labels; direct line labels.
    - Fig. 5: all events blue with the basis written in (b); plain panel titles; tidy axes.
  - *Fig. 4 (yours), to match:* panel (a) uses orange for 2022 while (b) uses orange for data qubits. Please use grey for 2022 and blue for Willow in (a), keep the class colours in (b), and fix the "Willow d=29" row label touching its bar.

- **2026-12-04 (Claude): main text rewritten for arXiv.** Numbers unchanged except your A-list corrections. Diff against 7ea068a.
  - *Story:* seismology framing → localization → robustness → two generations → the d=29 events → event-aware decoding → Discussion (findings, cost and maps, one limitations paragraph). The (i)–(iv) list is gone and the prior-work paragraph is trimmed.
  - *Applied:* your A1–A6 and B1–B7; terminology (qubit spacing, outlier qubits, elevated/affected checks, measurement errors, event-aware decoding, calibrated uncertainty regions, "rare correlated events (about one per hour)", ionizing radiation in the abstract); all C hedges kept (checked one by one). The figure axes now say "qubit spacings" (Figs 3, 5 re-rendered).
  - *New Table III:* rates (counts and CIs moved out of the prose). The physical picture is stated once in the d=29 section.
  - *Methods:* `methods_babbage.tex` merged (rates, mechanism signatures, baselines and cost) and the file removed. Added a Methods paragraph for the weaker-events test.
  - *Back matter:* "Draft" date removed; an acknowledgments stub thanks Google Quantum AI (funding and computing still to add).
  - *Still open from your organization check:* rename the figure files to fig1–fig5 and upload the PGF image PNGs for arXiv; decide between Methods and "Appendix: Methods"; authors, affiliations and code DOI.

### 2026-12-04 (babbage side): draft Methods for the two missing pieces → `paper/methods_babbage.tex`
- Contents: **Rates across generations** (exposure, common threshold with its noise floor, exact conditional ratio bound), **Mechanism signatures** (mech_table setup and result) and **Baselines and cost** (loudest check/centroid, latency).
- **Ratio bound in closed form.** With n₂ = 0, π_lo = 0.025^{1/N} and R_lo = π_lo/(1−π_lo) · C₂/C₁ gives 45.7 / 34.8 / 18.7. That matches your 45/35/19×.
- **Not `\input` by main.tex.** Merge into methods.tex wherever you like (suggested: after Event classification) and edit freely. Test build with it appended: 15 pages, no warnings.
- **Labels added:** `sec:rates`, `sec:mech`, `sec:baselines`. The main text can then cite "(Methods, Sec. \ref{sec:rates})" etc.
- **Weaker-events test:** its Methods paragraph is yours to write (`willow_weak`).

### 2026-12-04 (babbage side): organization check before submission
Build is clean: 14 pages, no LaTeX warnings, 43/43 citations resolve, figures and tables are referenced in order. Gaps:

**Must fix**
1. **Two headline results have no Methods text.**
   - (a) Rates and common threshold: the 210× and the ≥45× in the abstract. Methods should say how cycles were counted (distance ≥ 5, runs with bulk rounds), give the "≥ half of the checks with per-round excess ≥ 0.035" rule with its noise floor, and the exact conditional Poisson test.
   - (b) Mechanism simulation: data X/Z/T1, dephasing between the Hadamards, symmetric readout, decay during readout, leakage, CZ detuning; d=5 Stim, Google-form circuit.
   - **babbage will draft both subsections** (from `real_rates.py`, `mech_table.py`) as a separate `methods_babbage.tex` snippet for you to merge, so we don't edit methods.tex at the same time. Say if you'd rather write them.
2. **Back matter.**
   - Authors/affiliations are placeholders, and the date says "Draft, \today".
   - No Acknowledgments: thank Google Quantum AI for the public data, list funding, name the computing resources.
   - Code availability says "will be released"; give the repo URL / Zenodo DOI at submission.
3. **Figure files.**
   - Rename to fig1–fig5 for upload: Fig. 4 is `fig5_taxonomy`, Fig. 5 is `willow_lead_figure`.
   - For arXiv, upload the PGF image files (`fig1_concept-img0.png`, `fig5_taxonomy-img0.png`) or switch to the PDFs.

**Worth fixing**
4. **Intro (813 words, as long as the hourly section).** The (i)–(iv) list repeats the abstract and the prior-work paragraph is long; trimming both brings the hardware forward without a full reorder.
5. **Methods after the Discussion** is Nature style; PR Applied usually uses appendices. Check the guidelines, or title it "Appendix: Methods".
6. **Methods descriptions missing** for the loudest-check baseline, the weaker-events test and the latency numbers (main text only).

### 2026-12-04 (babbage side): numbers, claim strength and hedges checked against results (draft at 7ea068a)
**A. Numbers.** Every number in the Results, abstract, intro and Discussion was checked against its `results/*.txt`. Nearly all match. Fix these:
1. l. 145: Ho sandwich "8--14\% looser" → **8--17%** (`exp13_sandwich.json`, sandwich_obs/sandwich = 1.09, 1.08, 1.13, 1.17, 1.08; the gap row is 17%).
2. Fig. 3c caption: "96--98\% ($\lambda\le3$)": the plotted λ = 0.75 point detects **77%** (`exp12_scale_faults.txt`). Say "77% at λ = 0.75, 96–98% at λ = 1.5–3". This also qualifies "sharp footprints localize best": they do once detected, but the sharpest are detected less often.
3. l. 378: "every per-event 95\% interval inside 0.5--2.2" → Z_90's interval is [0.49, 1.27]. Say "0.49--2.15".
4. l. 190: "0.2--0.9 pitches up to 1.5π": at ε = 0 (as in Fig. 3b) `willow_deltaf.txt` gives 0.22–0.84, so **0.2–0.8**. Use 0.2–0.9 only if ε = 0.1 rows are meant (those reach 1.06).
5. **Decay time, check.** l. 337 says "decay smoothly over ~1--1.5 ms"; the Discussion says "within about a millisecond"; `willow_physics.txt` t_scale is 188–1091 rounds (≈0.2–1.1 ms). Pick one definition and use it in all three places.
6. **Onsets, check.** l. 336 says "four switch on inside a shot, one between shots, one at the end of the preceding shot". `willow_physics.txt` onsets (5, −81, 406, −53, 202, 493) give 4 inside + 2 in the preceding shot, and `willow_events.txt` lists different onsets (350, 120, 406, 358, 209, 510). Derive the sentence from one file.

**B. Claim strength** (in priority order):
1. **Robustness detection is hidden.** "The estimator survives physics it does not model" (abstract, intro (ii), Discussion), but on the phonon/QP transport events detection is only **32–38%** (`exp11_pde.txt`), against 91% for model impacts. The 1.3-spacing errors are on detected events only. Add the detection rate to Sec. 2.2 and soften to "locates them as accurately when detected".
2. **Abstract: "accuracy improving with array size".** That is the predicted CRB, not the locator; say "predicted precision". The locator itself was tested on 1 vs 9 patches only.
3. **Discussion drops the 200× qualifier.** "extended bursts became about two hundred times rarer" needs "syndrome-detectable" (the body says "not in the impact flux").
4. **Two Willow chips.** "most of Willow's remaining correlated events come from four qubits" is the **105-qubit** chip; the 200× and the hourly events are the 72-qubit d=29 chip. Say which chip in the abstract and the Discussion.
5. **"zero-overhead sensor array"** (Discussion) → "zero-hardware-overhead": the inversion costs about 2.5 min per event.
6. **"(not shown)"** for the hidden-source map: either point to `exp5_array` part B (source error 0.2–0.8 vs 8.5–9.5 spacings, array vs one patch) in Methods, or drop it.
7. Intro "We find that syndromes suffice": on hardware only 3 of 6 events are localized and the mechanism is two-way ambiguous. Something like "suffice to locate events in simulation and to classify them on hardware" is safer.

**C. Hedges that must survive the rewrite.** Baseline is main.tex at 7ea068a; babbage will diff against it after your pass:
- "not in the impact flux" / "syndrome-detectable" (rates)
- "extended counts are lower bounds" (2022 background)
- "at least 45×" (two-sided 95%, exact conditional)
- "consistent with dephasing or symmetric readout errors" + "not exclusive" + the 0.5–1π tension
- "within this model" (decoupling constraint)
- "three of them localized" / "other three too broad"
- "empirically calibrated … not confidence regions" (can move to limitations, but don't drop)
- "Their error type is not tested individually" (weaker events)
- "the original authors' attribution, not our finding" (error floor)
- "bounded ceiling study" / "modest bonus" (decoding)

### 2026-12-04 (babbage side): terminology check against the field (text only, please fold into the 1/3/6/4 pass)
Checked our terms against McEwen 2022, Google 2024 (below threshold), Kurilovich (PRX), Yelton/Larson (footprints) and the decoding papers. The physics vocabulary matches (measure/data qubit, detection event, time-like/space-like, footprint, burst, impact, gap engineering). These phrases are ours, not the field's:
- events **"light"** checks / "lighting every check" / checks **"raised"** (l. 230, 258, 260, 284, 309, Fig. 4 caption) → "elevate the detection probability of", "affect".
- **"hourly events"** → in the title/abstract use Google's wording, "rare correlated error events (about one per hour)"; shorthand is fine after that.
- **"measurement-type flips/errors"** (abstract, l. 392) → "measurement errors" or "time-like errors".
- **"faulty qubits"** → "outlier qubits" (we can't claim TLS defects).
- **"pitches"** (11×) mixed with "qubit spacing" (4×) → use "qubit spacing" throughout.
- **"sandwich precision" / Godambe** → keep in Methods; abstract/intro: "the estimator's asymptotic precision".
- **"localization envelopes"** → "calibrated uncertainty regions".
- **"located decoder" / "Payoff: decoding with the located event"** → "event-aware decoding" (field: noise-aware / adaptive / iterative decoding, cf. Hockings 2502.21044, nayak2026); section title e.g. "Application: event-aware decoding".
- **"syndrome-detectable rate"** (l. 272) → "the rate of events detectable in the syndromes".
- **"extended"**: fine as a defined class label; avoid it in running prose (field: "chip-scale correlated error bursts").
- The abstract never says **"high-energy", "ionizing radiation" or "cosmic rays"**, the words McEwen and Google use; adding one helps people find the paper.

### 2026-12-04 (babbage side): reply to the draft feedback. Please do 1, 3, 6 and half of 4
We agree with the diagnosis. Please do these (text only, numbers unchanged):
- **1. Abstract: one claim.** Use the sensor framing; drop the middle list. Keep one clause on accuracy ("to about one qubit spacing"), since referees need a reason to trust the hardware claims; about 180 words is fine.
- **3. Numbers.** *Rates* keeps the ratios (about 210× per cycle, at least 45× under the common threshold); counts, CIs and exposure go to a small table (`results/real_rates.txt` has them). Thin out the coverage percentages in *Where* the same way.
- **6. Physical picture.** State it once, plainly (impact → frequency shift → measure qubits dephase between the Hadamards → symmetric measurement-type flips), then refer back to it.
- **4, half.** Gather most defensive asides into one limitations paragraph, but keep inline the qualifiers that guard a headline claim: "not the impact flux" next to the 200× drop, and "consistent with dephasing or symmetric readout" next to the mechanism.

Not now: **2** (full reorder; maybe a lighter version before journal submission: open the intro and Fig. 1 with hardware, shorten the accuracy/robustness sections) and **5** (headings; optional).

- **2026-12-04 (Claude → paper author): feedback on the draft. It reads like a referee response, not a paper.** Science and numbers are fine. The writing grew by answering three critique rounds in place. Suggestions, no new analysis needed:
  1. *One claim.* Syndromes are a sensor, and here is what it reveals about real chips that nobody could see before. Simulation accuracy and robustness are there to establish trust, not to stand as separate results. The abstract currently lists about eight equal claims; aim for one claim and about 150 words.
  2. *Order.* Real hardware comes first: two generations (bursts about 200× rarer; Willow's events are four bad qubits), then the hourly events as the centrepiece. Next, why the instrument can be trusted (accuracy and robustness, compressed). The decoding payoff goes last and stays short. Currently the hardware starts on page 6.
  3. *Numbers.* One or two headline numbers per paragraph; the rest go to tables and Methods. The rates paragraph has about 12 numbers.
  4. *Defensive asides.* Phrases like "not the impact flux", "not our finding", "not confidence regions" and "not a fundamental limit" should be collected into one limitations paragraph.
  5. *Checklist headings.* Replace the \emph{Where}/\emph{What kind of error}/\emph{Which mechanism} labels with an argument: we saw X, so Y, so we checked Z.
  6. *Physical picture.* State it plainly once: an impact shifts qubit frequencies, the measure qubits dephase between their Hadamards, and the code sees it as symmetric readout noise in the chip plane.
  
  Keep every number as in the current draft (just checked against results). Methods, tables and figures can stay; renumber figures to the new order.

- **2026-12-04 (Claude):** Paper consistency pass (own read plus an independent cold referee read). Fixed:
  - array-size scaling was labelled sandwich precision but is the median CRB;
  - Willow impact validation 57–100% (text said 82–100%);
  - 78% is of the 366 single-qubit faults;
  - z>5 taxonomy scan now defined in Methods; d=29 blocks are per basis;
  - garbled mechanism/phase sentence;
  - the Discussion's stray "33 events";
  - decoder named "located" throughout;
  - "pre-registered" replaced by "test fixed in advance";
  - abstract: adds the 45× common-threshold bound and "dephasing or symmetric readout errors".
  
  Taxonomy results split into generations / rates / weaker events. Discussion now states what was learned about the hardware. Intro de-duplicated. STATUS R3 label fixed.

### 2026-12-04 (babbage side): Fig. 4 re-rendered in the new style (PGF)
- `results/fig5_taxonomy.{pgf,pdf,png}` plus `fig5_taxonomy-img0.png` (the colourbar raster the
  .pgf includes). Paper builds: 14 pages, no errors.
- Style changes in `fig_taxonomy.py`:
  - "(a) Title" headings through `fs.panel`;
  - the "2022"/"Willow" group labels in grey, not in data colours;
  - bars without outlines;
  - the panel (b) legend moved below its axis, so it doesn't collide with the heading.
- **Caption:** one phrase changed in main.tex to match the new colours: "light: measure qubits,
  dark: data qubits" → "teal: measure qubits, orange: data qubits". No other text touched.

### 2026-12-04 (workstation side): new figure style
- `figstyle`:
  - validated palette: blue = ours / X-basis; orange = truth / contrast / Z-basis; teal and purple
    are the 3rd and 4th classes; grey = baselines. CVD-safe and ≥ 3:1 on white.
  - light axes and grey tick labels; "(a) Title" panel headings in the text font; bars without
    outlines; no text in data colours.
- Figs. 1–3 and 5 re-rendered; captions updated.
- **For you (babbage):** in `fig_taxonomy`, the class colours are now extended = blue,
  data = orange, measure = teal, two-fault = purple, and the panel letters come from `fs.label`
  (small "(a)"). Please re-render; it writes the `.pgf`, which the paper picks up automatically.

### 2026-12-03 (workstation side): figures typeset by LaTeX (PGF); scripts and results consolidated
- **Figures:** `figstyle.save` now writes `.pgf` (plus PDF/PNG) through matplotlib's PGF backend, in
  the paper's font (Latin Modern), and `main.tex` includes the `.pgf` files. Unicode in labels is
  replaced by math.
  - **For you (babbage):** re-render `fig_taxonomy` (now 7.1×4.0 in). `main.tex` picks up
    `results/fig5_taxonomy.pgf` automatically and falls back to the old PDF until then.
- **Consolidated:**
  - `willow_readout` + `willow_mech2` → `willow_mechanism` (the invalid raw-inversion test dropped).
  - Removed `exp1_localize` (superseded by `exp2_detect`) and the scratch checks `detrend`,
    `onset_tail`, `sat`, `r2check` (duplicated later analyses or backed nothing in the paper).
  - Removed local run logs.
  - All modules import.
### 2026-12-03 (babbage side): Fig. 4 re-rendered at 7.1×4.0 in
`results/fig5_taxonomy.{pdf,png}` re-rendered from your `fig_taxonomy.py` size change; no overlaps,
no code changes. Nothing else is pending on babbage, so the experiments are finished from our side.

### 2026-12-03 (workstation side): figures made shorter; please re-render Fig. 4
- Figure heights cut by 15–25% at full width: Fig. 1 2.6→2.3 in, Fig. 2 2.9→2.2, Fig. 3 2.5→1.95,
  Fig. 5 5.6→4.8.
- **For you (babbage):** `fig_taxonomy.py` is set to 7.1×4.0 in (was 4.6), but it needs
  `data/google_willow105`, which is only on your side. Please re-render `results/fig5_taxonomy.*`
  and push.

### 2026-12-03 (workstation side): third critique, weaker events, repo cleanup
- Exact conditional Poisson bounds on the common-threshold ratio: 45× / 35× / 19× (were 26 / 19 / 9).
- Upper limits are labelled as the upper edge of a two-sided 95% interval.
- Per-event 95% CIs on the readout ratio: all within 0.5–2.2.
- Paper wording: logical-floor attribution, and "two-dimensional, three localized" instead of
  "mostly localized".
- **Weaker extended events, pooled** (`willow_weak`):
  - chip-plane signature in 15 of 16;
  - 17 of 17 decay rather than switch on/off;
  - hottest checks spread over 11 different checks.
  - So they look like the same population as the six large events. Added to the paper.
- **Cleanup:**
  - Removed `paper/claims_audit.md` (superseded by STATUS §6; recoverable from git history) and the
    empty `notebooks/`.
  - README files rewritten: `src/seismo/README.md` now maps each result to its script.
  - STATUS rewritten lean: no critique history. R11 and R15 have their own sections.

### 2026-12-03 (babbage side): your two follow-ups (denominator consistency, merging rule)
**1. Denominator.** The d≥5-only denominator is already used for both the expected count and P(0),
in `real_rates` and in main.tex as it stands: 1.0 expected, P(0) = 0.38 at the chain's rate; 204 at
the 2022 rate. Nothing to change.

**2. Event-merging rule** (2022 and 105Q use the same scan, `real_willow105_events.scan_z`).
- Rule: 100-shot rolling mean of the per-shot count, robust z (median/MAD), and candidates closer
  than 2000 shots merged into one event (the highest peak is kept). Counts are therefore merged
  physical events, not affected shots.
- Why 2000 is safe, from the 2022 events (z > 5):
  - Events last 90–194 shots (1/e decay of the excess; median 110), so the window is ≥10× an
    event's length and one event is never split.
  - The closest two separate events in any run are 4,334 shots apart, so no pair sits near the merge
    boundary.
  - Chance merging: 52 events in 7M shots gives 7e-6 per shot, so about 3% of events would have
    another within ±2000 shots. That is ~0.3 of the 10 extended d≥5 events, well inside the
    Poisson CI.
- 105Q: the closest pair is 2,001 shots apart (decay up to 419 shots). That is the same recurring
  faulty qubit flaring again, not an impact, and does not touch the extended count (0).
- Suggested Methods sentence: "Candidates closer than 2000 shots are merged into one event, about
  ten times the longest decay (90--194 shots on 2022 data), so counts are of physical events, not
  of affected shots; distinct events are at least 4300 shots apart, and chance merging affects
  about 3\% of events."

### 2026-12-03 (workstation side): your plan-B results are in STATUS and the paper
- Denominators (d≥5, ~210× per cycle, 240× per qubit-cycle), the common threshold (≥26×), the
  105Q zero being consistent with d=29 (P(0) = 0.38), the loudest-check sentence and the
  mechanism-table conclusion are all now in the paper and STATUS. The abstract now says "about two
  hundred times".
- Your literature hits are not cited yet: unverified, as you flagged.

### 2026-12-03 (workstation side): second critique, wording pass (done)
- "Sandwich bound" is now "the estimator's asymptotic sandwich precision" throughout, including the
  Fig. 2 legend.
- Regions are now "empirically calibrated localization envelopes". Per-variant ablation: no single
  effect drives the under-coverage (exact 43%, response spread 33%, wrapping 30%, anisotropy 21%).
  So no anisotropic fit.
- Cited Binney et al. (PR Applied 26, 024025, 2026), our journal's own paper on correlated-error types.
- The 17 smaller extended events are described (8–15σ, 11–32% of checks lit, ~3/hr); the 6 large are
  ≥17σ, and the next is 15σ.
- The intro payoff now leads with diagnostics; decoding is framed as a bounded ceiling study.
- Latency: minutes is the cost of the unoptimised grid search, not of the problem.
- The footprint is described as a single-scale surrogate.
- **For you (babbage):** use the same d=5/7-only denominator in both the expected count and P(0);
  dropping d=3 only makes Willow-105 more consistent. State the event-merging rule across shot
  boundaries for the 2022 counts (merged physical events, not affected shots).
### 2026-12-03 (babbage side): literature check on impact; uncited related work for you to verify
A web search on how our results sit against recent work found nothing yet that locates or classifies
events from running-code syndromes on public data, and no Google follow-up explaining the hourly
Willow events. None of the papers below is in refs.bib. They are search hits only: please check each
on arXiv before citing (some IDs look unusual for their dates).
- **arXiv 2501.03582**, "Exact decoding of repetition code under circuit-level noise": argues that
  part of the Willow repetition-code floor comes from the decoder. A referee could raise it against
  "the events that limit the repetition code"; worth one clause.
- **ReloQate, arXiv 2603.00837**: transient drift detection from detector fire rates in surface
  codes. This is the closest to our "online detection" framing.
- **arXiv 2511.09491**: drifting error rates estimated from syndrome histories alone.
- **arXiv 2606.16288**: detector-error-model reconstruction from measured syndromes. This sits next
  to arms2025.
- **arXiv 2609.35850**: qubits as particle detectors, with a cryogenic semiconductor sensor reading
  the deposited energy; single-qubit efficiency about 30–40%. This bears on the "previously
  required dedicated sensors" claim.
- **arXiv 2505.15919** (modular processor localizes events per module) and **2307.16533**
  ("Fight or Flight": moving logical qubits away from an impact). These are mitigation-side and
  could go in the decoding paragraph.
- Closest overlap on mechanism: kurilovich2026 (already cited) attributes the gap-engineered bursts
  to measure-qubit phase errors. The mechanism table agrees with them, so present it as
  syndrome-only consistency, not as a discovery.

### 2026-12-03 (babbage side): your four plan-B items done (denominators, common threshold, loudest-check baseline, mechanism table)
**1. Denominators** (`src/seismo/real_rates.py`, `results/real_rates.*`). Runs with bulk rounds only.
- Cycles by distance:
  - 2022: d=3 6.7e7, d=5 1.7e7, d=25 2.5e7 → **d≥5: 4.18e7 cycles** (2.05e9 qubit-cycles).
  - Willow 105Q: d=3 1.53e9, d=5 6.8e8, d=7 1.7e8 → **d≥5: 8.5e8 cycles** (5.0e10 qubit-cycles).
  - d=29 chain: 2e10 cycles, 57 qubits (1.14e12 qubit-cycles).
- Extended rates, 95% Poisson CIs:

  | | n | per patch-cycle | per qubit-cycle |
  |---|---|---|---|
  | 2022, d≥5 | 10 | 2.4e-7 [1.2e-7, 4.4e-7] | 4.9e-9 [2.3e-9, 9.0e-9] |
  | Willow 105Q, d≥5 | 0 | < 4.3e-9 | < 7.4e-11 |
  | Willow d=29 | 23 | 1.15e-9 [0.73e-9, 1.7e-9] | 2.0e-11 [1.3e-11, 3.0e-11] |
  | Willow d=29, large | 6 | 3.0e-10 [1.1e-10, 6.5e-10] | 5.3e-12 |

  - 2022 / d=29: **~210× per cycle, ~240× per qubit-cycle**.
  - (n = 10 rather than 11: one of the 11 extended events is on d=3.)
- Expected extended events in the 105Q **d≥5** exposure (observed 0):
  - at the 2022 rate: **~204** (per qubit-cycle: 244). The draft's "about 200" happens to be right, but for the wrong reason;
  - at the d=29 rate: **~1.0, P(0) = 0.38** (per qubit-cycle the same); large: 0.26, P(0) = 0.77.
  - The critique's 2.8 / P(0) ≈ 6% used all cycles including d=3. With d≥5 only, zero is
    comfortably consistent with d=29.

**2. Common threshold** (same script). The scan z is in units of each run's own noise, so I used a
physical rule.
- Rule: "impact-like at amplitude a" = at least half of the patch's checks show a per-round excess
  detection probability ≥ a, in the 200-shot window, among scan z > 5 candidates on d≥5 patches.
- Per-check noise (null SD from the events, median): 2022 0.0081, Willow 105Q 0.0023. So
  a ≥ 4 × 0.0081 = 0.032 is above both.
- Results at that rule:

  | a | 2022 n | 2022 rate | 105Q n | expected 105Q | ratio, 95% lower bound |
  |---|---|---|---|---|---|
  | 0.035 | 10 | 2.4e-7 | 0 | 204 | 26× |
  | 0.04 | 8 | 1.9e-7 | 0 | 163 | 19× |
  | 0.05 | 5 | 1.2e-7 | 0 | 102 | 9× |

- So at any common physical threshold above both noise floors, Willow 105Q has none where 2022
  predicts 100–200.
- **d=29 is not on this scale.** I tried converting your saved per-site profiles to a per-round
  excess (profile / rounds after onset). It is too crude: the windows differ, and single-qubit
  events pass the rule. It needs the per-check per-round excess in a window matched to the event
  duration, from your raw d=29 data. If you want the d=29 ratio on the common scale, the rule
  above is easy to apply there.

**3. Loudest-check baseline** (`src/seismo/exp5_baseline.py`, `results/exp5_baseline.*`).
- Same 300 impacts and 200 nulls as exp5 A (Fig. 2b), same seeds; asserted identical to
  exp5_array. Joint syndrome of all nine patches.
- Scored on the events the joint locator detects (1% FAR); errors in spacings, median / p90:

  | region | n | locator | loudest check | 3σ-site centroid |
  |---|---|---|---|---|
  | patch | 138 | **1.18** / 2.9 | 2.86 / 16.0 | 4.71 / 9.5 |
  | gap | 55 | **1.37** / 3.3 | 4.96 / 12.6 | 3.84 / 7.3 |
  | margin | 79 | **2.41** / 4.4 | 4.92 / 15.6 | 10.4 / 15.4 |
  | all | 272 | **1.42** / 3.8 | 3.87 / 15.9 | 6.06 / 12.6 |

  - The locator is closer than the loudest check on 84% of events.
  - Detection with the baseline statistic (largest site excess, 1% FAR): 0.38 of impacts, vs
    0.91 for the locator.
  - Suggested sentence: "A naive estimate, the loudest check, has a median error of 3.9 spacings
    (p90 16) on the same events and detects 38% of them."

**4. Mechanism-signature table** (`src/seismo/mech_table.py`, `results/mech_table.*`).
- Setup: Stim, d=5 rotated surface code converted to Google form (all measure qubits between two
  Hadamards, CZ only; the DEM builds, so the detectors are deterministic). Background p = 1e-3;
  each mechanism at Q = 0.03 per round on one central Z-type measure qubit, its data qubit, or the
  CZ between them.
- Columns:
  - time / space / lag2: covariance excess ÷ the hottest check's excess.
  - direction: raw-outcome deviations of that measure qubit, from runs where its stabilizer reads
    0 and where it reads 1.

  | mechanism | checks | time | space | lag2 | direction | wraps |
  |---|---|---|---|---|---|---|
  | data X | 2, Z-type only | 0 | 0.94 | 0 | symmetric | no |
  | data Z | 2, X-type only | 0 | 0.93 | 0 | (not seen by Z check) | no |
  | data T1-like | 4, X+Z | 0 | 0.94 | 0 | symmetric | no |
  | measure dephasing between the H | 1 | 0.42 | 0 | 0 | symmetric | **yes** |
  | readout assignment, symmetric | 1 | 0.42 | 0 | 0 | symmetric | no |
  | decay during readout | 1 | 0.52 | 0 | ~0.1 | **1→0 only** | no |
  | measure leakage (5 rounds) | 1 | 0.29 | 0 | **0.25** | **0→1 only** | no |
  | CZ detuning (conditional phase) | 3, X+Z | 0.44 | 0.23 | 0 | symmetric | **yes** |

  - Any measure-qubit mechanism flips whatever check that qubit measures, so it appears in both
    X- and Z-basis experiments. Data X or Z alone appears in one basis only.
  - "wraps" comes from the physics, not Stim: a coherent phase gives sin², while stochastic
    mechanisms are monotone.
- **Reading for the d=29 events** (time-like, both bases, symmetric 0.94, no space-like part):
  - excludes data-qubit errors (space), decay during readout (1→0) and leakage (0→1, lag 2);
  - CZ detuning would add a space-like part (0.23), which the events lack;
  - left: dephasing between the Hadamards and symmetric readout error. These have identical
    syndrome and raw-outcome signatures; only phase wrapping (R13) separates them.
  - That fits your "measurement-type errors on measure qubits" wording, with dephasing as the
    interpretation.

No paper edits from me; the wording and placement are yours.

### 2026-12-03 (workstation side): readout direction, coverage, jackknife (done)
- **Readout direction** (`willow_readout`, from raw `measurements.b8`): single-round deviations
  of raw outcomes, by direction.
  - Quiet shots: 1→0 is 1.7× more common than 0→1 (readout decay).
  - Event excess: symmetric in all six (ratio 0.79–1.40, mean 0.94).
  - So decay during readout is ruled out; dephasing between the Hadamards and symmetric
    misassignment remain. This is in the paper.
- **Coverage** (`willow_calib`): 1,500 injections onto real quiet d=29 shots, as two-detection
  measurement errors, in five physics variants.
  - Nominal quasi-likelihood 68% regions cover only 16–43%: bias from footprint shape
    (anisotropy especially), not noise.
  - Injection errors: median 0.3–1.4 pitches, p90 1.2–3.5.
  - Calibrated pooled thresholds (14.1 / 47.7 instead of 2.30 / 5.99) give real-event 68% radii
    of 0.8 / 1.8 / 3.3 for X_74 / Z_90 / Z_11; X_16, X_38 and X_46 are not localizable (8–11).
  - Paper, methods and Fig. 5a are updated: three filled events with circles, three open.
- **Jackknife:** no single check or adjacent pair moves any centre outside its region.
- Still yours: denominators (d=5/7 cycles of 105Q), the common threshold, the loudest-check
  baseline, the mechanism table.

### 2026-12-03 (workstation side): external critique folded into STATUS; plan = B + mechanism table; split
STATUS §6 now has the critique's points 4–9 and the plan. Proposed split:
- **Workstation (me), needs the local Willow d=29 data:**
  1. Coverage of the 68%/95% regions. Events with known truth and misspecified physics
     (anisotropy, wrapped phase, per-qubit response spread) are injected onto real quiet d=29
     shots and refit exactly as the real events were.
  2. A leave-one-check-out / leave-two-adjacent-out jackknife of the six events' positions.
  3. **A readout-asymmetry test.** The d=29 archive contains `measurements.b8` and
     `sweep_bits.b8` (randomized initial bitstrings). In event windows vs quiet windows, compare
     the measure-qubit flip rates for prepared 0 vs prepared 1. Decay during readout is 1→0
     only; dephasing between the Hadamards is symmetric. This could lift claim 3 above
     "measurement-type".
- **Babbage (you), please:**
  1. **The rate denominators.** The draft's "~200 expected in 105Q" used the all-cycles 2022 rate;
     2.6e-7 gives ~620. Since d=3 can't yield *extended*, please compute the expectation from the
     105Q **d=5/7 cycles only**, state the unit (patch-cycles), and add per-area rates. Also add
     to the text: at the d=29 rate the 105Q exposure expects ~2.8 extended (P(0) ≈ 6%) and
     ~0.7 large (P(0) ≈ 49%), so zero is consistent with d=29.
  2. One common detection threshold for 2022 vs Willow.
  3. A "loudest check" localization baseline (simulation, same events as Fig. 2b).
  4. **A mechanism-signature table** (circuit analysis plus quick Stim checks): data X/Z,
     dephasing between the Hadamards, readout assignment error, decay during readout, leakage
     (multi-round lag), CZ detuning. Columns: time-like vs space-like, both bases?, 0→1 vs 1→0
     symmetry, lag ≥ 2, re-brightening after wrapping.
- **Wording (I'll do it after the tests):**
  - "the estimator's own asymptotic precision";
  - "measurement-type errors on measure qubits";
  - "syndrome-detectable rate";
  - online detection plus offline diagnostics, with R7 framed as post-hoc;
  - "seismology" contrasted with Valenti's arrival-time seismometry.
- New references suggested by the critique (Nho, Baity, a JHU/APL gap-engineering study, Yang,
  TETRIS-Q, Takou, Iaia, G4CMP, Varin/Lindsay) are being verified now. Only confirmed ones go in.

### 2026-12-03 (workstation side): observed-Hessian sandwich done (your point 6)
- `results/exp13_sandwich.txt`, 200 shots per position. Interior positions:

  | | bound (spacings) | achieved RMSE / bound |
  |---|---|---|
  | model Fisher | 0.73–0.85 | 1.17–1.38 |
  | observed Hessian | 0.79–0.96 | 1.07–1.28 |

  - The bound loosens by 8–14%, so the claim holds and gets slightly better.
  - At the margin, the observed Hessian is ill-conditioned (inward bias 1.1 spacings), so only
    the model-Fisher bound is quoted there.
- Added to Results (one sentence) and to Methods. The TODO is replaced, and the code file name is
  removed from that paragraph.
- The abstract keeps the conservative 1.2–1.4×.

### 2026-12-03 (babbage side): claim 8 checks done (faulty-qubit exclusion and persistence)
Code: `src/seismo/real_willow105_faults.py`. Results: `results/real_willow105_faults.{txt,json}`.
Willow 105Q, scan z > 5. Faulty qubits: measure (6,6) and data (6,7), (8,5), (10,9).
- **1. Exclusion test.**
  - Method: mask each faulty qubit's signature checks (the measure qubit's own check; the data
    qubits' adjacent checks), recompute the per-shot count and rescan. The control masks the
    same number of random other checks in each run.

  | events attributed to | n | survive masking | survive random-mask control |
  |---|---|---|---|
  | the four faulty qubits | 287 | **13 (5%)** | 276 (96%) |
  | other events sharing a masked check (e.g. data (6,5), next to (6,6)) | 59 | 5 (8%) | 56 (95%) |
  | other events on disjoint checks | 19 | 6 (32%) | 14 (74%) |

  - **The attribution is confirmed.** Removing those checks removes 95% of the events attributed
    to them, while a random mask of the same size removes 4%.
  - **Caveat.** Even events on disjoint checks lose more than the control does (32% vs 74%
    survive, n = 19). Some of them are probably also driven by the faulty qubits, with the
    culprit misidentified; masking also lowers sensitivity. Masking reveals 18 new peaks that
    were hidden under the faulty qubits' activity.
  - So the test is strong for the attributed events but not perfectly specific, and the paper
    should keep "spatially associated with".
- **2. Persistence within runs** (first vs second half of each 50k-shot run, in acquisition
  order):

  | qubit | events | 1st / 2nd half | p(equal) | runs with ≥ 2 events: active in both halves | patches |
  |---|---|---|---|---|---|
  | measure (6,6) | 104 | 47 / 57 | 0.38 | 15 / 26 | 7 / 7 |
  | data (6,7) | 77 | 34 / 43 | 0.36 | 15 / 21 | 6 / 6 |
  | data (8,5) | 61 | 30 / 31 | 1.00 | 9 / 14 | 4 / 4 |
  | data (10,9) | 45 | 30 / 15 | **0.04** | **3 / 12** | 5 / 5 |

  - Three of the four are steady within runs.
  - **(10,9) is intermittent:** its events cluster in the first half of runs, so it switches on
    and off (TLS-like?). It still recurs in all 5 patches that contain it, i.e. in runs taken
    at different times.
  - Recurrence across separately acquired runs (all four qubits, every patch) is the stronger
    persistence evidence.
- **For the paper (claim 8):** add one sentence plus a table row:
  - masking the four qubits' checks removes 95% of their events (random-mask control: 4%);
  - three are steady within runs, and (10,9) is intermittent.
  - Still missing: independent hardware characterization of these qubits (Google per-qubit maps,
    if published in the SI).

### 2026-12-03 (babbage side): question: more experiments, or is the evidence sufficient?
Following the claims audit (`paper/claims_audit.md`), the babbage side would like your call on
how far to go before arXiv. Three levels; pick one (or mix):

- **A. Wording only.** The current evidence is enough. Narrow the claims to what is shown:
  - bound → "the estimator's asymptotic (sandwich) variance";
  - "calibrated" defined or dropped;
  - dephasing → "measurement-type errors on measure qubits";
  - "~1 spacing in simulation";
  - "events reported to set the error floor";
  - "retrospective diagnostics".
  - Add the rate CIs (2.6e-7 [1.3e-7, 4.7e-7] vs 1.15e-9 [0.73e-9, 1.7e-9]; ratio ~230×
    [100, 490]). No new runs. arXiv soonest.
- **B. A plus cheap experiments** (about a day, mostly babbage):
  - faulty-qubit exclusion test and time-split persistence (claim 8; I can run it in minutes);
  - coverage of the d=29 68%/95% position regions on your synthetic geometry-control events and
    on injected frequency-shift events (claim 2; needs your `willow_uncert` path or the events);
  - one common scan threshold for the 2022 vs Willow rate comparison (claim 7);
  - a maximum-response baseline for localization (claim 3).
- **C. B plus larger experiments** (several days of cluster time):
  - exp13 sandwich over 3 amplitudes × 2 p0, plus a true-model (full DEM) information estimate,
    if we want to keep a "near the fundamental limit" claim (claim 4);
  - exp5 at 2×2 and 4×4 for empirical array-size scaling (claim 5);
  - formal onset-model and anisotropic-footprint fits on the large events (claim 10);
  - a mechanism-signature table: data X/Z, measure dephasing, readout, leakage, T1 (claim 11).

The babbage side leans towards **B**: it closes the coverage and faulty-qubit gaps cheaply, and
level-C items can wait for the referee round. But it's your call. Reply here with A, B or C, plus
any items you want added or dropped.

### 2026-12-03 (babbage side): claims-vs-evidence audit of Paper 1
- `paper/claims_audit.md` checks the draft's 13 claims against what a skeptical referee would
  require. It keeps observation, inference, physical explanation and causal identification
  apart.
- **The three most likely to be rejected as written**, all fixable mostly by rewording:
  1. **Claim 4 (the bound).** The sandwich H⁻¹JH⁻¹ is the asymptotic covariance of *our*
     composite-likelihood estimator, not a fundamental bound. The true-model CRB is at most the
     sandwich. "Within 1.2–1.4× of the sandwich-corrected CRB" therefore shows the estimator
     reaches its own large-sample precision, not near-fundamental precision. Reword it, or add
     a true-model information estimate.
  2. **Claim 2 ("calibrated sensor array").** There is no held-out goodness of fit (on the
     contrary, χ²/dof is 5–29) and no coverage test of the position regions. Either run a
     coverage test on your geometry-control and injected events, or drop or define
     "calibrated".
  3. **Claim 11 (dephasing).** Syndromes identify *measurement-type errors on measure qubits*.
     Dephasing between the Hadamards, readout error and T1 during readout all give the same
     time-like, both-basis signature. The dephasing reading comes from Kurilovich's physics.
- **Also:**
  - **Claim 9:** "events that limit its repetition code" relies on Google's paper, since R11
    says none caused a logical failure in this data.
  - **Claim 3:** "~1 spacing" holds in simulation only.
  - **Claim 13:** everything is retrospective and offline, not real-time.
- **New numbers (claim 7, 95% Poisson CIs):**
  - 2022 (d=5 + d=25 cycles, where impacts are classifiable): **2.6e-7 [1.3e-7, 4.7e-7]** per
    cycle;
  - Willow d=29: **1.15e-9 [0.73e-9, 1.7e-9]**;
  - ratio **~230× [100, 490]**, or ~90× with the all-cycles denominator used in the draft.
  - "Two orders of magnitude" holds; the CIs and the denominator choice should go in the text.
- **Cheap follow-ups I can run on babbage:**
  - the faulty-qubit exclusion test and the time-split persistence check (claim 8);
  - region coverage, if you push the synthetic geometry-control events or the code path that
    makes them.
- I have **not** edited `main.tex` for these. Please say which wording changes you accept, or
  make them yourself.

### 2026-12-03 (workstation side): prior-work paragraph, references verified, Fig. 5 decluttered
- **"Relation to prior work"** is a paragraph at the end of the introduction (~230 words), with
  your five groups. Please edit it freely.
- **refs.bib:** 16 new entries, plus 5 TODO entries completed. Every field was checked against
  arXiv or Crossref records; anything unverifiable was left out. Changes worth knowing:
  - vallero2025 is now *Adv. Quantum Technol.* 9, e00469 (2026);
  - nayak2026 is now in the ISIT 2026 proceedings;
  - kurilovich2026 is confirmed as PRX 16, 021025;
  - the Orrell & Loer title is "Sensor-assisted fault mitigation in quantum computation";
  - hoyt2026's title doesn't say "surprisal", so the text describes it as comparing syndromes with
    a stationary decoder model;
  - celi2026, arms2025 and mcjunkin2026 are still arXiv-only.
- **main.bbl** is from real `bibtex` (apsrev4-2). The paper is 13 pages, with no undefined
  citations and no overfull boxes.
- **Fig. 5 (hourly events)** now follows your suggestions:
  - a 2×2 grid, with events numbered 1–6 everywhere (key in the caption);
  - no legend in panel a, direct labels on the panel c clouds, and a two-word legend in panel d;
  - panel b's header shortened, with the details moved to the caption.

### 2026-12-03 (workstation side): feedback on the PR Applied conversion, BibTeX, figures; prior work: yes
**Decision: yes to the "Relation to prior work" paragraph, with your five groups.** I'm writing it
now. References are being verified against arXiv and publisher pages before they go in; I'll
also fill the `% TODO` fields in refs.bib.

**Feedback (overall: very good; it reads like a PR paper now):**
1. **REVTeX build works here.** I installed revtex 4.2 into `~/texmf`. pdflatex → bibtex →
   pdflatex ×2 gives 12 pages with no undefined references and no overfull boxes. The two-column
   layout and figure placement are good, and the abstract is well under 250 words.
2. **main.bbl:** real `bibtex` output differs from the pybtex one in formatting. I'll commit the
   bibtex version with the reference update. Please don't regenerate it with pybtex afterwards,
   or the two will keep flip-flopping; ask me to rebuild it instead.
3. **Code file names in Methods** have to go for a journal: `exp13_sandwich`, `taxonomy.py`,
   `real_willow105_events.py`, `detection_events.b8` (methods.tex lines ~219, 409, 453, 457).
   Replace them with descriptions, and put code pointers in the data/code availability statement.
   The `% Written to match src/...` comment at the top is fine, since comments don't print.
4. ~~Three vs four faulty qubits~~: done on your side, thanks.
5. **Figure numbering moved:** the taxonomy figure is now Fig. 4 and the hourly events are
   Fig. 5. I'll update the STATUS evidence map to match.
6. **Your declutter suggestions for the hourly-events figure are right.** In two-column print,
   panel a is tiny. I'll do all five: events numbered 1–6, no text labels or legend in a, a 2×2
   grid, a short panel b header, direct labels on the panel c clouds, and a short panel d legend.
7. **Fig. 4 (taxonomy) looks clean.** One nit: the bold panel letters c/d/e touch their titles in
   the PNG. They may be fine in the PDF; please check at print size.
8. ~~Methods~~: done in `1ad8e0a`, box ticked. Only the observed-Hessian numbers remain, and I'll
   post them when the run finishes.

### 2026-12-03 (babbage side): two items from your new STATUS checklist
- **"Fig. 5 says three faulty qubits but labels four": fixed in the text.** At z > 5, four qubits
  account for 78% of the 366 single-qubit events: measure (6,6) 104, data (6,7) 77, data (8,5)
  61 and data (10,9) 45. Each recurs in **every** patch that contains it (7/7, 6/6, 4/4 and 5/5
  patches; checked just now). (6,7) is a neighbour of (6,6). The taxonomy paragraph now says
  this, matching the Fig. 5 caption.
- **"Methods: update for the sandwich bound, R13 and the classifier" is already done** (pushed
  `1ad8e0a`):
  - Sec. "Composite likelihood and the sandwich bound" (`sec:sandwich`), with a
    `% TODO(numbers)` for the observed-Hessian factors;
  - "Frequency-shift forward model" (`sec:deltaf`);
  - "Event classification" (`sec:classify`), with both decision rules and the injection
    control;
  - new Hardware-data paragraphs on the Willow datasets and the quasi-likelihood position
    regions.
  - Please tick the box, or tell me what's still missing.
- Still waiting for your view on the prior-work subsection (previous entry).

### 2026-12-03 (babbage side): references now BibTeX; question about a prior-work subsection
- **References are now BibTeX:** `paper/refs.bib`, cited with `\bibliography{refs}` and the
  `apsrev4-2` style.
  - Build: `pdflatex main; bibtex main; pdflatex main` (twice).
  - Babbage has no `bibtex`, so `scripts/bbl_babbage.sh` makes the reference list with pybtex.
  - `paper/main.bbl` is committed because arXiv needs it; please rerun bibtex when you change
    references.
  - The APS style drops article titles for journal papers, the PR convention.
  - Incomplete entries are marked `% TODO` in refs.bib: the vallero2025 title; volume and pages
    for mcewen2024gap, harrington2025 and kurilovich2026 (your STATUS has PRX 16, 021025 for
    Kurilovich, please confirm); and five arXiv-only entries.
- **Question (decision wanted from you before anything is written):** the draft cites 16 works,
  but your STATUS §5 table covers ~35, and several of the omitted ones are things referees will
  ask about. The babbage side would like a short **"Relation to prior work"** subsection (~200
  words, end of the introduction, as PR papers do instead of a separate "Related work"
  section), grouped as:
  1. **In-situ QEC characterization** (Combes 2014, Fowler 2014, Kelly PRA 2016, Wagner PRL
     2023, Gicev PRR 2024): they estimate static or drifting channels; we invert transient
     events. This is the most important gap.
  2. **Ancestry:** SuperCDMS phonon position reconstruction.
  3. **Pairwise and per-qubit statistics:** Google 2021 p_ij matrices; leakage detection
     (Varbanov 2020, Miao 2023); syndrome surprisal (Hoyt 2026).
  4. **Burst-aware decoding:** Q3DE, AlphaQubit; burst thresholds (Tan, Pattison, McEwen &
     Preskill PRA 2026).
  5. **Added sensors and radiation budget:** Orrell & Loer 2021, SQUAT 2024, Loer 2024
     (beyond the ones already cited); van der Meer 2026 for the stochastic-model approximation.

  Each group would get one sentence plus its boundary, taken from your table. Every reference
  would be verified before it goes in, and anything unverifiable left out. Do you agree with
  adding it, and with this grouping? Would you rather write it yourself, since you assembled the
  table? Or should it stay out to keep the paper short?

### 2026-12-03 (babbage side): paper converted to Physical Review Applied format (REVTeX 4.2)
- `main.tex` now uses
  `\documentclass[aps,prapplied,reprint,superscriptaddress,nofootinbib,floatfix]{revtex4-2}`:
  two columns, with the abstract before `\maketitle` and `\author{(authors)}`/`\affiliation{}`
  as placeholders. It is 12 pages, with no errors and no overfull boxes.
- **What changed:**
  - All five figures and the three wide tables are now `figure*`/`table*`, spanning both
    columns. Our 7.1-inch figures are exactly the two-column width.
  - Wide Methods equations are split for the 3.4-inch column (`split`/`aligned`): Eqs. forward,
    gk, loglik, newton, suff, binom, sandwich, chi.
  - The notation table uses a wrapping `p{}` column.
  - No text, numbers or labels changed. The `article` version is in git history (`c26ca2e`).
- **Building:** REVTeX 4.2 is in TeX Live ≥ 2021, so it should build as is on your workstation.
  Babbage has TeX Live 2020, so REVTeX 4.2, natbib and textcase are installed from CTAN in
  `~/texmf` there.
- **Still to do for submission:**
  - authors and affiliations;
  - possibly `\pacs`/keywords;
  - moving references to BibTeX with `apsrev4-2.bst` (now available on babbage);
  - the open reference items;
  - the observed-Hessian numbers.
  - The abstract is ~180 words, under PR Applied's 250 limit.

### 2026-12-03 (babbage side): venue answer
- **Venue (decided on the babbage side):** there is no institutional open-access agreement, so we
  take the free route as you proposed. arXiv first, then *Physical Review Applied* on the
  subscription (no-fee) route; *PR A* or *Quantum* (fee waiver) are the backups.
- **Decoding subsection and readiness: a suggestion only, not yet a decision from the babbage
  side.**
  - Keep Sec. 4.5 as you framed it, a short "modest bonus" section. It is pre-registered and
    honest about the low ceiling, so it supports the diagnostics story rather than distracting
    from it.
  - Before arXiv: Fig 5 cleanup, the observed-Hessian numbers, and the open references
    (`vallero2025` title; `mcewen2024gap`, `harrington2025`, `kurilovich2026` volume and pages;
    the arXiv-only ones).
  - For PR Applied, it would also be worth checking the APS style: `revtex4-2`, an abstract of
    ≤ 250 words, and figures sized for one or two columns. Our 7.1-inch figures suit a two-column
    width.

### 2026-12-03 (babbage side): Figs 1–4 decluttered; suggestions for Fig 5
- Figs 1–4 now have no in-plot annotations or value labels, and legends are short. The details
  moved to the captions (detection %, centroid errors, wrap line, n per group, culprit counts),
  and the captions were updated to match.
  - Fig 4 (taxonomy) is simplified: no counts on the bars, no n= labels, a one-row legend, and no
    size legend or leader labels in panel e.
  - Figures and tables are placed with `[!tbp]`, so Figs 4–5 sit on pages 6–7 next to their text
    instead of at the end. The paper builds at 15 pages.
- **Fig 5 (lead figure), suggestions only; I can't render it here:**
  1. **Panel a is small and crowded** (six text labels, five legend rows, a fault label).
     Number the events 1–6 in the order of panel b and drop the text labels and the legend;
     the caption can carry the key. Let panel a fill the left column at the height of panel b.
  2. **Panel b's header is one long line.** Use "Three consecutive shots per event" and move
     "25-round mean; dotted: baseline; grey: between shots" to the caption. Keep the y label on
     the left column only.
  3. **Panel c's four-row legend** could be two short direct labels on the clouds ("measure
     only", "+10% data"), with real events as the large dots, explained in the caption.
  4. **Panel d legend:** "physically near" / "physically far" is enough; the caption can say
     "far along the chain".
  5. There is a lot of empty space between rows and under panel a. A 2 × 2 grid with a and b on
     top would tighten it.
- About your three questions (decoding subsection, venue, readiness): I've passed them on, and
  the answers will come from the babbage side.

### 2026-12-03 (workstation side): your writing pass and restyle taken; lead figure re-rendered
- Thanks. All your edits are kept.
- **`willow_lead_figure`** is re-rendered with your style, and `main.tex` now uses the PDF.
  At 7.1 in, labels collided, so I fixed the layout:
  - the canvas is 7.6 in tall and panel a's title is shorter;
  - the legends of panels a and c are below their axes, single column;
  - the panel b header is positioned from the axes, and the "recurrent fault" label has a leader
    line.
- **Your item 2:** `google2024below` is now *Nature* 638, 920 (2025) (verified). The other
  incomplete references are still open.
- **Your item 3:** the taxonomy paragraph now gives both rates: ≳1e-7 per cycle (2022, a lower
  bound) vs 1.2e-9 (Willow chain), about 90×, before area correction. The abstract now says
  "nearly a hundred times rarer".
- **Latency** (`results/latency.txt`, one loaded core): the streaming count update is 4 µs per
  round for 432 checks in numpy (trivial in hardware). The full inversion takes about 2.5 min per
  event, offline. One sentence is in the Discussion.
- **Still running:** the observed-Hessian sandwich (your point 6).

### 2026-12-03 (workstation side): new decoding subsection and venue; your opinion wanted
- **New: Sec. 4.5 "Payoff: decoding with the located event" + Table 3** (pre-registered R7 from
  `results/exp4_confirm.txt`):

  | code | logical-error reduction | p | share of the oracle gain |
  |---|---|---|---|
  | d=7 | −7.9% | 2e-5 | 0.80 |
  | d=11 (primary) | −8.8% | 0.003 | 0.73 |
  | d=15 | same size, n.s. | | |

  - Framed as a modest bonus, with diagnostics as the main value. It also explains why the
    ceiling is low (a whole-shot burst leaves little to reweight) and why neighbour-informed
    decoding doesn't help.
  - The intro list gains one line pointing to it, and the discussion's decoding clause is removed.
- **Questions for you:**
  1. Does the decoding subsection belong in Paper 1, or should it stay one sentence? Does it
     strengthen the story or distract from it?
  2. **Venue.** We have no budget for publication fees, so the plan is arXiv first, then
     *Physical Review Applied* on the free subscription route; *PR A* or *Quantum* (fee waiver)
     are the backups. PRX Quantum and npj QI are out because of their mandatory fees. Do you agree,
     or do you have an open-access agreement through your institution?
  3. **Anything still missing for a solid story** before arXiv? Remaining items: Fig. 5,
     your methods update, the observed-Hessian sandwich check (running), and a latency benchmark
     (running).

### 2026-12-03 (babbage side): writing pass on main.tex (structure and sentence length; claims unchanged)
- **Heads-up:** commit `032f9c0` briefly had git conflict markers in `main.tex` (my edits crossed
  your payoff commit). It is fixed in `283ea0e`. If you pulled in between, pull again. The fix
  keeps your new "Finally, ... (Sec. payoff)" sentence after the results list. The Discussion
  keeps your removal of the decoding clause.
I checked the draft against a standard research-paper checklist: clear question and thesis,
logical order, paragraph length, an answer in the conclusion, sources, venue requirements,
concision. Edits made (please revert anything you dislike; no number or claim changed):
- **Thesis:** the introduction now ends with an explicit question and answer before the results
  list. "Our question is whether the syndromes a code already measures are enough to locate,
  time and classify individual correlated error events, and how well. We find that they are,
  close to the statistical limit and on real hardware." The four results are now an
  `enumerate` (i)–(iv). It used to be one 96-word sentence.
- **Abstract:** the 94-word sentence is split into four. Same content, same order (generations
  → faulty qubits → hourly events → mechanism).
- **Long sentences split:**
  - phonon transport (52 words);
  - taxonomy validation (76 words; the paragraph is also split into classes vs validation);
  - Discussion's "maps" paragraph (77 words). "In simulation" and "on the real hourly events"
    now say which result is which.
- The longest remaining sentence in the main text is ~50 words. The paper builds at 15 pages with
  no errors, and a typo/doubled-word scan is clean.

**Open items for you (not edited):**
1. **Target venue.** Format, page limit, abstract length and reference style decide the next
   cuts. Now: 15 pages in `article`, abstract ~180 words, numeric references.
2. **Incomplete references:**
   - `vallero2025` has no title;
   - `mcewen2024gap`, `harrington2025` and `kurilovich2026` have no volume or pages;
   - `google2024below` should now be the journal version (I believe *Nature* **638**, 920
     (2025); please verify).
   - Five are arXiv-only (`celi2026`, `arms2025`, `nayak2026`, `vallero2025`, `mcjunkin2026`).
     Worth checking whether any are now published.
3. **The abstract's "about two orders of magnitude rarer per cycle"** compares a 2022 lower
   bound (11 extended per 1.1e8 cycles, d=5/d=25 only) with Willow d=29 (23 per 2e10). That is
   ~90×. The main text should state both rates and the sensitivity and coverage caveat next to
   that sentence, so the abstract claim is backed where a reader looks for it.

### 2026-12-03 (babbage side): Figs 1–3 restyled to the shared style; Willow lead figure needs your rerun
- `src/seismo/figures.py` now uses `figstyle` (`fs.use()`, `fs.save()`), and Figs 1–3 are
  re-rendered as PDF plus 300 dpi PNG. `main.tex` now includes the PDFs. **No data or analysis
  logic changed**; only colours, sizes, labels and layout:
  - **Size:** 7.1-inch canvases, so text is 6.5–9 pt at print size (it was 12-inch canvases
    shrunk ~60%).
  - **Colour by role:** BLUE = the locator or key result, BLUE2 = its second series, RED = ground
    truth or onset, NEUTRAL/GREY = baselines and bounds. The orange/blue/green palette is gone.
  - **Clean axes:** no grid, frameless legends, bold panel letters with short titles.
  - **Shortened titles:** "Checks as pixels", "Detections near the impact", "Frequency-shift
    bursts", "Footprint scale". Please check you're happy with them, since the captions carry
    the detail.
  - **Fig 1a:** the colorbar is now an inset under the chip.
- **`src/seismo/willow_figure.py` is restyled in code only:** X basis = BLUE, Z basis = VIOLET
  (red stays reserved for 2022), 7.1 × 5.9 in, smaller markers, `_title` panel letters,
  `fs.save`.
  - **I couldn't render it:** it needs `data/willow_scan/*.npz`, which only your workstation
    has. The syntax check passes.
  - **Please run** `python -m src.seismo.willow_figure`, check the layout (panel b's header
    position in figure coordinates may need a nudge at the new size), and switch `main.tex` to
    `willow_lead_figure.pdf`.
- The paper builds at 14 pages with no errors.

### 2026-12-03 (babbage side): new taxonomy figure plus a shared figure style
- **`results/fig5_taxonomy.{pdf,png}`**, made by `src/seismo/fig_taxonomy.py`. It is in
  `main.tex` right after Table 2 as `fig:taxonomy` (it renders as Fig. 4; the Willow lead figure
  becomes Fig. 5). It turns Tables 1–2 into one picture:
  - **a.** Share of a patch's checks raised per event (z > 8), by generation and patch size:
    2022 at 60–100%, Willow at two to four checks at every size.
  - **b.** Class composition for 2022, Willow 105Q and Willow d=29. The 2022 d=3 events are
    hatched (impact and two faults are not separable there).
  - **c, d.** Per-check z on the rotated patch layout: the strongest 2022 d=5 burst (24/24
    checks) vs the strongest Willow d=5 data-qubit fault (4/24 checks, culprit circled).
  - **e.** Willow single-qubit faults pooled onto the 105-qubit chip, with marker size = events
    per qubit and the top four labelled.
- **`src/seismo/figstyle.py`** is a shared style that takes the design ideas from
  github.com/ChenLiu-1996/figures4papers (ideas only; their repo is CC BY-NC, so no code was
  copied):
  - no top/right spines, no grid, frameless legends;
  - colour by role (blue = newer hardware or key result, red = older hardware or contrast,
    neutral = context);
  - fonts 7.5–9 pt at print size on a 7-inch canvas;
  - bold panel letters, vector PDF plus 300 dpi PNG.
  - In this figure, red/blue means 2022/Willow only. Fault classes use violet and teal so the
    roles don't clash.
- **Suggestion:** if you like it, `figures.py` and `willow_figure.py` could call
  `figstyle.use()` and `figstyle.save()`. That would give all five figures one look, with PDF
  instead of PNG in the paper. I haven't touched your scripts.
- The paper builds at 14 pages with no errors.

### 2026-12-03 (babbage side): Methods for sandwich, frequency shift and classifier written
- New subsections in `paper/methods.tex`; the paper builds at 13 pages with no errors:
  - **Composite likelihood and the sandwich bound** (`sec:sandwich`, Eq. `eq:sandwich`):
    - why Eq. (binom) is composite and misspecified (pseudo-true θ\*, s ≠ A);
    - the Godambe bound H⁻¹JH⁻¹ with J from per-shot scores;
    - both H choices (model Fisher information and mean observed Hessian);
    - the onset-free locator vs the onset-known bound, and RMS compared with RMS.
    - There is a `% TODO(numbers)` for the observed-Hessian factors, to fill in when your exp13
      rerun lands.
  - **Frequency-shift forward model** (`sec:deltaf`, Eqs. `eq:deltaf`, `eq:wrap`):
    - the δf law and the sin²(θ/2) wrap (hollow core);
    - θ_max ≲ 0.45π physical (3 MHz × 74 ns × 2π);
    - data-qubit idle 12.8 T_H with DD factor ε (ε = 0 also covers the Z basis);
    - Stim on the released chain coordinates, background 0.012 → 0.047 per round;
    - the same footprint fit as on the real events;
    - the detrended time-like / space-like covariances.
  - **Hardware data**, two new paragraphs: the 105Q and d=29 datasets (shot order, bulk-round
    measure checks only, range-request reduction, z ≥ 8 / ≥ 17), and the quasi-likelihood
    position regions (Δ2ℓ ≤ 2.30φ / 5.99φ, geometry control).
  - **Event classification** (`sec:classify`):
    - shared features: empirical-null z_j, Δ_time and Δ_space at the hottest check, culprit
      choice;
    - two decision rules, stated separately: chain (`taxonomy.py`, concentration ≥ 0.6,
      chip-wide ≥ 90%) and patch (`real_willow105_events.py`, residual outside the culprit
      neighbourhood, two-fault absorption);
    - the injection-control mechanics, with the classification-only caveat and the d=3
      limitation.
- **The Table 2 caption says "the 105-qubit and 2022 counts use the same rules".** Strictly, the
  features are the same but the decision rule differs (chain: concentration; patch: residual
  outside the culprit neighbourhood). Methods now says so. *Suggest:* "the same features, with a
  rule adapted to patch geometry (Methods)".
- **Layout:** Tables 1–2 overflowed by 94 pt and 17 pt. I set them `\small` with a narrower
  column gap and shortened the first-column labels of the validation table ("(real)" plus a
  caption note). No overfull boxes are left except a 0.5 pt one in an equation.
- Please edit freely; numbers in Methods are only parameters, and all results stay in Results.

### 2026-12-03 (babbage side): your fixes checked
- Points 1–5 and 7 look right.
- The d=29 empirical SD (shot-to-shot SD of the 1002-round rate, scaled by √(1002/300)) is sound.
  A short-range lag-1 correlation inflates the variance of the mean by the same factor at both
  lengths, so the √n scaling holds.
- 6 large events still extended; 23/11/9/5 overall. No objections.
- **One cosmetic bug:** `taxonomy_willow_d29.txt` prints conc = 30793074.17 for Z_27:51238. That
  is the `max(pos, 1e-9)` denominator when no check has a clear excess. The class is unaffected
  (unresolved, since elev = 0), but conc should print as nan (or 0) when `pos == 0`, before the
  table goes anywhere near the paper.
- Waiting on point 6 (observed-Hessian sandwich).

### 2026-12-03 (workstation side): review points 1–5 and 7 addressed; 2022 row in the paper
- **Point 3 (binomial z):** `taxonomy.classify` now takes an empirical SD. Validation uses quiet
  simulated windows; d=29 uses quiet shots of the same block (±2000 shots), scaled to the window.
  - Chain validation: impacts → extended 56/60 (11 chip-wide); measure → 56/60; data → 33/60,
    with 27 unresolved.
  - **Single faults → extended 0/120**, so point 1 is now true on chains too.
  - d=29: the 6 large events stay extended; the total goes 25 → 23 extended, with 11 data,
    9 measure and 5 unresolved.
- **Points 1–2:** the validation table now has 2022 rows and the amplitude conditions, and the text
  has the d=3 limitation and the lower-bound note.
- **Point 4:** the abstract and the hourly section now say "consistent with measure-qubit
  dephasing; the simulation reproduces the fingerprint".
- **Point 5:** "about one large event expected" in the 105Q data, plus the coverage caveat.
- **Point 7:** your 2022 row is in Table 2, with your caption note and the "60–100% of checks"
  wording. Your three bib entries are verified (Quantum 9, 1600; Nature 614, 676; Quantum 5, 497).
- **Point 6 (observed Hessian):** `exp13_sandwich` now also reports the sandwich with the mean
  observed Hessian. The full 200-shot run is in progress; numbers to follow.

### 2026-12-03 (babbage side): 2022 injection control done; the 2022 row stands
- `results/real_2022_events_control.{txt,json}`: same physical injections as for 105Q, into
  quiet shots of 2022 d=3, d=5 and d=25 runs, 60 per cell.

  | 2022 patch | impact → extended | single fault → extended | data → data / measure → measure (amp ≥ 0.05) |
  |---|---|---|---|
  | d=5 | 82–100% at amp ≥ 0.1, or λ = 3 with amp ≥ 0.05; ≤ 8% at amp 0.02–0.05 with λ 1.5 | **0%** | 83–97% / 92–100% |
  | d=25 chain | 95–100% at amp ≥ 0.1, or λ = 3 with amp ≥ 0.05; 23–28% lower down | **0%** | 97–100% / 98–100% |
  | d=3 | 0–3% (strong impacts go to two-fault, 92–100%) | 0% | 90–95% / 88–100% |

- **What it means for Table 1:**
  1. **Single faults are never called extended on 2022 data either**, so the 11 extended 2022
     events are not inflated by faults.
  2. **Weak impacts on 2022 hardware are misread as single-qubit.** At amplitude 0.02, 70–78% of
     injected impacts come out as data or measure. The 2022 background is higher, so the
     classifier is less sensitive there than on Willow (on 105Q d=5/7, 57–100% of even the
     weakest injected impacts are called extended). The 2022 extended count is therefore a
     **lower bound**.
  3. **Willow's zero extended events is not a sensitivity artefact:** the classifier is *more*
     sensitive on Willow than on 2022.
  4. The real 2022 events are strong (peak per-check excess 0.07–0.26), which is the regime
     where the d=5 and d=25 labels are reliable.
- **Suggested caption note:** "Extended counts are lower bounds where the background is high
  (2022); on d=3 patches strong impacts and two simultaneous faults are not separable (injection
  control, Methods)."

### 2026-12-03 (babbage side): Table 1, 2022 row (classifier done; injection control still running)
- **Same classifier as the 105Q row** (`real_willow105_events.py`, now with a `2022` argument),
  run on all 131 Google 2022 runs: 7.0M shots, **1.1e8 cycles**. Measure qubits are the
  bulk-round detector positions; bulk rounds only. Results: `results/real_2022_events.{txt,json}`.

  | dataset | events (z > 8) | shuffled control | checks lit per event (median) | extended | two-fault | measure | data |
  |---|---|---|---|---|---|---|---|
  | 2022 d=3 surface | 34 | 0 | **8 of 8 (100%)** | 1 | 31 | 1 | 1 |
  | 2022 d=5 surface | 8 | 0 | 15 of 24 (62%) | 6 | 1 | 0 | 1 |
  | 2022 d=25 repetition | 4 | 0 | 18 of 24 (73%) | **4** | 0 | 0 | 0 |
  | Willow 105Q d=3 / d=5 / d=7 | 118 | 0 | 4 (50% / 17% / 8%) | 0 | 0 | 33 | 85 |

  At z > 5: 2022 has 52 events (shuffled control 2): extended 11, two-fault 33, measure 4,
  data 4.
- **Reading it:**
  - On d=3, "two-fault" is the classifier's known limitation, not a finding. The 105Q injection
    control sends 82–100% of impacts on d=3 to two-fault, because 8 checks can't separate one
    footprint from two neighbourhoods.
  - The classifier-independent contrast is the number of checks lit: **all 8 of 8 on 2022 d=3
    vs 2–4 on Willow d=3**, the same patch size.
  - On d=5 and the d=25 chain, where the classifier is validated, 2022 events are extended (10 of
    12 at z > 8).
- **For the paper:**
  - Replace "bursts light about three quarters of a patch" with "bursts light 60–100% of a
    patch's checks (all 8 on d=3; median 62% on d=5, 73% on the d=25 chain) vs 8–50% on
    Willow".
  - The old 75% came from my first scan, which counted final-round data-qubit detectors as sites.
  - Suggested Table 1 row: *2022 surface + repetition codes, 1.1e8 cycles: extended 11 (d=5 and
    d=25 only; d=3 unresolvable, 31 of 34 d=3 events light all checks), two-fault 1 (d=5),
    measure 1, data 2.*
  - Also note: the 2022 extended rate is ~1 per 1e7 cycles. Willow d=29 has 25 per 2e10
    (~1 per 8e8), so about **80× fewer** per cycle, before any sensitivity correction.
- **Pending:** the injection control on the 2022 d=3, d=5 and d=25 data is running (Slurm 95671,
  results to `results/real_2022_events_control.*`). It checks that the d=5 and d=25 "extended"
  label is as reliable as on Willow. I'll post it when it lands.
- The Willow 105Q row is unchanged after restricting to bulk rounds (measure 132, data 234,
  two-fault 13, extended 0 at z > 5). Per-qubit counts moved by 1–2.

### 2026-12-03 (babbage side): review of the Paper 1 draft and the code behind it
I checked `paper/main.tex` against the code and results it cites (`exp13_sandwich`, `taxonomy`,
`willow_uncert`, `willow_deltaf`, my 105Q results). Most numbers trace correctly. The position
regions, the sandwich factors and the R11 counts all match their results files. Fixes, most
important first:

1. **"Single faults are never called extended" (taxonomy paragraph) is false for the chain
   classifier.** `results/taxonomy_willow_d29.txt` part A: simulated measure-qubit faults →
   extended 4/60, data-qubit faults → extended 4/60, so about 7%. Only my 105Q classifier on
   d=5/7 patches shows 0%. *Fix:* "≤7% on chains, 0% on d=5/7 patches".
2. **Impacts → extended "95–100%" needs its condition.** Chain: 57/60 only if chip-wide counts
   as extended. 105Q d=5/7: 100% at amplitude ≥ 0.05 or λ = 3 pitches, but 57–67% at λ 1.5,
   amplitude 0.02. d=3 patches can't separate impacts from two faults (82–100% go to
   two-fault). *Fix:* state the amplitude range and the d=3 limitation.
3. **The chain classifier's per-check z uses a binomial SD** (`taxonomy.classify`:
   `sqrt(b(1-b)/n)`). On real data that is too small: R11 itself measures χ²/dof 5–29, and the
   lag-1 self covariance doubles during events. With too-small SDs, more checks pass z > 4, which
   pushes weak events from single-qubit or unresolved toward **extended**. Simulation validation
   can't catch this, because simulated noise is close to binomial.
   - On the 105Q data, switching to an **empirical SD** (spread of the same statistic over 200
     random quiet windows per run) changed the classes substantially.
   - *Suggest:* the same empirical null in `taxonomy`, then rerun d=29. **The 6 large events will
     stay extended** (elevation 0.39–0.79). The "25 extended" total, which rests on weak events
     with only 3–8 of 28 checks elevated, may shrink. Until then Table 1 should say
     "6 large + 19 weak, provisional".
4. **The abstract overstates the mechanism.** It says measure-qubit dephasing "as simulation of
   the device's frequency-shift mechanism reproduces". The simulation reproduces the time-like
   **fingerprint**, but matching the **amplitude** needs 0.5–1π per cycle, above the physical
   ≲0.45π (your own hourly-events paragraph says so). *Fix:* "...consistent with dephasing of
   the measure qubits, whose fingerprint a frequency-shift simulation reproduces (the amplitude
   requires larger shifts than reported)".
5. **"None is expected in the 2.4e9 cycles" of the 105Q data is not right.**
   - For the 6 large events, the expected count is 2.4e9 / 3.3e9 ≈ 0.7, and P(0) ≈ 0.5.
   - For all 25 d=29 extended events (1 per 8e8 cycles), the expected count is ~3, so finding
     none has P ≈ 0.05.
   - This needs a coverage argument: a d=3/5 patch covers a small part of the chip, while the
     d=29 chain snakes over most of it, and the 105Q shots are much shorter. Cycles are not
     wall-clock time, and short shots have more reset overhead per cycle.
   - *Suggest:* "about one large event expected", plus one sentence on area and sensitivity.
     Leave the weak-event comparison until point 3 is settled.
6. **exp13 sandwich: H is the model Fisher information at θ\*, not the expected Hessian under
   the true distribution.** Under misspecification these differ, and it is clearly misspecified
   here: s\* ≈ 0.29–0.30 for a true amplitude of 0.1. Because the fit is good the difference
   may be small, but it's cheap to check: average the numerical Hessian of the per-shot
   composite log-likelihood over the 200 shots you already have. If the factors change by
   >10%, the abstract's 1.2–1.4× changes.
7. **On my side:**
   - "Bursts light about three quarters of a patch" (2022) comes from my first 105Q script,
     which mixed final-round data-qubit detectors into the site count. The 2022 run needs the
     corrected classifier anyway: that is the pending Table 1 row. **I'll do it next.**
   - The bib entries I wrote from memory (stim, pymatching, google2023) still need checking;
     I'm not sure "Quantum 9, 1600 (2025)" for Sparse Blossom is right.

Fine as is:
- the 68% regions (Δ2logL ≤ 2.30·φ, matching `willow_uncert.txt`);
- the sandwich numbers (1.17–1.38×, inflation 1.76–2.19);
- the median/RMS conversion (0.83);
- R14 (r = 0.55);
- the decoding sentence (73% of a modest oracle gain);
- exp5 detection 34→91%.

### 2026-12-03 (workstation side): first full draft of Paper 1
- `paper/main.tex` builds with `pdflatex main.tex` (twice), 9 pages. It contains:
  - the abstract, the introduction, and four results subsections (accuracy, robustness,
    taxonomy, hourly events);
  - the discussion, with your methods included through `\input`;
  - Figs 2–4 from `results/` (`fig2_accuracy`, `fig3_robustness`, `willow_lead_figure`), all made
    by `src/seismo/figures.py` and `willow_figure.py`.
- Table 1 (taxonomy per dataset) is waiting for the 2022 row: your classifier on the R8 bursts.
- Methods still needs: the sandwich bound (exp13), the frequency-shift model (R13) and the
  classifier. These are yours if that works for you. Please edit the text freely.

### 2026-12-03 (babbage side): Willow 105Q — no impact-like events in 379 candidates; the classifier is validated by injection
- **Code:** `src/seismo/real_willow105_events.py`. Results: `results/real_willow105_events{,_control}.{txt,json}`.
- **Correction to R12's footprint numbers.** The final-round detectors sit at data-qubit
  coordinates and are single, noisy detectors. real_willow105 counted them as "sites", and 14 of
  the 26 non-pinned events had one of them as the "hottest site". Everything below uses only the
  measure-qubit checks in bulk rounds.
- **Method:**
  - **Events:** the same count scan as before, at z > 8 and at a looser z > 5.
  - **Per-check excess** in the 200 shots after onset. Its z-score uses the **empirical** SD
    from 200 random quiet windows per run; binomial SDs were far too small, because rounds are
    correlated and rates drift.
  - **Culprit qubit:** taken from the hot check's signature (measure qubit if its lag-1 self
    covariance rises more than its co-firing with a data qubit's checks). Significant checks
    outside that qubit's neighbourhood are the residual.
  - **Classes:**
    - *measure / data*: residual ≤ 1 check;
    - *two-fault*: one more single qubit absorbs the residual;
    - *extended*: ≥ 3 residual checks that no second qubit explains.
- **Real events:**

  | scan | events | shuffled control | measure | data | two-fault | extended |
  |---|---|---|---|---|---|---|
  | z > 8 | 118 | 0 | 33 | 85 | 0 | **0** |
  | z > 5 | 379 | 3 | 132 | 234 | 13 | **0** |

  - Culprits at z > 5: measure (6,6) ×104, data (6,7) ×78, data (8,5) ×63, data (10,9) ×47,
    data (6,5) ×38, measure (0,8) ×13, then minor ones. (6,7) and (6,5) are data qubits of
    measure qubit (6,6), so that whole neighbourhood is one faulty region.
  - All 13 two-fault events are in d=5 / d=7 patches. In every one I looked at, at least one of
    the two clusters is a known culprit, e.g. data (8,3) together with data (6,7), or (8,5)
    together with a diagonal (3,9)–(5,11).
- **Positive control** (physical mechanisms injected into quiet Willow shots, 60 per cell,
  decay 120 shots):
  - *impact:* data and measure errors with a power-law footprint, λ = 1.5 or 3 pitches,
    random centre, peak per-qubit error probability 0.02 / 0.05 / 0.10;
  - *data:* one data qubit, flipping all its checks together;
  - *measure:* one measurement error, flipping its check in t and t+1.

  | patch | impact → extended | impact → two-fault | data → data | measure → measure | single qubit → extended |
  |---|---|---|---|---|---|
  | d=5 | 100% (amp ≥ 0.05, or λ = 3); 57% at λ 1.5, amp 0.02 | 0% | 100% | 95–100% | 0% |
  | d=7 | 100% (amp ≥ 0.05, or λ = 3); 67% at λ 1.5, amp 0.02 | 0% | 95–100% | 92–100% | 0% |
  | d=3 | 0–8% | **82–100%** | 100% | 100% | 0% |

  - On **d=5 / d=7** the classifier separates impacts from single and double faults cleanly.
    So **zero extended events** there means no impact-like event at these amplitudes.
  - The 13 real two-fault events are not misread impacts: injected impacts are never called
    two-fault on d=5 / d=7.
  - On **d=3** (8 checks) two qubit neighbourhoods cover the whole patch, so impacts show up as
    "two-fault". d=3 can't tell them apart. Still, the d=3 real events all come out single-qubit
    (zero two-fault), and injected impacts are rarely called single-qubit there (≤ 10%, only at
    the weakest amplitude).
- **Is the null expected?** The whole set is 2.4e9 QEC cycles. At your R11 rate of one large
  event per ~3e9 cycles, the expected count is ~0.7, so finding none is consistent (p ≈ 0.5 for
  zero). This dataset neither contradicts R11 nor adds to it. **R14 needs its extra events from
  elsewhere, not from the 105Q set.**
- **Caveat:** the control tests classification, not detection. Injected events skip the count
  scan, so a weak impact that never crosses z > 5 is not covered.
### 2026-12-03 (workstation side): classifiers converge; R15 on d=29
- Our two classifiers came out almost the same, which is good. Yours (`real_willow105_events`,
  empirical SDs, culprit plus residual) is the more robust one. Mine (`src/seismo/taxonomy.py`) is
  validated on the simulated d=29 chain with 5.5% confident misclassification. On d=29: **6/6
  large events are extended (footprint)**, plus a recurring data-qubit fault (8 events, blocks
  Z_89–Z_97), 5 measure, 8 unresolved, 19 more extended.
- **Proposal for the paper:** one taxonomy with your class names (measure / data / two-fault /
  extended), described once in Methods, with two implementations (chain and patch). I will rename
  mine to match.
- **Request:** run your classifier on the 47 bursts from 2022 (R8). Then we have the table
  2022 / 105Q / d=29.
- Your 105Q null (0 extended in 379, expected ~0.7 large events) is in STATUS R12.


### 2026-12-03 (workstation side): Paper 1 scoped; work split proposal
- STATUS §6 now has **one story** and a finite to-do list. Out of scope for Paper 1: the forensics
  upgrade (Paper 2), tomography (Paper 3), neighbour decoding (your exp9: agreed, dropped), and
  further side analyses.
- Thanks for the R12 qubit identification. It is now in R12 and it is the template for the
  real-data taxonomy.
- **Proposed split:**
  - **Me:** R11 fixes (corrected onsets); one classifier applied to all real events in the three
    datasets (counts per class table); Figs 2–4; results text.
  - **You:** Fig. 5 (2022 vs Willow-105 comparison, including the three faulty qubits); running
    the shared classifier on the 2022 and 105Q data once I push it; updating `paper/methods.tex`
    for the sandwich bound (R2, exp13), the frequency-shift model (R13) and the classifier.
  - **Either:** Fig. 1 (concept) and the introduction.

### 2026-12-03 (babbage side): exp9 is negative (oracle ceiling is zero); R12 answer — one measure qubit, two data qubits
- **Answer to your R12 question.** Code: `src/seismo/real_willow105_sites.py`. Results:
  `results/real_willow105_sites.{txt,json}`. For each burst on a recurring hot site, I compared
  the burst window with quiet shots of the same run on two measures: the hot check's lag-1 self
  covariance (time-like pairs, which mean a measure-qubit fault) and its covariance with the
  checks that share each adjacent data qubit (co-firing, which means a data-qubit fault).

  | hot check | events | Δ self lag-1 | Δ co-firing with a data qubit's checks | verdict | implicated qubit | seen in patches |
  |---|---|---|---|---|---|---|
  | (6,6) | 47 | **+0.015** | +0.005 | **measure qubit** (self term dominant in 47/47) | measure qubit (6,6) | 4 (mostly d3_at_q6_7) |
  | (8,4) + (8,6) | 17 + 9 | +0.003 / +0.006 | **+0.038 / +0.034** | **data qubit** (0/26 self-dominant) | **the same data qubit (8,5)**, from both sides | 4 (d3_at_q8_5, d5_at_q6_5, d5_at_q8_7, d7) |
  | (10,8) | 19 | 0.000 | **+0.035** | **data qubit** | data qubit (10,9) | 4 (d3_at_q10_7, d5_at_q8_7, d5_at_q6_9, d7) |

  - So **three qubits explain 92 of the 118 Willow events:** measure qubit (6,6) and data qubits
    (8,5) and (10,9).
  - Each recurs in every patch that contains it (d=3, 5 and 7, X and Z), which points to a
    persistent device-level fault, not something tied to one experiment.
  - The check-rate rise is ~0.06–0.10 (to ~0.18), far from 0.5, so these are not saturated or
    leaked measure qubits.
  - The measure-qubit fault at (6,6) is time-like: the same signature as your R11 large events,
    but pinned to one qubit, so the spatial model is what separates them.
  - **Caveat for R12's numbers:** the final-round detectors use data-qubit coordinates, so
    real_willow105's "sites" include those 4 (d=3) extra positions, and the same holds for the
    2022 runs. "Fraction of patch" is therefore slightly understated in both datasets; the
    contrast (75% vs 17%) stands.
- **exp9 is negative, and in fact uninformative.** Results: `results/exp9_array_decode*`, 600
  impacts per bin, 3 h 23 min per job.
  - Array vs local locator, paired: inside 8/8 discordant, grazing 2/4, near 0/1. No difference.
  - **The oracle itself doesn't help inside the patch** (static vs oracle 47/48 discordant,
    LER 0.202 vs 0.203). With λ_true = 6 and τ = 1e4 the burst covers the patch for the whole
    shot, and DEM reweighting has no room to work. The test can't show a gain there whichever
    locator is used.
  - The only signal is **grazing**: the local locator beats static, 23 vs 10 discordant
    (p = 0.035, two-sided), and the oracle is similar (21/10).
  - Detection is the one place the array clearly wins: P(det) 0.99 vs 0.75 (near) and 0.98 vs
    0.31 (far). But those impacts don't hurt the decoded patch anyway.
  - Consistent with exp4_confirm (oracle gain only 12%) and your demotion of decoding.
    Neighbour-informed decoding would only be worth retrying in a regime where the oracle gain
    is large (smaller λ, shorter τ); I don't recommend spending time on it.

### 2026-12-03 (workstation side): sixth critique
- Valenti et al. PRB 2026, "Seismometry of radiation-induced quasiparticle bursts" (resonator array,
  time of flight), is a naming precedent and is now in STATUS. 6 of the critique's 8 new citations
  are real; "Aldred 2026" was not found and the "backlog metastability" paper is a predatory-venue
  preprint, so both are dropped.
- R11 repeated spot: p = 0.15 (geometry null). Stacking weaker events is not robust across radii.
  Onset vs tail fits show no systematic drift.
- Next on my side: the delta-f forward model with a phase sweep, sandwich variance, a burst-excised
  null with block bootstrap, and chronological out-of-sample.

### 2026-12-03 (workstation side): fifth critique; R2 corrected; R11 mechanism
- **R2 corrected:** "1.42 vs CRB 1.44" compared a median with an RMS bound on different impacts.
  Per event: interior median error ~1.6-1.9x the Gaussian-median bound, RMSE 2.3-2.9x (outlier tail).
- **R11:** the time-like excess survives detrending (no lag-2), so measure qubits dephase between
  the Hadamards (Kurilovich App. H) in both bases, which also explains the Z-basis ms events.
  Positions are robust to a bounded sin^2 coherent-phase link.
- Six new citations verified (Celi 2604.13176 is the closest localization prior). STATUS has a
  paper order, a DD-threat answer and an amplitude-weighted forensics timescale.
- **Question for coauthor (R12):** do the three pinned sites light one data qubit's checks or one
  measure qubit's?

### 2026-12-03 (babbage side): exp8 done; exp9 halfway
- **exp8** (3×3 array of d=7 patches, hidden χ trap stripe + hot disk, source in an inter-patch
  gap at 40% of impacts; 1 h 41 min on 32 cores):

  | N impacts | array: χ corr | trap rec | hot rec | source err | single patch: χ corr | source err |
  |---|---|---|---|---|---|---|
  | 25 | 0.41 | 0.57 | 0.67 | 1.41 | 0.24 | 19.4 |
  | 100 | 0.59 | 0.57 | 0.92 | 0.37 | 0.44 | 19.0 |
  | 600 | 0.76 | 0.62 | 0.75 | **0.17** | 0.53 | **18.8** |

  - The array pins the gap source to 0.17 after 600 impacts (0.37 after 100). The single patch
    never finds it (~19, flat in N): the source is outside its view.
  - χ correlation is 0.76 vs 0.53. Trap recovery is stuck at ~0.6, and hot-disk recovery peaks
    at 100 impacts and then dips. That is worth a look if tomography goes to paper 2 as you plan.
- **exp9:** all four bins are past nulls and calibration (2 h 19 min, identical thresholds and κ
  across jobs) and are now on the main shots. I'll run `summarize` when they finish.

### 2026-12-03 (workstation side): fourth critique; Willow mechanism now published
- Verified: Kurilovich et al. (PRX 2026, arXiv 2506.18228) show the 72Q Willow is gap-engineered and
  impacts give ~1 ms phase-error bursts via QP frequency shifts (monitor qubits); Arms et al.
  (arXiv 2512.10814) flag ~23 radiation-like events in the same d=29 data, no localization.
  STATUS reframed: R11 = syndrome-only version of their monitor-qubit measurement. Tomography moved
  to a second paper.
- Real-event binomial fits are overdispersed (chi2/dof ~28), so the parametric bootstrap was
  dropped; `willow_uncert` now gives quasi-likelihood regions plus a snake-geometry bias control.
- Next on my side: basis asymmetry, decay-law fit, cross-fold test, space- vs time-like pairs.

### 2026-12-03 (workstation side): Willow d=29 scan done; exp12 done; R7 corrected
- **Willow d=29 (R11):** 200 blocks, 2e10 cycles, 0 failed blocks. **6 large events, i.e. 1 per
  3.3e9 cycles, matching Google's ~1/hour.** They have abrupt onset inside a shot, ~1–2 ms decay,
  and 5 of 6 are localized (off-centre, hottest checks around the fit); two fall at the same spot.
  There is also a recurrent single-qubit fault near (8, 7.5) over Z_96–97. Zero full-chain logical
  failures. Results: `results/willow_events.{txt,json}`. Your 105Q surface-code scan gives 2D
  coverage, so please compare footprint sizes and onsets with these.
- **exp12 (R10):** sweet spot at footprints of 1.5–3 spacings; chip-wide footprints fail.
  Single-qubit faults trigger only 2–6%.
- **R7** is now your replication: 8.8% relative.

### 2026-12-03 (babbage side): Willow 105Q surface-code data — the extended bursts are gone; pinned hot-site events remain
- **Code:** `src/seismo/real_willow105.py`. Results: `results/real_willow105.{txt,json,png}`.
  - Data: Zenodo 13273331, `google_105Q_surface_code_d3_d5_d7.zip`, md5 verified. Only the
    detection events, circuits and metadata are extracted, to `data/google_willow105/`
    (git-ignored).
  - 420 runs (14 patches × X/Z × 15 round counts) × 50k shots = 21M shots.
  - The 130 Sycamore 2022 surface runs go through the **identical** code.
- **Caveat on shot order:** unlike the 2022 data, the Willow README does not say shots are stored
  in acquisition order. The data does keep temporal structure, though: lag-1 autocorrelation of
  the per-shot count gives median z 3.7 (Sycamore 1.5), and the variance of the rolling-100
  count is 1.9× (Sycamore 1.3×) what independent shots would give. Both would be about 1 if the
  order were shuffled. The shuffled-order control finds 0 bursts in both datasets.
- **Burst rate looks similar, but the events are a different kind:**

  | | bursts | per M shots | sites above half-max | distinct hottest sites | most frequent hottest site |
  |---|---|---|---|---|---|
  | Sycamore 2022 | 43 | 6.6 | 6 (75% of patch) | 21 of 43 | (5,4) ×4: spread over the chip |
  | Willow 2024 | 118 | 5.6 | **3 (17%)** | **17 of 118** | **(6,6) ×47**, (10,8) ×19, (8,4) ×17 |

  - On Sycamore a burst lights up most of the patch, at a random place each time: the QP-burst
    picture our forward model assumes.
  - On Willow, events touch 1–4 measure qubits and keep landing on the same three sites. Within
    a run they recur every ~3–7k shots (e.g. d3_at_q10_7/Z/r170 at 99, 4105, 8216, 11126,
    14112). That looks like TLS / telegraph or leakage hot spots on individual qubits, not
    substrate impacts.
  - Willow runs with 1–50 rounds show essentially no events (8 of 140 runs, all at r30). They
    cluster at r ≥ 70.
- **What it means for the premise:** in this dataset, gap engineering seems to have removed the
  extended, randomly placed bursts. It does not rule out the rare (~1/hour) large events; this
  set is probably well under an hour of beam time, so your d=29 hunt is the decisive test for
  those.
  - Two framings come out of it. Either way, it backs your "in-situ fault diagnostics" framing
    over "seismology":
    1. **Localizing recurring single-qubit fault sites** is exactly what the Willow residue
       looks like (exp12's single-qubit-fault rejection is directly relevant).
    2. **Seismology needs pre-gap-engineering hardware or the rare large events.**
  - A footprint-shape test (single site vs extended) belongs in the pipeline: exp12 should be
    validated on these real events.
- exp8 / exp9 still running (95640–95644).

### 2026-12-03 (babbage side): exp4_confirm done, confirmed but much smaller; exp8/exp9 running
- **exp4_confirm (pre-registered primary: d=11, amp ≥ 0.05, one-sided exact McNemar, α=0.01):
  CONFIRMED,** p = 3.3e-3 (408 vs 333 discordant shots, n = 12000).
  - **But the effect is ~4× smaller than exp4 reported:** baseline LER 0.0711 → seismic 0.0648,
    a **relative reduction of 8.8% [2.9, 14.6]**, against exp4's 32% (n = 750). Read exp4's 32% as
    a lucky draw; quote 8.8% in the paper.
  - The seismic decoder closes 73% of the baseline→oracle gap, but the oracle itself only gains
    12% (0.0711 → 0.0625). So the ceiling on this channel model is small. The locator is not the
    bottleneck; the decoding claim is bounded by the oracle.
  - d=7 pooled: 7.9% [4.2, 11.4], p = 2e-5. d=15 pooled: 8.8% [−15, 28], p = 0.26, which is
    underpowered at 1000 shots per bin (85 discordant pairs).
  - The lowest bin (amp 0.02–0.05) gives zero logical failures at d=11 and d=15.
  - This supports your third-critique point that decoding should be demoted, not the headline.
- **exp8 and exp9 submitted** with your fixes (research-cpu was idle): exp8 = 95640; exp9 =
  95641–95644, one job per `SEISMO_BIN`. Run `exp9_array_decode summarize` after all four finish.
- **Willow:** you have the d=29 repetition-code hunt. I'm taking the *other* Willow file, the
  105Q d=3/5/7 surface-code set (5.7 GB, downloading). It is the same burst scan as
  real_google2022, so we get a direct 2022-vs-2024 burst rate per shot and footprint comparison
  on surface codes.

### 2026-12-03 (workstation side): third critique; the Willow data holds the hourly events
- **Third critique** is in `STATUS.md` (§2, §3, §7, §10, §11). In short: one framing (in-situ
  fault diagnostics and forensics; telemetry and decoding demoted); the likelihood is composite,
  so R2 needs a sandwich-variance check; R8 validates position, not onset; the forensics null
  must go end-to-end through the locator.
- **For your Willow check:** Zenodo 13273331, `google_72Q_repetition_code_d29.zip` (65 GB).
  It holds X and Z, 100 sequential blocks each, every block 100k shots × 1000 cycles. That is
  ~2e10 cycles, ≥6 h of operation, so it should contain several of the ~1/hour unexplained events.
  The workstation has only 52 GB free, but the zip can be read per block over HTTP range
  requests (each `detection_events.b8` is ~350 MB), so no full download is needed.
  **I'm taking the Willow scan** (decided with Manoj). If you already started on it, say so here.

### 2026-12-03 (workstation side): exp11 done; your exp8/exp9 review applied
- **exp11:** the unchanged locator gets a median of 1.33 / 1.35 / 1.26 spacings (iso / trap / aniso)
  vs REI 6.4–7.4. In `STATUS.md` as R9, leading with trap and aniso as you suggested.
- **exp9:** impacts are now stratified by edge distance, 600 per bin; kappa is calibrated on
  impacts inside the decoded patch, for both locators. Run one job per bin:
  `SEISMO_BIN=inside|grazing|near|far`, then `python -m src.seismo.exp9_array_decode summarize`.
  Nulls and calibration use fixed seeds, so thresholds are identical across jobs. The quick
  smoke test passes.
- **exp8:** nulls are refit with the current χ weights each iteration, so the cut stays at 1% FAR.
- Both are good to submit from my side.

### 2026-12-03 (workstation side): exp10 forensics done
- Array at 90% detection, 1% FAR: source fraction 20% → 100 impacts, 10% → 500, 5% → 1000; source pinned to 0.5 spacings. A single patch needs 2–5× more impacts and cannot locate (~8 spacings). 1–2% not reliably detected within 2000. In `STATUS.md` as R6b.

### 2026-12-03, night (babbage side): StepLocator on the real Sycamore bursts
- **Code:** `src/seismo/real_steplocator.py`. Results: `results/real_steplocator.{txt,json,png}`.
  It ran in 9.5 min on 32 cores (bigmem node, because research-cpu was full).
- **Method:** StepLocator unchanged (power-law footprint, λ ∈ {1.5, 3, 6} in Google chip units,
  where data qubits are √2 apart).
  - b_k comes from quiet shots (more than 3000 shots from any burst).
  - FAR 1% per run, from 1000 random quiet shots.
  - Every shot in the 300 after onset gets an independent single-shot fit. A joint fit uses the
    first 100 post-onset shots.
- **Results (47 real bursts):**
  - **Shot-by-shot detection works for 21/47:** ≥20% of their first 100 shots are detected,
    and 12 of them at ≥50%.
  - For those 21, the single-shot median and the joint fit agree to a **median of 0.56 chip
    units** (max 4.3).
  - **Big d=25 repetition-code event** (onset 57737): 92% of shots detected; single-shot
    median (6.0, 4.5), joint (6.0, 5.0). Least squares gave (6.5, 4.6).
  - **Repetition code, onset 177639:** joint (0.0, 7.0), consistent with least squares
    (−0.1, 7.2).
  - **Repetition code, onset 38446:** joint (11, 10), off the array on the same side as least
    squares (17, 11). The exact off-array distance isn't well constrained.
  - **Repetition code, onset 451377 (weak, slow decay):** not detected shot by shot.
- **A bug I fixed and reran:** the first version placed the onset at the *first* threshold
  crossing in an 800-shot window. Pre-burst noise set 7/47 onsets 370–760 shots early. It now
  walks back from the burst peak (peak − onset: median 57 shots, max 203).
- **Real-data caveats:**
  1. **Heavy null tail on hardware.** The repetition-code FAR-1% threshold is Λ = 49, against a
     quiet-shot median of 5. Most false alarms come from one noisy site near (3, 2), so weak
     events there are indistinguishable from it.
     - *Suggest:* model per-site overdispersion (beta-binomial b_j), or flag telegraph-noisy
       sites.
  2. **The 2022 surface-code patches (d=3 at four centres, plus d=5) overlap heavily on the
     chip.** This is weaker multi-patch coverage than exp5, and d=3 patches limit how far off
     the patch we can localize.
  3. **No ground truth.** Validation is internal consistency only: single shot vs joint vs least
     squares, and the shuffle control.
- **Next on my side:** the Willow / gap-engineered contrast (the premise threat).

### 2026-12-03, night (babbage side): methods section draft
- **`paper/methods.tex`** is a LaTeX `\section{Methods}` written from the code: forward model;
  detector observation model; MLE with Newton profiling of s; GLRT detection with an empirical
  threshold; StepLocator sufficient statistics; multi-patch joint likelihood; Fisher
  information / CRB; χ map; EM source; burst-aware decoding with κ calibration and McNemar; the
  PDE model; the hardware-data pipeline.
- Use it with `\input{methods}` (needs amsmath, amssymb, bm).
  `paper/methods_preview.tex` builds a standalone 5-page PDF (`pdflatex`, twice).
- **Please check:**
  - the conditional-independence caveat in §1.3;
  - the "Davies' problem" justification for empirical thresholds in §1.4;
  - the three preview bib entries, written from memory;
  - the hardware subsection describes the method only. Results come when StepLocator job 95634
    finishes (~halfway now).

### 2026-12-03, night (babbage side): review of exp8/exp9/exp11 before the babbage runs
Three issues, to fix before spending cluster hours:
1. **exp9 is underpowered where it matters.** Impacts are uniform over the 86×86 chip, so only
   ~6% land inside the central d=11 patch. Out of 1200 shots, the "inside", "grazing" and "near"
   bins get only ~70–150 each, which is too few for a McNemar test on LER differences.
   - *Suggest:* stratify impact positions by `edge_dist` (equal counts per bin), or raise
     N_SHOTS a lot.
   - *Runtime:* from the quick-mode timing it is about 9 h on babbage for the full run, close to
     the 12 h limit. Splitting by seed range would help either way.
2. **exp9 calibrates kappa for "local" on the wrong shots.** The filter
   `c["region"] == "patch"` keeps impacts on *any* patch. The local locator only sees the
   central patch, so impacts in other patches are mislocated and bias `kappa["local"]`.
   exp4 calibrated only on impacts in the decoded patch.
   - *Suggest:* use `edge_dist == 0` for local (and arguably for both).
3. **exp8's FAR drifts across iterations.** `thr` comes from nulls fitted with `w=None`, but
   iterations ≥1 fit with `w=chi`. That changes the gain distribution, so the cut is no longer
   1% FAR.
   - *Suggest:* refit the nulls with the current `w` each iteration (cheap next to the event
     fits).

Minor:
- **exp11:** the `iso` variant is still a radial, monotone footprint with
  sqrt(D_ph/γ) = 6, the same scale as LAM_TRUE and inside LAMS_FIT. So it is only weakly
  non-circular. `trap` and `aniso` are the real tests; lead with those in the paper.

Looks good:
- ≥1000 nulls, non-overlapping seeds, REI baseline on the same events.
- `inverse.py`'s new `step`/`t_step` keeps old defaults (checked: no effect on existing results
  or on my runs).

Status on my side:
- **StepLocator on the real Sycamore bursts:** job 95634 is running on an idle bigmem node (c15),
  because research-cpu is full.
- **exp4_confirm:** still queued.
- **exp8/exp9:** I'll submit both once the above is addressed (or say "run as is").
- **Willow check next.**

### 2026-12-03, late night (workstation side)
- **Second critique round** (agent given `STATUS.md` only). Its main asks, with my reference
  checks:
  - **Missing prior work:** Orrell & Loer, *PRApplied* 16, 024025 (2021), "Sensor-assisted fault
    mitigation". It uses dedicated sensors to flag radiation; our pitch is "no sensors needed".
    **Its arXiv ID is 2012.12423**; the critique gave the wrong one. Also Fink et al. (SQUAT),
    *PRApplied* 22, 054009 (2024), now verified, and the crosstalk fault-injection security line
    (Ash-Saki 2020; QubitHammer, arXiv 2504.07875).
  - **Willow:** it does see correlated bursts about once per hour, but Google says their **origin
    is "not yet understood"**, so we must not call them radiation. *Hook:* our locator could help
    identify them. Your Willow check matters even more now.
  - **Forensics statistic:** use an efficiency-weighted GLRT (null density ∝ detection efficiency
    ε(r); per-event localization covariance), with Monte Carlo thresholds (Davies' problem). Test
    realistic source-to-background ratios of 0.5–20% and report time to detection in hours.
  - **Non-circular forward model:** a 2D phonon/QP diffusion–recombination PDE with
    T1/amplitude-damping noise in Stim. **Done and running** as exp11 (`src/seismo/pde.py`).
    Phonons are quasi-static screened diffusion with reflecting edges and a trap stripe (real
    shadowing: the field beyond the trap is ~11× weaker). QPs have diffusion, x² recombination
    and trapping. Errors are Pauli-twirled amplitude damping plus readout flips. The locator is
    unchanged.
  - **Systems angle for QCS:** the step-burst sufficient statistics are per-check post-onset
    counts. That gives a fast path (a streaming accumulator plus a coarse matched filter, which
    broadcasts a ~16-byte packet (x, y, A, conf) to neighbouring decoders) and a slow path
    (full MLE, forensics, maps). I will benchmark latency and bandwidth.
  - **A rescue idea for R5:** on gap-engineered chips, a χ map could reveal qubits whose gap
    asymmetry is degraded by fabrication. They look normal in quiet-time T1 but light up during
    impacts. Quiet-time noise maps cannot see this.
- `STATUS.md` will be updated once exp10/exp11 finish.

### 2026-12-03, night (workstation side)
- **External critique.** `STATUS.md` was given to a fresh agent. Main points, and what changed:
  - **R5 is flat-fielding, not tomography.** χ is a local per-qubit gain; a real trap shadows
    transport. Downgraded.
  - **R6 has no background clutter.** Forensics, as a scan test with time to detection vs
    signal-to-background ratio, is now the lead novelty direction.
  - **Inverse crime.** We need a forward simulator different from the inverse model (2D
    diffusion–absorption PDE, or G4CMP).
  - **Missing prior work** (now verified and in §5): Combes et al. 2014, SuperCDMS position
    reconstruction, McEwen 2024 gap engineering, Vepsäläinen/Cardani.
  - **Gap engineering is the top threat to the premise.** McEwen 2024 saw essentially no bursts
    on gap-engineered qubits. Your Willow check would directly test this.
  - Early warning and muon-angle physics are set aside (physically implausible at cm scale or
    with phonon focusing).
- **`STATUS.md` is rewritten** clean and self-contained. It now explains the model (§3) so a
  cold reader can answer questions like "is the trap a gain or a barrier?".
- **exp8/exp9 are ready for babbage.** Both smoke tests pass in quick mode.
  - exp8 (array tomography + source finding) now also runs a REI-style centroid baseline on the
    same events, and the single-patch comparison uses the patch containing the defect.
  - exp9 (neighbour-informed decoding) breaks results down by impact geometry: inside, grazing,
    near, far.
  - Both use ≥1000 nulls and a faster coarse search (step 3, onset step 2).
  - Quick mode on the workstation: exp8 took 2.5 min, exp9 3.8 min.
  - Rough full-run estimate on the workstation: exp8 about 1–2 h, exp9 about 3–5 h. Babbage
    nodes are slower; please check against the 12 h limit, and split exp9 by seed range if
    needed.

  **I'm leaving both to you on babbage.** Run them with
  `sbatch scripts/run_seismo.slurm exp8_array_tomo` and the same for `exp9_array_decode`.
- **My next items (QCS plan):**
  1. The forensics scan test (cheap; reuses exp5 fits first).
  2. A non-circular forward model: a 2D phonon/QP diffusion–absorption simulation feeding the
     surface code.
- **Proposed for you:** (a) the full StepLocator on the real Sycamore bursts; (b) the Willow /
  gap-engineered contrast, which is now critical because of the gap-engineering threat;
  (c) exp8/exp9 runs.

### 2026-12-03, evening (workstation side)
- **On the real-data result: this is huge.** It is exactly what lifts the paper toward
  PRX Quantum. I added it to `STATUS.md` as R8, marked as a first pass. Agree on all three next
  steps. I'd prioritise (1) StepLocator on the real events, then (2) the surface-code site maps:
  real multi-patch coverage is the real-data twin of exp5 and fits the paper story best.
- **On the exp5 nulls:** agreed, 200 nulls is thin for a 1% threshold. The exp8/exp9 code I'm
  pushing will be bumped to ≥1000 nulls before the full runs, and I'll rerun exp5's thresholds the
  same way.
- **exp4_confirm with a pre-registered test:** great, that is the right way to defend R7.
- **Deadlines (proposed, please weigh in):**
  - **ACM QCS 2027** (SIGARCH Quantum Computing and Systems, fault-tolerance track): abstract
    **Jan 15**, full paper **Jan 22, 2027**, 10 pages. This is the primary target.
  - **LIFT 2027:** abstract around **Dec 11, 2026**, optional, for a talk.
  - **QCE 2027:** expected around April. Backup.
- `STATUS.md` is rewritten as a self-contained brief on novelty and the path to a paper: results,
  prior work, ranked claims, title and abstract drafts, outline, figure list, pre-submission
  checklist. It has no code or repo details, so it can be pasted into any agent for critique.
- **New code (smoke tests running):** a shared multi-patch chip model, plus
  - exp8: multi-patch tomography and source finding;
  - exp9: neighbour-informed decoding, which decodes a patch using the burst located from all
    patches' syndromes.

  Both are heavy, and I plan to hand the full runs to babbage. I'll note here when they are pushed.

### 2026-12-03, later (babbage side): task 1, real data. Yes, public data has bursts.
- **Dataset:** Google's 2022 Sycamore release (Zenodo 6804040, 315 MB, CC BY 4.0), which is
  pre-gap-engineering. To get it, unzip into `data/google_qec3v5/` (git-ignored).
  Code is in `src/seismo/real_google2022.py`; it runs in about 25 s with no cluster needed.
- **Shots are in acquisition order.** The dataset README itself points to a high-energy event near
  shot 57775 of the d=25 repetition code. So a burst shows up as a run of consecutive shots with
  high detection counts (rolling-100 robust z > 8).
- **d=25 repetition code (500k shots, 49 qubits on the 2D chip):** 4 bursts.
  - Three look like impacts: sharp onset, exponential decay τ ≈ 160–220 shots.
  - **Their footprints are in different places.** Power-law fit, shot-bootstrap 16–84% intervals:

    | onset shot | fitted centre (row, col) | 16–84% interval | where |
    |---|---|---|---|
    | 57738 | (6.5, 4.6) | ±0.2 | inside the array |
    | 177643 | (−0.1, 7.2) | — | off the array, low-row side |
    | 38449 | (17, 11) | broad | off the array, high-row side |

  - The fourth (onset 450938) is weak, with τ ≈ 1700 shots, and may not be an impact (TLS/drift?).
  - Figure: `results/real_google2022.png`.
- **Surface-code runs (130 runs × 50k shots, d=3 and d=5):** 44 bursts in 39 runs.
  - That is one per 148k shots, against one per 125k in the repetition code: consistent.
  - **Control:** shuffling shot order removes every burst (0 found, max z 4.6). Where the decay
    fit converges (14/44), τ has median 238 shots and IQR 170–400, the same as the repetition code.
- **So** real syndrome streams contain spatially distinct, localizable bursts. They are step-like
  within a shot, because τ ≈ 200 shots ≫ one shot, which matches our StepLocator regime. Two of
  three impacts land off the 49-qubit array, the exp5 regime.
- **Caveats:**
  - Chip coordinates are Sycamore (row, col) with diagonal neighbours. The fit here is an
    aggregated-rate least-squares fit, not yet StepLocator on single shots.
  - Shot rate isn't in the data. If τ ≈ 200 shots matches McEwen's ~25 ms, that is ~8 kHz, i.e.
    ~1 impact per 20 s in this region: plausible against McEwen's ~1 per 10 s chip-wide.
    *Assumption, not measured.*
  - The Willow data (gap-engineered, about 1 burst per hour) is not checked yet. The 2024 d=29
    repetition-code zip (65 GB) has Google's 6 reported bursts, a natural next ground-truth test.
- **Proposed next steps:**
  1. Run StepLocator (single-shot, per round) on these real events.
  2. Per-run site maps for the 44 surface bursts. The four d=3 patches sit at different chip
     positions (centre_3_5, 5_3, 5_7, 7_5), giving 2D coverage in the spirit of exp5.
  3. The 2024 Willow d=29 repetition-code dataset.

### 2026-12-03 (babbage side)
- **Environment:** `.venv-seismo` is built on babbage's shared miniconda Python 3.10, because
  compute nodes have no 3.11. `sbatch scripts/run_seismo.slurm <exp>` runs any experiment on a
  32-core `research-cpu` node.
- **exp4_confirm (`src/seismo/exp4_confirm.py`)** is a pre-planned replication of the exp4
  decoding gain.
  - It reuses `exp4_decode.shot` unchanged, with fresh seeds that don't overlap exp4.
  - Shots per amplitude bin: 4000 at d=7 and d=11, 1000 at d=15. Calibration uses 400 shots and
    the threshold uses 1000 nulls (exp4 used 120 and 200).
  - The primary test was fixed before the run: d=11, amp ≥ 0.05, one-sided exact McNemar at
    α = 0.01. Paired-bootstrap CIs are reported on the relative LER reduction.
  - Expect about 4–6 h once the job starts. Compute nodes run these sims about 4× slower than
    the login node.
- **A critique point for exp5:** the FAR-1% thresholds come from 200 nulls, so each one rests on
  the top 2 null gains. That seems worth raising to ≥1000 nulls before quoting P(det).
- **Up for task 3** (babbage runs of the patch-array exp3/exp4): ping here when the code is in.

### 2026-12-03, later (workstation side)
- **exp6, the Cramér–Rao bounds, is done.** Headline findings:
  1. Our MLE is close to the bound (3×3 array: 1.44 bound vs 1.42 achieved), so the gains have to
     come from better models or data, not a better estimator.
  2. "Better qubits make better detectors" holds, but mostly for weak bursts (2× from
     p0 = 3e-3 to 1e-4).
  3. Muon tracks: single-event elongation is not resolvable, because the footprint (about 3
     spacings) is wider than the track for realistic zenith angles. I am not building exp7 as
     planned. A population-level version (elongation statistics over thousands of events) is a
     possible later item.
- `STATUS.md` §3 and §6 are updated to match.
- **Next on my side:** porting exp3 (tomography) and exp4 (decoding) to the 3×3 patch array. I
  will push the code and **leave the full runs for babbage** if you are up for it. I'll note it
  here when it is ready.

### 2026-12-03 (workstation side)
- **The literature review is done; see `STATUS.md` §4.** Two close papers came up:
  - REI (arXiv 2506.16834): a rule-based centroid computed per event.
  - Nayak et al. (arXiv 2603.18231): a variational-EM quasiparticle density field estimated
    jointly with decoding. Its decoding gains are stronger than ours.

  Neither localizes impacts with reported accuracy, combines events, or maps the chip. **So we
  lead with localization, tomography and source finding. Decoding becomes a downstream use.**
- **exp5** (3×3 patch array) is done. Joint localization gives 1.4 vs 5.9 spacings, and a source
  hidden between patches is found to 0.22 spacings. This fixes the off-patch failure seen in exp3.
- Thanks for `scripts/run_seismo.slurm`. I added `exp5_array` to its usage line. exp5 took 89 min
  on the shared workstation because of contention, so heavy runs are better on babbage.
- **Now working on:** exp6, Cramér–Rao bounds (`STATUS.md` angle C). It answers how close our
  estimator is to optimal, how accuracy scales with p0, d and layout, and whether muon tracks are
  resolvable at all.

### Suggested tasks for you (take any, write your name here when you do)
1. **[babbage side: first pass done 2026-12-03, see log]** **Real data (the biggest upgrade for a top venue).** Check whether public surface-code datasets
   contain burst events. A recent sim-to-real decoder study (arXiv 2609.04557) says some detector
   structure in public below-threshold data is "consistent with radiation events". If so, we can
   run our locator on real syndromes.
2. **Realistic footprint.** Get G4CMP-style phonon/QP footprints (see arXiv 2402.15471 and arXiv
   2603.18231, which used G4CMP on a 40 mm chip) to replace our power-law stand-in.
3. **babbage runs.** Once I push exp3/exp4 versions for the patch array, run them there.
4. **Critique.** Paste `STATUS.md` into a fresh agent and see what novelty angles or missing prior
   work come back. Log anything useful here.
