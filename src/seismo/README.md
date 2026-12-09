# src/seismo: the code behind each result in the paper

Run any module from the repository root:

```bash
.venv/bin/python -m src.seismo.<module>
```

Each module writes `results/<module>.{txt,json}` unless noted. Every module's docstring says what
it computes, which part of the paper it supports, and how long it takes. Positions are in Stim
chip coordinates (neighboring data qubits 2 apart); the paper reports qubit spacings (divide by 2).

## Core model

| module | what |
|---|---|
| `forward.py` | forward model: impact → qubit error rates → Stim surface-code circuit (Sec. III A) |
| `inverse.py` | the locator: maximum likelihood on per-site counts after onset, `StepLocator` (Sec. III B–C) |
| `chip.py` | a simulated chip: an array of patches on one substrate |
| `crb.py` | Fisher information and the Cramér–Rao bound (Sec. III D) |
| `pde.py` | phonon and quasiparticle transport model for robustness tests (App. B 1) |
| `taxonomy.py` | event classifier on the distance-29 chain (Sec. III E, App. A 6) |
| `figstyle.py` | shared figure style |

## Simulations

| paper result | module |
|---|---|
| Fig. 2a: locator vs Cramér–Rao bound and sandwich precision | `exp13_sandwich.py` |
| Fig. 2b: array vs single patch; App. D 2: recurring source | `exp5_array.py` |
| App. A 5: loudest-check and centroid baselines | `exp5_baseline.py` |
| Fig. 3a: transport model | `exp11_pde.py` |
| Fig. 3b: frequency-shift events on the d=29 chain | `willow_deltaf.py` |
| Fig. 3c: footprint scale; App. A 5: single-qubit faults | `exp12_scale_faults.py` |
| Fig. 6: Cramér–Rao scaling | `exp6_crb.py` |
| Table I: event-aware decoding | `exp4_confirm.py` (uses `exp4_decode.py`) |
| Sec. IV C: neighbor-informed decoding (negative result) | `exp9_array_decode.py` |
| Table V: mechanism signatures | `mech_table.py` |
| App. A 5: latency | `checks/latency.py` |

## Real data (public Google Quantum AI releases, Zenodo 6804040 and 13273331)

| paper result | module |
|---|---|
| burst scan and data loader (shared) | `real_google2022.py`, `real_willow105.py` |
| Sec. IV D: shot order of the 105-qubit release | `real_willow105.py` |
| Tables II–III, Fig. 4: events in the patches, classified; injection control | `real_willow105_events.py` (`real_willow105_sites.py`: early signature check) |
| Sec. IV D: the four recurring faulty qubits | `real_willow105_faults.py` |
| Table IV, App. C 6: rates and the ≥45× bound | `real_rates.py`, `willow_window_check.py` |
| d=29 chain: streaming the 65 GB archive | `willow_scan.py` |
| Sec. IV E: d=29 events | `willow_events.py`, classified by `taxonomy.py` |
| Sec. IV E, Fig. 5: decay, error type, chip-plane test | `willow_physics.py` |
| Sec. IV E: readout direction, early vs late footprint | `willow_mechanism.py` |
| App. C 5, Fig. 7a: position regions and their calibration | `willow_uncert.py`, `willow_calib.py` |
| App. C 7, Fig. 7b–c: the 17 weaker events | `willow_weak.py` |

## Figures

| figure | module |
|---|---|
| Figs. 1–3 | `figures.py` |
| Fig. 4 | `fig_taxonomy.py` |
| Fig. 5 | `willow_figure.py` |
| Figs. 6–7 | `appendix_figures.py` |

## Order of the d=29 pipeline

```bash
.venv/bin/python -m src.seismo.willow_scan 6        # stream and reduce the archive (resumable)
.venv/bin/python -m src.seismo.willow_scan logical  # per-shot logical failures
.venv/bin/python -m src.seismo.willow_events
.venv/bin/python -m src.seismo.willow_physics
.venv/bin/python -m src.seismo.willow_uncert
.venv/bin/python -m src.seismo.willow_calib
.venv/bin/python -m src.seismo.willow_mechanism
.venv/bin/python -m src.seismo.willow_weak
.venv/bin/python -m src.seismo.taxonomy
.venv/bin/python -m src.seismo.willow_deltaf
.venv/bin/python -m src.seismo.willow_figure
```
