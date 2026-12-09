"""Independent numerical adversarial search. NOT a certificate.
Does not import FBE producer or its verifier. Uses exact hull copied from pinned GitHub evidence.
"""
from pathlib import Path
import json, math, argparse
import numpy as np
from scipy.optimize import differential_evolution, minimize_scalar
from itertools import combinations
from fractions import Fraction

DATA=Path(__file__).resolve().parents[1]/'data'

def hull():
    raw=json.loads((DATA/'fbe_r00_hull_52e6856.json').read_text())
    return np.array([[float(Fraction(c)) for c in p] for p in raw['hull_vertices_exact']])

def facets(hullpts):
    v=np.roll(hullpts,-1,axis=0)-hullpts
    N=np.column_stack([v[:,1],-v[:,0]])
    N=N/np.linalg.norm(N,axis=1)[:,None]
    H=(N*hullpts).sum(axis=1)
    return N,H

def duals(N):
    m=len(N); out=[]; src=[]
    for inds in combinations(range(m),3):
        A=np.vstack([N[list(inds)].T, np.ones(3)])
        if abs(np.linalg.det(A))<1e-12:continue
        sol=np.linalg.solve(A,np.array([0.,0.,1.]))
        if min(sol)<-1e-11: continue
        if min(sol)<0:sol=np.maximum(sol,0);sol/=sum(sol)
        full=np.zeros(m);full[list(inds)]=sol
        if np.max(abs(N.T@full))>1e-8:continue
        out.append(full);src.append(inds)
    for i,j in combinations(range(m),2):
        if np.linalg.norm(N[i]+N[j]) < 1e-11:
            full=np.zeros(m);full[i]=.5;full[j]=.5;out.append(full);src.append((i,j))
    assert out
    return np.array(out),src

def curves_from_params(z,n_seg):
    # z = length log-weights, relative turning angles. arbitrary angles, all unit length (numerical).
    ln=np.array(z[:n_seg]); weights=np.exp(ln-np.max(ln)); weights/=sum(weights)
    turns=z[n_seg:]; phases=np.r_[0.,np.cumsum(turns)]
    steps=weights[:,None]*np.column_stack([np.cos(phases),np.sin(phases)])
    vertices=np.vstack([np.zeros(2),np.cumsum(steps,axis=0)])
    return vertices,weights,turns

class Engine:
    def __init__(self, angles=720):
        self.P=hull();self.N,self.H=facets(self.P);self.duals,self.sources=duals(self.N)
        self.angles=np.linspace(0.,2*math.pi,angles,endpoint=False)
        self.sin=np.sin(self.angles);self.cos=np.cos(self.angles)
        self.q=self.duals @ self.H
    def values(self, pts,cos=None,sin=None):
        if cos is None:cos=self.cos;sin=self.sin
        x=pts[:,0];y=pts[:,1]
        rot=np.stack([cos[:,None]*x-sin[:,None]*y,sin[:,None]*x+cos[:,None]*y],axis=-1)
        supp=np.max(np.einsum('aji,ki->ajk',rot,self.N),axis=1)
        allvalues=supp@self.duals.T-self.q
        # max over non-negative dual vector; minimum over theta
        return allvalues.max(axis=1)
    def detailed(self,pts):
        v=self.values(pts);i=int(np.argmin(v));
        def calc(a):
            return self.values(pts,np.array([math.cos(a)]),np.array([math.sin(a)]))[0]
        rr=minimize_scalar(calc,bounds=(self.angles[i]-2*math.pi/len(v),self.angles[i]+2*math.pi/len(v)),method='bounded',options={'xatol':1e-13})
        return min(float(v[i]),float(rr.fun)),float(rr.x%(2*math.pi)),float(v[i]),float(v.max())

def run_search(nseg,popsize,maxiter,angles,seed,save):
    E=Engine(angles=angles)
    print('n_facets',len(E.N),'dual-extremes',len(E.duals),flush=True)
    n=nseg
    lower=[(-2.,2.)]*n+[(-math.pi,math.pi)]*(n-1)
    calls=0;last_best=-1
    def fitness(z):
        nonlocal calls,last_best
        p,_,_=curves_from_params(z,n)
        val=float(E.values(p).min())
        calls+=1
        if val>last_best+0.0002:
            last_best=val
            print('new best',calls,round(val,7),flush=True)
        return -val
    rr=differential_evolution(fitness,lower,seed=seed,maxiter=maxiter,popsize=popsize,polish=False,updating='immediate',workers=1,mutation=(0.5,1.0),recombination=.8)
    p,lengths,turns=curves_from_params(rr.x,n)
    E2=Engine(angles=4096)
    fine=E2.detailed(p)
    result={'kind':'NUMERICAL_CANDIDATE_NOT_PROOF','seed':seed,'segments':n,'angle_samples':angles,'calls':calls,'objective':-rr.fun,'fine':{'min_violation':fine[0],'best_angle':fine[1],'discrete_min':fine[2],'discrete_max':fine[3]},'lengths':lengths.tolist(),'turns':turns.tolist(),'points':p.tolist(),'params':rr.x.tolist(),'source_ref':'52e685637cc859ca5f9f4efd7ba26aca8807b7d4'}
    if save:
        (DATA/f'numeric_search_{n}seg_seed{seed}.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps(result,indent=2))
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--segments',type=int,default=5);ap.add_argument('--popsize',type=int,default=8);ap.add_argument('--maxiter',type=int,default=50);ap.add_argument('--angles',type=int,default=256);ap.add_argument('--seed',type=int,default=57);ap.add_argument('--no-save',action='store_true');a=ap.parse_args()
    run_search(a.segments,a.popsize,a.maxiter,a.angles,a.seed,not a.no_save)
