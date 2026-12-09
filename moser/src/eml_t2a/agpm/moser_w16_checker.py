"""Independent W16 exact rational sample-fiber checker.

Does not import W16 producer/core, any old Moser producer or AGPM-M1.
It reconstructs the 1089 W3 net, W14 pairwise exclusions and W15 dual
exclusions and checks each positive W16 sample pair. The W15 placement
chain is separately checked by the Windows parent gate, not this module.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib,json

SCHEMA='agpm-moser-w16-closed-liftability-v1'
SCOPE='W15_PINNED_TWO_STEP_CLOSED_QUANTIZATION_SOURCE_FIBER'
PARENT_SHA='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
PARENT_COMMIT='9e64fad1888f9cbed5219621ba77566cb9970314'
OLD_AREA='103114548886277081952852569/28134997093449142307389440'
NOTE=('Complete exact source-fiber classification ONLY for W3 n=2 q=1/4 '
        'under set-valued CLOSED nearest-coordinate rounding: 364 W14 pairwise '
        'exclusions, 48 W15 quadratic-dual exclusions, 677 constructive rational '
        'source sample lifts. Unit-arclength curve existence follows from an '
        'explicit two-leg length-1/2 detour lemma. Closed-square boundary ties '
        'are not valid for every unspecified deterministic rounding convention. '
        'No new area gain, general Moser optimum, native CAD, Lean proof or '
        'independent W15 placement replay is claimed by this receipt.')
GUARDS={'m15_m22_native_executed':False,
        'w15_parent_replayed_by_receipt_itself':False,
        'deterministic_tie_break_certified':False,
        'all_original_curves_directly_enumerated':False,
        'lean_machine_checked':False,
        'new_moser_area_bound':False,
        'moser_optimum_proved':False}

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def require(v,message):
    if not v:raise ValueError(message)


def keys(record,ks):
    require(type(record) is dict and set(record)==set(ks),'schema field mismatch')


def num(raw):
    require(type(raw) is str and 1<=len(raw)<=140,'rational field not string')
    a=F(raw)
    require(str(a)==raw and max(a.numerator.bit_length(),a.denominator.bit_length())<=256,
            'rational noncanonical or excessive')
    return a


def canonical(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')


def digest(obj):return hashlib.sha256(canonical(obj)).hexdigest()


def original_dictionary():
    """Original bounded W3 recursion, independently implemented."""
    q=F(1,4)
    routes=[((F(0),F(0)),)]
    for k in (1,2):
        perimeter=F(k,2)+F(1,8)
        bound=int(perimeter//q)
        next_routes=[]
        for prefix in routes:
            old=prefix[-1]
            for ix in range(-bound,bound+1):
                for iy in range(-bound,bound+1):
                    new=(q*ix,q*iy)
                    if abs(new[0]-old[0])<=F(3,4) and abs(new[1]-old[1])<=F(3,4):
                        next_routes.append(prefix+(new,))
        routes=next_routes
    require(len(routes)==1089,'unexpected dictionary size')
    return routes


def excluded_by_pair(path):
    for i,j in ((0,1),(0,2),(1,2)):
        allowance=F(1,8) if i==0 else F(1,4)
        sx=max(F(0),abs(path[i][0]-path[j][0])-allowance)
        sy=max(F(0),abs(path[i][1]-path[j][1])-allowance)
        if sx*sx+sy*sy>F((j-i)**2,4):return True
    return False


def one_axis_quadratic_min(c1,c2):
    """Independent three-region convex minimisation (not W15 producer)."""
    alpha,beta=F(1,4),F(1)
    lo,hi=c1-F(1,8),c1+F(1,8)
    left,right=c2-F(1,8),c2+F(1,8)
    solutions=[]
    def clamp(x,L,H):return min(H,max(L,x))
    L,H=lo,min(hi,left)
    if L<=H:
        x=clamp(beta*left/(alpha+beta),L,H)
        solutions.append(alpha*x*x+beta*(left-x)**2)
    L,H=max(lo,left),min(hi,right)
    if L<=H:
        x=clamp(F(0),L,H)
        solutions.append(alpha*x*x)
    L,H=max(lo,right),hi
    if L<=H:
        x=clamp(beta*right/(alpha+beta),L,H)
        solutions.append(alpha*x*x+beta*(x-right)**2)
    require(bool(solutions),'empty closed source intervals')
    return min(solutions)


def excluded_by_dual(path):
    minimum=sum((one_axis_quadratic_min(path[1][j],path[2][j]) for j in (0,1)),F(0))
    return minimum>F(5,16)


def partition():
    paths=original_dictionary();p=[];d=[];ret=[]
    for k,path in enumerate(paths):
        if excluded_by_pair(path):p.append(k)
        elif excluded_by_dual(path):d.append(k)
        else:ret.append(k)
    require((len(p),len(d),len(ret))==(364,48,677), 'unexpected W15 classification')
    return paths,p,d,ret


def source_validate(s):
    keys(s,{'id','parent_w15_commit','parent_w15_replay_sha256','mesh_intervals',
            'grid_step','closed_rounding_halfwidth','rational_lift_grid',
            'arclength_step','max_retained_paths','source_semantics'})
    budget=s['max_retained_paths']
    require(type(budget) is int and budget in (40,677),'unrecognized source budget')
    require(s['id']==('complete_closed_sample_fibers' if budget==677
                      else 'budget_40_closed_sample_fibers'),'wrong profile ID')
    require(s['parent_w15_commit']==PARENT_COMMIT and
            s['parent_w15_replay_sha256']==PARENT_SHA,'unpinned W15 parent')
    require(type(s['mesh_intervals']) is int and s['mesh_intervals']==2 and
            s['grid_step']=='1/4' and s['closed_rounding_halfwidth']=='1/8' and
            s['rational_lift_grid']=='1/128' and s['arclength_step']=='1/2' and
            s['source_semantics']=='SET_VALUED_NEAREST_ROUNDING_CLOSED_SQUARES',
            'source semantics altered')
    return budget


def check(cert):
    keys(cert,{'schema','scope','source','source_sha256','parent_w15_replay_sha256',
               'parent_w15_commit','finite_dictionary_total',
               'w14_pairwise_excluded_indices','w15_dual_excluded_indices',
               'retained_indices','exclusions_total','closed_liftable_total',
               'examined_closed_liftable','all_closed_liftable_witnesses_checked',
               'source_classification_complete','witnesses',
               'closed_square_boundary_witness_count','inherited_w15_area_exact',
               'new_area_improvement_exact','outcome','scope_guards','note'})
    require(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['note']==NOTE,
            'incorrect epistemic scope')
    keys(cert['scope_guards'],GUARDS)
    require(all(type(cert['scope_guards'][k]) is bool and cert['scope_guards'][k] is v
                for k,v in GUARDS.items()),'forged positive unsupported proof')
    budget=source_validate(cert['source'])
    require(cert['source_sha256']==digest(cert['source']) and
            cert['parent_w15_replay_sha256']==PARENT_SHA and
            cert['parent_w15_commit']==PARENT_COMMIT,'source or parent digest altered')
    require(type(cert['finite_dictionary_total']) is int and cert['finite_dictionary_total']==1089 and
            type(cert['exclusions_total']) is int and cert['exclusions_total']==412 and
            type(cert['closed_liftable_total']) is int and cert['closed_liftable_total']==677 and
            type(cert['examined_closed_liftable']) is int and
            cert['examined_closed_liftable']==budget,'partition metadata changed')
    require(cert['all_closed_liftable_witnesses_checked'] is (budget==677) and
            cert['source_classification_complete'] is (budget==677) and
            cert['outcome']==('CERTIFIED_CLOSED_QUANTIZATION_SOURCE_CLASSIFICATION'
                              if budget==677 else 'CERTIFIED_BUDGETED_CLOSED_SAMPLE_LIFTS'),
            'false classification completeness')
    require(cert['inherited_w15_area_exact']==OLD_AREA and
            cert['new_area_improvement_exact']=='0', 'new or unsupported area claim')
    paths,p,d,ret=partition()
    require(cert['w14_pairwise_excluded_indices']==p and
            cert['w15_dual_excluded_indices']==d and
            cert['retained_indices']==ret,'missing or forged exclusion partition')
    records=cert['witnesses']
    require(type(records) is list and len(records)==budget,'missing source witnesses')
    on_boundary=0
    for rank,item in enumerate(records):
        keys(item,{'path_index','sample_at_half','sample_at_one',
                   'first_squared_distance','second_squared_distance',
                   'closed_square_boundary_used'})
        index=ret[rank]
        require(type(item['path_index']) is int and item['path_index']==index,
                'wrong source path index or order')
        seq=[]
        for which in ('sample_at_half','sample_at_one'):
            raw=item[which]
            require(type(raw) is list and len(raw)==2,'not a sample pair')
            q=tuple(num(v) for v in raw)
            require(all((v*128).denominator==1 for v in q),'witness not from declared rational grid')
            seq.append(q)
        z1,z2=seq;path=paths[index]
        require(all(abs(z1[j]-path[1][j])<=F(1,8) and
                    abs(z2[j]-path[2][j])<=F(1,8) for j in (0,1)),
                'rational samples outside their closed quantization squares')
        first=z1[0]*z1[0]+z1[1]*z1[1]
        second=(z2[0]-z1[0])**2+(z2[1]-z1[1])**2
        require(first<=F(1,4) and second<=F(1,4),
                'inter-sample speed limit violated')
        require(item['first_squared_distance']==str(first) and
                item['second_squared_distance']==str(second),'forged squared distance')
        boundary=any(abs(z1[j]-path[1][j])==F(1,8) or
                     abs(z2[j]-path[2][j])==F(1,8) for j in (0,1))
        require(type(item['closed_square_boundary_used']) is bool and
                item['closed_square_boundary_used'] is boundary,'false boundary flag')
        on_boundary+=int(boundary)
    require(type(cert['closed_square_boundary_witness_count']) is int and
            cert['closed_square_boundary_witness_count']==on_boundary,'false boundary count')
    return {'total':1089,'pairwise_excluded':364,'dual_excluded':48,
            'closed_liftable':677,'witnesses_checked':budget,
            'boundary_choosing_witnesses':on_boundary,'complete':budget==677,
            'model':'closed_set_valued_nearest_rounding'}


def verify(cert):
    try:
        return Verification(True,'ACCEPTED_W16_EXACT_CLOSED_SAMPLE_FIBERS',
                            json.dumps(check(cert),sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,OverflowError,
            RecursionError,ZeroDivisionError) as e:
        return Verification(False,'REJECTED',f'{type(e).__name__}: {str(e)[:200]}')
