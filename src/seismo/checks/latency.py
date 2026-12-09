"""Speed of the pipeline on one core: can it run beside the decoder? (paper Sec. IV C, App. A 5)
(1) streaming accumulation of per-check counts (the sufficient statistic), per cycle;
(2) the full likelihood inversion (locate_refined) of one event on a 3x3 chip of d=7 patches.
Run:  PYTHONPATH=. .venv/bin/python src/seismo/checks/latency.py"""
import os, time
os.environ["OMP_NUM_THREADS"] = "1"
import numpy as np
from src.seismo.chip import Chip
from src.seismo.forward import Impact

chip = Chip(d=7, n=3); c = chip.prep(); loc = c["full"]
ev = chip.sample(Impact(30.0, 17.0, 8, 0.12, 6.0, 1e4, "power"), 7).astype(float)
n_sites = len(loc.sites); T = loc.t.max() + 1
rounds = [ev[loc.t == t] for t in range(T)]
sof = [loc.site_of[loc.t == t] for t in range(T)]
cnt = np.zeros(n_sites)
t0 = time.perf_counter(); R = 20000
for i in range(R):
    t = i % T
    np.add.at(cnt, sof[t], rounds[t])
per_round = (time.perf_counter() - t0) / R
loc.locate_refined(ev, chip.lo, chip.hi, (3.0, 6.0, 12.0), "power")
ts = []
for _ in range(5):
    t0 = time.perf_counter(); loc.locate_refined(ev, chip.lo, chip.hi, (3.0, 6.0, 12.0), "power"); ts.append(time.perf_counter() - t0)
txt = (f"3x3 chip of d=7 patches: {n_sites} checks, {T} rounds per shot\n"
       f"(1) streaming count update: {per_round * 1e6:.1f} us per round, one core, numpy\n"
       f"(2) full inversion (position, onset, strength, footprint): median {np.median(ts) * 1e3:.0f} ms per event, one core")
print(txt); open("results/latency.txt", "w").write(txt)
