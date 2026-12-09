"""Optional visualization (numerical diagnostics only; not part of proof)."""
from __future__ import annotations
from pathlib import Path
import json,math,sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fractions import Fraction as F
from scipy.optimize import linprog

ROOT=Path(__file__).resolve().parents[1];DATA=ROOT/'data';FIG=ROOT/'figures'
Kj=json.loads((DATA/'fbe_r00_hull_52e6856.json').read_text());Wj=json.loads((DATA/'candidate_adversarial_unit_worm.json').read_text());C=json.loads((DATA/'all_se2_unsat_certificate.json').read_text());L=json.loads((DATA/'independent_scipy_lp.json').read_text())
K=np.array([[float(F(q)) for q in p] for p in Kj['hull_vertices_exact']]); W=np.array([[float(F(q)) for q in p] for p in Wj['vertices']]);Kc=np.vstack([K,K[0]])
ed=np.roll(K,-1,axis=0)-K;N=np.column_stack([ed[:,1],-ed[:,0]]);N/=np.linalg.norm(N,axis=1)[:,None];b=np.sum(N*K,axis=1);AA=np.column_stack([N,-np.ones((len(N),1))]);
fig,ax=plt.subplots(figsize=(8.4,5.6),dpi=160)
ax.plot(Kc[:,0],Kc[:,1],lw=2,label='Pinned exact FBE-R00 hull K')
ax.fill(Kc[:,0],Kc[:,1],alpha=0.1)
for mirror in (1,-1):
   inf=L[str(mirror)];t=inf['best_theta'];tx,ty=inf['translation_xy'];co,si=math.cos(t),math.sin(t)
   pts=W*np.array([1,mirror]);new=np.column_stack([co*pts[:,0]-si*pts[:,1]+tx,si*pts[:,0]+co*pts[:,1]+ty]);
   ax.plot(new[:,0],new[:,1],marker='o',ls='-',label=f'Best-fit 4-seg (mirror={mirror}), violation={inf["optimized_min_translation_slack"]:.5f}',lw=1.4,alpha=0.87)
ax.set_title('Independent 4-segment worm vs FBE-R00 pinned hull\n(best numerical poses, rigorous exclusion certified separately)')
ax.set_aspect('equal',adjustable='box');ax.grid(alpha=.16);ax.legend(fontsize=8);ax.set_xlabel('x');ax.set_ylabel('y');fig.tight_layout();fig.savefig(FIG/'FBE_R00_independent_adversarial_worm.png');plt.close(fig)

angles=np.linspace(0.,2*math.pi,240,endpoint=False)
fig,ax=plt.subplots(figsize=(9,3.8),dpi=150)
for mirror in (1,-1):
  pts=W*np.array([1,mirror]);vals=[]
  for t in angles:
    co,si=math.cos(t),math.sin(t);r=np.column_stack([co*pts[:,0]-si*pts[:,1],si*pts[:,0]+co*pts[:,1]])
    offs=b-np.max(r@N.T,axis=0)
    res=linprog([0,0,1],A_ub=AA,b_ub=offs,bounds=[(None,None)]*3,method='highs')
    vals.append(float(res.fun))
  ax.plot(angles*180/math.pi,vals,label='original' if mirror==1 else 'mirrored',lw=1.35)
ax.axhline(0,ls='--',alpha=.8);ax.set_xlabel('Rotation angle (degrees)');ax.set_ylabel('Minimum LP facet violation');ax.set_title('Independent numerical LP diagnostic (NOT the mathematical proof)');ax.grid(alpha=.18);ax.legend();fig.tight_layout();fig.savefig(FIG/'All_orientation_numerical_LP_check.png');plt.close(fig)

fig,ax=plt.subplots(figsize=(9,2.9),dpi=150)
for idx,(mirror,chart) in enumerate([(1,1),(1,-1),(-1,1),(-1,-1)]):
  for leaf in C['leaves']:
    if leaf['mirror']!=mirror or leaf['chart']!=chart:continue
    low,high=-1.,1.
    for ch in leaf['binary_path']:
        mid=(low+high)/2
        if ch=='0':high=mid
        else:low=mid
    ax.plot([low,high],[idx,idx],lw=8,solid_capstyle='butt')
ax.set_yticks(range(4),['Original / Chart +','Original / Chart -','Mirror / Chart +','Mirror / Chart -']);ax.set_xlim(-1.04,1.04);ax.set_ylim(-.8,3.8);ax.invert_yaxis();ax.set_xlabel('Cayley half-angle rational parameter');ax.set_title('27 exact dyadic leaf certificates covering all four orientation charts');ax.grid(axis='x',alpha=.2);fig.tight_layout();fig.savefig(FIG/'Exact_dyadic_orientation_coverage.png');plt.close(fig)
print('figures:',*[p.name for p in FIG.glob('*.png')])
