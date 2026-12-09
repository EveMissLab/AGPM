"""AGPM-M9 untrusted producer: exact TWO real-fiber mixed-prefix elimination.

Conjunction of rational affine comparisons in source x, y, z.  The two
fibers are continuous half-open rational intervals, *not* sampled points.
Prefix EE/EA/AE/AA is applied in that order to y,z.  Source-only
M1/M3 geometry is checked by M5 and is not modified by fiber elimination.
This is restricted quantifier elimination, not a general real QE solver.
"""
from __future__ import annotations
from fractions import Fraction as F
from .m1_formula import validate_expr, encode
from .m3_types import check_cells
from .m5_search import LinearBound, make_m5_certificate
from .m7_continuum import _axes,_pair,_q,_all,_none,_point_satisfies

SCHEMA='agpm-m9-two-continuous-fibers-mixed-prefix-v1'
SCOPE='RATIONAL_AFFINE_TWO_REAL_FIBERS_MIXED_PREFIX_NO_RH'
CLAIMS={
    'PROJECT':'EXACT_TWO_FIBER_PREFIX_PROJECTION_ONLY',
    'ALL_BASE':'ALL_BASE_PREFIX_CONDITION_PROVED',
    'NO_BASE':'ALL_BASE_NO_PREFIX_SOLUTION_PROVED',
    'SOURCE_POINT':'EXISTS_BASE_PREFIX_CONDITION_PROVED',
    'EXPLICIT_TRIPLE':'EXISTS_EXPLICIT_SOURCE_Y_Z_PROVED',
}
MAX_INPUT_ROWS=14
MAX_STAGE1=180
MAX_STAGE2=600
MAX_BITS=512
MAX_DEPTH=3
MAX_NODES=63


def _bounded(t):
    if type(t) is not F or max(t.numerator.bit_length(),t.denominator.bit_length())>MAX_BITS:
        raise ValueError('M9 exact rational exceeds intermediate bit budget')
    return t


def _record(coeffs,bias,relation,origin):
    return {'coeffs':[str(_bounded(x)) for x in coeffs],
            'bias':str(_bounded(bias)),'relation':relation,'origin':origin}


def _fm_last(rows,domain,axis,dimension):
    """Exact ∃last-axis Fourier–Motzkin; open lower/upper tags retained."""
    dim=dimension
    zero=(F(0),)*dim
    lower=[(zero,domain[0],False,'DOMAIN_'+axis+'_LOWER')]
    upper=[(zero,domain[1],True,'DOMAIN_'+axis+'_UPPER')]
    output=[]
    for idx,(a,b,relation) in enumerate(rows):
        if len(a)!=dim+1:raise ValueError('projection dimension mismatch')
        c=a[-1]
        if c==0:
            output.append(_record(a[:-1],b,relation,{'source':'INPUT_'+str(idx)}))
        else:
            bound=(tuple(_bounded(-v/c) for v in a[:-1]), _bounded(-b/c),
                   relation=='lt','INPUT_'+str(idx))
            (lower if c<0 else upper).append(bound)
    for la,lb,ls,li in lower:
        for ua,ub,us,ui in upper:
            output.append(_record(tuple(_bounded(x-y) for x,y in zip(la,ua)),
                                  _bounded(lb-ub),'lt' if ls or us else 'le',
                                  {'lower':li,'upper':ui}))
            if len(output)>MAX_STAGE2:raise ValueError('FM row explosion limit')
    return output


def _forall_last(rows,domain,axis):
    """Exact ∀last-axis: an open-upper supremum changes strict to <=."""
    result=[]
    for idx,(a,b,relation) in enumerate(rows):
        c=a[-1]
        if c>0:
            bias=_bounded(b+c*domain[1])
            rel='le' # open supremum is never attained, even for original '<'
            tag='OPEN_UPPER'
        elif c<0:
            bias=_bounded(b+c*domain[0])
            rel=relation # included lower endpoint achieves the supremum
            tag='CLOSED_LOWER'
        else:
            bias=b;rel=relation;tag='INDEPENDENT'
        result.append(_record(a[:-1],bias,rel,
                              {'forall':'INPUT_'+str(idx),'supremum':tag}))
        if len(result)>MAX_STAGE2:raise ValueError('universal row budget')
    return result


def _parsed_rows(records):
    return [(tuple(F(v) for v in r['coeffs']),F(r['bias']),r['relation'])
            for r in records]


def _reduce(constraints,fy,fz,prefix,dimension):
    initial=[(c.coeffs,c.bias,c.relation) for c in constraints]
    # Stage 1 always eliminates z, so that y remains the last axis.
    if prefix[1]=='E':
        first=_fm_last(initial,fz,'Z',dimension+1);rule1='FM_EXISTS_Z'
    else:
        first=_forall_last(initial,fz,'Z');rule1='ENDPOINT_FORALL_Z'
    if len(first)>MAX_STAGE1:raise ValueError('M9 first-stage row budget exceeded')
    middle=_parsed_rows(first)
    if prefix[0]=='E':
        second=_fm_last(middle,fy,'Y',dimension);rule2='FM_EXISTS_Y'
    else:
        second=_forall_last(middle,fy,'Y');rule2='ENDPOINT_FORALL_Y'
    if len(second)>MAX_STAGE2:raise ValueError('M9 second-stage row budget exceeded')
    assert all(len(r['coeffs'])==dimension for r in second)
    return {'stage1_rule':rule1,'stage1':first,
            'stage2_rule':rule2,'stage2':second}


def _transport():
    return {'kind':'SYMBOLIC_H_SOURCE_X_FIRST_TWO_COORDS_ONLY',
            'continuous_real_fibers':2,
            'target_numeric_coordinates':None,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'added_boundary_witness':False,
            'rh_claim':False,'mechanized':False}


def _m5(formula,box,cells,terms,mode,point=None):
    return make_m5_certificate(formula,axes=box,cells=cells,mode=mode,
                               constraints=(),depth=0,pi_terms=terms,witness=point)


def _leaf_no(formula,box,cells,terms,projected):
    for idx,r in enumerate(projected):
        c=LinearBound(tuple(F(t) for t in r['coeffs']),F(r['bias']),r['relation'])
        if _none(c,box):return {'rule':'PROJECTED_ROW_FALSE','index':idx}
    g=_m5(formula,box,cells,terms,'EMPTY')
    if g['claim']=='EMPTY_PROVED':return {'rule':'SOURCE_GEOMETRY_EMPTY','m5':g}
    return None


def _no_cover(formula,box,cells,terms,projected,depth,used):
    used[0]+=1
    if used[0]>MAX_NODES:return None
    leaf=_leaf_no(formula,box,cells,terms,projected)
    if leaf is not None:return leaf
    if depth<=0:return None
    # Ordering is only a heuristic, never used to validate a proof.
    scores=[]
    for i,(a,b) in enumerate(box):
        cost=sum((abs(F(r['coeffs'][i]))*(b-a) for r in projected),F(0))
        scores.append((-cost,i))
    for _,axis in sorted(scores):
        a,b=box[axis];cut=(a+b)/2
        left=list(box);right=list(box)
        left[axis]=(a,cut);right[axis]=(cut,b)
        l=_no_cover(formula,tuple(left),cells,terms,projected,depth-1,used)
        if l is None:continue
        r=_no_cover(formula,tuple(right),cells,terms,projected,depth-1,used)
        if r is not None:
            return {'rule':'SOURCE_SPLIT_NO','axis':axis,'cut':str(cut),
                    'left':l,'right':r}
    return None


def make_m9_certificate(formula,*,base_axes,fiber_y,fiber_z,cells,
                        constraints=(),prefix='EE',mode='PROJECT',depth=1,
                        pi_terms=12,base_point=None,y=None,z=None):
    box=_axes(base_axes,low=2,high=4)
    iy=_pair(fiber_y);iz=_pair(fiber_z)
    validate_expr(formula,2)
    cells=check_cells(cells)
    if not 1<=len(cells)<=8:raise ValueError('M9 requires 1..8 source microcells')
    if type(constraints) not in (list,tuple) or len(constraints)>MAX_INPUT_ROWS:
        raise ValueError('invalid affine constraint budget')
    constraints=tuple(constraints)
    for c in constraints:
        if type(c) is not LinearBound or len(c.coeffs)!=len(box)+2:
            raise ValueError('each affine row must contain source, y and z coordinates')
    if type(prefix) is not str or prefix not in ('EE','EA','AE','AA'):
        raise ValueError('unsupported two-fiber quantifier order')
    if type(mode) is not str or mode not in CLAIMS:
        raise ValueError('invalid M9 mode')
    if type(depth) is not int or not 0<=depth<=MAX_DEPTH:
        raise ValueError('invalid M9 search depth')
    if type(pi_terms) is not int or not 1<=pi_terms<=32:
        raise ValueError('invalid M9 pi budget')
    if mode=='EXPLICIT_TRIPLE' and prefix!='EE':
        raise ValueError('explicit two-fiber witness allowed only for EE')
    if (mode in ('SOURCE_POINT','EXPLICIT_TRIPLE'))!=(base_point is not None):
        raise ValueError('source point required exactly for witness modes')
    if (mode=='EXPLICIT_TRIPLE')!=(y is not None and z is not None):
        raise ValueError('y,z witness values required only for explicit triple')
    if mode!='EXPLICIT_TRIPLE' and (y is not None or z is not None):
        raise ValueError('unexpected fiber witness')
    if base_point is not None:
        if type(base_point) not in (tuple,list) or len(base_point)!=len(box):
            raise ValueError('source witness arity')
        base_point=tuple(_q(p) for p in base_point)
    if mode=='EXPLICIT_TRIPLE':y,z=_q(y),_q(z)
    reduction=_reduce(constraints,iy,iz,prefix,len(box))
    projected=reduction['stage2']
    proof=None;witness=None
    if mode=='PROJECT':
        proof={'rule':'TWO_STAGE_EXACT_PREFIX_IDENTITY'}
    elif mode=='ALL_BASE':
        if all(_all(LinearBound(tuple(F(v) for v in r['coeffs']),F(r['bias']),r['relation']),box)
               for r in projected):
            g=_m5(formula,box,cells,pi_terms,'FULL')
            if g['claim']=='FULL_PROVED':
                proof={'rule':'ALL_SOURCE_PREFIX_FULL','m5':g}
    elif mode=='NO_BASE':
        proof=_no_cover(formula,box,cells,pi_terms,projected,depth,[0])
    elif mode=='SOURCE_POINT':
        if all(a<=x<b for x,(a,b) in zip(base_point,box)):
            if all(_point_satisfies(LinearBound(tuple(F(v) for v in r['coeffs']),
                                                   F(r['bias']),r['relation']),base_point)
                   for r in projected):
                g=_m5(formula,box,cells,pi_terms,'WITNESS',base_point)
                if g['claim']=='WITNESS_PROVED':
                    witness={'base':[str(v) for v in base_point]}
                    proof={'rule':'SOURCE_POINT_PREFIX_WITNESS','m5':g}
    elif (all(a<=x<b for x,(a,b) in zip(base_point,box))
          and iy[0]<=y<iy[1] and iz[0]<=z<iz[1]
          and all(_point_satisfies(c,base_point+(y,z)) for c in constraints)):
        g=_m5(formula,box,cells,pi_terms,'WITNESS',base_point)
        if g['claim']=='WITNESS_PROVED':
            witness={'base':[str(v) for v in base_point],'y':str(y),'z':str(z)}
            proof={'rule':'EXPLICIT_REAL_YZ_WITNESS','m5':g}
    return {'schema':SCHEMA,'scope':SCOPE,
      'source':{'base_axes':[[str(a),str(b)] for a,b in box],
                'fiber_y':[str(v) for v in iy],
                'fiber_z':[str(v) for v in iz],
                'formula':encode(formula),'microcells':[c.record() for c in cells],
                'constraints':[c.record() for c in constraints],
                'pi_terms':pi_terms,
                'quantified_axes':'Y_THEN_Z_TWO_CONTINUOUS_REAL_HALF_OPEN'},
      'prefix':prefix,'mode':mode,'search_depth':depth,'reduction':reduction,
      'claim':CLAIMS[mode] if proof is not None else 'UNKNOWN',
      'proof':proof,'witness':witness,'transport':_transport(),
      'assurance':'RESTRICTED_EXACT_PAPER_RULES_NOT_LEAN'}
