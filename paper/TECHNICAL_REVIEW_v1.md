# Technical review of arXiv:2612.09243v1 (for v2 and the PR Applied submission)

Reviewed 2026-12-09 (babbage side). Source reviewed: `paper/*.tex` on `collab`. It is v1 plus the
post-submission fixes. v1 itself is the Dec 4 tarball `arxiv_build/arxiv.tar.gz`, which was
confirmed against the arXiv full text: it still has the old radii 0.8/1.8/3.3, coverage 50–85% and
thresholds 14.1/47.7. The current source already fixes these.

Method:
- Every number in the main text, the method section, the appendix, the tables and the figure
  captions was checked against `results/*.txt`.
- Every equation was re-derived.
- All modules that can run on babbage were rerun from a fresh clone of `main`, with the pinned
  versions installed from scratch.

## Bottom line

Nearly every number in the paper matches the results files. Tables I–V and Table VI were checked
cell by cell. The equations are correct: Eq. 3 (detector XOR), Eq. 7 (binomial form), Eq. 9 (Fisher
information), Eq. 11 (sandwich), the conditional-Poisson bound R_lo = 45.7/34.8/18.7 (recomputed),
and the detector rate ½ sin²φ.

There are no errors that change a conclusion. Below are the problems a referee could find, ordered by
priority.

## A. Fix before journal submission (claims not supported as written)

1. **"no positive lag-2 correlation" in the real events** (main Sec. IV E, ¶ "The excess detection
   events are measurement errors"; Table V row "hourly events: lag 2 ≤ 0").
   - No script on any branch (main, collab or debug) computes a lag-2 covariance on the real d=29
     events. `mech_table` computes lag 2 only for the simulated mechanisms.
   - Either add the computation (in `willow_figure.fig_c` or `willow_physics`: lag-2 detrended
     self-covariance in the 300 cycles after onset, minus null shots) and write it to a results file,
     or remove the clause and the Table V entry.

2. **"During the events the excess is symmetric in all six"** (Sec. IV E).
   - `willow_mechanism.txt`: Z_11 has ratio 0.79 with a 95% interval of [0.62, 0.98], which excludes 1.
   - The direction is opposite to decay (more 0→1), so the conclusion that T1 decay is not the
     mechanism stands.
   - Suggested wording: "In all six the excess includes 0→1 flips at a rate comparable to 1→0
     (ratio 0.79–1.40, mean 0.94). Five of the six per-event 95% intervals include 1, and the sixth
     leans toward 0→1, against decay."

3. **"lag-1 autocovariance of each check doubles" and the Table V hourly row**
   - The real-event Δ-covariances are computed in `willow_figure.fig_c` but only plotted, never
     written to a results file.
   - The only number in `results/` is a hard-coded string in `willow_deltaf.py` ("real events: …
     time excess +0.2–0.4").
   - Write the six events' (Δspace, Δtime, Δlag2) values to `results/willow_figure.json`, so the
     claim and Table V's last row can be traced to code. This goes together with item 1.

4. **Shuffled-order control** (App. C 2: "the same scan finds no event in any run with its shot
   order randomly permuted"; App. C 1: "the scan finds no events in shuffled order").
   - True at z > 8.
   - At the z > 5 threshold behind Table III, the shuffled scan finds 3 events on Willow 105Q (against
     379 real) and 2 on 2022 (against 52 real). See `real_willow105_events.txt` and
     `real_2022_events.txt`.
   - Suggested wording: "…finds no event at z > 8 and 3 (Willow) and 2 (2022) at z > 5, against 379
     and 52 in the real order."

5. **Transport detection range "32–38%"** (Sec. IV B).
   - `exp11_pde` seeds with Python `hash()`, which changes per process, so it reproduces only
     statistically.
   - A fresh rerun gives detection 28/32/37% and medians 1.34/1.23/1.15, against 1.33/1.35/1.26 in
     the paper. The conclusion is unchanged, but the quoted range does not contain the rerun.
   - The same seeding issue affects `exp12_scale_faults` and `willow_deltaf` (Fig. 3b–c).
   - Recommendation for v2:
     - switch these three scripts to deterministic seeds (`zlib.crc32(repr(args))`);
     - rerun them (about 1–2 h each on research-cpu; `willow_deltaf` needs the d=29 data on your
       workstation);
     - update the numbers;
     - or quote ranges that include run-to-run spread.

## B. Small accuracy fixes

6. **Bias "below 0.17"** (Sec. IV A). The maximum is 0.17 exactly (patch edge, `exp13_sandwich`).
   Change to "at most 0.17", as App. A 4 already says.
7. **Single-patch recurring-source error "8–9"** (Sec. IV C, App. D 2). `exp5_array` gives
   8.45–9.46. Change to "8.5–9.5", or "about 9".
8. **Decay "0.2–1.1 ms"** (abstract-level claim; Sec. IV E).
   - The fitted t_scale is 188–1091 cycles.
   - At the 1.1 µs per cycle used elsewhere in the paper (App. C 6), that is 0.21–1.2 ms.
   - Either say "0.2–1.2 ms" or use 1 µs per cycle consistently.
9. **"92–100% of injected impacts there are labeled two-fault"** (Sec. IV D, on d = 3).
   - This holds for the impacts defined in Table II (footprint 3 at A ≥ 0.05, or 1.5 at 0.10).
   - Weak impacts on 2022 d = 3 are often labeled data or measure instead.
   - Add "of the impacts defined in Table II".
10. **Latency**: 2.5 min per event was measured on the workstation. It takes 7.7 s on one babbage core
    (same code). The claim is conservative, so it can stay as is. Optionally add "on one core of a
    workstation".

## C. Submission-level items

11. **AI disclosure (APS policy of June 2026)**. APS now asks for:
    - the tool and its version;
    - what it was used for;
    - how the authors verified the output.

    The current sentence ("used Claude (Anthropic) to assist with code and editing") lacks the version
    and the verification. Suggested text: "The authors used Claude (Anthropic; Claude Opus models,
    2026) to assist with writing analysis code and editing the text. All code was reviewed and every
    reported number was checked against the analysis outputs by the authors, who take full
    responsibility for the content."
12. **Code availability**: replace "available from the authors on request" with the GitHub URL once
    the repository is public. `main` is code only, MIT-licensed, and pinned in `requirements.txt`.
13. **v2 on arXiv**: bundle the calibration-number fixes (already in source), the abstract fix, and
    items 1–9.

## D. Reproducibility of the public code (fresh clone of `main`, pinned versions)

- **Byte-identical to the committed results:**
  - `mech_table`, `exp6_crb`, `exp5_baseline`, `real_google2022`;
  - both injection controls (`real_*_events_control`);
  - `real_willow105_sites`;
  - `real_willow105`, except a wall-clock line;
  - `exp4_decode`: all decoding numbers. Its "gap closed" column is now `nan` where the denominator is
    noise, because a guard was added after that results file was produced.
- **Bug found and fixed (code only, numbers unchanged):**
  - `real_willow105`, `real_willow105_events` and `real_willow105_faults` seeded their random null
    windows from the run's absolute path.
  - A clone in any other folder therefore gave slightly different Table III counts (data/measure
    85/33 → 83/34 at z > 8) and a different common-threshold noise (0.0081 → 0.0084). The headline
    count of 10 at a = 0.035 is unchanged.
  - New helper: `real_google2022.path_seed`. It seeds from the path as it was on babbage.
  - Verified: a clone elsewhere now reproduces every `real_*` text and JSON file byte for byte.
- **Statistical only:** `exp11_pde`, `exp12_scale_faults`, `willow_deltaf` (`hash()` seeds; item 5).
- **Not runnable without the d=29 reduction** (`data/willow_scan`, on the workstation only): all
  `willow_*` scripts and `taxonomy`.
- **Still running at the time of writing:** `exp4_confirm` (Table I), `exp5_array`, `exp9`, `exp12`,
  `exp13` and the figure builds.
- **Cosmetic:**
  - `taxonomy_willow_d29.txt` prints `conc 30793074` for one unresolved event (division by a
    near-zero excess). It is unused in the paper.
  - The row order in `willow_window_check.txt` varies between runs.
  - `real_rates.txt` prints a ratio bound of 26× from the ratio-of-limits method, next to the paper's
    conditional-test 45×, which `willow_window_check.txt` prints. Print the conditional bound in
    `real_rates` too, so the two outputs don't disagree.
