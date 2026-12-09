"""AGPM-M8: finite Fourier–Motzkin projection of ONE continuous real fiber.

Untrusted certificate producer.  It does not claim general quantifier elimination,
nonlinear elimination, RH/GRH results, or native-inner-ring numerical geometry.
Geometric predicates depend only on x, and are checked separately by M5.
The fiber y varies over a genuine half-open REAL interval, not sampled values.
"""
from __future__ import annotations
from fractions import Fraction as F
from .m1_formula import validate_expr, encode
from .m3_types import check_cells
from .m5_search import LinearBound, make_m5_certificate
from .m7_continuum import _axes, _pair, _q, _transport, _m5, _all, _none

SCHEMA='agpm-m8-exact-one-real-fiber-fm-v1'
SCOPE='RATIONAL_AFFINE_SINGLE_CONTINUOUS_REAL_FIBER_EXACT_PROJECTION_NO_RH'
CLAIMS={'PROJECT':'EXACT_FM_PROJECTION_ONLY',
        'ALL_SOME':'ALL_BASE_SOME_REAL_FIBER_PROVED',
        'NO_PAIR':'ALL_BASE_NO_REAL_FIBER_PROVED'}
MAX_ROWS=180
MAX_NODES=63
MAX_DEPTH=3
MAX_BITS=1024


def _bounded(v):
    if not isinstance(v,F) or v.numerator.bit_length()>MAX_BITS or v.denominator.bit_length()>MAX_BITS:
        raise ValueError('projected rational coefficient exceeds resource budget')
    return v


def _projection(constraints, fiber, dimension):
    """Exact ∃y projection of a finite affine conjunction.

    Every lower and upper includes strictness and a provenance tag.  The
    y-independent constraints pass through unchanged.  This output is NEVER
    accepted as a theorem without the independent M8 checker.
    """
    zero=(F(0),)*dimension
    lower=[(zero,fiber[0],False,'DOMAIN_LOWER')]
    upper=[(zero,fiber[1],True,'DOMAIN_UPPER')]
    out=[]
    for i,c in enumerate(constraints):
        co=c.coeffs[-1]
        if co==0:
            out.append({'coeffs':[str(v) for v in c.coeffs[:-1]],
                        'bias':str(c.bias),'relation':c.relation,
                        'origin':{'source':f'INPUT_{i}'}})
            continue
        weights=tuple(_bounded(-v/co) for v in c.coeffs[:-1])
        value=_bounded(-c.bias/co)
        bound=(weights,value,c.relation=='lt',f'INPUT_{i}')
        if co<0:lower.append(bound)
        else:upper.append(bound)
    for lc,lb,ls,li in lower:
        for uc,ub,us,ui in upper:
            coeffs=tuple(_bounded(a-b) for a,b in zip(lc,uc))
            bias=_bounded(lb-ub)
            out.append({'coeffs':[str(v) for v in coeffs], 'bias':str(bias),
                        'relation':'lt' if ls or us else 'le',
                        'origin':{'lower':li,'upper':ui}})
            if len(out)>MAX_ROWS:
                raise ValueError('projection row budget exceeded')
    return out


def _check_projected_universal(rows,box):
    for r in rows:
        row=LinearBound(tuple(F(x) for x in r['coeffs']),F(r['bias']),r['relation'])
        if not _all(row,box):return False
    return True


def _projected_false_leaf(rows,box):
    for i,r in enumerate(rows):
        row=LinearBound(tuple(F(x) for x in r['coeffs']),F(r['bias']),r['relation'])
        if _none(row,box):return {'rule':'FM_ROW_FALSE','row_index':i}
    return None


def _search_no(formula,box,cells,terms,rows,depth,nodes):
    nodes[0]+=1
    if nodes[0]>MAX_NODES:return None
    leaf=_projected_false_leaf(rows,box)
    if leaf is not None:return leaf
    geom=_m5(formula,box,cells,terms,'EMPTY')
    if geom['claim']=='EMPTY_PROVED':return {'rule':'M5_SOURCE_EMPTY','m5':geom}
    if depth==0:return None
    # Pure heuristic: checker never trusts this ordering or partition coverage.
    scores=[]
    for axis,(lo,hi) in enumerate(box):
        score=sum((abs(F(r['coeffs'][axis]))*(hi-lo) for r in rows),F(0))
        scores.append((-score,axis))
    for _,axis in sorted(scores):
        lo,hi=box[axis];cut=(lo+hi)/2
        left=list(box);right=list(box)
        left[axis]=(lo,cut);right[axis]=(cut,hi)
        l=_search_no(formula,tuple(left),cells,terms,rows,depth-1,nodes)
        if l is None:continue
        r=_search_no(formula,tuple(right),cells,terms,rows,depth-1,nodes)
        if r is not None:
            return {'rule':'FM_SPLIT_NO_PAIR','axis':axis,'cut':str(cut),
                    'left':l,'right':r}
    return None


def make_m8_certificate(formula, *,base_axes,fiber_interval,cells,constraints=(),
                        mode='PROJECT',depth=1,pi_terms=12):
    box=_axes(base_axes);fiber=_pair(fiber_interval)
    validate_expr(formula,2)
    cells=check_cells(cells)
    if not 1<=len(cells)<=8:raise ValueError('M8 requires 1..8 microcell constraints')
    if type(constraints) not in (list,tuple) or len(constraints)>20:
        raise ValueError('too many affine constraints')
    constraints=tuple(constraints)
    for c in constraints:
        if type(c) is not LinearBound or len(c.coeffs)!=len(box)+1:
            raise ValueError('continuous fiber affine coefficient dimension mismatch')
    if type(mode) is not str or mode not in CLAIMS:raise ValueError('invalid M8 mode')
    if type(depth) is not int or not 0<=depth<=MAX_DEPTH:
        raise ValueError('M8 depth budget must be an integer in 0..3')
    if type(pi_terms) is not int or not 1<=pi_terms<=32:
        raise ValueError('certified pi term budget must be 1..32')
    projection=_projection(constraints,fiber,len(box))
    proof=None
    if mode=='PROJECT':
        proof={'rule':'FM_FINITE_PAIRWISE_PROJECTION_IDENTITY'}
    elif mode=='ALL_SOME':
        if _check_projected_universal(projection,box):
            geom=_m5(formula,box,cells,pi_terms,'FULL')
            if geom['claim']=='FULL_PROVED':
                proof={'rule':'FM_ALL_SOURCE_EXISTS_FIBER','m5':geom}
    else:
        proof=_search_no(formula,box,cells,pi_terms,projection,depth,[0])
    return {'schema':SCHEMA,'scope':SCOPE,'source':{
                'base_axes':[[str(lo),str(hi)] for lo,hi in box],
                'fiber_interval':[str(x) for x in fiber],
                'formula':encode(formula),'microcells':[c.record() for c in cells],
                'constraints':[c.record() for c in constraints],
                'pi_terms':pi_terms,
                'quantified_axis':'LAST_AXIS_CONTINUOUS_REAL_HALF_OPEN'},
            'mode':mode,'search_depth':depth,'projection':projection,
            'claim':CLAIMS[mode] if proof is not None else 'UNKNOWN',
            'proof':proof,'transport':_transport(),
            'assurance':'RESTRICTED_EXACT_RULE_CHECKING_NOT_MECHANIZED'}
