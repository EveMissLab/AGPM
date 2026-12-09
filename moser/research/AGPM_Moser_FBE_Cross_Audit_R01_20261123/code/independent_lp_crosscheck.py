"""Secondary numerical-only SciPy LP crosscheck, logically separate from Fraction certificate."""
from __future__ import annotations
from pathlib import Path
import json,math
import numpy as np
from scipy.optimize import linprog,minimize_scalar
from fractions import Fraction as Q

DATA=Path(__file__).resolve().parents[1]/'data'

def run(n_angles=1440):
    src=json.loads((DATA/'fbe_r00_hull_52e6856.json').read_text())
    arc=json.loads((DATA/'candidate_adversarial_unit_worm.json').read_text())
    K=np.array([[float(Q(x)),float(Q(y))] for x,y in src['hull_vertices_exact']]);P=np.array([[float(Q(x)),float(Q(y))] for x,y in arc['vertices']]);
    edges=np.roll(K,-1,axis=0)-K;N=np.column_stack([edges[:,1],-edges[:,0]]);N=N/np.linalg.norm(N,axis=1)[:,None];b=np.sum(N*K,axis=1)
    AA=np.column_stack([N,-np.ones((len(N),1))])
    result={}
    for mirror in (1,-1):
        Qp=P*np.array([1.,float(mirror)])
        def score(theta,keep=False):
            c,s=math.cos(theta),math.sin(theta)
            rot=np.column_stack([c*Qp[:,0]-s*Qp[:,1],s*Qp[:,0]+c*Qp[:,1]])
            offset=b-np.max(rot@N.T,axis=0)
            r=linprog([0.,0.,1.],A_ub=AA,b_ub=offset,bounds=[(None,None)]*3,method='highs')
            if not r.success:raise ValueError(r.message)
            return (float(r.fun),r.x.tolist(),rot.tolist()) if keep else float(r.fun)
        angles=np.linspace(0,2*math.pi,n_angles,endpoint=False);arr=np.array([score(t) for t in angles]);isort=np.argsort(arr)[:6];solutions=[]
        for idx in isort:
            seed=angles[idx]
            opt=minimize_scalar(score,bounds=(seed-2*math.pi/n_angles,seed+2*math.pi/n_angles),method='bounded',options={'xatol':1e-12})
            solutions.append((opt.fun,opt.x))
        best=min(solutions)
        val,x,rot=score(best[1],keep=True)
        result[str(mirror)]={'angles':n_angles,'discrete_min_translation_slack':float(arr.min()),'optimized_min_translation_slack':val,'best_theta':float(best[1]),'translation_xy':x[:2]}
    result['warning']='Numerical LP only. Proof requires independent_checker.py exact orientation cover.'
    (DATA/'independent_scipy_lp.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    return result
if __name__=='__main__':print(json.dumps(run(),indent=2))
