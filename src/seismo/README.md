# src/seismo: code for each result

Run any module from the repository root: `.venv/bin/python -m src.seismo.<module>`. Each writes
`results/<module>.{txt,json}` unless noted. R-numbers follow `STATUS.md`.

## Core model

| module | what |
|---|---|
| `forward.py` | impact → space-time error field → Stim surface-code circuit |
| `inverse.py` | maximum-likelihood locator (`StepLocator`: per-check counts after onset) |
| `chip.py` | a chip as an array of patches on one substrate |
| `pde.py` | 2D phonon/quasiparticle transport model (non-circular test) |
| `crb.py` | Fisher information and Cramér–Rao bounds |
| `taxonomy.py` | event classifier: extended / measure / data / two-fault / unresolved |
| `figstyle.py` | shared figure style |

## Simulation results

| result | module |
|---|---|
| R1 single-patch localization | `exp1_localize.py`, `exp2_detect.py` |
| R2 sandwich precision vs achieved error | `exp13_sandwich.py` (and `exp6_crb.py`) |
| R3 tiled chip as an array; loudest-check baseline | `exp5_array.py`, `exp5_baseline.py` |
| R4–R6 (not in Paper 1): sensitivity, susceptibility map, source finding | `exp2_detect.py`, `exp3_tomography.py`, `exp8_array_tomo.py` |
| R7 decoding with the located event | `exp4_decode.py`, `exp4_confirm.py` (pre-registered); `exp9_array_decode.py` (negative) |
| R9 transport model | `exp11_pde.py` |
| R10 footprint scale, single-fault rejection | `exp12_scale_faults.py` |
| Radiation forensics (a later paper) | `exp10_forensics.py` |

## Real data

| result | module |
|---|---|
| R8 2022 bursts | `real_google2022.py`, `real_steplocator.py` |
| R12 Willow 105-qubit faulty qubits | `real_willow105.py`, `real_willow105_events.py`, `real_willow105_faults.py`, `real_willow105_sites.py` |
| R15 rates and denominators | `real_rates.py` (with `taxonomy.py`) |
| R11 Willow d=29: scan and events | `willow_scan.py` (streams the archive), `willow_events.py` |
| R11 physics: decay, error type, cross-fold | `willow_physics.py` |
| R11 positions, calibration, jackknife | `willow_uncert.py`, `willow_calib.py` |
| R11 readout direction; raw-outcome tests | `willow_readout.py`, `willow_mech2.py` |
| R11 weaker extended events, pooled | `willow_weak.py` |
| R11 mechanism-signature table | `mech_table.py` |
| R13 frequency-shift simulation | `willow_deltaf.py` |
| R14 per-qubit response map | `willow_oos.py` |
| Checks: onset vs tail, recurrence, latency, detrending | `checks/` |

## Figures

| figure | module |
|---|---|
| Figs. 1–3 | `figures.py` |
| Fig. 4 (taxonomy) | `fig_taxonomy.py` |
| Fig. 5 (Willow events) | `willow_figure.py` |
