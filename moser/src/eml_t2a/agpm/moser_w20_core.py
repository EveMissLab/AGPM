"""W20 untrusted proposal executor. Pure rational arithmetic, no I/O and no M1.

W19 is advisory. W20 actually finds 12 certified point-angle SE(2) placements
and transfers the remaining 665 verified W15 placements by facetwise upper
inequalities. Every producer record must be rechecked by moser_w20_checker.
"""
from __future__ import annotations
from fractions import Fraction as F
from hashlib import sha256
import json
from . import moser_w3_core as w3

SCHEMA='agpm-moser-w20-sparse-reroute-facet-release-v1'
SCOPE='CONDITIONAL_W15_SE2_SOURCE_W19_RARE_CELL_EXECUTION'
P19='26af29b5860ce16201a8353a077522d3877f5c4c8f368d8a65d1aecf8ddb54fd'
C19='89c52f8'  # commit prefix verified against real Git in the Windows gate
P19_MAIN='06e6eb1ee3415f3cdc87713a53cf3b7d059cbf5f6fdc7b26b78447b9d293cc8e'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P18_MAIN='48c367b97db5cc9f6f0fd4966f1af043f7083cad7b77ae081c8303ba3892675f'
IDS=(0,8,16,24)
DENSE=(0,8)
RARE=(16,24)
GUARDS={'w15_original_placements_replayed_inside_w20':False,
        'w19_original_parent_independently_replayed_inside_w20':False,
        'finite_1089_dictionary_complete_at_this_stage':True,
        'unconditional_world_moser_optimum_proved':False,
        'new_competitive_moser_area_bound_proved':False,
        'all_rotation_angles_searched':False,
        'lean_coq_checked':False,
        'runtime_speedup_claimed':False}
NOTE=('W19 executed action: in the bounded original W15 677-path ledger, retain '
      'the 665 dense-cell placements by exact facetwise margin transfer and '
      'replace 12 sparse-cell placements with explicit exact Cayley SE(2) '
      'rotations and rational translations, proven by 8 halfplane inequalities '
      'per path for W3 chord plus rotated quantization error. W15 W3 analytic '
      'source bridge and independent W19 Windows parent gate remain EXTERNAL '
      'antecedents. Budget prefix is not an exhaustive claim. No Moser optimum '
      'or competitive upper bound and no formal kernel verification is claimed.')


def canonical(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')

def digest(obj):return sha256(canonical(obj)).hexdigest()

def dot(a,b):return a[0]*b[0]+a[1]*b[1]

def intersection(n,h,m,k):
    det=n[0]*m[1]-n[1]*m[0]
    if det==0:raise ValueError('parallel support lines')
    return ((h*m[1]-n[1]*k)/det,(n[0]*k-h*m[0])/det)

def polygon(normals,rhs):
    points=tuple(intersection(normals[i-1],rhs[i-1],normals[i],rhs[i]) for i in range(8))
    for i,n in enumerate(normals):
        if dot(n,points[i])!=rhs[i] or dot(n,points[(i+1)%8])!=rhs[i]:raise ValueError('inactive facet')
        if any(dot(n,p)>rhs[i] for p in points):raise ValueError('support containment lost')
        a,b,c=points[i-1],points[i],points[(i+1)%8]
        if (b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])<=0:
            raise ValueError('polygon non-strictly convex')
    area=sum((p[0]*points[(i+1)%8][1]-p[1]*points[(i+1)%8][0]
              for i,p in enumerate(points)),F(0))/2
    if area<=0:raise ValueError('area nonpositive')
    return points,area


def exact_cayley(t):return (1-t*t)/(1+t*t),2*t/(1+t*t)

def transformed(p,t,T):
    c,s=exact_cayley(t)
    return (c*p[0]-s*p[1]+T[0],s*p[0]+c*p[1]+T[1])

def rounded_error(normal,t,beta):
    c,s=exact_cayley(t)
    nx,ny=normal
    return beta/4 + (abs(nx*c+ny*s)+abs(ny*c-nx*s))/8

def motion_rhs(path,t,normals,rhs,betas):
    c,s=exact_cayley(t)
    out=[]
    for i,(nx,ny) in enumerate(normals):
        support=max(nx*(c*x-s*y)+ny*(s*x+c*y) for x,y in path)
        out.append(rhs[i]-support-rounded_error((nx,ny),t,betas[i]))
    return tuple(out)


def feasible_vertices(normals,rhs):
    points=set()
    for i in range(8):
        for j in range(i+1,8):
            try:p=intersection(normals[i],rhs[i],normals[j],rhs[j])
            except ValueError:continue
            if all(dot(normal,p)<=value for normal,value in zip(normals,rhs)):
                points.add(p)
    return tuple(sorted(points))


def half_up(q):return (2*q.numerator+q.denominator)//(2*q.denominator)

def find_translation(path,t,normals,rhs,betas,den=1024):
    limits=motion_rhs(path,t,normals,rhs,betas)
    vertices=feasible_vertices(normals,limits)
    if not vertices:return None
    centroid=tuple(sum((p[k] for p in vertices),F(0))/len(vertices) for k in range(2))
    snapped=tuple(F(half_up(x*den),den) for x in centroid)
    txy=snapped if all(dot(n,snapped)<=v for n,v in zip(normals,limits)) else centroid
    return txy,min(v-dot(n,txy) for n,v in zip(normals,limits))


def new_geometry(parent):
    w18=parent['parent_w18_certificate']
    w17=w18['parent_w17_certificate']
    normals=tuple(tuple(map(F,x)) for x in w17['facet_normals'])
    old_rhs=tuple(F(row['new_rhs_exact']) for row in w18['facet_bounds'])
    bounds={k:tuple(F(next(row['local_bound_exact'] for row in facet['cells']
                         if row['cell_index']==k)) for facet in parent['facet_grid_bounds']) for k in IDS}
    global_bound=tuple(F(row['uniform_bound_exact']) for row in parent['facet_grid_bounds'])
    release=tuple(min((global_bound[i]-bounds[k][i])/8 for k in DENSE) for i in range(8))
    updated=tuple(a-b for a,b in zip(old_rhs,release))
    oldpoly,oldarea=polygon(normals,old_rhs)
    newpoly,newarea=polygon(normals,updated)
    betas=tuple(F(row['upper_norm_exact']) for row in w17['rational_norm_bounds'])
    return (normals,betas,old_rhs,updated,release,oldpoly,oldarea,newpoly,newarea,bounds,global_bound)


def produce(source,parent,w16):
    if source['parent_w19_replay_sha256']!=P19 or source['parent_w19_commit']!=C19:
        raise ValueError('W19 lineage changed')
    if digest(parent)!=P19_MAIN or digest(w16)!=P16:raise ValueError('parent digests altered')
    limit=source['source_prefix']
    if limit not in (677,40) or type(limit) is not int or source['case_id']!=('full_12_path_verified_action' if limit==677 else 'budget_40_verified_action'):
        raise ValueError('unsupported source prefix')
    if source['policy']!='EXECUTE_TOP_W19_RARE_CELL_REROUTE_POINT_SE2' or source['translation_grid_denominator']!=1024:
        raise ValueError('action strategy changed')
    (normals,betas,old_rhs,hnew,release,oldpoly,oldarea,newpoly,newarea,bounds,global_bound)=new_geometry(parent)
    indices=w16['profiles'][0]['certificate']['retained_indices']
    rows=parent['path_atlas'][:limit]
    grid=w3.grid_dictionary(2,F(1,4))
    reassigned=[];inherited=[]
    for rank,row in enumerate(rows):
        idx=indices[rank];oldcell=row['angle_cell_index']
        if oldcell in DENSE:
            inherited.append(idx)
        elif oldcell in RARE:
            for t in (F(-71,100),F(-7,10)) if oldcell==16 else (F(71,100),F(7,10)):
                candidate=find_translation(grid[idx],t,normals,hnew,betas)
                if candidate is not None:break
            if candidate is None:raise ValueError('failed exact reroute path '+str(idx))
            xy,slack=candidate
            reassigned.append({'path_index':idx,'old_cell':oldcell,
                'new_cayley_t_exact':str(t),'translation_exact':list(map(str,xy)),
                'min_support_slack_exact':str(slack)})
        else:raise ValueError('original W15 cell not allowed')
    entries=[{'facet_index':i, 'old_rhs_exact':str(old_rhs[i]),
              'dense_cell_0_upper_exact':str(bounds[0][i]),
              'dense_cell_8_upper_exact':str(bounds[8][i]),
              'common_upper_exact':str(global_bound[i]),
              'released_support_exact':str(release[i]),
              'new_rhs_exact':str(hnew[i])} for i in range(8)]
    cert={'schema':SCHEMA,'scope':SCOPE,'source':source,'source_sha256':digest(source),
        'parent_w19_main_sha256':P19_MAIN,'parent_w19_replay_sha256':P19,
        'parent_w16_replay_sha256':P16,'parent_w15_replay_sha256':P15,
        'source_paths_examined':limit,'source_dictionary_paths':1089,
        'source_exclusions':412,'original_retained_paths':677,
        'exhausted_all_retained_paths':limit==677,
        'inherited_path_count':len(inherited),'inherited_ids_sha256':digest(inherited),
        'rerouted_paths':reassigned,'rerouted_path_count':len(reassigned),
        'used_old_angle_cells':[0,8,16,24],
        'reassigned_cells':[16,24],'certified_new_action_facets':[0,2,4,6],
        'facet_releases':entries,
        'old_polygon':[[str(x),str(y)] for x,y in oldpoly],
        'new_polygon':[[str(x),str(y)] for x,y in newpoly],
        'old_area_exact':str(oldarea),'new_area_exact':str(newarea),
        'area_reduction_exact':str(oldarea-newarea),
        'cost_proxy':{'inherited_facet_comparisons':8*len(inherited),
            'reassigned_vertex_facet_checks':3*8*len(reassigned),
            'exact_reroute_witness_count':len(reassigned),'cpu_time_claimed':False},
        'claim':('CONDITIONAL_W20_FULL_677_SE2_RARE_CELL_REROUTE_AREA_TRANSFER' if limit==677
                 else 'CONDITIONAL_W20_NONEXHAUSTIVE_40_PREFIX_REROUTE'),
        'scope_guards':GUARDS.copy(),'note':NOTE}
    return cert
