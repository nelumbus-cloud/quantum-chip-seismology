import json, numpy as np
u=json.load(open('results/willow_uncert.json')); xy=np.array(u['site_xy']); N=1002
lo,hi=xy.min(0)-3,xy.max(0)+3
X,Y=np.meshgrid(np.arange(lo[0],hi[0]+1e-9,0.5),np.arange(lo[1],hi[1]+1e-9,0.5),indexing='ij'); gx,gy=X.ravel(),Y.ravel()
D=np.hypot(xy[None,:,0]-gx[:,None],xy[None,:,1]-gy[:,None])
LAMS=[0.7,1.0,1.5,2,3,4.5,6,9,12,24]
G=np.concatenate([1/(1+(D/l)**2) for l in LAMS])
def ll(c,q): q=np.clip(q,1e-9,1-1e-9); return (c*np.log(q)+(N-c)*np.log(1-q)).sum(1)
for e in u['events']:
    c=np.array(e['counts'],float); b=np.clip(np.array(e['base'])/N,1e-4,.5)
    mono=max(ll(c,b+(1-2*b)*s*G).max() for s in np.geomspace(.002,.5,60))
    best=(-np.inf,)
    for phi in np.linspace(0.1,1.6,30):
        f=np.sin(phi*G/2)**2
        for k in np.geomspace(.02,.5,25):
            L=ll(c,b+(1-2*b)*k*f); i=int(L.argmax())
            if L[i]>best[0]: best=(L[i],phi,k,i)
    L0,phi,k,i=best; npos=len(gx)
    print(f"{e['event']:>14}: 2*dLL(sin^2 - monotone) = {2*(L0-mono):7.1f}; phase at centre {phi:.2f} rad (>pi = past the peak, 'volcano'); lam {LAMS[i//npos]}; centre ({gx[i%npos]:.1f},{gy[i%npos]:.1f}) vs monotone ({e['x0']:.1f},{e['y0']:.1f}); chi2/dof monotone {e['chi2_dof']:.1f}")
