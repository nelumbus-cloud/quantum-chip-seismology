import json, numpy as np
from scipy.ndimage import uniform_filter1d
from src.seismo.willow_physics import bits
ev=json.load(open('results/willow_events.json'))
big=sorted([e for e in ev['events'] if e['z_total']>=17],key=lambda e:-e['z_total'])
W=31
def cov(B):
    B=B.astype(float); p=uniform_filter1d(B,W,axis=0,mode='nearest'); r=B-p
    n=len(B)
    return dict(sp=(r[:,:-1]*r[:,1:]).sum()/n, sp2=(r[:,:-2]*r[:,2:]).sum()/n,
                l1=(r[:-1]*r[1:]).sum()/n, l2=(r[:-2]*r[2:]).sum()/n, l3=(r[:-3]*r[3:]).sum()/n, rate=B.sum()/n)
print(f"detrended with a {W}-round moving average per site; covariances summed over sites, per round")
for e in big:
    d=np.load(f"data/willow_scan/{e['block']}.npz"); raw,idx=d['raw'],list(d['raw_idx'])
    pk,t0=e['shot'],e['onset_round']
    pre=[cov(bits(raw[idx.index(s)])) for s in range(pk-3,pk) if s in idx]
    b={k:np.mean([p[k] for p in pre]) for k in pre[0]}
    w=cov(bits(raw[idx.index(pk)])[t0:t0+400])
    ex={k:w[k]-b[k] for k in w}
    print(f"{e['block']}:{pk} rate {b['rate']:.2f}->{w['rate']:.2f} | base: space {b['sp']:+.3f} time-lag1 {b['l1']:+.3f} lag2 {b['l2']:+.3f} | event: space {w['sp']:+.3f} lag1 {w['l1']:+.3f} lag2 {w['l2']:+.3f} lag3 {w['l3']:+.3f} | excess space/lag1 {ex['sp']/ex['l1']:+.2f}")
