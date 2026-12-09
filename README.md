# Quantum chip seismology

Using the syndromes of a running quantum error-correcting code as a sensor array: locate, time and
classify the correlated error events (radiation impacts, faulty qubits) that limit current hardware.

- `STATUS.md`: self-contained project brief (idea, results, prior work, paper plan).
- `COLLAB.md`: who owns what, and the working log.
- `paper/`: the manuscript (REVTeX; build with `pdflatex main; bibtex main; pdflatex main` twice).
- `src/seismo/`: all code; `src/seismo/README.md` maps each result in the paper to its script.
- `results/`: outputs (text, JSON, figures) of those scripts.
- `scripts/`: cluster job and bibliography helpers.

Data are public (Zenodo 6804040 and 13273331) and downloaded on demand; they are not stored here.
Each script's docstring says which file to download and where to put it.

Branches: `main` holds only the code behind the paper's results. `debug` keeps the full working
history, including exploratory scripts whose results are not in the paper.

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.seismo.<module>        # e.g. src.seismo.willow_physics
```

## License

Code: MIT (see `LICENSE`). The Google Quantum AI datasets keep their own CC BY 4.0 license.
