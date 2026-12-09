"""W14 independent exact-rational rule checker.

Does not import W14 core or producer. Reconstructs the full original 1089
W3 paths and the necessary Lipschitz liftability screen independently.
For retained paths it rechecks every angular knot and full segment polynomial.
This is a Python rule checker, not Lean/Coq or a complete liftability solver.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import json,hashlib
from . import moser_w13_checker as p13

SCHEMA='agpm-moser-w14-lipschitz-liftability-v1'
SCOPE='W13_PINNED_LIPSCHITZ_NECESSARY_LIFTABILITY_AND_SE2_FINITE_NET'
BRIDGE='EXACT_QUANTIZATION_BOX_SEPARATION_PLUS_PIECEWISE_CUBIC_BERNSTEIN'
PARENT_REPLAY_SHA='a5552cd15b766227d9bf88776a9ed113e9c4b46b42086c9b91661ea6dfb498c1'
PARENT_MAIN_SHA='19b2477367244c4fa2577d9d78b9c68312f284223c0f3bdec0bb29b6324f80db'
PARENT_COMMIT='a353d35ab13e9291b42d47f71c6a8689de27991d'
NOTE=('Exact necessary Lipschitz liftability: source samples at 0,1/2,1, '
      'initial sample exactly origin; each later sample is inside a closed '
      'coordinate q/2 quantization square around its rounded vertex. '
      'A pair of squares separated farther than the 1-Lipschitz travel '
      'budget cannot be a rounded source path. This removes only provably '
      'unliftable members of the original W3 overcover, not all unliftables. '
      'Every retained path gets a whole-interval exact SE2 translation '
      'certificate at erosion 2048/65536. The W3 chord-rounding bridge is '
      'an analytic hypothesis carried from W3, not Lean-checked. '
      'No global optimality, competitive new upper bound, complete '
      'liftability decision, all-angle search, or external CAD claim.')

@dataclass(frozen=True)
class Verification:
    accepted: bool
    verdict: str
    detail: str


def need(ok,why):
    if not ok:raise ValueError(why)


def exact_keys(obj,fields):
    need(type(obj) is dict and set(obj)==set(fields),'incorrect W14 record keys')


def number(s):
    need(type(s) is str and 1<=len(s)<=240,'non-string/oversized exact rational')
    v=F(s)
    need(str(v)==s and max(v.numerator.bit_length(),v.denominator.bit_length())<=512,
         'noncanonical or over-budget rational')
    return v


def sha(obj):
    b=(json.dumps(obj,sort_keys=True,ensure_ascii=False,
                  separators=(',',':'),allow_nan=False)+'\n').encode('utf8')
    return hashlib.sha256(b).hexdigest()


def source_check(src):
    exact_keys(src,('id','parent_w13_replay_sha256','parent_w13_main_sha256',
                    'parent_w13_commit','mesh_intervals','grid_step','quantization_rule',
                    'pruning_rule','parent_step','target_step','denominator',
                    'max_retained_paths','angle_policy','motion_policy','source_class'))
    n=src['max_retained_paths']
    need(type(n) is int and n in (40,725),'unsupported examined prefix')
    need(src['id']==('full_lipschitz_filtered_net' if n==725 else 'budget_40_lipschitz_filtered_prefix'),
         'source ID not bound to its budget')
    need(src['parent_w13_replay_sha256']==PARENT_REPLAY_SHA and
         src['parent_w13_main_sha256']==PARENT_MAIN_SHA and
         src['parent_w13_commit']==PARENT_COMMIT,'W13 parent identity mismatch')
    need(type(src['mesh_intervals']) is int and src['mesh_intervals']==2 and
         src['grid_step']=='1/4' and
         src['quantization_rule']=='CLOSED_NEAREST_COORDINATE_Q_OVER_2' and
         src['pruning_rule']=='PAIRWISE_SQUARED_BOX_DISTANCE_NECESSITY' and
         type(src['parent_step']) is int and src['parent_step']==136 and
         type(src['target_step']) is int and src['target_step']==2048 and
         type(src['denominator']) is int and src['denominator']==65536 and
         src['angle_policy']=='PARENT_FIRST_THEN_65_CELLS' and
         src['motion_policy']=='FOUR_SEGMENTS_FIRST_16_RETAINED_ELSE_TWO' and
         src['source_class']=='NORMALIZED_ARCLENGTH_ONE_LIPSCHITZ',
         'W14 source changes mathematical semantics')
    return n


def _gap(path,i,j):
    # Starting point has zero rounding error; all later points have q/2
    # uncertainty in EACH coordinate. The minimum distance between closed
    # squares is exactly computed by truncated component differences.
    q=F(1,4)
    allowance=q/2 if i==0 else q
    d0=max(F(0),abs(path[i][0]-path[j][0])-allowance)
    d1=max(F(0),abs(path[i][1]-path[j][1])-allowance)
    return d0,d1,d0*d0+d1*d1,F((j-i)**2,4)


def independent_partition(paths):
    kept=[];deleted=[]
    for index,path in enumerate(paths):
        failure=None
        for i,j in ((0,1),(0,2),(1,2)):
            dx,dy,d2,limit=_gap(path,i,j)
            if d2>limit:
                failure={'path_index':index,'pair':[i,j],
                         'dx':str(dx),'dy':str(dy),
                         'distance_squared':str(d2),'allowed_squared':str(limit)}
                break
        if failure is None:kept.append(index)
        else:deleted.append(failure)
    return kept,deleted


def dot(n,p):return n[0]*p[0]+n[1]*p[1]


def _cubic(point,n,l,r,first,last,h):
    # Independent derivation after multiplication by the positive (1+u^2).
    x,y=point;nx,ny=n
    slope=(dot(n,last)-dot(n,first))/(r-l)
    bias=dot(n,first)-slope*l+F(1,2)*(abs(nx)+abs(ny))-h
    a=nx*x+ny*y
    b=ny*x-nx*y
    return (a+bias,2*b+slope,bias-a,slope)


def _exact_projection(point,n,u):
    x,y=point;nx,ny=n
    return ((nx*x+ny*y)*(1-u*u)+2*(ny*x-nx*y)*u)/(1+u*u)


def check(cert):
    exact_keys(cert,('schema','scope','bridge','source','source_sha256',
           'parent_w13_replay_sha256','parent_w13_main_sha256',
           'finite_dictionary_total','liftability_excluded_count',
           'not_excluded_by_liftability_count','excluded_paths','retained_indices',
           'examined_retained_paths','retained_dictionary_exhausted','angle_cells',
           'facet_normals','facet_rhs','polygon','prior_area_exact',
           'area_exact','area_improvement_exact','placements','angle_use_counts',
           'four_segment_placements','nonconstant_placements',
           'bernstein_subdivision_depth','orientation_group','outcome',
           'se2_cover_subject_to_w3_analytic_bridge','all_retained_paths_certified',
           'all_angles_exhausted','all_kept_paths_proven_liftable',
           'native_m15_m20_checked','lean_machine_checked',
           'general_moser_optimum_proved','competitive_new_moser_bound_proved','note'))
    need((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),'invalid W14 scope')
    need(cert['note']==NOTE and cert['orientation_group']=='SE2','W14 note/direction drift')
    for label in ('all_angles_exhausted','all_kept_paths_proven_liftable','native_m15_m20_checked',
                  'lean_machine_checked','general_moser_optimum_proved',
                  'competitive_new_moser_bound_proved'):
        need(cert[label] is False, 'forged unsupported claim '+label)
    src=cert['source'];budget=source_check(src)
    need(cert['source_sha256']==sha(src) and
         cert['parent_w13_replay_sha256']==PARENT_REPLAY_SHA and
         cert['parent_w13_main_sha256']==PARENT_MAIN_SHA,
         'W13 parent/source SHA changed')
    need(cert['finite_dictionary_total']==1089 and
         cert['liftability_excluded_count']==364 and
         cert['not_excluded_by_liftability_count']==725,'dictionary classification counts changed')
    paths=p13.parent10.grid_paths()
    need(len(paths)==1089,'W3 original grid dictionary changed')
    kept,deleted=independent_partition(paths)
    need(len(kept)==725 and len(deleted)==364,'independent net partition differs')
    need(cert['retained_indices']==kept and cert['excluded_paths']==deleted,
         'missing/forged source-liftability exclusions')
    need(type(cert['examined_retained_paths']) is int and cert['examined_retained_paths']==budget and
         cert['retained_dictionary_exhausted'] is (budget==725) and
         cert['se2_cover_subject_to_w3_analytic_bridge'] is (budget==725) and
         cert['all_retained_paths_certified'] is (budget==725) and
         cert['outcome']==('CERTIFIED_W14_EXACT_PRUNED_SE2_FINITE_NET' if budget==725
                            else 'CERTIFIED_W14_FILTERED_BUDGETED_PREFIX') and
         type(cert['bernstein_subdivision_depth']) is int and
         cert['bernstein_subdivision_depth']==2,
         'false global exhaustion/decision status')
    normals,base=p13.parent11.geometry()
    old_rhs=tuple(h-F(136,65536) for h in base)
    new_rhs=tuple(h-F(2048,65536) for h in base)
    old_vertices,old_area=p13.parent10.polygon(normals,old_rhs)
    vertices,area=p13.parent10.polygon(normals,new_rhs)
    need(F(0)<area<old_area,'no strict area decrease')
    need(cert['facet_normals']==[[str(x),str(y)] for x,y in normals] and
         cert['facet_rhs']==[str(x) for x in new_rhs] and
         cert['polygon']==[[str(x),str(y)] for x,y in vertices] and
         cert['prior_area_exact']==str(old_area) and cert['area_exact']==str(area) and
         cert['area_improvement_exact']==str(old_area-area),
         'facet/area/polygon mismatch')
    cells=p13.exact_cells()
    need(len(cells)==65 and cert['angle_cells']==[[str(t),str(r),hand] for t,r,hand in cells],
         'angle catalog differs from original W13')
    rows=cert['placements']
    need(type(rows) is list and len(rows)==budget,'missing retained source records')
    counts=[0]*65;multiseg=0;dynamic=0
    for rank,row in enumerate(rows):
        exact_keys(row,('path_index','angle_cell_index','segments','translation_knots'))
        idx=kept[rank]
        need(type(row['path_index']) is int and row['path_index']==idx,
             'missing/reordered rounded path witness')
        angle=row['angle_cell_index']
        need(type(angle) is int and 0<=angle<65,'invalid SE2 angle cell index')
        t,r,hand=cells[angle]
        need(hand==1 and r>0,'unpermitted reflection or empty angle')
        segments=4 if rank<16 else 2
        need(type(row['segments']) is int and row['segments']==segments,
             'invalid four/two segment policy')
        raw=row['translation_knots']
        need(type(raw) is list and len(raw)==segments+1,'missing translation knot')
        points=[]
        for xy in raw:
            need(type(xy) is list and len(xy)==2,'bad translation point')
            points.append(tuple(number(v) for v in xy))
        knots=tuple(t-r+2*r*F(i,segments) for i in range(segments+1))
        # Endpoint verification detects errors before Bernstein inequalities.
        for v in paths[idx]:
            for n,h in zip(normals,new_rhs):
                pad=F(1,2)*(abs(n[0])+abs(n[1]))
                for u,tr in zip(knots,points):
                    need(_exact_projection(v,n,u)+dot(n,tr)+pad<=h,
                         f'W14 endpoint invalid path={idx}')
                for j in range(segments):
                    coeff=_cubic(v,n,knots[j],knots[j+1],points[j],points[j+1],h)
                    controls=p13.cubic_controls(coeff,knots[j],knots[j+1])
                    need(p13.all_nonpositive(controls,2),
                         f'W14 Bernstein cubic fails path={idx} segment={j}')
        counts[angle]+=1;multiseg+=int(segments==4)
        dynamic+=int(len(set(points))>1)
    need(cert['angle_use_counts']==counts and
         type(cert['four_segment_placements']) is int and cert['four_segment_placements']==multiseg and
         type(cert['nonconstant_placements']) is int and cert['nonconstant_placements']==dynamic,
         'forged angle-use or motion counters')
    return {'kept':725,'pruned':364,'examined':budget,'area':str(area),
            'four_segment_motion':multiseg,'dynamic_motion':dynamic,
            'finite_exhaustive':budget==725}


def verify(cert):
    try:
        r=check(cert)
        return Verification(True,'ACCEPTED_W14_LIPSCHITZ_NET_AND_PIECEWISE_CUBICS',
                            json.dumps(r,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OverflowError,
            ArithmeticError,RecursionError) as e:
        return Verification(False,'REJECTED',f'{type(e).__name__}: {str(e)[:180]}')
