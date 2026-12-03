"""Is the repeated R11 epicentre (two events ~0.56 pitch apart) more than chance?
(1) min-pairwise-distance p-value: draw 6 fitted centres from the geometry-control sims (uniform
    synthetic events fitted on the real chain, so estimator bias and resolution are folded in);
(2) out-of-sample stacking: the candidate coordinate is fixed from the two large events; count weaker
    events (8 <= z < 17) whose fitted centre lies within R of it, vs the null fraction from the sims."""
import json, numpy as np
u = json.load(open("results/willow_uncert.json")); ev = json.load(open("results/willow_events.json"))
sims = np.array(u["sims"]); fc = sims[:, 2:4]
big = np.array([[e["x0"], e["y0"]] for e in u["events"]])
d = np.hypot(*(big[:, None] - big[None]).transpose(2, 0, 1)); obs = d[np.triu_indices(6, 1)].min()
rng = np.random.default_rng(0)
mins = []
for _ in range(20000):
    p = fc[rng.choice(len(fc), 6, replace=False)]
    dd = np.hypot(*(p[:, None] - p[None]).transpose(2, 0, 1)); mins.append(dd[np.triu_indices(6, 1)].min())
print(f"observed min pairwise distance {obs:.2f}; P(min <= obs | geometry null) = {np.mean(np.array(mins) <= obs):.3f}")
star = big[[3, 4]].mean(0)
weak = [e for e in ev["events"] if 8 <= e["z_total"] < 17]
W = np.array([[e["x0"], e["y0"]] for e in weak])
from scipy.stats import binomtest
for R in (1.0, 1.5, 2.0):
    k = int((np.hypot(*(W - star).T) <= R).sum()); p0 = np.mean(np.hypot(*(fc - star).T) <= R)
    print(f"candidate ({star[0]:.2f},{star[1]:.2f}), R={R}: {k}/{len(W)} weaker events vs null {p0:.3f} "
          f"(expected {p0 * len(W):.1f}); one-sided p = {binomtest(k, len(W), p0, 'greater').pvalue:.3f}")
blocks = sorted({e['block'] for e in weak if np.hypot(e['x0'] - star[0], e['y0'] - star[1]) <= 1.5})
print("blocks of the nearby weaker events:", blocks)
