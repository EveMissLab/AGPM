"""Producer-independent exact-rational W20 action verifier.

W20 proves a conditional *new* finite-net SE(2) cover using old W15
placements for dense paths, plus explicitly rechecked replacements for 12 rare
paths. It does NOT import moser_w20_core or moser_w20_prover. The W15–W19
chain remains a separately mandatory native parent gate.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
import json
from itertools import product

SCHEMA='agpm-moser-w20-sparse-reroute-facet-release-v1'
SCOPE='CONDITIONAL_W15_SE2_SOURCE_W19_RARE_CELL_EXECUTION'
P19='26af29b5860ce16201a8353a077522d3877f5c4c8f368d8a65d1aecf8ddb54fd'
C19='89c52f8'
P19_MAIN='06e6eb1ee3415f3cdc87713a53cf3b7d059cbf5f6fdc7b26b78447b9d293cc8e'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P18_MAIN='48c367b97db5cc9f6f0fd4966f1af043f7083cad7b77ae081c8303ba3892675f'
MAP_SHA='492ae6765fd84a87b58c6111fc94c7510878a8046fae2d67054c7c7e7b4f30da'
IDS=(0,8,16,24)
DENSE=(0,8)
RARE=(16,24)
CELLS={0:(Q(-7,16384),Q(1,16384)),8:(Q(16377,16384),Q(1,16384)),
       16:(Q(-12295,16384),Q(1,16384)),24:(Q(12281,16384),Q(1,16384))}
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
CERT_FIELDS={'schema','scope','source','source_sha256','parent_w19_main_sha256',
    'parent_w19_replay_sha256','parent_w16_replay_sha256','parent_w15_replay_sha256',
    'source_paths_examined','source_dictionary_paths','source_exclusions',
    'original_retained_paths','exhausted_all_retained_paths','inherited_path_count',
    'inherited_ids_sha256','rerouted_paths','rerouted_path_count',
    'used_old_angle_cells','reassigned_cells','certified_new_action_facets',
    'facet_releases','old_polygon','new_polygon','old_area_exact','new_area_exact',
    'area_reduction_exact','cost_proxy','claim','scope_guards','note'}
SOURCE_FIELDS={'case_id','parent_w19_replay_sha256','parent_w19_main_sha256',
    'parent_w19_commit','parent_w16_replay_sha256','source_prefix',
    'translation_grid_denominator','policy'}
REASSIGNED_FIELDS={'path_index','old_cell','new_cayley_t_exact',
                   'translation_exact','min_support_slack_exact'}
FACET_FIELDS={'facet_index','old_rhs_exact','dense_cell_0_upper_exact',
             'dense_cell_8_upper_exact','common_upper_exact',
             'released_support_exact','new_rhs_exact'}
COST_FIELDS={'inherited_facet_comparisons','reassigned_vertex_facet_checks',
             'exact_reroute_witness_count','cpu_time_claimed'}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    verdict:str
    detail:str

def require(ok,msg):
    if not ok:raise ValueError(msg)

def exact(v):
    require(type(v) is str and 1<=len(v)<=220,'not a rational string')
    x=Q(v)
    require(str(x)==v and max(x.numerator.bit_length(),x.denominator.bit_length())<=512,
            'not a bounded canonical rational')
    return x

def shape(d,k):require(type(d) is dict and set(d)==k,'invalid certificate keys')

def canonical(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')

def digest(obj):return sha256(canonical(obj)).hexdigest()

def dot(a,b):return a[0]*b[0]+a[1]*b[1]

def poly(normals,heights):
    verts=[]
    for i in range(8):
        x,y=normals[i-1];u,v=normals[i]
        det=x*v-y*u
        require(det!=0,'parallel adjacent supports')
        hi,hj=heights[i-1],heights[i]
        verts.append(((hi*v-y*hj)/det,(x*hj-hi*u)/det))
    for i,n in enumerate(normals):
        require(dot(n,verts[i])==heights[i] and dot(n,verts[(i+1)%8])==heights[i],
                'inactive polygon facet')
        require(all(dot(n,p)<=heights[i] for p in verts),'polygon support violation')
        a,b,c=verts[i-1],verts[i],verts[(i+1)%8]
        require((b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])>0,'nonconvex polygon')
    area=sum((p[0]*verts[(i+1)%8][1]-p[1]*verts[(i+1)%8][0]
              for i,p in enumerate(verts)),Q(0))/2
    require(area>0,'nonpositive polygon area')
    return verts,area


def qmin(a,b,c,l,r):
    vals=[(a*l*l+b*l+c,l),(a*r*r+b*r+c,r)]
    if a>0:
        critical=-b/(2*a)
        if l<=critical<=r:vals.append((c-b*b/(4*a),critical))
    return min(vals)

def signed(normal,k,t,sx,sy):
    nx,ny=normal
    return k*(1+t*t)-sx*(nx*(1-t*t)+2*ny*t)-sy*(ny*(1-t*t)-2*nx*t)

def angle_l1_proved(n,k,cell_id):
    center,radius=CELLS[cell_id]
    for sx,sy in product((-1,1),repeat=2):
        nx,ny=n;a=k+sx*nx+sy*ny;b=2*(sy*nx-sx*ny);c=k-sx*nx-sy*ny
        if qmin(a,b,c,center-radius,center+radius)[0]<0:return False
    return True


def dictionary():
    """Independent enumeration of W3 D(2,1/4), 1089 indexed 3-vertex paths."""
    q=Q(1,4);routes=[((Q(0),Q(0)),)]
    for stage in (1,2):
        bound=Q(stage,2)+q/2
        radius=int(bound//q)
        pts=((q*x,q*y) for x in range(-radius,radius+1)
              for y in range(-radius,radius+1))
        # avoid exhausting generator for every parent
        choices=tuple(pts)
        routes=[line+(p,) for line in routes for p in choices
                if max(abs(p[0]-line[-1][0]),abs(p[1]-line[-1][1]))<=Q(3,4)]
    require(len(routes)==1089,'W3 path dictionary enumeration changed')
    return tuple(routes)


def sample_angle_upper(path,n,t):
    nx,ny=n;c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
    return max((nx*(c*x-s*y)+ny*(s*x+c*y) for x,y in path))

def exact_error(n,t,beta):
    c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
    nx,ny=n
    return beta/4+(abs(nx*c+ny*s)+abs(ny*c-nx*s))/8


def check(cert,w19,w16):
    shape(cert,CERT_FIELDS)
    require(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['note']==NOTE,
            'W20 proof scope modified')
    shape(cert['scope_guards'],set(GUARDS))
    require(all(type(cert['scope_guards'][k]) is bool and cert['scope_guards'][k] is v
                for k,v in GUARDS.items()),'unsupported theorem or kernel claim')
    src=cert['source'];shape(src,SOURCE_FIELDS)
    budget=src['source_prefix']
    require(type(budget) is int and budget in (677,40),'unsupported path prefix')
    require(src['case_id']==('full_12_path_verified_action' if budget==677 else
                            'budget_40_verified_action'),'source case ID changed')
    require(src['parent_w19_replay_sha256']==P19 and src['parent_w19_main_sha256']==P19_MAIN
            and src['parent_w19_commit']==C19 and src['parent_w16_replay_sha256']==P16
            and type(src['translation_grid_denominator']) is int
            and src['translation_grid_denominator']==1024
            and src['policy']=='EXECUTE_TOP_W19_RARE_CELL_REROUTE_POINT_SE2',
            'W19 parent/source policy changed')
    require(digest(src)==cert['source_sha256'],'source SHA not canonical')
    require(cert['parent_w19_main_sha256']==P19_MAIN
            and cert['parent_w19_replay_sha256']==P19
            and cert['parent_w16_replay_sha256']==P16
            and cert['parent_w15_replay_sha256']==P15,'parent claims forged')
    require(digest(w19)==P19 and digest(w16)==P16,'independent original references altered')
    rows=w19['profiles'];require(type(rows) is list and len(rows)==2,'W19 replay cases missing')
    p19=rows[0]['certificate']
    require(digest(p19)==P19_MAIN,'W19 pinned full atlas changed')
    require(p19['positive_actions_considered']==23,'W19 ranked actions changed')
    top=p19['reported_actions'][:4]
    require([a['facet_index'] for a in top]==[0,2,4,6]
            and all(a['reassignment_cells']==[16,24] and a['affected_paths']==12 for a in top),
            'not executing W19 top rare-cell action')
    w18=p19['parent_w18_certificate']
    require(digest(w18)==P18_MAIN,'W18 parent certificate changed')
    w17=w18['parent_w17_certificate']
    normals=[tuple(exact(a) for a in p) for p in w17['facet_normals']]
    require(len(normals)==8,'wrong number of support faces')
    betas=[exact(row['upper_norm_exact']) for row in w17['rational_norm_bounds']]
    require(len(betas)==8 and all(b>=0 and b*b>=dot(n,n) for b,n in zip(betas,normals)),
            'uncertified upper Euclidean norms')
    old_h=[exact(row['new_rhs_exact']) for row in w18['facet_bounds']]
    original_h=[exact(q) for q in w17['original_rhs_exact']]
    require(len(original_h)==8,'old W15 support source missing')
    atlas=p19['facet_grid_bounds'];require(len(atlas)==8,'W19 facet atlas missing')
    releases=[];new_h=[];saving_cells={}
    for i,(n,b,h,H,row) in enumerate(zip(normals,betas,old_h,original_h,atlas)):
        require(row['facet_index']==i and [exact(x) for x in row['normal_exact']]==list(n),
                'W19 source facet switched')
        glob=exact(row['uniform_bound_exact']);local={}
        require([q['cell_index'] for q in row['cells']]==list(IDS),
                'source Cayley cells incomplete')
        for r in row['cells']:
            j=r['cell_index'];val=exact(r['local_bound_exact'])
            require(type(r['local_numerator']) is int and
                    val==Q(r['local_numerator'],1<<20) and val<=glob
                    and angle_l1_proved(n,val,j),'W19 local proof overstates upper bound')
            witness=r['previous_grid_counterexample']
            sx,sy=witness['sign_x'],witness['sign_y']
            require(type(sx) is int and sx in (-1,1) and type(sy) is int and sy in (-1,1),
                    'W19 lower witness sign invalid')
            t=exact(witness['parameter_exact']);center,width=CELLS[j]
            v=signed(n,val-Q(1,1<<20),t,sx,sy)
            require(center-width<=t<=center+width and v<0 and
                    str(v)==witness['negative_gap_exact'],'W19 lower grid witness forged')
            local[j]=val
        require(max(local.values())==glob and
                w18['facet_bounds'][i]['angle_l1_upper_exact']==str(glob),
                'W18 global/cell maxima inconsistent')
        previous=Q(1,2)*(abs(n[0])+abs(n[1]))
        require(H-h==previous-(b/4+glob/8),
                'W15->W18 analytic support transfer identity fails')
        delta=min((glob-local[j])/8 for j in DENSE)
        rhs=h-delta
        for j in DENSE:
            require(rhs>=H-previous+(b/4+local[j]/8),
                    'W15 inherited dense-cell path not safe after shrinking')
        releases.append(delta);new_h.append(rhs);saving_cells[i]=local
        got=cert['facet_releases'][i]
        shape(got,FACET_FIELDS)
        require(got=={'facet_index':i,'old_rhs_exact':str(h),
            'dense_cell_0_upper_exact':str(local[0]),
            'dense_cell_8_upper_exact':str(local[8]),
            'common_upper_exact':str(glob),
            'released_support_exact':str(delta),'new_rhs_exact':str(rhs)},
            'claimed facet release not independently reproducible')
    require(len(cert['facet_releases'])==8 and [i for i,d in enumerate(releases) if d>0]==[0,2,4,6],
            'unexpected released facet set')
    oldpoly,oldarea=poly(normals,old_h);newpoly,newarea=poly(normals,new_h)
    require(newarea<oldarea and oldarea==exact(w18['new_area_exact']),
            'no independently proven area decrease')
    require(cert['old_polygon']==[[str(x),str(y)] for x,y in oldpoly]
            and cert['new_polygon']==[[str(x),str(y)] for x,y in newpoly]
            and cert['old_area_exact']==str(oldarea)
            and cert['new_area_exact']==str(newarea)
            and cert['area_reduction_exact']==str(oldarea-newarea),
            'forged polygon or exact area arithmetic')
    require(cert['certified_new_action_facets']==[0,2,4,6]
            and cert['used_old_angle_cells']==[0,8,16,24]
            and cert['reassigned_cells']==[16,24],
            'selected W19 action changed')
    provenance=w16['profiles'][0]['certificate']['retained_indices']
    require(len(provenance)==677 and len(set(provenance))==677,'W16 full provenance missing')
    atlas_paths=p19['path_atlas'];require(len(atlas_paths)==677,'W19 complete atlas missing')
    amap=bytes.fromhex(p19['source']['w15_original_angle_map_hex'])
    require(sha256(amap).hexdigest()==MAP_SHA and len(amap)==677,'original W15 angle map not pinned')
    require(all(row['path_index']==provenance[i] and row['angle_cell_index']==amap[i]
                for i,row in enumerate(atlas_paths)),'W19 path-to-angle provenance changed')
    dense=[provenance[i] for i in range(budget) if amap[i] in DENSE]
    rare=[(provenance[i],amap[i]) for i in range(budget) if amap[i] in RARE]
    require(cert['source_paths_examined']==budget and
            cert['original_retained_paths']==677 and
            cert['source_dictionary_paths']==1089 and cert['source_exclusions']==412
            and cert['exhausted_all_retained_paths'] is (budget==677)
            and type(cert['inherited_path_count']) is int and cert['inherited_path_count']==len(dense)
            and cert['inherited_ids_sha256']==digest(dense)
            and type(cert['rerouted_path_count']) is int and cert['rerouted_path_count']==len(rare),
            'missing paths or false exhaustion claim')
    items=cert['rerouted_paths']
    require(type(items) is list and len(items)==len(rare),'rare W15 paths not exactly replaced')
    grid=dictionary()
    smallest=None
    for row,(id_,oldcell) in zip(items,rare):
        shape(row,REASSIGNED_FIELDS)
        require(type(row['path_index']) is int and row['path_index']==id_
                and type(row['old_cell']) is int and row['old_cell']==oldcell,
                'unexpected rare path or duplicated route')
        t=exact(row['new_cayley_t_exact'])
        require(t in ((Q(-71,100),Q(-7,10)) if oldcell==16 else
                      (Q(71,100),Q(7,10))),
                'illegal candidate angle or orientation')
        trans=row['translation_exact'];require(type(trans) is list and len(trans)==2,
                                               'expected exact SE2 translation')
        tx,ty=exact(trans[0]),exact(trans[1])
        c=(1-t*t)/(1+t*t);s=2*t/(1+t*t)
        # Direct, point-angle SE2 proof for each 3-vertex reference path;
        # same chord and rotated quantization tube as W17/W18.
        margins=[]
        for i,(n,b,h) in enumerate(zip(normals,betas,new_h)):
            nx,ny=n
            d=max((nx*(c*x-s*y+tx)+ny*(s*x+c*y+ty) for x,y in grid[id_]))
            rounding=(abs(nx*c+ny*s)+abs(ny*c-nx*s))/8
            remaining=h-d-b/4-rounding
            require(remaining>=0,'new SE2 motion fails point/facet bound')
            margins.append(remaining)
        m=min(margins)
        require(row['min_support_slack_exact']==str(m),'forged placement margin')
        smallest=m if smallest is None else min(m,smallest)
    expected_cost={'inherited_facet_comparisons':8*len(dense),
         'reassigned_vertex_facet_checks':3*8*len(rare),
         'exact_reroute_witness_count':len(rare),'cpu_time_claimed':False}
    shape(cert['cost_proxy'],COST_FIELDS)
    require(cert['cost_proxy']==expected_cost,'unsound workload/cost proxy')
    require(cert['claim']==('CONDITIONAL_W20_FULL_677_SE2_RARE_CELL_REROUTE_AREA_TRANSFER'
           if budget==677 else 'CONDITIONAL_W20_NONEXHAUSTIVE_40_PREFIX_REROUTE'),
            'claimed scope exceeds checked quantifier')
    return {'checked_paths':budget,'replaced':len(rare),'inherited':len(dense),
        'area_before_exact':str(oldarea),'area_after_exact':str(newarea),
        'minimum_sparse_margin_exact':str(smallest),
        'conditional_W15_motion_parent_gate_needed':True,
        'new_area_conditional_if_gate_passes':budget==677,
        'general_Moser_optimum_proved':False}


def verify(cert,w19,w16):
    try:
        result=check(cert,w19,w16)
        return Verdict(True,'ACCEPTED_CONDITIONAL_W20_SPARSE_REROUTE',str(result))
    except (KeyError,ValueError,TypeError,ArithmeticError,OverflowError,
            IndexError,ZeroDivisionError,RecursionError) as e:
        return Verdict(False,'REJECTED',f'{type(e).__name__}: {str(e)[:200]}')
