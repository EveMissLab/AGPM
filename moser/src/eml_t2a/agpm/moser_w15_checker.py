"""Independent W15 rational dual/pruning and full SE2 placement verifier.

Does NOT import W15 producer or core. Parent W14 main must be supplied and is
fully rechecked. Implements the 1D quadratic minimization via three regions,
not the producer's list-of-stationary-points approach.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import json
from . import moser_w14_checker as w14,moser_w13_checker as p13

SCHEMA='agpm-moser-w15-joint-sample-dual-v1'
SCOPE='W14_PINNED_THREE_SAMPLE_JOINT_QUADRATIC_NECESSITY_SE2_FINITE_NET'
BRIDGE='EXACT_RATIONAL_WEIGHTED_TWO_STEP_MINIMUM_PLUS_CUBIC_BERNSTEIN'
PARENT_REPLAY_SHA='227683b464a98f2d64a6c18a5d1e12d10e7b79230fa6828296af24e9946c004f'
PARENT_MAIN_SHA='eaac3378818fb7ac18b552d4c217ab2cdef743f4a8cb84c48d35ab09a5a6354e'
PARENT_COMMIT='b1393d1de8872f016adeb2f25008b0d2aee58928'
NOTE=('W15 uses the SAME middle sample for both adjacent Lipschitz steps. '
      'For any true 1-Lipschitz source, (1/4)|z1|^2+|z2-z1|^2<=5/16. '
      'An exact lower bound over CLOSED independent quantization squares '
      'greater than 5/16 proves the rounded triple unliftable. '
      'Only 48 new paths are removed beyond W14 364, leaving 677. '
      'The retained 677 are not proven liftable; they receive full exact '
      'SE2 finite-dictionary placement certificates under the W3 analytic bridge. '
      'All angle choices are W14-parent pinned, step 2190 is a selected '
      '8-facet valid shape, not a globally optimal or competitive Moser bound. '
      'No native CAD/Lean check, no all-angle or shape completeness.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str

def need(c,m):
    if not c:raise ValueError(m)

def keys(x,*names):
    need(type(x) is dict and set(x)==set(names),'unexpected certificate fields')

def num(raw):
    need(type(raw) is str and 1<=len(raw)<=240,'rational must be string')
    v=F(raw)
    need(str(v)==raw and max(v.numerator.bit_length(),v.denominator.bit_length())<=512,'invalid rational')
    return v

def clamp(z,l,h):return min(h,max(l,z))

def independent_axis_min(c1,c2):
    """Exact quadratic-program minimum, separately by y-clamp regions."""
    a=F(1,4);b=F(1)
    l,h=c1-F(1,8),c1+F(1,8)
    ll,hh=c2-F(1,8),c2+F(1,8)
    values=[]
    L,H=l,min(h,ll)
    if L<=H:
        x=clamp(b*ll/(a+b),L,H)
        values.append(a*x*x+b*(ll-x)**2)
    L,H=max(l,ll),min(h,hh)
    if L<=H:
        x=clamp(F(0),L,H)
        values.append(a*x*x)
    L,H=max(l,hh),h
    if L<=H:
        x=clamp(b*hh/(a+b),L,H)
        values.append(a*x*x+b*(x-hh)**2)
    need(bool(values),'empty 1D quantization intervals')
    return min(values)

def independent_dual_min(path):
    return sum((independent_axis_min(path[1][j],path[2][j]) for j in (0,1)),F(0))

def source_check(s):
    keys(s,'id','parent_w14_replay_sha256','parent_w14_main_sha256',
         'parent_w14_commit','mesh_intervals','grid_step','rounding',
         'joint_dual_weight_01','joint_dual_weight_12','old_step',
         'new_step','denominator','max_retained_paths','angle_policy',
         'motion_policy','source_class')
    budget=s['max_retained_paths']
    need(type(budget) is int and budget in (40,677),'invalid prefix')
    need(s['id']==('complete_joint_sample_dual' if budget==677 else 'budget_40_joint_prefix'),
         'wrong profile id')
    need((s['parent_w14_replay_sha256'],s['parent_w14_main_sha256'],s['parent_w14_commit'])==
         (PARENT_REPLAY_SHA,PARENT_MAIN_SHA,PARENT_COMMIT),'wrong W14 parent')
    need(type(s['mesh_intervals']) is int and s['mesh_intervals']==2 and
         s['grid_step']=='1/4' and s['rounding']=='CLOSED_NEAREST_COORDINATE_Q_OVER_2' and
         s['joint_dual_weight_01']=='1/4' and s['joint_dual_weight_12']=='1' and
         type(s['old_step']) is int and s['old_step']==2048 and
         type(s['new_step']) is int and s['new_step']==2190 and
         type(s['denominator']) is int and s['denominator']==65536 and
         s['angle_policy']=='REUSE_W14_VERIFIED_PATH_ANGLES' and
         s['motion_policy']=='FOUR_SEGMENTS_FIRST_16_RETAINED_ELSE_TWO' and
         s['source_class']=='NORMALIZED_ARCLENGTH_ONE_LIPSCHITZ',
         'changed W15 source semantics')
    return budget

def check(cert,parent):
    keys(cert,'schema','scope','bridge','source','source_sha256','parent_w14_replay_sha256',
         'parent_w14_main_sha256','finite_dictionary_total','w14_pairwise_excluded_count',
         'w15_joint_additional_excluded_count','cumulative_excluded_count',
         'not_excluded_count','joint_dual_threshold_exact','newly_excluded_paths',
         'retained_indices','examined_retained_paths','retained_dictionary_exhausted',
         'facet_normals','facet_rhs','polygon','prior_area_exact','area_exact',
         'area_improvement_exact','angle_cells','placements','angle_use_counts',
         'four_segment_placements','nonconstant_placements','bernstein_subdivision_depth',
         'orientation_group','outcome','se2_cover_subject_to_w3_bridge',
         'all_retained_paths_certified','all_kept_paths_proven_liftable',
         'native_m15_m21_checked','lean_machine_checked',
         'all_angle_catalogs_exhausted','general_moser_optimum_proved',
         'competitive_new_moser_bound_proved','note')
    need((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),'W15 certificate scope')
    need(cert['note']==NOTE and cert['orientation_group']=='SE2','note/orientation altered')
    for k in ('all_kept_paths_proven_liftable','native_m15_m21_checked',
              'lean_machine_checked','all_angle_catalogs_exhausted',
              'general_moser_optimum_proved','competitive_new_moser_bound_proved'):
        need(cert[k] is False,'unsupported truth promotion '+k)
    src=cert['source'];budget=source_check(src)
    need(cert['source_sha256']==w14.sha(src) and
         cert['parent_w14_replay_sha256']==PARENT_REPLAY_SHA and
         cert['parent_w14_main_sha256']==PARENT_MAIN_SHA,'W14 origin hash altered')
    need(type(parent) is dict and w14.sha(parent)==PARENT_MAIN_SHA and
         parent.get('outcome')=='CERTIFIED_W14_EXACT_PRUNED_SE2_FINITE_NET',
         'complete W14 parent absent or noncanonical')
    w14.check(parent)   # Independently recompute ALL 725 W14 placements and 364 original exclusions.
    need(cert['finite_dictionary_total']==1089 and cert['w14_pairwise_excluded_count']==364 and
         cert['w15_joint_additional_excluded_count']==48 and
         cert['cumulative_excluded_count']==412 and cert['not_excluded_count']==677 and
         cert['joint_dual_threshold_exact']=='5/16','incorrect W15 partition metadata')
    paths=p13.parent10.grid_paths()
    kept,old_pruned=w14.independent_partition(paths)
    need(len(paths)==1089 and len(kept)==725 and len(old_pruned)==364 and
         kept==parent['retained_indices'],'original W14 partition mismatch')
    extra=[];rest=[]
    for idx in kept:
        val=independent_dual_min(paths[idx])
        if val>F(5,16):
            extra.append({'path_index':idx,'dual_minimum_exact':str(val),
                          'dual_threshold_exact':'5/16'})
        else:rest.append(idx)
    need(len(extra)==48 and len(rest)==677 and
         cert['newly_excluded_paths']==extra and cert['retained_indices']==rest,
         'joint dual proof incomplete or falsified')
    need(type(cert['examined_retained_paths']) is int and
         cert['examined_retained_paths']==budget and
         cert['retained_dictionary_exhausted'] is (budget==677) and
         cert['se2_cover_subject_to_w3_bridge'] is (budget==677) and
         cert['all_retained_paths_certified'] is (budget==677) and
         cert['outcome']==('CERTIFIED_W15_JOINT_NECESSITY_AND_SE2_FINITE_NET' if budget==677 else 'CERTIFIED_W15_JOINT_BUDGETED_PREFIX') and
         type(cert['bernstein_subdivision_depth']) is int and cert['bernstein_subdivision_depth']==2,
         'false exhaustion/unknown policy')
    normals,support=p13.parent11.geometry()
    old_rhs=tuple(z-F(2048,65536) for z in support)
    rhs=tuple(z-F(2190,65536) for z in support)
    _,oldarea=p13.parent10.polygon(normals,old_rhs)
    vertices,area=p13.parent10.polygon(normals,rhs)
    need(F(0)<area<oldarea,'incorrect area order')
    need(cert['facet_normals']==[[str(x),str(y)] for x,y in normals] and
         cert['facet_rhs']==[str(x) for x in rhs] and
         cert['polygon']==[[str(x),str(y)] for x,y in vertices] and
         cert['prior_area_exact']==str(oldarea) and
         cert['area_exact']==str(area) and
         cert['area_improvement_exact']==str(oldarea-area),'shape/area receipt falsified')
    cells=p13.exact_cells()
    need(len(cells)==65 and cert['angle_cells']==[[str(t),str(r),h] for t,r,h in cells],
         'angle catalog changed')
    rows=cert['placements']
    need(type(rows) is list and len(rows)==budget,'missing motion records')
    parent_angles={r['path_index']:r['angle_cell_index'] for r in parent['placements']}
    counts=[0]*65;multiseg=0;dynamic=0
    for rank,row in enumerate(rows):
        keys(row,'path_index','angle_cell_index','segments','translation_knots')
        idx=rest[rank]
        need(type(row['path_index']) is int and row['path_index']==idx,'wrong path index')
        j=row['angle_cell_index']
        need(type(j) is int and j==parent_angles[idx],'angle is not W14-parent pinned')
        t,r,hand=cells[j]
        need(hand==1 and r>0,'non-SE2/degenerate angle')
        segs=4 if rank<16 else 2
        need(type(row['segments']) is int and row['segments']==segs,
             'unexpected piecewise segment count')
        raw=row['translation_knots']
        need(type(raw) is list and len(raw)==segs+1,'missing translation knots')
        trans=[]
        for xy in raw:
            need(type(xy) is list and len(xy)==2,'bad translation coordinate')
            trans.append(tuple(num(z) for z in xy))
        grid=tuple(t-r+2*r*F(k,segs) for k in range(segs+1))
        for point in paths[idx]:
            for n,h in zip(normals,rhs):
                pad=F(1,2)*(abs(n[0])+abs(n[1]))
                for ang,tr in zip(grid,trans):
                    need(w14._exact_projection(point,n,ang)+w14.dot(n,tr)+pad<=h,
                         'W15 endpoint is outside container at path '+str(idx))
                for k in range(segs):
                    polynomial=w14._cubic(point,n,grid[k],grid[k+1],trans[k],trans[k+1],h)
                    coeffs=p13.cubic_controls(polynomial,grid[k],grid[k+1])
                    need(p13.all_nonpositive(coeffs,2),
                         'W15 cubic Bernstein failure at path '+str(idx))
        counts[j]+=1;multiseg+=int(segs==4);dynamic+=int(len(set(trans))>1)
    need(cert['angle_use_counts']==counts and
         type(cert['four_segment_placements']) is int and cert['four_segment_placements']==multiseg and
         type(cert['nonconstant_placements']) is int and cert['nonconstant_placements']==dynamic,
         'motion counters forged')
    return {'paths':1089,'pairwise_excluded':364,'joint_excluded':48,'retained':677,
            'examined':budget,'area':str(area),'certified_complete':budget==677}

def verify(cert,parent):
    try:
        result=check(cert,parent)
        return Verification(True,'ACCEPTED_W15_JOINT_DUAL_AND_SE2_FINITE_NET',
                            json.dumps(result,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,
            OverflowError,ArithmeticError,RecursionError) as e:
        return Verification(False,'REJECTED',f'{type(e).__name__}: {str(e)[:200]}')
