"""Deterministic finite fixtures; all proof claims independently checked."""
from __future__ import annotations
from fractions import Fraction as F
from pathlib import Path
import json
from agpm_m18 import _m16_checker_ref as m

ROOT=Path(__file__).resolve().parents[1]
Z={};O={0:F(1)};X={1:F(1)}
def C(k):return {0:F(k)} if k else {}
def add(*terms):
 r={}
 for z in terms:r=m.add(r,z)
 return r
def minus(p):return m.scale(p,F(-1))
def multiple(p,q):return m.mult(p,q)
def line(v,u=O):return (v,u,Z)
def times(p,q):
 out=[{}, {}, {}]
 for i,pp in enumerate(p):
  for j,qq in enumerate(q):
   if i+j<=2:out[i+j]=add(out[i+j],multiple(pp,qq))
   elif pp and qq:raise ValueError('Y_DEGREE_TOO_HIGH')
 return tuple(out)
def scaled(p,c):return tuple(multiple(x,c) for x in p)
def x_only(p):return (p,Z,Z)
def atom(p,relation='='):
 return {'b':m.dense(p[0]),'a':m.dense(p[1]),'c':m.dense(p[2]),'relation':relation}
def domain(lo=None,hi=None,lc=False,hc=False):
 return {'lower':str(lo) if lo is not None else None,
         'upper':str(hi) if hi is not None else None,
         'lower_closed':bool(lc),'upper_closed':bool(hc)}
def source(name,polys,relations=None,mode='EXISTS',dx=None,dy=None,formula=None):
 rels=relations if relations is not None else ['=']*len(polys)
 return {'schema':'agpm-m18-quadratic-fiber-source-v1','source_id':name,
         'variables':['x','y'],'domain':{'x':dx or domain(),'y':dy or domain()},
         'atoms':[atom(p,r) for p,r in zip(polys,rels)],
         'formula':formula or ({'atom':0} if len(polys)==1 else {'all':[{'atom':i} for i in range(len(polys))]}),
         'quantifier':mode}

Y=line(Z);YY=times(Y,Y)
YP=line(O);YSQ=times(YP,YP)
YM=line(minus(O));YSQM=times(YM,YM)
YX=line(minus(X));Y1=line(minus(O));Y2=line(minus(C(2)))
YPLUS=line(O)
XP2=add(m.mult(X,X),minus(C(2)))
P=times(YX,Y1);Q=times(YX,Y2)
S=times(YX,YPLUS);T=times(YX,YX)
R=times(YX,line(minus(m.mult(X,X))))
E=times(line(Z),line(Z))
ZQUAD=({0:F(1)},Z,{0:F(1)})
CASES=[
 source('REP_ZERO_EQ',[YY]),
 source('REP_ZERO_GLOBAL_NONNEG',[YY],['>='],'FORALL'),
 source('REP_ZERO_STRICT_GT_FALSE',[YY],['>'],'FORALL'),
 source('REP_SHIFT_NONNEG',[YSQ],['>='],'FORALL'),
 source('REP_SHIFT_NEGATIVE_EMPTY',[YSQ],['<'],'EXISTS'),
 source('REP_SHIFT_OPEN_ENDPOINT',[YSQ],['='],'EXISTS',dy=domain(lo=-1,lc=False)),
 source('REP_SHIFT_CLOSED_ENDPOINT',[YSQ],['='],'EXISTS',dy=domain(lo=-1,lc=True)),
 source('REP_REVERSE_SHIFT',[YSQM],['=']),
 source('REP_SCALED_DUPLICATE',[YSQ,scaled(YSQ,C(3))]),
 source('SHARED_TRANSVERSE',[P,Q]),
 source('SHARED_TRANSVERSE_FORALL',[P,Q],['=','='],'FORALL'),
 source('SHARED_WITH_Y_BOUND_TRUE',[P,Q],dx=domain(lo=1,hi=2,lc=True,hc=False),dy=domain(lo=1,hi=2,lc=True,hc=False)),
 source('SHARED_WITH_Y_BOUND_FALSE',[P,Q],dx=domain(lo=1,hi=2,lc=False,hc=False),dy=domain(lo=0,hi=1,lc=True,hc=False)),
 source('SHARED_SUBRESULTANT_TURN',[P,R]),
 source('SHARED_SUBRESULTANT_FORALL',[P,R],mode='FORALL'),
 source('PROPORTIONAL_VARIABLE_MULTIPLIER',[scaled(ZQUAD,add(X,O)),scaled(ZQUAD,add(X,minus(O)))]),
 source('NULLIFIED_IRRATIONAL_X',[scaled(ZQUAD,XP2),x_only(XP2)]),
 source('NULLIFIED_IRRATIONAL_X_EXCLUDED',[scaled(ZQUAD,XP2),x_only(XP2)],dx=domain(lo=0,hi=1,lc=True,hc=True)),
 source('REPEATED_NULLIFIED_IRRATIONAL_X',[scaled(YSQ,XP2),x_only(XP2)]),
 source('REPEATED_NULLIFIED_IRRATIONAL_X_FORALL',[scaled(YSQ,XP2)],mode='FORALL',relations=['>=']),
 source('REPEATED_SEPARATE_ROOTS',[YSQ,YSQM]),
 source('REPEATED_COMMON_AND_SIMPLE',[S,T]),
 source('SHARED_THREE_CURVES',[P,Q,T]),
 source('SHARED_YX_WITH_AXIS',[S,T,x_only(X)]),
 source('ZERO_ONLY_Y_DOMAIN',[YY],dy=domain(lo=0,hi=1,lc=False,hc=True)),
 source('ZERO_ONLY_Y_DOMAIN_CLOSED',[YY],dy=domain(lo=0,hi=1,lc=True,hc=False)),
 source('X_DEPENDENT_PROPORTIONAL_REPEAT',[scaled(YSQ,add(X,O)),scaled(YSQ,add(X,minus(O)))],['=','=']),
 source('X_DEPENDENT_SHARED_NONSTRICT',[P,Q],['>=','<=']),
]

def generate():
 files=[]
 for s in CASES:
  path=ROOT/'fixtures/m19_new'/(s['source_id']+'.json')
  path.parent.mkdir(parents=True,exist_ok=True)
  path.write_text(json.dumps(s,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
  files.append(path)
 return files
if __name__=='__main__':
 generate();print('M19_NEW_FIXTURES:',len(CASES))
