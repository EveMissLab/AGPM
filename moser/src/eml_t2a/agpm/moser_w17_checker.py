"""Producer-free W17 exact rational transfer and conditional area certificate.

No W17 producer/core imported. W16 source classified by its independent checker.
W15's original motion proof is an EXTERNAL pinned premise, separately replayed
by the Windows parent gate. Do not promote a conditional transfer to a new
unconditional formalized theorem without that upstream gate.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as Q
from math import lcm
from . import moser_w16_checker as w16

SCHEMA='agpm-moser-w17-directional-source-tube-transfer-v1'
SCOPE='W15_FULL_PLACEMENTS_AND_W16_CLOSED_SOURCE_CLASSIFICATION_CONDITIONAL_TRANSFER'
P15='0a57f889fab603305a30c3b4269edb02f6554f699370913c6ed1e42e6c7373ec'
P16='ed35914a866e6dfd7e230951c200ce51af3eccad96c3a0fc89f1ea1a2b2732d3'
C15='9e64fad1888f9cbed5219621ba77566cb9970314'
C16='e0037d5813285ec48d8a7848bd0d2bd17a0c6512'
W15_AREA='103114548886277081952852569/28134997093449142307389440'
BASE_NORMALS=((Q(0),-Q(1)),(Q(1),-Q(1)),(Q(1),Q(0)),(Q(1),Q(1)),
              (Q(0),Q(1)),(-Q(1),Q(1)),(-Q(1),Q(0)),(-Q(1),-Q(1)))
NORMAL_STEPS=(0,12,0,0,0,0,0,-1)
SUPPORT_NUMS=(57169,128417,73433,128817,57617,128905,73521,128457)
NOTE=('Conditional-on-verified-W15 full 677-path SE2 motion ledger and W16 complete '
      'closed set-valued nearest-rounding source classification. New facetwise '
      'mesh support error uses rotation-invariant Euclidean chord deviation 1/4 '
      'plus Euclidean grid rounding radius sqrt(2)/8, times |normal|_2. '
      'Both sqrt(2) and normal length have exact rational upper square checks. '
      'This is a proof-preserving shrink of the W15 '
      '8-halfplane cover without changing its angle or translation witnesses. '
      'The source gamma->net analytic bridge is explicitly documented, not '
      'Lean/Coq-checked. Standalone W17 checker accepts only a conditional '
      'transfer: W15 upstream original receipt and Git ancestry must be '
      'independently replayed in the Windows parent gate. No optimum or '
      'competitive new Moser bound is claimed.')
GUARDS={'w15_parent_replayed_by_this_certificate':False,
        'w16_rounded_path_classification_rebuilt':True,
        'global_moser_optimum_proved':False,
        'competitive_new_moser_bound_proved':False,
        'lean_coq_checked':False,
        'native_m15_m24_checker_invoked':False,
        'all_angle_positions_exhausted':False,
        'deterministic_rounding_tiebreak_proved':False}
CERT_KEYS={'schema','scope','source','source_sha256','parent_w15_receipt_sha256',
           'parent_w16_receipt_sha256','parent_w15_commit','parent_w16_commit',
           'finite_dictionary_paths','excluded_by_w14','excluded_by_w15',
           'w16_closed_liftable_paths','transferred_paths_count','transferred_path_indices',
           'facet_normals','original_rhs_exact','rational_norm_bounds','new_rhs_exact',
           'sqrt2_scale','sqrt2_integer_upper','sqrt2_upper_exact',
           'old_polygon','new_polygon','old_area_exact','new_area_exact',
           'area_improvement_exact','claimed_continuum_curve_class',
           'inherited_motion_policy','outcome','scope_guards','note'}
BOUND_KEYS={'scale','integer_upper','upper_norm_exact','norm_squared_exact',
            'old_padding_exact','new_padding_exact','facet_saving_exact','new_rhs_exact'}

@dataclass(frozen=True)
class Result:
    accepted:bool
    verdict:str
    detail:str


def need(test,reason):
    if not test:raise ValueError(reason)


def shape(obj,fields):
    need(type(obj) is dict and set(obj)==fields,'unexpected/missing fields')


def rational(raw):
    need(type(raw) is str and 1<=len(raw)<=200,'non-string or oversized rational')
    v=Q(raw)
    need(str(v)==raw and v.numerator.bit_length()<=512 and v.denominator.bit_length()<=512,
         'noncanonical/oversized fraction')
    return v


def pair(raw):
    need(type(raw) is list and len(raw)==2,'incorrect coordinate pair')
    return tuple(rational(v) for v in raw)


def scalar(n,p):return n[0]*p[0]+n[1]*p[1]


def actual_polygon(normals,rhs):
    """Construct exact adjacent intersections from scratch; verify all facets."""
    P=[]
    for i in range(8):
        ax,ay=normals[(i-1)%8];bx,by=normals[i]
        h=rhs[(i-1)%8];k=rhs[i]
        determinant=ax*by-ay*bx
        need(determinant!=0,'parallel adjacent facets')
        P.append(((h*by-ay*k)/determinant,(ax*k-h*bx)/determinant))
    pts=tuple(P)
    for i in range(8):
        need(scalar(normals[i],pts[i])==rhs[i] and
             scalar(normals[i],pts[(i+1)%8])==rhs[i],
             'active facet not incident to expected vertices')
        need(all(scalar(normals[i],v)<=rhs[i] for v in pts),
             'geometric halfplane violation')
    for i in range(8):
        a,b,c=pts[i-1],pts[i],pts[(i+1)%8]
        cross=(b[0]-a[0])*(c[1]-b[1])-(b[1]-a[1])*(c[0]-b[0])
        need(cross>0,'polygon is not strictly convex')
    A=sum((p[0]*pts[(i+1)%8][1]-pts[(i+1)%8][0]*p[1]
           for i,p in enumerate(pts)),Q(0))/2
    need(A>0,'polygon area is not positive')
    return pts,A


def inspect(cert,w16_replay):
    shape(cert,CERT_KEYS)
    need(cert['schema']==SCHEMA and cert['scope']==SCOPE and cert['note']==NOTE,
         'scope or formal notice modified')
    shape(cert['scope_guards'],set(GUARDS))
    need(all(type(cert['scope_guards'][k]) is bool and cert['scope_guards'][k] is v
             for k,v in GUARDS.items()), 'scope guard promoted')
    src=cert['source'];shape(src,{'id','parent_w15_receipt_sha256',
            'parent_w16_receipt_sha256','parent_w16_commit','norm_grid_bits',
            'mesh_intervals','grid_step','rounding_halfwidth','parent_error_policy',
            'new_error_policy','max_liftable_paths','orientation_group'})
    budget=src['max_liftable_paths'];bits=src['norm_grid_bits']
    need(type(budget) is int and budget in (40,677) and
         type(bits) is int and bits in (4,12) and (budget==677)==(bits==12),
         'invalid fixed grid or budget')
    need(src['id']==('complete_directional_mesh_tubes' if budget==677
                    else 'budget_40_directional_prefix') and
         src['parent_w15_receipt_sha256']==P15 and
         src['parent_w16_receipt_sha256']==P16 and
         src['parent_w16_commit']==C16 and
         type(src['mesh_intervals']) is int and src['mesh_intervals']==2 and
         src['grid_step']=='1/4' and src['rounding_halfwidth']=='1/8' and
         src['parent_error_policy']=='HALF_L1_ALL_FACETS' and
         src['new_error_policy']=='ROTATION_SAFE_QUARTER_PLUS_SQRT2_EIGHTH_L2' and
         src['orientation_group']=='SE2','source changed or unsupported')
    need(cert['source_sha256']==w16.digest(src) and
         cert['parent_w15_receipt_sha256']==P15 and
         cert['parent_w16_receipt_sha256']==P16 and
         cert['parent_w15_commit']==C15 and cert['parent_w16_commit']==C16,
         'unpinned source/parent')
    need(type(w16_replay) is dict and w16.digest(w16_replay)==P16,
         'independent source W16 receipt absent or hash mismatch')
    need(w16_replay['schema']=='agpm-moser-w16-reference-replay-v1' and
         len(w16_replay['profiles'])==2,'wrong W16 data kind')
    for profile in w16_replay['profiles']:
        receipt=profile['certificate'];v=w16.verify(receipt)
        need(v.accepted and
             profile['check']=={'accepted':True,'verdict':v.verdict,'detail':v.detail},
             'W16 source lift certificate independently rejected')
    full=w16_replay['profiles'][0]['certificate']
    need(full['source_classification_complete'] is True and
         full['closed_liftable_total']==677 and full['exclusions_total']==412,
         'W16 not a fully classified source')
    expected_indices=full['retained_indices'][:budget]
    need(cert['transferred_paths_count']==budget and
         type(cert['transferred_path_indices']) is list and
         cert['transferred_path_indices']==expected_indices,
         'missing/out-of-order path inherited from W16')
    need(all(type(cert[k]) is int and cert[k]==v for k,v in
             [('finite_dictionary_paths',1089),('excluded_by_w14',364),
              ('excluded_by_w15',48),('w16_closed_liftable_paths',677)]),
         'forged source partition counts')
    old_normals=tuple((x-Q(k,32768)*y,y+Q(k,32768)*x)
                      for (x,y),k in zip(BASE_NORMALS,NORMAL_STEPS))
    rhs0=tuple(Q(s-2190,65536) for s in SUPPORT_NUMS)
    need(cert['facet_normals']==[[str(a),str(b)] for a,b in old_normals] and
         cert['original_rhs_exact']==[str(h) for h in rhs0],
         'W15 eight-normal geometry altered')
    bounds=cert['rational_norm_bounds']
    need(type(bounds) is list and len(bounds)==8 and
         type(cert['new_rhs_exact']) is list and len(cert['new_rhs_exact'])==8,
         'missing facet upper bounds or rights')
    # One globally valid Euclidean bound for quantization errors after arbitrary rotations.
    root2_scale=1<<bits
    root2_num=cert['sqrt2_integer_upper'];root2_scale_submitted=cert['sqrt2_scale']
    need(type(root2_num) is int and type(root2_scale_submitted) is int and
         root2_scale_submitted==root2_scale and 0<root2_num<2**128 and
         root2_num*root2_num>=2*root2_scale*root2_scale and
         (root2_num-1)*(root2_num-1)<2*root2_scale*root2_scale,
         'sqrt(2) upper bound does not certify rotated rounding error')
    rho=Q(root2_num,root2_scale)
    need(cert['sqrt2_upper_exact']==str(rho),'forged sqrt2 rational upper bound')
    new_rhs=[]
    for j,(n,h,record) in enumerate(zip(old_normals,rhs0,bounds)):
        shape(record,BOUND_KEYS)
        nx,ny=n
        from math import lcm
        scale=lcm(nx.denominator,ny.denominator)*(1<<bits)
        a=int(nx*scale);b=int(ny*scale);norm2=a*a+b*b
        m=record['integer_upper'];got_scale=record['scale']
        need(type(m) is int and type(got_scale) is int and
             got_scale==scale and 0<m<2**128 and
             m*m>=norm2 and (m-1)*(m-1)<norm2,
             'rational Euclidean norm bound not minimal/sound')
        beta=Q(m,scale)
        nq=nx*nx+ny*ny
        old=Q(1,2)*(abs(nx)+abs(ny))
        new=(Q(1,4)+rho/8)*beta
        delta=old-new
        new_h=h-delta
        need(delta>0 and beta*beta>=nq,'support savings not justified')
        need(record=={'scale':scale,'integer_upper':m,'upper_norm_exact':str(beta),
                      'norm_squared_exact':str(nq),'old_padding_exact':str(old),
                      'new_padding_exact':str(new),'facet_saving_exact':str(delta),
                      'new_rhs_exact':str(new_h)},
             'signed facet bound or pad was forged')
        need(cert['new_rhs_exact'][j]==str(new_h), 'new supporting halfplane differs')
        # Algebraic transfer: old vertex+motion + old_pad <= old_rhs
        # implies the very same motion + new_pad <= new_rhs.
        need(new-new_h==old-h,
             'proof-preserving support identity changed')
        new_rhs.append(new_h)
    old_pts,area0=actual_polygon(old_normals,rhs0)
    new_pts,area1=actual_polygon(old_normals,new_rhs)
    need(area0==rational(W15_AREA) and area1<area0,'parent geometry/area is wrong')
    need(cert['old_polygon']==[[str(a),str(b)] for a,b in old_pts] and
         cert['new_polygon']==[[str(a),str(b)] for a,b in new_pts] and
         cert['old_area_exact']==str(area0) and
         cert['new_area_exact']==str(area1) and
         cert['area_improvement_exact']==str(area0-area1),
         'polygon topology/area/source transfer forged')
    need(cert['claimed_continuum_curve_class']=='NORMALIZED_UNIT_ARCLENGTH_1_LIPSCHITZ' and
         cert['inherited_motion_policy']=='REUSE_W15_WITNESSES_WITHOUT_RESEARCH' and
         cert['outcome']==('CONDITIONAL_W17_FULL_DIRECTIONAL_ERROR_TRANSFER'
                          if budget==677 else 'CONDITIONAL_W17_BUDGETED_SOURCE_PREFIX'),
         'unexpected level of mathematical claim')
    return {'old_area_exact':str(area0),'new_area_exact':str(area1),
            'improvement_exact':str(area0-area1),'source_paths':budget,
            'all_closed_source_paths':677,'conditional_on_original_W15_proof':True,
            'full_closed_source_coverage_if_W15_is_verified':budget==677,
            'polygon_vertices':len(new_pts)}


def verify(cert,w16_replay):
    try:
        result=inspect(cert,w16_replay)
        return Result(True,'ACCEPTED_CONDITIONAL_DIRECTIONAL_MESH_TRANSFER',
                      str(result))
    except (ValueError,TypeError,IndexError,KeyError,ArithmeticError,
            OverflowError,ZeroDivisionError,RecursionError) as e:
        return Result(False,'REJECTED',f'{type(e).__name__}: {str(e)[:200]}')
