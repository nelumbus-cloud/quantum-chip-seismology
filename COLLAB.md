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
| exp3/exp4 re-run on the 3×3 patch array | **open — babbage?** | babbage | not started (code not written yet) |

## Log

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
1. **Real data (the biggest upgrade for a top venue).** Check whether public surface-code datasets
   contain burst events. A recent sim-to-real decoder study (arXiv 2609.04557) says some detector
   structure in public below-threshold data is "consistent with radiation events". If so, we can
   run our locator on real syndromes.
2. **Realistic footprint.** Get G4CMP-style phonon/QP footprints (see arXiv 2402.15471 and arXiv
   2603.18231, which used G4CMP on a 40 mm chip) to replace our power-law stand-in.
3. **babbage runs.** Once I push exp3/exp4 versions for the patch array, run them there.
4. **Critique.** Paste `STATUS.md` into a fresh agent and see what novelty angles or missing prior
   work come back. Log anything useful here.
