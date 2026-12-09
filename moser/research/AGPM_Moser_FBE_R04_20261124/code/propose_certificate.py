"""Proposal engine (untrusted). R04 vs exact parent FBE-R03, pure rational Farkas witness builder.
All proofs checked by independent verify_fbe_r04.py; this uses numerical guidance only for witness selection.
"""
from __future__ import annotations
import itertools,json,math,zipfile
from pathlib import Path
from fractions import Fraction as F
from hashlib import sha256
import numpy as np
P=Path(__file__).resolve().parents[1]
PARENT=P/'parent/AGPM_Moser_FBE_R03_SelfContained_Reply_20261124.zip'
PARENT_ENTRY='AGPM_Moser_FBE_R03_SelfContained_Reply_20261124/FBE_R03_SELFCONTAINED_BUNDLE.json'

def load_parent():
  with zipfile.ZipFile(PARENT) as z: return json.loads(z.read(PARENT_ENTRY))

LENGTHS=[F(217,500),F(85,500),F(21,500),F(177,500)]
TURNS=[F(6,7),F(6,13),F(1,17)]

def fstr(a):return f'{a.numerator}/{a.denominator}'
def vstr(pt):return [fstr(pt[0]),fstr(pt[1])]
def cdot(a,b):return a[0]*b[0]+a[1]*b[1]
def cross(a,b):return a[0]*b[1]-a[1]*b[0]
def cayley(t):return ((1-t*t)/(1+t*t),(2*t)/(1+t*t))
def rot(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
def build_worm():
  assert sum(LENGTHS,F(0))==F(1)
  pts=[(F(0),F(0))];u=(F(1),F(0))
  for i,l in enumerate(LENGTHS):
    pts.append((pts[-1][0]+l*u[0],pts[-1][1]+l*u[1]))
    if i<len(TURNS):u=rot(u,cayley(TURNS[i]))
  return pts

def get_facets(h):
  out=[]
  for i,a in enumerate(h):
    b=h[(i+1)%len(h)];n=(b[1]-a[1],a[0]-b[0]);rhs=cdot(n,a)
    assert all(cdot(n,p)<=rhs for p in h),i
    out.append((n,rhs))
  return out

def circles(facets):
  out=[];N=len(facets)
  for inds in itertools.combinations(range(N),3):
    ni,nj,nk=[facets[i][0] for i in inds]
    di=cross(nj,nk);dj=cross(nk,ni);dk=cross(ni,nj)
    if min(di,dj,dk)>0:out.append((inds,(di,dj,dk)))
    elif max(di,dj,dk)<0:out.append((inds,(-di,-dj,-dk)))
  return out

def dye(path):
  a,b=F(-1),F(1)
  for bit in path:
    m=(a+b)/2
    if bit=='0':b=m
    else:a=m
  return a,b

def poly_coeff(mu,sgn,verts,facets,fi,vi,lams):
  c0=c1=c2=F(0)
  for fac,vix,l in zip(fi,vi,lams):
    n,h=facets[fac];vx,vy=verts[vix];vy*=mu
    A=cdot(n,(vx,vy));B=2*(n[1]*vx-n[0]*vy)
    c0+=l*(sgn*A-h);c1+=l*sgn*B;c2+=l*(-sgn*A-h)
  return c0,c1,c2

def exact_poly_min(c,a,b):
  c0,c1,c2=c;values=[(a,c0+c1*a+c2*a*a),(b,c0+c1*b+c2*b*b)]
  if c2>0:
    v=-c1/(2*c2)
    if a<v<b:values.append((v,c0+c1*v+c2*v*v))
  return min(values,key=lambda v:v[1])

def producer(limit_depth=11):
  data=load_parent()
  parent_h=[tuple(F(k) for k in v) for v in data['hull_vertices_exact']]
  facets=get_facets(parent_h)
  circuits=circles(facets)
  verts=build_worm()
  hnum=np.array([float(x[1]) for x in facets]);nnum=np.array([[float(y) for y in f[0]] for f in facets]);vnum=np.array([[float(z) for z in v] for v in verts])
  cmat=[]
  for inds,lamb in circuits:
    lamb=[float(a) for a in lamb];lamb=np.array(lamb)/sum(lamb)
    cmat.append((inds,lamb))
  leaves=[];recs={}
  def try_it(mu,sgn,path):
    a,b=dye(path);mid=float((a+b)/2)
    cr=(1-mid*mid)/(1+mid*mid)*sgn
    si=2*mid/(1+mid*mid)*sgn
    pnum=vnum*np.array([1,mu]);xp=cr*pnum[:,0]-si*pnum[:,1];yp=si*pnum[:,0]+cr*pnum[:,1]
    projs=(nnum[:,0,None]*xp[None,:]+nnum[:,1,None]*yp[None,:]);maxvi=np.argmax(projs,axis=1)
    gains=np.max(projs,axis=1)-hnum
    order=sorted(range(len(cmat)),key=lambda i:-sum(w*gains[j] for j,w in zip(cmat[i][0],cmat[i][1])))
    choices=[]
    for rank in order:
      inds,lamb=circuits[rank];vi=tuple(int(maxvi[j]) for j in inds)
      c=poly_coeff(mu,sgn,verts,facets,inds,vi,lamb)
      x,m=exact_poly_min(c,a,b)
      if m>0:
        mass=sum(l*(abs(facets[j][0][0])+abs(facets[j][0][1])) for j,l in zip(inds,lamb))
        eps=m/(2*mass)
        choices.append((eps,rank,vi,c,x,m))
        if len(choices)>=12: break
    if not choices:
      if len(path)>=limit_depth: raise RuntimeError(f'cannot certify {mu,sgn,path}, t∈[{a},{b}]')
      try_it(mu,sgn,path+'0');try_it(mu,sgn,path+'1');return
    eps,rank,vi,c,x,m=max(choices,key=lambda z:z[0]);inds,lams=circuits[rank]
    leaves.append({'mirror':mu,'chart':sgn,'binary_path':path,'facets':list(inds),'curve_vertices':list(vi),'orientation_interval':[fstr(a),fstr(b)],'lambda_positive':[fstr(l) for l in lams],'quadratic_coeff':[fstr(cj) for cj in c],'minimum_at':fstr(x),'min_poly_positive':fstr(m),'robust_linf_eps':fstr(eps)})
  for mu in (1,-1):
    for sgn in (1,-1):try_it(mu,sgn,'')
  m_eps=min(F(r['robust_linf_eps']) for r in leaves)
  meta={'schema':'eml-agpm-moser-fbe-r04-independent-all-o2-v1','parent':'AGPM_Moser_FBE_R03_SelfContained_Reply_20261124.zip','parent_fbe_r03_receipt_sha256':data['fbe_r03_receipt_sha256'],'parent_area_exact':data['hull_area_exact'], 'target_hull_vertices':data['hull_vertices_exact'],'worm_id':'ShoulderArchPerturb4_217_85_21_177','worm_lengths':[fstr(x) for x in LENGTHS], 'worm_turn_params':[fstr(t) for t in TURNS], 'worm_vertices_exact':[vstr(v) for v in verts], 'orientation_convention':'for mirror ±1 and sigma ±1, positions = sigma*R(Cayley(t))*diag(1,mirror)*v+translation; t in [-1,1]', 'proof_method':'positive Farkas triples, exact quadratic lower minima on dyadic t interval', 'leaves':sorted(leaves,key=lambda z:(-z['mirror'],-z['chart'],z['binary_path'])),'leaf_count':len(leaves),'maximum_depth':max(len(x['binary_path']) for x in leaves),'l_infinity_robust_expansion_bound':fstr(m_eps),'min_eps_approx':float(m_eps),'guards':{'all_O2_SE2_UNSAT_vs_parent_fbe_r03_proved':True,'unconditional_all_unit_curves_universality_of_new_hull_proved':False,'global_Moser_minimum_proved':False,'shape_uniqueness_proved':False}}
  print('new cert',len(leaves),'max depth',meta['maximum_depth'],'eps',m_eps,'approx',float(m_eps))
  P.joinpath('certificates/CERTIFICATE_FBE_R04.json').write_text(json.dumps(meta,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
  return meta

if __name__=='__main__':producer()
