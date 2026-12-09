from __future__ import annotations
import math,json,sys
from pathlib import Path
from fractions import Fraction as F
import numpy as np
from scipy.optimize import minimize, linprog
from scipy.spatial import ConvexHull
sys.path.insert(0,str(Path(__file__).resolve().parent))
from propose_certificate import P,PARENT,load_parent,build_worm
par=load_parent()
V=np.array([[float(F(y)) for y in x] for x in par['hull_vertices_exact']]);pts=np.array([[float(x),float(y)] for x,y in build_worm()]);
e=np.roll(V,-1,axis=0)-V;n=np.column_stack((e[:,1],-e[:,0]));n=n/np.linalg.norm(n,axis=1)[:,None];h=np.sum(n*V,axis=1)

def pose(w, p):
  theta,tx,ty=p; c,s=np.cos(theta),np.sin(theta)
  return np.column_stack((c*w[:,0]-s*w[:,1]+tx,s*w[:,0]+c*w[:,1]+ty))
def area(*placed):
  return float(ConvexHull(np.vstack((V,)+placed)).volume)

def starting_poses(w):
  ss=[]
  for theta in np.linspace(0,2*math.pi,120,endpoint=False):
    out=pose(w,(theta,0.,0.));q=h-np.max(out@n.T,axis=0)
    AA=np.column_stack([n,-np.ones(len(h))]); res=linprog([0,0,1],A_ub=AA,b_ub=q,bounds=[(None,None)]*3,method='highs')
    if res.success:ss.append((res.fun,(theta,*res.x[:2])))
  ss.sort(key=lambda a:a[0])
  return [x[1] for x in ss[:30]]

def minimize_pose(w,extra=None):
 def f(p):return area(pose(w,p),*(extra or []))
 candidates=[]
 for initial in starting_poses(w):
  res=minimize(f,initial,method='Nelder-Mead',options={'maxiter':450,'xatol':1e-11,'fatol':1e-12})
  candidates.append((res.fun,res.x))
 candidates.sort(key=lambda a:a[0]);return candidates[:20]

if __name__=='__main__':
 wp=pts;wm=pts*np.array([1,-1]);
 cand1=minimize_pose(wp)
 print('one worm',[(a,x.round(8)) for a,x in cand1[:6]],flush=True)
 best=[]
 for c1,cx in cand1[:4]:
  cand2=minimize_pose(wm,[pose(wp,cx)])
  print('two starting',c1,cand2[0],flush=True)
  for c2,cy in cand2[:4]:
   x0=np.r_[cx,cy]
   def obj(x):return area(pose(wp,x[:3]),pose(wm,x[3:]))
   res=minimize(obj,x0,method='Nelder-Mead',options={'maxiter':1500,'xatol':1e-11,'fatol':1e-12})
   best.append((res.fun,res.x))
 best.sort(key=lambda a:a[0]);print('TOP',[(a,x.tolist()) for a,x in best[:6]],flush=True)
 (P/'exploration/new_placement_numeric.json').write_text(json.dumps([{'area':a,'poses':x.tolist()} for a,x in best[:8]],indent=2))
