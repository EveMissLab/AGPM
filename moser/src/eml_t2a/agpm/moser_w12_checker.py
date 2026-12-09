"""W12 independent rule checker. Does NOT import W12 producer or W12 core.

Reconstructs real-domain Cayley inequalities from the pinned W10/W11 source
geometry. Affine-in-parameter translations create rational cubic polynomials;
Bernstein convex-hull coefficients certify the full closed real interval.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib,json,re
from . import moser_w11_checker as old
from . import moser_w10_checker as geo

SCHEMA='agpm-moser-w12-affine-translation-cubic-v1'
SCOPE='W11_PINNED_FINITE_NET_SE2_63_CELLS_AFFINE_TRANSLATION_CUBIC'
BRIDGE='POSITIVE_CAYLEY_DENOMINATOR_BERNSTEIN_CUBIC_WHOLE_REAL_INTERVAL'
PARENT_SHA='039039daa13a4ada1dbadf1146e4d97de43044bed7f9b341df1b9c29655142dc'
PARENT_COMMIT='7da5468ac8f4d4d137fae6960b0ad54685c947cc'
NOTE=('Pinned 1089 three-vertex W3 overcover dictionary with 1/2 L-infinity '
        'support-error sufficient bound, 61 W11 Cayley cells and 2 new narrow '
        'SE2 cells. Each path has a rational translation affine in Cayley u '
        'over one selected closed interval. Full-interval cubic Bernstein '
        'control coefficients are rechecked independently. Finite catalog '
        'and bounded producer policy only. W3 continuum bridge is an analytic '
        'lemma, not Lean-checked; no optimal Moser, competitive upper-bound '
        'or catalog impossibility claim. M15 native checker not invoked.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str

def need(ok,reason):
    if not ok:raise ValueError(reason)

def fields(obj,keys):
    need(type(obj) is dict and set(obj)==set(keys),'W12 unexpected/missing fields')

def rat(text):
    need(type(text) is str and 1<=len(text)<=185,'invalid rational type')
    q=F(text)
    need(str(q)==text and q.numerator.bit_length()<=512 and q.denominator.bit_length()<=512,
         'noncanonical/oversized exact rational')
    return q

def digest(v):
    return hashlib.sha256((json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')).hexdigest()

def dot(a,b):return a[0]*b[0]+a[1]*b[1]

def poly_sum(a,b):
    return tuple((a[i] if i<len(a) else F(0))+(b[i] if i<len(b) else F(0))
                 for i in range(max(len(a),len(b))))

def poly_mult(a,b):
    out=[F(0)]*(len(a)+len(b)-1)
    for i,x in enumerate(a):
        for j,y in enumerate(b):out[i+j]+=x*y
    return tuple(out)

def poly_eval(a,u):
    q=F(0)
    for x in reversed(a):q=q*u+x
    return q

def controls(a,l,r):
    need(len(a)==4 and l<r,'W12 needs degree 3 and positive cell width')
    derivative=(a[1],2*a[2],3*a[3]);length=r-l
    ql=poly_eval(a,l);qr=poly_eval(a,r)
    return (ql,ql+length*poly_eval(derivative,l)/3,
            qr-length*poly_eval(derivative,r)/3,qr)

def de_casteljau_halves(c):
    a,b,d,e=c
    ab=(a+b)/2;bd=(b+d)/2;de=(d+e)/2
    abd=(ab+bd)/2;bde=(bd+de)/2
    middle=(abd+bde)/2
    return (a,ab,abd,middle),(middle,bde,de,e)

def nonpositive(c,remaining):
    if max(c)<=0:return True
    if remaining<=0:return False
    l,r=de_casteljau_halves(c)
    return nonpositive(l,remaining-1) and nonpositive(r,remaining-1)

def projection_poly(point,normal):
    x,y=point;nx,ny=normal
    # Expand nx*((1-u^2)x-2uy)+ny*(2ux+(1-u^2)y).
    return (nx*x+ny*y,2*(ny*x-nx*y),-nx*x-ny*y)

def curve_poly(point,normal,left,right,left_move,right_move,limit):
    nx,ny=normal
    v0=dot(normal,left_move);v1=dot(normal,right_move)
    rate=(v1-v0)/(right-left)
    shift=(v0-rate*left+F(1,2)*(abs(nx)+abs(ny))-limit,rate)
    return poly_sum(projection_poly(point,normal),poly_mult(shift,(F(1),F(0),F(1))))

def point_truth_at(point,normal,translation,limit,u):
    x,y=point;nx,ny=normal
    X=(1-u*u)*x-2*u*y
    Y=2*u*x+(1-u*u)*y
    return (nx*X+ny*Y)/(1+u*u)+dot(normal,translation)+F(1,2)*(abs(nx)+abs(ny))<=limit

def check_source(source):
    fields(source,{'id','parent_w11_replay_sha256','parent_w11_commit',
          'base_inward_step','target_inward_step','inward_denominator',
          'new_cayley_centers','new_cayley_radius','max_paths','search_policy'})
    need(type(source['id']) is str and source['id'] in ('complete_affine_translation','budget_40_affine_translation'),
         'invalid source id')
    need(source['parent_w11_replay_sha256']==PARENT_SHA and source['parent_w11_commit']==PARENT_COMMIT,
         'unrecognized W11 parent')
    need(type(source['base_inward_step']) is int and source['base_inward_step']==87
         and type(source['target_inward_step']) is int and source['target_inward_step']==132
         and type(source['inward_denominator']) is int and source['inward_denominator']==65536,
         'unapproved support step')
    need(source['new_cayley_centers']==['-385/512','385/512']
         and source['new_cayley_radius']=='1/65536'
         and source['search_policy']=='FIRST_CERTIFIED_ENDPOINT_LP_AND_CUBIC_BERNSTEIN',
         'unexpected angle catalog or proof policy')
    budget=source['max_paths']
    need(type(budget) is int and budget in (40,1089)
         and (source['id']=='complete_affine_translation')==(budget==1089),'bad path budget')
    return budget

def inspect(cert):
    fields(cert,{'schema','scope','bridge','source','source_sha256','parent_w11_replay_sha256',
          'angle_cells','old_area_exact','new_area_exact','area_reduction_exact','new_polygon',
          'facet_normals','new_support_rhs','finite_dictionary_total','examined_paths',
          'dictionary_exhausted','placements','used_angle_counts','new_angle_placements',
          'nonconstant_affine_placements','certified_bernstein_subdivision_depth',
          'orientation_group','outcome','complete_angle_search_proved',
          'native_m15_checker_invoked','lean_machine_checked','global_moser_optimum_proved',
          'competitive_new_moser_bound_proved','note'})
    need((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),'invalid W12 cert identity')
    need(cert['orientation_group']=='SE2' and cert['note']==NOTE and
         all(cert[k] is False for k in ('complete_angle_search_proved','native_m15_checker_invoked',
                    'lean_machine_checked','global_moser_optimum_proved','competitive_new_moser_bound_proved')),
         'overclaim of W12 theorem status')
    src=cert['source'];budget=check_source(src)
    need(cert['source_sha256']==digest(src) and cert['parent_w11_replay_sha256']==PARENT_SHA,
         'source/parent fingerprint mismatch')
    normals,h0=old.geometry()
    old_rhs=tuple(a-F(87,65536) for a in h0)
    rhs=tuple(a-F(132,65536) for a in h0)
    _,old_area=geo.polygon(normals,old_rhs)
    points,area=geo.polygon(normals,rhs)
    need(area<old_area and
         cert['old_area_exact']==str(old_area) and cert['new_area_exact']==str(area)
         and cert['area_reduction_exact']==str(old_area-area)
         and cert['new_polygon']==[[str(a),str(b)] for a,b in points]
         and cert['facet_normals']==[[str(a),str(b)] for a,b in normals]
         and cert['new_support_rhs']==[str(h) for h in rhs],
         'polygon / area / support not independently reproduced')
    cells=old.angle_list()+((F(-385,512),F(1,65536),1),
                             (F(385,512),F(1,65536),1))
    need(len(cells)==63 and cert['angle_cells']==[[str(t),str(r),e] for t,r,e in cells],
         'angle cells incomplete/modified')
    need(cert['finite_dictionary_total']==1089 and cert['examined_paths']==budget and
         cert['dictionary_exhausted'] is (budget==1089) and
         cert['certified_bernstein_subdivision_depth']==2 and
         cert['outcome']==('CERTIFIED_W12_AFFINE_CAYLEY_FINITE_NET' if budget==1089
                             else 'CERTIFIED_W12_BUDGETED_PREFIX'),
         'false dictionary exhaustion or search status')
    rows=cert['placements'];need(type(rows) is list and len(rows)==budget,'missing paths')
    paths=geo.grid_paths()
    need(len(paths)==1089,'upstream grid dictionary mismatch')
    usage=[0]*63;nonconstant=0
    for i,row in enumerate(rows):
        fields(row,{'path_index','angle_cell_index','translation_left','translation_right'})
        need(type(row['path_index']) is int and row['path_index']==i,'path index missing/duplicated')
        j=row['angle_cell_index'];need(type(j) is int and 0<=j<63,'unsupported angle index')
        for key in ('translation_left','translation_right'):
            need(type(row[key]) is list and len(row[key])==2,'invalid translation pair')
        a=tuple(rat(v) for v in row['translation_left']);b=tuple(rat(v) for v in row['translation_right'])
        t,r,hand=cells[j];need(hand==1 and r>0,'non-SE2 angle')
        l=t-r;h=t+r
        for point in paths[i]:
            for normal,limit in zip(normals,rhs):
                need(point_truth_at(point,normal,a,limit,l) and
                     point_truth_at(point,normal,b,limit,h),
                     f'W12 endpoint placement invalid on path {i}')
                polynomial=curve_poly(point,normal,l,h,a,b,limit)
                need(len(polynomial)==4 and nonpositive(controls(polynomial,l,h),2),
                     f'W12 cubic Bernstein rejected path {i}')
        usage[j]+=1
        nonconstant+=int(a!=b)
    need(cert['used_angle_counts']==usage and
         cert['new_angle_placements']==sum(usage[61:]) and
         cert['nonconstant_affine_placements']==nonconstant,
         'W12 catalog usage/affine activation dishonest')
    return {'examined':budget,'new_angle_paths':sum(usage[61:]),'dynamic':nonconstant,
            'area':str(area),'complete':budget==1089}

def verify(cert):
    try:
        result=inspect(cert)
        return Verification(True,'ACCEPTED_W12_EXACT_AFFINE_CONTINUUM',json.dumps(result,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,ArithmeticError,RecursionError) as ex:
        return Verification(False,'REJECTED',f'{type(ex).__name__}: {str(ex)[:150]}')
