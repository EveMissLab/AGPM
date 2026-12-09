"""AGPM-M7 bounded continuous real-fiber *candidate producer*.

Base x ranges over rational half-open R^d boxes (d=2..5); y ranges over a
single REAL interval [a,b), not a finite sampled list. M1/M3 geometry is
source-only (x[0:2]); M7 mixed constraints are conjunctions of exact rational
affine inequalities in (x,y).  Only this limited sublanguage is supported.

The producer's proofs are untrusted.  Independent m7_checker does not import
this module, and rederives extrema, half-open endpoint rules, covers, and
embedded M5 certificates.
"""
from __future__ import annotations
from fractions import Fraction as F
from .m1_formula import validate_expr, encode
from .m3_types import check_cells
from .m5_search import LinearBound, make_m5_certificate

SCHEMA='agpm-m7-continuous-affine-fiber-v1'
SCOPE='RATIONAL_SOURCE_BOX_CONTINUOUS_REAL_HALF_OPEN_FIBER_RESTRICTED_AFFINE_NO_RH'
CLAIMS={
 'ALL_PAIR':'ALL_BASE_ALL_REAL_FIBER_PROVED',
 'NO_PAIR':'ALL_BASE_NO_REAL_FIBER_PROVED',
 'SOME_PAIR':'EXISTS_REAL_FIBER_PAIR_PROVED',
 'SOME_ALL':'EXISTS_BASE_ALL_REAL_FIBER_PROVED',
 'ALL_SOME':'ALL_BASE_SOME_REAL_FIBER_PROVED',
}
MAX_DEPTH=3
MAX_NODES=31
MAX_AFFINE=20
MAX_SELECTOR_CANDIDATES=75


def _q(v):
    if type(v) is not F or v.numerator.bit_length()>256 or v.denominator.bit_length()>256:
        raise ValueError('M7 inputs require exact bounded Fraction; no floats or implicit casts')
    return v


def _axes(value,low=2,high=5):
    if type(value) not in (list,tuple) or not low<=len(value)<=high:
        raise ValueError('M7 base source requires 2..5 axes')
    out=[]
    for v in value:
        if type(v) not in (list,tuple) or len(v)!=2: raise ValueError('half-open axis invalid')
        l,h=(_q(v[0]),_q(v[1]))
        if not l<h: raise ValueError('empty or reversed source axis')
        out.append((l,h))
    return tuple(out)


def _pair(value):
    if type(value) not in (list,tuple) or len(value)!=2:
        raise ValueError('fiber is a two-endpoint continuous interval')
    a,b=(_q(value[0]),_q(value[1]))
    if a>=b: raise ValueError('fiber interval must be nonempty')
    return a,b


def _bound(coeffs,bias,axes):
    """Inf/sup and attainment flags on an exact HALF-OPEN Cartesian box."""
    mini=maxi=bias;min_att=max_att=True
    for a,(lo,hi) in zip(coeffs,axes):
        if a>0:
            mini+=a*lo;maxi+=a*hi;max_att=False
        elif a<0:
            mini+=a*hi;maxi+=a*lo;min_att=False
    return mini,min_att,maxi,max_att


def _all(c,axes):
    _,_,sup,att=_bound(c.coeffs,c.bias,axes)
    return sup<=0 if c.relation=='le' else (sup<0 or (sup==0 and not att))


def _none(c,axes):
    low,att,_,_=_bound(c.coeffs,c.bias,axes)
    return (low>=0 if c.relation=='lt' else (low>0 or (low==0 and not att)))


def _point_satisfies(c,p):
    v=c.bias+sum((a*x for a,x in zip(c.coeffs,p)),F(0))
    return v<0 if c.relation=='lt' else v<=0


def _section_valid(selector,box,fiber,conditions):
    bias,weights=selector
    # y >= a and y < b (b excluded) must be checked for all source x.
    lower=LinearBound(tuple(-t for t in weights),fiber[0]-bias,'le')
    upper=LinearBound(tuple(weights),bias-fiber[1],'lt')
    if not _all(lower,box) or not _all(upper,box): return False
    for c in conditions:
        cy=c.coeffs[-1]
        reduced=LinearBound(tuple(a+cy*w for a,w in zip(c.coeffs[:-1],weights)),
                            c.bias+cy*bias,c.relation)
        if not _all(reduced,box): return False
    return True


def _candidate_selectors(conditions,box,fiber,policy):
    dim=len(box);zero=(F(0),)*dim
    a,b=fiber;gap=b-a
    choices=[(a,zero),((a+b)/2,zero),(a+gap/4,zero),(a+gap*F(3,4),zero)]
    edges=[]
    for c in conditions:
        cy=c.coeffs[-1]
        if cy==0: continue
        boundary=(-c.bias/cy,tuple(-v/cy for v in c.coeffs[:-1]))
        edges.append(boundary)
        # Constants selected from exact critical boundary end values.  These
        # are search hints, NEVER certificates without independent checking.
        z,w=boundary
        for take_upper in (False,True):
            t=z+sum((k*(hi if take_upper else lo) for k,(lo,hi) in zip(w,box)),F(0))
            choices.append((t,zero))
    if policy=='AFFINE':
        choices.extend(edges)
        all_lines=[(a,zero),(b,zero)]+edges
        for i in range(len(all_lines)):
            for j in range(i+1,len(all_lines)):
                v,w=all_lines[i],all_lines[j]
                choices.append(((v[0]+w[0])/2,tuple((x+y)/2 for x,y in zip(v[1],w[1]))))
                if len(choices)>=150:break
            if len(choices)>=150:break
    unique=[];seen=set()
    for bias,weights in choices:
        token=(bias,weights)
        if token not in seen and len(unique)<MAX_SELECTOR_CANDIDATES:
            seen.add(token);unique.append(token)
    return unique


def _m5(formula,box,cells,terms,mode,point=None):
    return make_m5_certificate(formula,axes=box,cells=cells,mode=mode,
                               constraints=(),depth=0,pi_terms=terms,witness=point)


def _selector_leaf(formula,box,cells,conditions,fiber,terms,policy):
    # The full M5 geometric source obligation is independent of quantified y.
    geom=_m5(formula,box,cells,terms,'FULL')
    if geom['claim']!='FULL_PROVED': return None
    for selector in _candidate_selectors(conditions,box,fiber,policy):
        if _section_valid(selector,box,fiber,conditions):
            bias,weights=selector
            return {'rule':'AFFINE_SECTION','selector':{'bias':str(bias),
                   'coeffs':[str(x) for x in weights]},'m5':geom}
    return None


def _cover(formula,box,cells,conditions,fiber,terms,policy,depth,nodes):
    nodes[0]+=1
    if nodes[0]>MAX_NODES:return None
    leaf=_selector_leaf(formula,box,cells,conditions,fiber,terms,policy)
    if leaf is not None:return leaf
    if depth==0:return None
    # This ordering is a heuristic, not part of certificate soundness.
    scores=[]
    for i,(lo,hi) in enumerate(box):
        dep=sum((abs(c.coeffs[i])*(hi-lo) for c in conditions),F(0))
        scores.append((-(dep+(hi-lo)/16),i))
    for _,axis in sorted(scores):
        lo,hi=box[axis];cut=(lo+hi)/2
        left=list(box);right=list(box)
        left[axis]=(lo,cut);right[axis]=(cut,hi)
        l=_cover(formula,tuple(left),cells,conditions,fiber,terms,policy,depth-1,nodes)
        if l is None:continue
        r=_cover(formula,tuple(right),cells,conditions,fiber,terms,policy,depth-1,nodes)
        if r is not None:
            return {'rule':'SPLIT_SECTION','axis':axis,'cut':str(cut),'left':l,'right':r}
    return None


def _transport():
    return {'rule':'SYMBOLIC_H_TIMES_ID_SOURCE_ONLY',
            'domain':'OPEN_DISC_X_REMAINING_SOURCE_AXES_X_CONTINUOUS_REAL_FIBER',
            'source_to_target':'BIJECTION_ONLY_WHEN_EXACT_SOURCE_POINT_RETAINED',
            'numeric_target_coordinates':None,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'added_boundary_witness':False,
            'unbounded_fiber_claim':False,'rh_claim':False,
            'homeomorphism_lemma':'AGPM_04_AND_09_PAPER_PROOF_NOT_LEAN_CHECKED'}


def make_m7_certificate(formula, *,base_axes,fiber_interval,cells,constraints=(),
                        mode='ALL_SOME',depth=2,pi_terms=12,point=None,
                        fiber_point=None,selector_policy='AFFINE'):
    box=_axes(base_axes);fib=_pair(fiber_interval)
    validate_expr(formula,2)
    cells=check_cells(cells)
    if not 1<=len(cells)<=8: raise ValueError('source microcells required')
    if type(constraints) not in (tuple,list) or len(constraints)>MAX_AFFINE:
        raise ValueError('source conjunctive affine constraint budget')
    for c in constraints:
        if type(c) is not LinearBound or len(c.coeffs)!=len(box)+1:
            raise ValueError('each affine constraint must include the real fiber axis')
    if type(depth) is not int or not 0<=depth<=MAX_DEPTH:
        raise ValueError('search depth must be 0..3')
    if type(pi_terms) is not int or not 1<=pi_terms<=32:
        raise ValueError('certified pi precision out of range')
    if type(mode) is not str or mode not in CLAIMS: raise ValueError('invalid M7 mode')
    if type(selector_policy) is not str or selector_policy not in ('AFFINE','CONSTANT'):
        raise ValueError('unknown producer candidate policy')
    if point is not None:
        if type(point) not in (tuple,list) or len(point)!=len(box):raise ValueError('point dimension mismatch')
        point=tuple(map(_q,point))
    if mode in ('SOME_PAIR','SOME_ALL'):
        if point is None:raise ValueError('existential source point is required')
    elif point is not None:raise ValueError('unexpected source point')
    if mode=='SOME_PAIR':
        if fiber_point is None:raise ValueError('explicit real fiber point required')
        fiber_point=_q(fiber_point)
        if not (fib[0]<=fiber_point<fib[1]):raise ValueError('fiber point lies outside half-open interval')
    elif fiber_point is not None:raise ValueError('unexpected explicit fiber point')
    constraints=tuple(constraints)
    proof=None;witness=None
    if mode=='ALL_PAIR':
        if all(_all(c,box+(fib,)) for c in constraints):
            geom=_m5(formula,box,cells,pi_terms,'FULL')
            if geom['claim']=='FULL_PROVED':proof={'rule':'UNIVERSAL_REAL_FIBER','m5':geom}
    elif mode=='NO_PAIR':
        for i,c in enumerate(constraints):
            if _none(c,box+(fib,)):
                proof={'rule':'GLOBAL_AFFINE_CONTRADICTION','constraint_index':i};break
        if proof is None:
            # Exact two-row nonnegative elimination of the real fiber variable.
            # This is a narrow Farkas-style combination; not arbitrary LP solving.
            for i,left in enumerate(constraints):
                for j in range(i+1,len(constraints)):
                    right=constraints[j]
                    cy,dy=left.coeffs[-1],right.coeffs[-1]
                    if cy*dy>=0:continue
                    lam,mu=abs(dy),abs(cy)
                    a=tuple(lam*x+mu*y for x,y in zip(left.coeffs[:-1],right.coeffs[:-1]))
                    bias=lam*left.bias+mu*right.bias
                    rel='lt' if left.relation=='lt' or right.relation=='lt' else 'le'
                    if _none(LinearBound(a,bias,rel),box):
                        proof={'rule':'PAIR_ELIMINATION_CONTRADICTION','left_index':i,'right_index':j}
                        break
                if proof is not None:break
        if proof is None:
            geom=_m5(formula,box,cells,pi_terms,'EMPTY')
            if geom['claim']=='EMPTY_PROVED':proof={'rule':'SOURCE_GEOMETRY_EMPTY','m5':geom}
    elif mode=='SOME_PAIR':
        if all(lo<=v<hi for v,(lo,hi) in zip(point,box)) and all(
           _point_satisfies(c,point+(fiber_point,)) for c in constraints):
            geom=_m5(formula,box,cells,pi_terms,'WITNESS',point)
            if geom['claim']=='WITNESS_PROVED':
                witness={'base_point':[str(x) for x in point],'fiber':str(fiber_point)}
                proof={'rule':'EXPLICIT_REAL_PAIR','m5':geom}
    elif mode=='SOME_ALL':
        if all(lo<=v<hi for v,(lo,hi) in zip(point,box)):
            geom=_m5(formula,box,cells,pi_terms,'WITNESS',point)
            if geom['claim']=='WITNESS_PROVED':
                # Quantify only y. x is fixed, not a source box interval.
                if all(_all(LinearBound((c.coeffs[-1],),
                       c.bias+sum((v*x for v,x in zip(c.coeffs[:-1],point)),F(0)),c.relation),
                       (fib,)) for c in constraints):
                    witness={'base_point':[str(x) for x in point]}
                    proof={'rule':'SOURCE_POINT_ALL_REAL_FIBER','m5':geom}
    else:
        proof=_cover(formula,box,cells,constraints,fib,pi_terms,selector_policy,depth,[0])
    return {'schema':SCHEMA,'scope':SCOPE,'continuous_fiber':True,
            'source':{'base_axes':[[str(lo),str(hi)] for lo,hi in box],
                     'fiber_interval':[str(x) for x in fib],
                     'formula':encode(formula),'microcells':[c.record() for c in cells],
                     'constraints':[c.record() for c in constraints],
                     'pi_terms':pi_terms,'quantified_axis':'LAST_AXIS_CONTINUOUS_REAL_HALF_OPEN'},
            'mode':mode,'search_depth':depth,
            'claim':CLAIMS[mode] if proof is not None else 'UNKNOWN',
            'witness':witness,'proof':proof,'transport':_transport()}
