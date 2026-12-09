"""Independent AGPM-M7 real-continuum quantified certificate checker.

Never imports m7_continuum producer, never trusts producer's interval extrema,
selector choice, split coverage, or proof-claim metadata.  Every acceptance is
relative to source's restricted rational-affine + source-only M5 geometry
language.  UNKNOWN conveys no quantified theorem.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import json
from .m1_formula import exact,decode,encode,validate_expr
from .m3_types import parse_cell
from .m5_checker import verify_m5_certificate

SCHEMA='agpm-m7-continuous-affine-fiber-v1'
SCOPE='RATIONAL_SOURCE_BOX_CONTINUOUS_REAL_HALF_OPEN_FIBER_RESTRICTED_AFFINE_NO_RH'
CLAIMS={
 'ALL_PAIR':'ALL_BASE_ALL_REAL_FIBER_PROVED',
 'NO_PAIR':'ALL_BASE_NO_REAL_FIBER_PROVED',
 'SOME_PAIR':'EXISTS_REAL_FIBER_PAIR_PROVED',
 'SOME_ALL':'EXISTS_BASE_ALL_REAL_FIBER_PROVED',
 'ALL_SOME':'ALL_BASE_SOME_REAL_FIBER_PROVED',
}

@dataclass(frozen=True)
class M7Verification:
    accepted:bool
    verdict:str
    detail:str


def _fields(obj,names):
    return type(obj) is dict and set(obj)==set(names)


def _q(v):
    if type(v) is not str or len(v)>130:raise ValueError('canonical rational string required')
    n=exact(v)
    if n.numerator.bit_length()>256 or n.denominator.bit_length()>256:
        raise ValueError('rational bit bound exceeded')
    return n


def _interval(v):
    if type(v) is not list or len(v)!=2:raise ValueError('interval must be a length-2 list')
    a,b=map(_q,v)
    if not a<b:raise ValueError('empty/reversed half-open interval')
    return a,b


def _read_source(s):
    if not _fields(s,{'base_axes','fiber_interval','formula','microcells',
                      'constraints','pi_terms','quantified_axis'}):
        raise ValueError('unexpected M7 source field set')
    if s['quantified_axis']!='LAST_AXIS_CONTINUOUS_REAL_HALF_OPEN':
        raise ValueError('finite/discrete or unspecified quantified axis')
    ar=s['base_axes']
    if type(ar) is not list or not 2<=len(ar)<=5:
        raise ValueError('base box must have 2..5 real axes')
    box=tuple(_interval(r) for r in ar)
    fiber=_interval(s['fiber_interval'])
    expr=decode(s['formula']);validate_expr(expr,2)
    if encode(expr)!=s['formula']:raise ValueError('formula noncanonical')
    micro=s['microcells']
    if type(micro) is not list or not 1<=len(micro)<=8:
        raise ValueError('microcells absent or too many')
    cells=[parse_cell(c) for c in micro]
    if [c.record() for c in cells]!=micro:raise ValueError('microcell source not canonical')
    source_constraints=s['constraints']
    if type(source_constraints) is not list or len(source_constraints)>20:
        raise ValueError('affine condition count invalid')
    out=[]
    for c in source_constraints:
        if not _fields(c,{'coeffs','bias','relation'}):
            raise ValueError('malformed conjunctive affine condition')
        weights=c['coeffs']
        if type(weights) is not list or len(weights)!=len(box)+1:
            raise ValueError('quantified real axis coefficient missing')
        a=tuple(_q(x) for x in weights);b=_q(c['bias']);rel=c['relation']
        if type(rel) is not str or rel not in ('lt','le'):
            raise ValueError('only lt/le rational affine predicates supported')
        out.append((a,b,rel))
    terms=s['pi_terms']
    if type(terms) is not int or not 1<=terms<=32:
        raise ValueError('pi precision budget invalid')
    return box,fiber,tuple(out)


def _bounds(weights,bias,domain):
    """Independent exact interval extrema with open-upper attainment flags."""
    low=bias;high=bias
    lower_achievable=True;upper_achievable=True
    if len(weights)!=len(domain):raise ValueError('affine/domain arity mismatch')
    for w,r in zip(weights,domain):
        left,right=r
        if w>=0:
            low+=w*left;high+=w*right
            if w>0:upper_achievable=False
        else:
            low+=w*right;high+=w*left
            lower_achievable=False
    return (low,lower_achievable,high,upper_achievable)


def _whole(weights,bias,relation,domain):
    low,lo_att,up,up_att=_bounds(weights,bias,domain)
    if relation=='le':return up<=0
    return up<0 or (up==0 and not up_att)


def _nothing(weights,bias,relation,domain):
    low,lo_att,up,up_att=_bounds(weights,bias,domain)
    if relation=='lt':return low>=0
    return low>0 or (low==0 and not lo_att)


def _at_point(coeffs,bias,relation,point):
    if len(coeffs)!=len(point):return False
    value=bias+sum((a*x for a,x in zip(coeffs,point)),F(0))
    return value<0 if relation=='lt' else value<=0


def _transport():
    return {'rule':'SYMBOLIC_H_TIMES_ID_SOURCE_ONLY',
            'domain':'OPEN_DISC_X_REMAINING_SOURCE_AXES_X_CONTINUOUS_REAL_FIBER',
            'source_to_target':'BIJECTION_ONLY_WHEN_EXACT_SOURCE_POINT_RETAINED',
            'numeric_target_coordinates':None,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'added_boundary_witness':False,
            'unbounded_fiber_claim':False,'rh_claim':False,
            'homeomorphism_lemma':'AGPM_04_AND_09_PAPER_PROOF_NOT_LEAN_CHECKED'}


def _check_m5(rec,raw,box,expected,point=None):
    if type(rec) is not dict:return False
    expected_source={'axes':[[str(lo),str(hi)] for lo,hi in box],
       'formula':raw['formula'],'microcells':raw['microcells'],
       'constraints':[], 'pi_terms':raw['pi_terms']}
    if rec.get('source')!=expected_source or rec.get('claim')!=expected:return False
    mode={'EMPTY_PROVED':'EMPTY','FULL_PROVED':'FULL','WITNESS_PROVED':'WITNESS'}[expected]
    if rec.get('mode')!=mode:return False
    if expected=='WITNESS_PROVED':
        if point is None or rec.get('witness')!=[str(x) for x in point]:return False
    elif rec.get('witness') is not None:return False
    check=verify_m5_certificate(rec)
    return check.accepted and check.verdict=='ACCEPTED_M5_'+expected


def _check_selector(sel,box,fiber,constraints):
    if not _fields(sel,{'bias','coeffs'}):return False
    weights=sel['coeffs']
    if type(weights) is not list or len(weights)!=len(box):return False
    w=tuple(_q(t) for t in weights);b=_q(sel['bias'])
    # The chosen y(x) must lie in the full real interval for EVERY x.
    if not _whole(tuple(-x for x in w),fiber[0]-b,'le',box):return False
    if not _whole(w,b-fiber[1],'lt',box):return False
    for a,off,rel in constraints:
        wnew=tuple(p+a[-1]*q for p,q in zip(a[:-1],w))
        offnew=off+a[-1]*b
        if not _whole(wnew,offnew,rel,box):return False
    return True


def _cover(node,raw,box,fiber,constraints,depth,nodes):
    nodes[0]+=1
    if nodes[0]>31 or type(node) is not dict:return False
    if _fields(node,{'rule','selector','m5'}) and node['rule']=='AFFINE_SECTION':
        return (_check_m5(node['m5'],raw,box,'FULL_PROVED')
                and _check_selector(node['selector'],box,fiber,constraints))
    if _fields(node,{'rule','axis','cut','left','right'}) and node['rule']=='SPLIT_SECTION':
        if depth==0:return False
        axis=node['axis']
        if type(axis) is not int or not 0<=axis<len(box):return False
        cut=_q(node['cut']);a,b=box[axis]
        if not a<cut<b:return False
        l=list(box);r=list(box);l[axis]=(a,cut);r[axis]=(cut,b)
        return _cover(node['left'],raw,tuple(l),fiber,constraints,depth-1,nodes) and \
               _cover(node['right'],raw,tuple(r),fiber,constraints,depth-1,nodes)
    return False


def verify_m7_certificate(c)->M7Verification:
    try:
        if not _fields(c,{'schema','scope','continuous_fiber','source','mode',
                         'search_depth','claim','witness','proof','transport'}):
            raise ValueError('bad M7 top-level record schema')
        if c['schema']!=SCHEMA or c['scope']!=SCOPE or c['continuous_fiber'] is not True:
            raise ValueError('discrete/invalid continuum certificate type')
        if len(json.dumps(c,ensure_ascii=False))>225000:
            raise ValueError('certificate exceeds serialization budget')
        raw=c['source'];box,fiber,constraints=_read_source(raw)
        mode=c['mode']
        if type(mode) is not str or mode not in CLAIMS:
            raise ValueError('unknown quantified task')
        depth=c['search_depth']
        if type(depth) is not int or not 0<=depth<=3:
            raise ValueError('bad bounded proof-tree depth')
        if c['transport']!=_transport():
            raise ValueError('unsupported numeric/unbounded/inner-ring claim')
        proof=c['proof'];witness=c['witness'];claim=c['claim']
        if claim=='UNKNOWN':
            if proof is not None or witness is not None:
                raise ValueError('UNKNOWN must never contain a purported theorem proof')
            return M7Verification(True,'UNRESOLVED_ONLY','no real continuum theorem asserted')
        if type(claim) is not str or claim!=CLAIMS[mode]:
            raise ValueError('claim differs from quantified task')
        ok=False
        if mode=='ALL_PAIR':
            if witness is None and _fields(proof,{'rule','m5'}) and proof['rule']=='UNIVERSAL_REAL_FIBER':
                ok=_check_m5(proof['m5'],raw,box,'FULL_PROVED') and all(
                    _whole(a,b,rel,box+(fiber,)) for a,b,rel in constraints)
        elif mode=='NO_PAIR':
            if witness is None and _fields(proof,{'rule','constraint_index'}):
                i=proof['constraint_index']
                ok=(proof['rule']=='GLOBAL_AFFINE_CONTRADICTION' and
                    type(i) is int and 0<=i<len(constraints) and
                    _nothing(*constraints[i],box+(fiber,)))
            elif witness is None and _fields(proof,{'rule','left_index','right_index'}) and proof['rule']=='PAIR_ELIMINATION_CONTRADICTION':
                i,j=proof['left_index'],proof['right_index']
                if type(i) is int and type(j) is int and 0<=i<j<len(constraints):
                    a,p,ra=constraints[i];b,q,rb=constraints[j]
                    if a[-1]*b[-1]<0:
                        # Positive multipliers cancel y; recompute all coefficients.
                        u,v=abs(b[-1]),abs(a[-1])
                        coeffs=tuple(u*x+v*y for x,y in zip(a[:-1],b[:-1]))
                        bias=u*p+v*q
                        relation='lt' if ra=='lt' or rb=='lt' else 'le'
                        ok=_nothing(coeffs,bias,relation,box)
            elif witness is None and _fields(proof,{'rule','m5'}) and proof['rule']=='SOURCE_GEOMETRY_EMPTY':
                ok=_check_m5(proof['m5'],raw,box,'EMPTY_PROVED')
        elif mode=='SOME_PAIR':
            if _fields(witness,{'base_point','fiber'}) and _fields(proof,{'rule','m5'}) and proof['rule']=='EXPLICIT_REAL_PAIR':
                wp=witness['base_point'];wv=witness['fiber']
                if type(wp) is list and len(wp)==len(box):
                    p=tuple(_q(v) for v in wp);y=_q(wv)
                    ok=(fiber[0]<=y<fiber[1] and
                        all(lo<=x<hi for x,(lo,hi) in zip(p,box)) and
                        _check_m5(proof['m5'],raw,box,'WITNESS_PROVED',p) and
                        all(_at_point(a,b,rel,p+(y,)) for a,b,rel in constraints))
        elif mode=='SOME_ALL':
            if _fields(witness,{'base_point'}) and _fields(proof,{'rule','m5'}) and proof['rule']=='SOURCE_POINT_ALL_REAL_FIBER':
                wp=witness['base_point']
                if type(wp) is list and len(wp)==len(box):
                    p=tuple(_q(v) for v in wp)
                    ok=(all(lo<=x<hi for x,(lo,hi) in zip(p,box)) and
                        _check_m5(proof['m5'],raw,box,'WITNESS_PROVED',p) and all(
                        _whole((a[-1],),b+sum((ai*x for ai,x in zip(a[:-1],p)),F(0)),rel,(fiber,))
                        for a,b,rel in constraints))
        elif mode=='ALL_SOME':
            if witness is None:
                ok=_cover(proof,raw,box,fiber,constraints,depth,[0])
        if not ok:
            raise ValueError('real-continuum proof failed independent exact interval or M5 verification')
        return M7Verification(True,'ACCEPTED_M7_'+claim,
            'exact half-open extremum, real-fiber quantifier, source geometry checked')
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,RecursionError,OverflowError,AttributeError) as exc:
        return M7Verification(False,'REJECTED',str(exc))
