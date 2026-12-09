import numpy as np, json, math, itertools
from pathlib import Path
from fractions import Fraction
from scipy.optimize import minimize, differential_evolution
import zipfile
ROOT=Path(__file__).resolve().parents[1]
with zipfile.ZipFile(ROOT/'parent/AGPM_Moser_FBE_R03_SelfContained_Reply_20261124.zip') as z:
  d=json.loads(z.read('AGPM_Moser_FBE_R03_SelfContained_Reply_20261124/FBE_R03_SELFCONTAINED_BUNDLE.json')); V=np.array([[float(Fraction(x)) for x in xy] for xy in d['hull_vertices_exact']]); assert len(V)==12
E=np.roll(V,-1,axis=0)-V; n=np.column_stack((E[:,1],-E[:,0])); n=n/np.linalg.norm(n,axis=1)[:,None]; h=np.sum(n*V,axis=1)
# enumerate dual 3 constraints weights >0 sum1, normals linear dependence, fallback pairs
weights=[]; paires=[]
for ix in itertools.combinations(range(len(n)),3):
  mat=np.vstack((n[list(ix)].T,np.ones(3)))
  try: q=np.linalg.solve(mat,np.array([0.,0.,1.]))
  except np.linalg.LinAlgError: continue
  if np.min(q)>=-1.e-10:
    row=np.zeros(len(n));row[list(ix)]=np.maximum(q,0)/sum(np.maximum(q,0));weights.append(row);paires.append(ix)
for ix in itertools.combinations(range(len(n)),2):
  if np.linalg.norm(n[ix[0]]+n[ix[1]])<1e-10:
    row=np.zeros(len(n));row[list(ix)]=.5;weights.append(row);paires.append(ix)
W=np.array(weights); print('duals',W.shape, 'area',float(Fraction(d['hull_area_exact'])))

def curve_from_vector(x, nseg=4):
   # x = logits length + turn angles degrees scaled /pi (so -1..1)
   lengths=np.exp(np.clip(x[:nseg],-5,5)); lengths/=sum(lengths)
   turns=x[nseg:]*np.pi
   theta=np.concatenate(([0.], np.cumsum(turns)))
   dirs=np.column_stack([np.cos(theta),np.sin(theta)])
   return np.concatenate((np.zeros((1,2)),np.cumsum(lengths[:,None]*dirs,axis=0)),axis=0),lengths,turns

def slack(x, nseg=4, angles=128, mirror=True, return_profile=False):
   pts,ll,tt=curve_from_vector(x,nseg)
   ang=np.linspace(0,2*np.pi,angles,endpoint=False)
   cosine=np.cos(ang);sine=np.sin(ang)
   best=[]
   for mu in ((1.,-1.) if mirror else (1.,)):
     P=pts * [1.,mu]
     # rotating curve, calculate q over angle per normal
     Rx=cosine[:,None]*P[None,:,0]-sine[:,None]*P[None,:,1];Ry=sine[:,None]*P[None,:,0]+cosine[:,None]*P[None,:,1]
     q=np.max(Rx[:,:,None]*n[:,0]+Ry[:,:,None]*n[:,1],axis=1)-h[None,:]
     M=np.dot(q,W.T).max(axis=1)
     i=np.argmin(M)
     best.append((M[i],ang[i],mu))
   z=min(best)
   if return_profile:return z,best
   return z[0]

if __name__=='__main__':
   from time import time
   np.random.seed(2601124);tm=time();best=[]
   for ns in (4,5):
      xx=[]
      for z in range(5000):
        l=np.random.normal(0,.7,ns)
        a=np.random.uniform(-.85,.85,ns-1)
        x=np.r_[l,a]
        s=slack(x,ns,angles=48)
        xx.append((s,x))
      xx.sort(key=lambda z:z[0],reverse=True)
      print('ns',ns,'top initial',[(round(a,7),np.round(b,3).tolist()) for a,b in xx[:3]],'tm',round(time()-tm,2),flush=True)
      for val,x in xx[:8]:
        bounds=[(-3,3)]*ns+[(-.99,.99)]*(ns-1)
        opt=minimize(lambda v:-slack(v,ns,angles=180), x,bounds=bounds,method='Nelder-Mead',options={'maxiter':350,'xatol':2e-5})
        s,bb=slack(opt.x,ns,angles=1500,return_profile=True)
        best.append((s,ns,opt.x,bb))
        print('improved',ns,round(s[0],7),'symm',bb,'lengths',curve_from_vector(opt.x,ns)[1],'turns deg',curve_from_vector(opt.x,ns)[2]*180/np.pi,flush=True)
   best.sort(reverse=True,key=lambda x:x[0][0]);print('BEST',best[:2],flush=True)

def slack_exact_orientation(pts, angle, mu):
   P=pts*np.array([1.,mu]);cc,ss=np.cos(angle),np.sin(angle)
   r=np.column_stack((cc*P[:,0]-ss*P[:,1],ss*P[:,0]+cc*P[:,1])); q=np.max(r @ n.T,axis=0)-h
   return np.max(W@q)

def robust_slack(x,nseg=4,na=180,mirror=True):
 from scipy.optimize import minimize_scalar
 p,_,_=curve_from_vector(x,nseg);out=[]
 for mu in ((1,-1) if mirror else (1,)):
  mesh=np.arange(na)*2*np.pi/na
  values=np.array([slack_exact_orientation(p,th,mu) for th in mesh])
  candidates=set(np.argsort(values)[:max(10,na//24)])
  local=np.where((values<=np.roll(values,1))&(values<=np.roll(values,-1)))[0]
  candidates.update(local)
  got=[]
  for j in candidates:
    theta=mesh[j];delta=2*np.pi/na
    r=minimize_scalar(lambda a:slack_exact_orientation(p,a,mu),bounds=(theta-delta,theta+delta),method='bounded',options={'xatol':1e-12})
    got.append((float(r.fun),float(r.x%(2*np.pi))))
  out.append((min(got), mu, min(values)))
 return min(x[0][0] for x in out),out

if __name__=='__preview__': pass
