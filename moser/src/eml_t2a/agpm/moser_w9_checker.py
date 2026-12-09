"""Independent W9 rational geometry + all-parameter interval checker.

No imports of W9 producer/core. The producer's translator and search choice are
NOT trusted: checks every exact selected halfplane for every finite path,
rebuilds all catalog areas, and independently verifies each AGPM-M1 witness.

A failed candidate is not a mathematical impossibility result; the W3 mesh
bridge remains an analytic lemma outside Lean/Coq formal verification.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from . import moser_w8_checker as w8c
from . import moser_w5_checker as w5c
from . import moser_w3_checker as w3c
from . import moser_w1_checker as w1c
from .m1_checker import verify_certificate

SCHEMA='agpm-moser-w9-joint-facet-translation-v1'
SCOPE='W8_PINNED_SE2_FINITE_NET_JOINT_NORMAL_SUPPORT_AND_PATHWISE_TRANSLATIONS'
BRIDGE='EXACT_RATIONAL_CAYLEY_PROJECTION_PLUS_INDEPENDENT_PATHWISE_TRANSLATIONS'
PARENT_REPLAY_SHA='f33e005959a02aa6129de8e0ba49fa689c14a5f10e44bbdb818ce0d5b7c87827'
PARENT_MAIN_SHA='f36c97b978988f729b51cf84008fda365df7dee6d6797da6d93920bbd0d47645'
NORMALS=((F(0),F(-1)),(F(1),F(-1)),(F(1),F(0)),(F(1),F(1)),
         (F(0),F(1)),(F(-1),F(1)),(F(-1),F(0)),(F(-1),F(-1)))
NOTE=('W8-pinned 1089-path finite dictionary, original per-path SE2 Cayley cells, '
      'one rational translation per path and exact support erosion. Finite '
      '17-geometry catalog only; all 1089 continuous-cell placements are '
      'certified. Candidate search results do not prove any global Moser '
      'minimum, best angle choice, or the absence of unmodeled placements. '
      'W3 analytic mesh bridge and Python M1 rule kernel are not Lean-checked.')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str

def require(ok,why):
    if not ok:raise ValueError(why)

def shape(x,keys):
    require(type(x) is dict and set(x)==set(keys),'noncanonical W9 schema fields')

def exact(s):
    require(type(s) is str and 1<=len(s)<=180,'rational field malformed')
    v=F(s)
    require(str(v)==s and v.numerator.bit_length()<=512 and v.denominator.bit_length()<=512,
            'rational field noncanonical or exceeds bit budget')
    return v

def dot(a,b):return a[0]*b[0]+a[1]*b[1]

def decode_xy(x):
    require(type(x) is list and len(x)==2,'coordinate must be exact pair')
    return tuple(exact(v) for v in x)

def source_policy(s):
    shape(s,{'id','parent_w8_replay_sha256','parent_w8_main_certificate_sha256',
          'support_inward_denominator','support_inward_steps',
          'normal_tilt_denominator','max_catalog_candidates','search_policy'})
    require(type(s['id']) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',s['id']) is not None,
            'bad case id')
    require((s['parent_w8_replay_sha256'],s['parent_w8_main_certificate_sha256'])==
            (PARENT_REPLAY_SHA,PARENT_MAIN_SHA),'W8 origin changed')
    require(type(s['support_inward_denominator']) is int and s['support_inward_denominator']==65536
            and type(s['support_inward_steps']) is int and s['support_inward_steps']==35
            and type(s['normal_tilt_denominator']) is int and s['normal_tilt_denominator']==32768,
            'support/normal quantization changed')
    require(type(s['max_catalog_candidates']) is int and 1<=s['max_catalog_candidates']<=17,
            'catalog budget invalid')
    require(s['search_policy']=='BOUNDED_JOINT_NORMAL_RHS_WITH_EXACT_PATHWISE_TRANSLATION',
            'W9 search policy invalid')
    return s['max_catalog_candidates']

def normals_of(steps):
    require(type(steps) in (list,tuple) and len(steps)==8 and all(type(k) is int for k in steps),
            'eight integer normal steps required')
    d=32768
    return tuple((x-F(k,d)*y,y+F(k,d)*x) for (x,y),k in zip(NORMALS,steps))

def intersect(a,A,b,B):
    det=a[0]*b[1]-a[1]*b[0]
    require(det!=0,'degenerate facet intersection')
    return ((A*b[1]-a[1]*B)/det,(a[0]*B-A*b[0])/det)

def polygon(h,steps):
    n=normals_of(steps)
    require(len(h)==8,'support width mismatch')
    pts=tuple(intersect(n[(i-1)%8],h[(i-1)%8],n[i],h[i]) for i in range(8))
    checked,area=w1c.convex_polygon([[str(x),str(y)] for x,y in pts])
    require(pts==checked,'polygon vertex ordering differs')
    for i,normal in enumerate(n):
        require(dot(normal,pts[i])==h[i] and dot(normal,pts[(i+1)%8])==h[i]
                and all(dot(normal,p)<=h[i] for p in pts),
                'inactive facet, inverted winding or overlapping edge')
    return pts,area

def candidate_catalog(steps,budget):
    out=[(0,tuple(steps))]
    for i in range(8):
        for delta in (-1,1):
            new=list(steps);new[i]+=delta
            out.append((1+2*i+(0 if delta==-1 else 1),tuple(new)))
    return tuple(out[:budget])

def atan_enclosures(t,h):
    """Independent rational interval bounds for Cayley (cos, sin)."""
    a=t-h;b=t+h
    min2=F(0) if a<=0<=b else min(a*a,b*b)
    max2=max(a*a,b*b)
    low=1+min2;high=1+max2
    def div_bounds(v,w):
        data=(v/low,v/high,w/low,w/high)
        return min(data),max(data)
    return div_bounds(1-max2,1-min2),div_bounds(2*a,2*b)

def multiply(I,s):
    a=s*I[0];b=s*I[1]
    return min(a,b),max(a,b)

def add(A,B):return A[0]+B[0],A[1]+B[1]

def projection_limits(path,cell,normals,eps):
    t,r,hand=cell
    cosine,sine=atan_enclosures(t,r)
    result=[]
    for nx,ny in normals:
        bound=None
        for x,y in path:
            first=multiply(cosine,nx*x+hand*ny*y)
            second=multiply(sine,ny*x-hand*nx*y)
            upper=add(first,second)[1]
            bound=upper if bound is None else max(bound,upper)
        result.append(bound+eps*(abs(nx)+abs(ny)))
    return tuple(result)

def midpoint_points(path,cell,translation):
    t,_,hand=cell
    c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
    tx,ty=translation
    return tuple((c*x-hand*s*y+tx,s*x+hand*c*y+ty) for x,y in path)

def verify(cert):
    try:
        shape(cert,{'schema','scope','bridge','source','source_sha256',
            'parent_w8_main_certificate_sha256','parent_w8_main_certificate',
            'baseline_normals_exact','new_normals_exact','new_support_rhs_exact',
            'candidate_catalog','selected_catalog_index','selected_signed_normal_tilt_steps',
            'old_container_polygon','new_container_polygon','base_area_exact',
            'new_area_exact','area_reduction_exact','area_reduction_fraction',
            'dictionary_total_paths','dictionary_exhausted','tube_epsilon_exact',
            'placements','min_certified_interval_slack_exact','m1_midpoint_witnesses',
            'agpm_m1_midpoint_witness_count','outcome','catalog_exhausted',
            'all_selected_cayley_intervals_certified','all_pathwise_translations_exact_rational',
            'se2_cover_certified_subject_to_w3_bridge','certified_catalog_geometry_minimum_only',
            'global_moser_optimum_proved','competitive_new_moser_bound_proved',
            'all_rotation_angles_exhausted','continuous_local_optimum_proved',
            'lean_machine_checked','note'})
        require((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),
                'wrong W9 proof scope')
        src=cert['source'];budget=source_policy(src)
        require(cert['source_sha256']==w3c.sha(src),'source SHA-256 mismatch')
        parent=cert['parent_w8_main_certificate']
        require(w3c.sha(parent)==PARENT_MAIN_SHA and
                cert['parent_w8_main_certificate_sha256']==PARENT_MAIN_SHA,
                'not pinned W8 complete parent')
        prior=w8c.verify(parent)
        require(prior.accepted and parent['outcome']=='CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP',
                'independent W8 parent verification failed')
        old=tuple(decode_xy(xy) for xy in parent['new_container_polygon'])
        prev=parent['optimized_w5_certificate']
        oldw5,old_area,segments,q,path_budget,policy,cells=w5c.read_source(prev['source'])
        require(oldw5==old and segments==2 and q==F(1,4) and
                path_budget>=1089 and policy=='SE2_ONLY' and
                len(prev['placements'])==1089 and
                prev['outcome']=='EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED',
                'W8 finite dictionary/SE2 source invalid')
        basecounts=parent['chosen_signed_tilt_steps']
        oldnorm=normals_of(basecounts)
        h0=tuple(dot(oldnorm[i],old[i]) for i in range(8))
        rhs=tuple(hi-F(35,65536) for hi in h0)
        require(cert['baseline_normals_exact']==[[str(x),str(y)] for x,y in oldnorm] and
                cert['new_support_rhs_exact']==list(map(str,rhs)),
                'parent normal / support source altered')
        catalog=[];good=[]
        for k,steps in candidate_catalog(basecounts,budget):
            try:
                pts,area=polygon(rhs,steps)
            except (ValueError,ZeroDivisionError):
                catalog.append({'catalog_index':k,'normal_steps':list(steps),
                                'polygon_valid':False,'area_exact':None})
                continue
            catalog.append({'catalog_index':k,'normal_steps':list(steps),
                            'polygon_valid':True,'area_exact':str(area)})
            if F(0)<area<old_area:good.append((area,k,steps))
        require(good,'no strict-area-improvement candidate')
        chosenarea,chosenindex,chosensteps=min(good)
        newpoly,verified_area=polygon(rhs,chosensteps)
        normals=normals_of(chosensteps)
        require(cert['candidate_catalog']==catalog and
                cert['selected_catalog_index']==chosenindex and
                cert['selected_signed_normal_tilt_steps']==list(chosensteps),
                'candidate ranking or catalog trace forged')
        require(cert['new_normals_exact']==[[str(x),str(y)] for x,y in normals] and
                cert['old_container_polygon']==[[str(x),str(y)] for x,y in old] and
                cert['new_container_polygon']==[[str(x),str(y)] for x,y in newpoly],
                'normal/facet/vertex witness changed')
        require(verified_area==chosenarea<old_area and
                cert['base_area_exact']==str(old_area) and
                cert['new_area_exact']==str(verified_area) and
                cert['area_reduction_exact']==str(old_area-verified_area) and
                cert['area_reduction_fraction']==str((old_area-verified_area)/old_area),
                'strict rational area decrease not supported')
        paths=w3c.dictionary(2,F(1,4))
        eps=F(1,2)
        require(len(paths)==1089 and cert['dictionary_total_paths']==len(paths) and
                cert['dictionary_exhausted'] is True and
                cert['tube_epsilon_exact']==str(eps),'incorrect W3 universal finite-net gate')
        rows=cert['placements']
        require(type(rows) is list and len(rows)==len(paths),'missing/duplicate path certificates')
        used=set(); expected_rows=[]; minimum=None
        for index,path in enumerate(paths):
            parent_row=prev['placements'][index]
            require(parent_row['path_index']==index,'W8 source placement order malformed')
            index_cell=parent_row['angle_cell_index']
            cell=cells[index_cell]
            require(cell[2]==1,'reflection not supported')
            row=rows[index]
            shape(row,{'path_index','angle_cell_index','translation',
                       'midpoint_vertex_indices','min_interval_facet_slack_exact'})
            require(type(row['path_index']) is int and row['path_index']==index and
                    type(row['angle_cell_index']) is int and row['angle_cell_index']==index_cell,
                    'path order or parent Cayley selection changed')
            tr=decode_xy(row['translation'])
            limits=projection_limits(path,cell,normals,eps)
            margins=tuple(rhs[i]-limits[i]-dot(normals[i],tr) for i in range(8))
            require(all(v>=0 for v in margins),'uncertified continuous angle/path placement')
            m=min(margins)
            require(row['min_interval_facet_slack_exact']==str(m),'path interval margin altered')
            minimum=m if minimum is None else min(minimum,m)
            mid=midpoint_points(path,cell,tr)
            used.update(mid)
            expected_rows.append(mid)
        ordered=tuple(sorted(used)); ids={xy:i for i,xy in enumerate(ordered)}
        for row,mid in zip(rows,expected_rows):
            require(type(row['midpoint_vertex_indices']) is list and
                    row['midpoint_vertex_indices']==[ids[x] for x in mid],
                    'path midpoint incidence altered')
        require(cert['min_certified_interval_slack_exact']==str(minimum) and minimum>=0,
                'global nonnegative slack ledger changed')
        witnesses=cert['m1_midpoint_witnesses']
        require(type(witnesses) is list and len(witnesses)==len(ordered) and
                type(cert['agpm_m1_midpoint_witness_count']) is int and
                cert['agpm_m1_midpoint_witness_count']==len(ordered),
                'M1 midpoint witness list incomplete')
        formula=w3c.expected_formula(newpoly,eps)
        for item,(x,y) in zip(witnesses,ordered):
            shape(item,{'point','m1_witness'})
            require(item['point']==[str(x),str(y)],'M1 midpoint order changed')
            proof=item['m1_witness']
            require(type(proof) is dict and proof.get('claim')=='WITNESS_PROVED' and
                    proof.get('witness')==[str(x),str(y)] and
                    proof.get('formula')==formula and
                    proof.get('box')==[[str(x-F(1,4)),str(x+F(1,4))],
                                      [str(y-F(1,4)),str(y+F(1,4))]],
                    'M1 payload/witness/formula was altered')
            v=verify_certificate(proof)
            require(v.accepted and v.verdict=='ACCEPTED_WITNESS_PROVED',
                    'AGPM-M1 independent checker rejects new midpoint')
        complete=budget==17
        expected=('CERTIFIED_JOINT_FINITE_CATALOG_AREA_WINNER' if complete else
                  'CERTIFIED_JOINT_BUDGETED_CATALOG_IMPROVEMENT')
        require(cert['outcome']==expected and cert['catalog_exhausted'] is complete and
                cert['certified_catalog_geometry_minimum_only'] is complete and
                all(cert[key] is True for key in (
                    'all_selected_cayley_intervals_certified',
                    'all_pathwise_translations_exact_rational',
                    'se2_cover_certified_subject_to_w3_bridge')) and
                all(cert[key] is False for key in (
                    'global_moser_optimum_proved','competitive_new_moser_bound_proved',
                    'all_rotation_angles_exhausted','continuous_local_optimum_proved',
                    'lean_machine_checked')) and cert['note']==NOTE,
                'exceeded limited catalog theorem scope')
        return Verification(True,'ACCEPTED_'+expected,
                f'{len(paths)} exact pathwise SE2 angle intervals and translations; '
                f'{len(ordered)} AGPM M1 witnesses; finite catalog {budget}/17; '
                f'area {old_area} -> {verified_area}; no global Moser theorem')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,
            RecursionError,AssertionError) as e:
        return Verification(False,'REJECTED',str(e)[:280])
