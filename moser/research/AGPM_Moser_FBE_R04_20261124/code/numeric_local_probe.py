from propose_certificate import load_parent
import json,sys,numpy as np,time
from fractions import Fraction as F
from numeric_geometry import *
d=load_parent()
cr=next(c for c in d['curve_suite_19'] if c['curve_id']=='ShoulderArch4_11_25')
lens=np.array([float(F(x)) for x in cr['lengths']]);turns=np.array([2*np.arctan(float(F(x))) for x in cr['turn_params']])/np.pi
x0=np.r_[np.log(lens),turns]; print('baseline',x0,slack(x0,4,angles=10000,mirror=True),robust_slack(x0,4,na=128),flush=True)
rng=np.random.default_rng(810177)
records=[]
for lev in [0.002,0.006,0.012,0.024,0.05,0.1]:
 a=[]
 for k in range(4000):
  noise=np.r_[rng.normal(0,lev*3,4),rng.normal(0,lev,3)]
  x=x0+noise
  va=slack(x,4,angles=128)
  a.append((va,x))
 a.sort(reverse=True,key=lambda z:z[0]);got=[]
 for v,x in a[:80]:
  vi=slack(x,4,angles=3072)
  got.append((vi,x))
 got.sort(reverse=True,key=lambda z:z[0]);print('lev',lev,'top grid3072',got[0][0],flush=True)
 for v,x in got[:10]:
  vr,det=robust_slack(x,4,na=128)
  records.append((vr,x.tolist(),det))
  if vr>1e-5:print('POS',lev,vr,x,det,flush=True)
records.sort(reverse=True,key=lambda z:z[0]);print('BEST5',records[:5])
json.dump(records,open(ROOT/'exploration/local_candidates.json','w'),indent=2)
