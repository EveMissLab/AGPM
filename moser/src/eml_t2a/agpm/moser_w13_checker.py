"""Independent AGPM-Moser W13 exact finite-net certificate checker.

DOES NOT import W13 producer or W13 core. Independently reconstructs the 65
Cayley cells, exact geometry, original W3 paths, signed polynomial coefficients,
Bernstein controls and the two dyadic subintervals of every path placement.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
import hashlib,json
from . import moser_w10_checker as parent10,moser_w11_checker as parent11

SCHEMA='agpm-moser-w13-piecewise-cayley-v1'
SCOPE='PINNED_W12_SE2_FINITE_NET_ONE_KNOT_PIECEWISE_TRANSLATION'
BRIDGE='POSITIVE_CAYLEY_DENOMINATOR_TWO_CUBIC_BERNSTEIN_SEGMENTS'
PARENT_SHA='06f18183048aa27974efa341934897725568f46540b0bb87fc2902e28d5a7b0d'
PARENT_MAIN_SHA='07686d03a0e3d2e1aeab467e91bcbeb84a4c63d4b873372a4641fb7e42cace25'
PARENT_COMMIT='70dad4498e1d292c1a2ae76568273a7ed545ee94'
BASE_STEP=132
STEP=136
DEN=65536
EPS=Q(1,2)
NOTE=('W12-pinned 1089 three-vertex W3 overcover dictionary with epsilon=1/2; '
      '63 inherited rational Cayley cells and two shifted narrow SE2 cells. '
      'Each path is certified on a chosen closed Cayley interval by continuous '
      'one-knot piecewise-affine translation, checked via two cubic Bernstein '
      'inequalities per point/facet. A finite budget is not exhaustion. '
      'W3 continuum approximation lemma is an analytic assumption not Lean-checked. '
      'No all-angle completeness, optimal Moser, new competitive bound, '
      'Lean kernel or native M15/M18 proof is claimed.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def require(cond,msg):
    if not cond:raise ValueError(msg)

def keys(o,ks):
    require(type(o) is dict and set(o)==set(ks),'unexpected/missing W13 fields')

def rational(s):
    require(type(s) is str and 1<=len(s)<=185,'non-string/big rational field')
    v=Q(s)
    require(str(v)==s and v.numerator.bit_length()<=512 and v.denominator.bit_length()<=512,
            'noncanonical or oversized rational')
    return v

def sha(obj):
    raw=(json.dumps(obj,ensure_ascii=False,sort_keys=True,
                    separators=(',',':'),allow_nan=False)+'\n').encode('utf8')
    return hashlib.sha256(raw).hexdigest()

def dot(a,b):return a[0]*b[0]+a[1]*b[1]

def exact_cells():
    old=parent11.angle_list()
    require(len(old)==61,'W11 ancestor angular basis changed')
    prev=old+((Q(-385,512),Q(1,65536),1),
              (Q(385,512),Q(1,65536),1))
    extra=((Q(-385,512)-Q(40,65536),Q(1,1048576),1),
           (Q(385,512)+Q(11,65536),Q(1,1048576),1))
    return prev+extra


def eval_poly(p,u):
    y=Q(0)
    for x in reversed(p):y=y*u+x
    return y


def cubic_controls(p,l,r):
    """Convert power basis in u to cubic Bernstein basis on [l,r]."""
    require(len(p)==4 and l<r,'invalid exact cubic/interval')
    h=r-l
    f=eval_poly(p,l)
    deriv=eval_poly((p[1],2*p[2],3*p[3]),l)
    sec=p[2]+3*p[3]*l
    q1=h*deriv
    q2=h*h*sec
    q3=h*h*h*p[3]
    return (f, f+q1/3, f+2*q1/3+q2/3, f+q1+q2+q3)


def split(c):
    a,b,d,e=c
    x=(a+b)/2;y=(b+d)/2;z=(d+e)/2
    v=(x+y)/2;w=(y+z)/2;s=(v+w)/2
    return (a,x,v,s),(s,w,z,e)


def all_nonpositive(c,depth=2):
    if max(c)<=0:return True
    if depth==0:return False
    l,r=split(c)
    return all_nonpositive(l,depth-1) and all_nonpositive(r,depth-1)


def polynomial(point,normal,start,end,tr0,tr1,h):
    x,y=point;nx,ny=normal
    dx=(dot(normal,tr1)-dot(normal,tr0))/(end-start)
    b=dot(normal,tr0)-dx*start+EPS*(abs(nx)+abs(ny))-h
    a=nx*x+ny*y
    return (a+b, 2*(ny*x-nx*y)+dx, b-a, dx)


def endpoint_ok(point,normal,u,trans,h):
    x,y=point;nx,ny=normal
    v=(nx*((1-u*u)*x-2*u*y)+ny*(2*u*x+(1-u*u)*y))/(1+u*u)
    return v+dot(normal,trans)+EPS*(abs(nx)+abs(ny))<=h


def source_gate(s):
    keys(s,('id','parent_w12_replay_sha256','parent_w12_main_sha256',
            'parent_w12_commit','base_step','target_step','step_denominator',
            'added_angle_centers','added_angle_radius','knot_policy',
            'max_paths','search_policy'))
    budget=s['max_paths']
    require(type(s['id']) is str and s['id'] in ('complete_65_piecewise_translation','budget_40_piecewise_prefix'),
            'unsupported W13 id')
    require(s['parent_w12_replay_sha256']==PARENT_SHA
            and s['parent_w12_main_sha256']==PARENT_MAIN_SHA
            and s['parent_w12_commit']==PARENT_COMMIT,'W12 parent pins changed')
    require(type(s['base_step']) is int and s['base_step']==BASE_STEP
            and type(s['target_step']) is int and s['target_step']==STEP
            and type(s['step_denominator']) is int and s['step_denominator']==DEN,
            'modified W13 geometry')
    require(s['added_angle_centers']==['-6165/8192','49291/65536']
            and s['added_angle_radius']=='1/1048576'
            and s['knot_policy']=='MIDPOINT_SHARED_CONTINUOUS_ONE_KNOT'
            and s['search_policy']=='FIRST_CERTIFIED_PIECEWISE_BERNSTEIN',
            'unsupported angle/translation policy')
    require(type(budget) is int and budget in (40,1089)
            and (s['id']=='complete_65_piecewise_translation')==(budget==1089),
            'unsupported finite prefix')
    return budget


def inspect(cert):
    keys(cert,('schema','scope','bridge','source','source_sha256',
               'parent_w12_replay_sha256','parent_w12_main_sha256','angle_cells',
               'old_area_exact','new_area_exact','area_reduction_exact',
               'polygon','facet_normals','facet_rhs',
               'finite_dictionary_total','examined_paths','dictionary_exhausted',
               'placements','used_angle_counts','new_angle_placements',
               'nonconstant_piecewise_placements','bernstein_depth',
               'orientation_group','outcome','all_angles_exhausted',
               'native_m15_m18_checker_invoked','lean_machine_checked',
               'global_moser_optimum_proved','competitive_new_bound_proved','note'))
    require((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),'unrecognized W13 theorem scope')
    require(cert['note']==NOTE and cert['orientation_group']=='SE2', 'W13 orientation/note changed')
    for flag in ('all_angles_exhausted','native_m15_m18_checker_invoked',
                 'lean_machine_checked','global_moser_optimum_proved','competitive_new_bound_proved'):
        require(cert[flag] is False,'unsupported W13 global/formal claim '+flag)
    source=cert['source'];budget=source_gate(source)
    require(cert['source_sha256']==sha(source) and
            cert['parent_w12_replay_sha256']==PARENT_SHA and
            cert['parent_w12_main_sha256']==PARENT_MAIN_SHA,
            'parent/source SHA mismatch')
    normals,base=parent11.geometry()
    rhs_old=tuple(x-Q(BASE_STEP,DEN) for x in base)
    rhs_new=tuple(x-Q(STEP,DEN) for x in base)
    _,old_area=parent10.polygon(normals,rhs_old)
    vertices,new_area=parent10.polygon(normals,rhs_new)
    require(0<new_area<old_area,'nondecreasing area')
    require(cert['facet_normals']==[[str(x),str(y)] for x,y in normals] and
            cert['facet_rhs']==list(map(str,rhs_new)) and
            cert['polygon']==[[str(x),str(y)] for x,y in vertices] and
            cert['old_area_exact']==str(old_area) and
            cert['new_area_exact']==str(new_area) and
            cert['area_reduction_exact']==str(old_area-new_area),
            'area / polygon / facet discrepancy')
    cells=exact_cells()
    require(len(cells)==65 and cert['angle_cells']==[[str(t),str(r),z] for t,r,z in cells],
            'angle cell catalog altered')
    require(cert['finite_dictionary_total']==1089 and cert['examined_paths']==budget
            and cert['dictionary_exhausted'] is (budget==1089)
            and type(cert['bernstein_depth']) is int and cert['bernstein_depth']==2
            and cert['outcome']==('CERTIFIED_W13_PIECEWISE_SE2_FINITE_NET' if budget==1089
                                  else 'CERTIFIED_W13_BUDGETED_PREFIX'),
            'finite source, outcome, or Bernstein budget altered')
    rows=cert['placements']
    require(type(rows) is list and len(rows)==budget,'missing/extra path rows')
    paths=parent10.grid_paths()
    require(len(paths)==1089,'pinned W3 finite dictionary no longer present')
    counts=[0]*65;dynamic=0
    for i,row in enumerate(rows):
        keys(row,('path_index','angle_cell_index','translation_knots'))
        require(type(row['path_index']) is int and row['path_index']==i,'path index mismatch or skipped')
        j=row['angle_cell_index']
        require(type(j) is int and 0<=j<65,'illegal angle index')
        raw=row['translation_knots']
        require(type(raw) is list and len(raw)==3,'one internal translation knot required')
        move=[]
        for v in raw:
            require(type(v) is list and len(v)==2,'bad translation pair')
            move.append(tuple(rational(z) for z in v))
        t,r,hand=cells[j]
        require(hand==1 and r>0,'reflection or zero-width Cayley interval')
        points=(t-r,t,t+r)
        # Check all 3 knots explicitly, independently of Bernstein.
        for point in paths[i]:
            for n,h in zip(normals,rhs_new):
                for u,tr in zip(points,move):
                    require(endpoint_ok(point,n,u,tr,h),f'invalid translation endpoint path={i}')
                for k in (0,1):
                    coeff=polynomial(point,n,points[k],points[k+1],move[k],move[k+1],h)
                    require(all_nonpositive(cubic_controls(coeff,points[k],points[k+1]),2),
                            f'cubic Bernstein failure path={i} cell={j} half={k}')
        counts[j]+=1
        dynamic+=int(len(set(move))>1)
    require(cert['used_angle_counts']==counts
            and cert['new_angle_placements']==sum(counts[63:])
            and cert['nonconstant_piecewise_placements']==dynamic,
            'usage/dynamic count forgery')
    return {'area':str(new_area),'examined':budget,'new_cells_used':sum(counts[63:]),
            'nonconstant_translations':dynamic,'complete':budget==1089}


def verify(cert):
    try:
        ans=inspect(cert)
        return Verification(True,'ACCEPTED_W13_TWO_SEGMENT_BERNSTEIN',json.dumps(ans,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,
            ArithmeticError,RecursionError) as exc:
        return Verification(False,'REJECTED',f'{type(exc).__name__}: {str(exc)[:160]}')
