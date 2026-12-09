from __future__ import annotations
import json,math
from pathlib import Path
from fractions import Fraction as F
from propose_certificate import P,PARENT,load_parent,build_worm,cayley,rot,fstr,vstr,cross

def hull_ccw(points):
 pts=sorted(set(points)); lo=[];hi=[]
 def cro(o,a,b):return cross((a[0]-o[0],a[1]-o[1]),(b[0]-o[0],b[1]-o[1]))
 for a in pts:
  while len(lo)>1 and cro(lo[-2],lo[-1],a)<=0:lo.pop()
  lo.append(a)
 for a in reversed(pts):
  while len(hi)>1 and cro(hi[-2],hi[-1],a)<=0:hi.pop()
  hi.append(a)
 return lo[:-1]+hi[:-1]

def area(pts):
 return sum(cross(pts[i],pts[(i+1)%len(pts)]) for i in range(len(pts)))/2

def located(w,tt,trans):
 u=cayley(tt);return [tuple(x+z for x,z in zip(rot(v,u),trans)) for v in w]

parent=load_parent()
parent_h=[tuple(F(z) for z in x) for x in parent['hull_vertices_exact']]
num=json.loads((P/'exploration/new_placement_numeric.json').read_text('utf-8'))[0];ths=num['poses'];
w=build_worm();mir=[(x,-y) for x,y in w];new=[]
for mu,ids,aa,tx,ty,coords in ((1,'ShoulderArchPerturb4_217_85_21_177',*ths[:3],w),(-1,'ShoulderArchPerturb4_217_85_21_177_Mirror',*ths[3:],mir)):
 t=F(math.tan(aa/2)).limit_denominator(30000);t0=F(tx).limit_denominator(100000);t1=F(ty).limit_denominator(100000)
 vv=located(coords,t,(t0,t1)); new.append({'curve_id':ids,'mirror':mu,'cayley_t':fstr(t),'translation':[fstr(t0),fstr(t1)],'placed_vertices_exact':[vstr(v) for v in vv]})
 print(ids,'theta',aa,'cayley',t,'tx',t0,'ty',t1,'bbox',min(x[0] for x in vv),max(x[0] for x in vv))
K=hull_ccw(parent_h+sum(([tuple(F(z) for z in p) for p in x['placed_vertices_exact']] for x in new),[]));A=area(K)
print('hull vertices',len(K),'area',A,'decimal',float(A),'gap',float(A-F(parent['hull_area_exact'])),'pi12',math.pi/12)
assert A>F(parent['hull_area_exact']) and A<F(223,71*12)
recs={'schema':'eml-agpm-moser-fbe-r04-exact-21-curve-extension-v1','parent_area_exact':parent['hull_area_exact'],'parent_hull_vertices':parent['hull_vertices_exact'],'new_worm_placements':new,'new_hull_vertices':[vstr(p) for p in K],'new_hull_area_exact':fstr(A),'strictly_less_than_archimedes_pi_12_lower':True,'total_curve_count':21,'guards':{'exact_21_curve_placements_proved':True,'universality_for_all_unit_curves_proved':False,'optimal_area_proved':False}}
(P/'certificates/PLACEMENT_FBE_R04.json').write_text(json.dumps(recs,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
