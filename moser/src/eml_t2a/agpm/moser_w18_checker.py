"""Independent W18 rational-quadratic proof checker (NO W18 core/prover imports).

Stand-alone ACCEPTED is CONDITIONAL on W15's original verified placement
selection being exactly the pinned four Cayley cells. Windows parent gate
checks that original 677-path receipt and W17 Git ancestry separately.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as R
from itertools import product
from . import moser_w17_checker as parent17
from .moser_w16_checker import digest

SCHEMA='agpm-moser-w18-angle-resolved-quantization-v1'
SCOPE='CONDITIONAL_W15_VERIFIED_SELECTED_CELLS_W17_SUPPORT_TRANSFER'
P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
P17='90aaf5455a731c60a391423985798e7cef21ed9ac49968cc8bc76091e71e1632'
P17_MAIN={677:'a6863a284940d9414fdb7924a7512f66daf8119bccfc346e071bb574eec92503',
          40:'c3748b38829177fb7abd839375e055d1474046db158e8be354d1ed99eef4a4ef'}
CELLS=((0,R(-7,16384),R(1,16384),1),
       (8,R(16377,16384),R(1,16384),1),
       (16,R(-12295,16384),R(1,16384),1),
       (24,R(12281,16384),R(1,16384),1))
FULL_USAGE={'0':495,'8':170,'16':6,'24':6}
PREFIX_USAGE={'0':33,'8':6,'16':1}
GUARDS={'w15_parent_replayed_inside_receipt':False,
        'w15_angle_histogram_checked_by_windows_parent_gate':False,
        'w17_parent_verified_by_standalone_checker':True,
        'new_global_moser_optimum':False,
        'competitive_moser_world_record':False,
        'all_rotation_angles_exhausted':False,
        'lean_coq_checked':False,
        'native_agpm_m15_m25_run':False,
        'deterministic_rounding_tie_rule_resolved':False}
NOTE=('Exact two-variable-coordinate rounding box projected after SE2 Cayley '
      'rotation, uniform only over four W15-selected angle cells; each facet '
      'uses a certified upper bound on abs(n dot R e_x)+abs(n dot R e_y), '
      'proved by four sign-wise rational quadratics on every closed cell. '
      'A W17 directional error/shape certificate is independently checked. '
      'W15 original all-677 motion receipt, exact angle-use subset and W17 '
      'Git ancestry are EXTERNAL Windows-parent-gate antecedents. '
      'Unconditional parent replay, mathematical optimum, competitive '
      'new Moser record, Lean/Coq check and all SO2 angles are NOT claimed.')
KEYS={'schema','scope','source','source_sha256','parent_w17_replay_sha256',
      'parent_w17_main_sha256','parent_w15_replay_sha256','parent_w16_replay_sha256',
      'parent_w17_certificate','angle_subset','w15_original_full_usage',
      'w15_original_prefix40_usage','source_paths_transferred','source_dictionary_total',
      'source_paths_proven_excluded','source_paths_unexcluded','quadratic_upper_grid_bits',
      'facet_bounds','old_polygon','new_polygon','old_area_exact','new_area_exact',
      'area_improvement_exact','claim','scope_guards','note'}
BOUND_KEYS={'facet_index','grid_numerator','angle_l1_upper_exact','chord_norm_upper_exact',
            'old_error_exact','new_error_exact','support_saving_exact','new_rhs_exact',
            'previous_grid_counterexample'}
WITNESS_KEYS={'cell_index','sign_x','sign_y','parameter_exact','negative_gap_exact'}
SOURCE_KEYS={'id','parent_w17_replay_sha256','parent_w17_commit',
             'parent_w15_replay_sha256','parent_w16_replay_sha256','max_source_paths',
             'upper_grid_bits','rotation_policy','angle_selection_policy','rounding_halfwidth'}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    verdict:str
    detail:str


def need(value, reason):
    if not value:raise ValueError(reason)


def fields(value,allowed):
    need(type(value) is dict and set(value)==allowed,'unexpected schema fields')


def frac(raw):
    need(type(raw) is str and 1<=len(raw)<=200,'rational must be nonempty string')
    val=R(raw)
    need(str(val)==raw and max(val.numerator.bit_length(),val.denominator.bit_length())<=512,
         'noncanonical or oversized rational')
    return val


def point(value):
    need(type(value) is list and len(value)==2,'expected two coordinates')
    return frac(value[0]),frac(value[1])


def poly(normals,rhs):
    """Independent vertex intersection, active-halfplane and convexity checks."""
    need(len(normals)==len(rhs)==8,'eight support faces required')
    verts=[]
    for i in range(8):
        nx,ny=normals[i-1];mx,my=normals[i]
        lhs,rhs_i=rhs[i-1],rhs[i]
        determinant=nx*my-ny*mx
        need(determinant!=0,'adjacent normal degeneracy')
        verts.append(((lhs*my-ny*rhs_i)/determinant,
                      (nx*rhs_i-lhs*mx)/determinant))
    def dot(n,p):return n[0]*p[0]+n[1]*p[1]
    for i,n in enumerate(normals):
        need(dot(n,verts[i])==rhs[i] and dot(n,verts[(i+1)%8])==rhs[i],
             'nonactive supporting edge')
        need(all(dot(n,v)<=rhs[i] for v in verts),'halfplane containment violated')
    for i in range(8):
        a,b,c=verts[i-1],verts[i],verts[(i+1)%8]
        cross=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
        need(cross>0,'not strictly convex')
    twice=sum((a[0]*verts[(i+1)%8][1]-a[1]*verts[(i+1)%8][0]
               for i,a in enumerate(verts)),R(0))
    need(twice>0,'nonpositive area')
    return tuple(verts),twice/2


def eval_signed(n,K,sign_x,sign_y,t):
    nx,ny=n
    w1=nx*(1-t*t)+2*ny*t
    w2=ny*(1-t*t)-2*nx*t
    return K*(1+t*t)-sign_x*w1-sign_y*w2


def min_poly(n,K,sx,sy,lower,upper):
    """Independent exact minimization on the CLOSED interval of a quadratic."""
    nx,ny=n
    a=K+sx*nx+sy*ny
    b=2*(sy*nx-sx*ny)
    c=K-sx*nx-sy*ny
    left=a*lower*lower+b*lower+c
    right=a*upper*upper+b*upper+c
    ret=min(left,right)
    if a>0:
        root=-b/(2*a)
        if lower<=root<=upper:
            ret=min(ret,c-b*b/(4*a))
    return ret


def verify_receipt(cert,w16_replay):
    fields(cert,KEYS)
    need(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['note']==NOTE,
         'version/scope/claim narrative changed')
    fields(cert['scope_guards'],set(GUARDS))
    need(all(type(cert['scope_guards'][k]) is bool and cert['scope_guards'][k] is v
             for k,v in GUARDS.items()),'invalid claimed mathematical scope')
    src=cert['source'];fields(src,SOURCE_KEYS)
    budget=src['max_source_paths'];bits=src['upper_grid_bits']
    need(type(budget) is int and type(bits) is int and
         (budget,bits) in ((677,20),(40,12)),'unsupported budget/precision')
    need(src['id']==('complete_four_cell_angular_error' if budget==677 else 'budget_40_angular_error')
         and src['parent_w17_replay_sha256']==P17 and src['parent_w17_commit']=='ab0c62366e88c09077f63ebb8f509d0b345c2564'
         and src['parent_w15_replay_sha256']==P15
         and src['parent_w16_replay_sha256']==P16
         and src['angle_selection_policy']=='W15_ORIGINAL_FOUR_SELECTED_CELLS_ONLY'
         and src['rotation_policy']=='SE2_CAYLEY_CLOSED'
         and src['rounding_halfwidth']=='1/8','source semantics modified')
    need(digest(src)==cert['source_sha256'],'source digest mismatch')
    need(cert['parent_w17_replay_sha256']==P17
         and cert['parent_w17_main_sha256']==P17_MAIN[budget]
         and cert['parent_w15_replay_sha256']==P15
         and cert['parent_w16_replay_sha256']==P16,
         'parent hash claim invalid')
    need(cert['angle_subset']==[[i,str(t),str(h),hand] for i,t,h,hand in CELLS]
         and cert['w15_original_full_usage']==FULL_USAGE
         and cert['w15_original_prefix40_usage']==PREFIX_USAGE,
         'W15 selected-cell source premise not pinned')
    need(type(cert['source_paths_transferred']) is int and cert['source_paths_transferred']==budget
         and type(cert['source_dictionary_total']) is int and cert['source_dictionary_total']==1089
         and type(cert['source_paths_proven_excluded']) is int and cert['source_paths_proven_excluded']==412
         and type(cert['source_paths_unexcluded']) is int and cert['source_paths_unexcluded']==677
         and type(cert['quadratic_upper_grid_bits']) is int and cert['quadratic_upper_grid_bits']==bits,
         'invalid finite path quantifiers')
    need(cert['claim']==('CONDITIONAL_W18_FULL_FOUR_CELL_SUPPORT_TRANSFER' if budget==677 else
                       'CONDITIONAL_W18_BUDGETED_FOUR_CELL_SUPPORT_TRANSFER'),
         'unjustified mathematical outcome')
    need(type(w16_replay) is dict and digest(w16_replay)==P16,'W16 independent source data absent')
    parent=cert['parent_w17_certificate']
    need(type(parent) is dict and digest(parent)==P17_MAIN[budget],
         'W17 parent precise SHA changed')
    check_parent=parent17.verify(parent,w16_replay)
    need(check_parent.accepted and parent['transferred_paths_count']==budget,
         'independent W17 parent verification failed')
    normal=[point(a) for a in parent['facet_normals']]
    old_rhs=[frac(z) for z in parent['new_rhs_exact']]
    oldshape,oldarea=poly(normal,old_rhs)
    need(str(oldarea)==parent['new_area_exact'],'W17 polygon source changed')
    margins=cert['facet_bounds']
    need(type(margins) is list and len(margins)==8,'eight facet margins required')
    new_rhs=[]
    for j,(n,h,row) in enumerate(zip(normal,old_rhs,margins)):
        fields(row,BOUND_KEYS)
        k=row['grid_numerator']
        need(type(row['facet_index']) is int and row['facet_index']==j and
             type(k) is int and 0<k<2**32,'bad facet/grid numerator')
        K=R(k,1<<bits)
        need(row['angle_l1_upper_exact']==str(K),'forged upper L1')
        for index,center,radius,hand in CELLS:
            need(hand==1,'E2 reflection forbidden')
            lo,hi=center-radius,center+radius
            for sx,sy in product((-1,1),repeat=2):
                need(min_poly(n,K,sx,sy,lo,hi)>=0,
                     'rotated rounding L1 upper fails on closed Cayley cell')
        # Discrete one-grid-step minimality is independently established by
        # checking a concrete rational negative polynomial witness.
        witness=row['previous_grid_counterexample'];fields(witness,WITNESS_KEYS)
        idx=witness['cell_index'];sx=witness['sign_x'];sy=witness['sign_y']
        need(type(idx) is int and idx in {0,8,16,24} and type(sx) is int and sx in (-1,1)
             and type(sy) is int and sy in (-1,1),'bad lower-grid witness selector')
        _,center,radius,_=next(q for q in CELLS if q[0]==idx)
        t=frac(witness['parameter_exact'])
        need(center-radius<=t<=center+radius,'lower-grid witness outside cell')
        gap=eval_signed(n,R(k-1,1<<bits),sx,sy,t)
        need(gap<0 and str(gap)==witness['negative_gap_exact'],
             'fake lower-grid counterwitness/precision claim')
        beta=frac(parent['rational_norm_bounds'][j]['upper_norm_exact'])
        rho=frac(parent['sqrt2_upper_exact'])
        old_padding=(R(1,4)+rho/8)*beta
        new_padding=beta/4+K/8
        saving=old_padding-new_padding
        need(saving>0,'no certified improvement over W17')
        updated=h-saving
        need(row['chord_norm_upper_exact']==str(beta)
             and row['old_error_exact']==str(old_padding)
             and row['new_error_exact']==str(new_padding)
             and row['support_saving_exact']==str(saving)
             and row['new_rhs_exact']==str(updated),
             'facet transfer arithmetic mismatch')
        need(old_padding-h==new_padding-updated,
             'parent support-transfer identity invalid')
        new_rhs.append(updated)
    newshape,area=poly(normal,new_rhs)
    need(area<oldarea,'missing area reduction')
    need(cert['old_polygon']==[[str(x),str(y)] for x,y in oldshape]
         and cert['new_polygon']==[[str(x),str(y)] for x,y in newshape]
         and cert['old_area_exact']==str(oldarea)
         and cert['new_area_exact']==str(area)
         and cert['area_improvement_exact']==str(oldarea-area),
         'polygon/area claim incorrect')
    return {'old_area':str(oldarea),'new_area':str(area),
            'source_paths':budget,'conditional_on_w15_parent_selected_cells':True,
            'all_w16_source_paths':677,'full_if_parent_gate':budget==677,
            'angle_cells_uniformly_checked':4,'quadratic_sign_proofs':8*4*4,
            'strictly_convex_facets':8}


def verify(cert,w16_replay):
    try:
        return Verdict(True,'ACCEPTED_CONDITIONAL_ANGLE_RESOLVED_SUPPORT_TRANSFER',
                       str(verify_receipt(cert,w16_replay)))
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ArithmeticError,
            ZeroDivisionError,RecursionError) as e:
        return Verdict(False,'REJECTED',f'{type(e).__name__}: {str(e)[:220]}')
