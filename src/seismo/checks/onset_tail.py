"""Onset-vs-tail stability: refit each large event's epicentre from (a) the first 150 rounds after onset
(largest phase, where coherent wrapping would bias) and (b) the tail: rounds >= onset+400 of the peak
shot plus the next shot (rates well below saturation). A systematic radial drift would signal
phase-wrapping bias; agreement within errors rules it out."""
import json, numpy as np
from src.seismo.willow_physics import bits
from src.seismo.willow_uncert import fit, grid, LAMS
ev = json.load(open("results/willow_events.json")); u = {e["event"]: e for e in json.load(open("results/willow_uncert.json"))["events"]}
xy = np.array(ev["site_xy"]); gx, gy = grid(xy); npos = len(gx)
D = np.hypot(xy[None, :, 0] - gx[:, None], xy[None, :, 1] - gy[:, None])
G = np.concatenate([1 / (1 + (D / l) ** 2) for l in LAMS])
for e in sorted([e for e in ev["events"] if e["z_total"] >= 17], key=lambda e: -e["z_total"]):
    d = np.load(f"data/willow_scan/{e['block']}.npz"); raw, idx = d["raw"], list(d["raw_idx"])
    pk, t0 = e["shot"], e["onset_round"]
    pre = np.concatenate([bits(raw[idx.index(s)]) for s in range(pk - 3, pk) if s in idx]); b = pre.mean(0)
    B = bits(raw[idx.index(pk)])
    seg = {"onset": B[t0:t0 + 150]}
    tail = [B[t0 + 400:]] + ([bits(raw[idx.index(pk + 1)])] if pk + 1 in idx else [])
    seg["tail"] = np.concatenate(tail)
    out = {}
    for k, S in seg.items():
        n = len(S); c = S.sum(0).astype(float)
        import src.seismo.willow_uncert as wu
        wu.N_ROUND = n
        _, j, s = fit(c, b, xy, G)
        out[k] = (gx[j % npos], gy[j % npos], LAMS[j // npos], s, c.sum() / n / b.sum())
    wu.N_ROUND = 1002
    name = f"{e['block']}:{pk}"
    dr = np.hypot(out["onset"][0] - out["tail"][0], out["onset"][1] - out["tail"][1])
    print(f"{name:>12}: onset ({out['onset'][0]:.2f},{out['onset'][1]:.2f}) lam {out['onset'][2]} rate x{out['onset'][4]:.1f} | "
          f"tail ({out['tail'][0]:.2f},{out['tail'][1]:.2f}) lam {out['tail'][2]} rate x{out['tail'][4]:.1f} | shift {dr:.2f} vs r68 {u[name]['r68']:.2f}")
