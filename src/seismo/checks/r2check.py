import json, numpy as np
from multiprocessing import Pool
from src.seismo.crb import site_background, tile, pos_rms_crb
d=json.load(open('results/exp5_array.json')); thr=d['thr']['full']
S7,b7=site_background(7,1e-3)
S,B=tile(S7,b7,[(i*18,j*18) for i in range(3) for j in range(3)])
ev=[r for r in d['res'] if r['kind']=='A']
def reg(x,y):
    inpatch=any(ox<=x<=ox+14 and oy<=y<=oy+14 for ox in (0,18,36) for oy in (0,18,36))
    if inpatch: return 'patch'
    return 'gap' if (0<=x<=50 and 0<=y<=50) else 'margin'
def one(r):
    x,y,t0,a=r['true']
    c=pos_rms_crb(S,B,20-t0,(x,y,3.0*a,6.0))/2
    e=np.hypot(r['full'][0]-x,r['full'][1]-y)/2
    return reg(x,y),c,e,r['full'][5]>thr
with Pool(16) as p: out=p.map(one,ev)
for name in ('patch','gap','margin','all'):
    o=[q for q in out if q[3] and (name=='all' or q[0]==name)]
    c=np.array([q[1] for q in o]); e=np.array([q[2] for q in o])
    print(f"{name:>6} n={len(o):>3}  achieved RMSE {np.sqrt(np.mean(e**2)):.2f}  RMS-CRB {np.sqrt(np.mean(c**2)):.2f}  ratio {np.sqrt(np.mean(e**2))/np.sqrt(np.mean(c**2)):.2f} | median err {np.median(e):.2f} vs median-equiv CRB {np.median(c)*np.sqrt(np.log(2)):.2f} | per-event e^2/crb^2 median {np.median(e**2/c**2):.2f}")
