# Quantum chip seismology

Code for the paper *Quantum chip seismology: Locating and classifying correlated errors from
error-correction syndromes* (Saroj Baral and Manoj Khatri).

Paper: [arXiv:2612.09243](https://arxiv.org/abs/2612.09243)

```bibtex
@article{baral2026quantum,
  title={Quantum chip seismology: Locating and classifying correlated errors from error-correction syndromes},
  author={Baral, Saroj and Khatri, Manoj},
  journal={arXiv preprint arXiv:2612.09243},
  year={2026}
}
```

The syndromes of a running quantum error-correcting code form a sensor array. This code locates,
times and classifies the correlated error events (radiation impacts, faulty qubits) that they
record, in circuit-level simulation and in Google Quantum AI's public surface-code and
repetition-code data.

## Layout

- `src/seismo/`: all code. [`src/seismo/README.md`](src/seismo/README.md) maps each figure, table
  and result of the paper to the script that produces it.
- `results/`: the outputs of those scripts (text, JSON and figures) behind the paper's numbers.
- `scripts/run_seismo.slurm`: runs one heavy script on a Slurm node.
- `data/`: where the public datasets go once downloaded (not stored in the repository).

The paper sources and the authors' working log are on the `collab` branch.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.seismo.exp6_crb        # a quick example (about 10 s)
```

Run every script from the repository root as `python -m src.seismo.<module>`. Simulation scripts
need no data. The heavier ones are meant for a 32-core node, and most accept `SEISMO_QUICK=1` for
a small test run. Figures use the Liberation Sans font if installed, as in the paper, and fall
back to DejaVu Sans otherwise.

## Data

The hardware analyses use public releases from Google Quantum AI (CC BY 4.0):

- 2022 Sycamore surface and repetition codes: Zenodo record 6804040
  (`google_qec3v5_experiment_data.zip`), unzipped into `data/google_qec3v5/`;
- Willow 105-qubit surface codes: Zenodo record 13273331
  (`google_105Q_surface_code_d3_d5_d7.zip`), extracted into `data/google_willow105/`;
- Willow distance-29 repetition code: Zenodo record 13273331
  (`google_72Q_repetition_code_d29.zip`, 65 GB). `willow_scan.py` streams it and keeps only
  per-shot reductions in `data/willow_scan/`; the archive is never stored.

Each script's docstring names the files it needs.

## License

Code: MIT (see `LICENSE`). The Google Quantum AI datasets keep their own CC BY 4.0 license.
