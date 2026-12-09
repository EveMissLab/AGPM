"""AGPM-M5 independent hyperbox proof checker.

Does NOT import m5_search or trust its adaptive heuristic. Recomputes every
high-dimensional affine bound with exact rationals and delegates each 2D leaf
to the already-independent M4 checker, checking identical source/scope.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import json
from .m1_formula import decode,encode,validate_expr,exact
from .m3_types import parse_cell
from .m4_checker import verify_m4_certificate

SCHEMA='agpm-m5-adaptive-hyperbox-joint-v1'
SCOPE='RATIONAL_R2_MICROCELL_X_EXTRA_AXES_AFFINE_NO_RH'
MAX_NODES=63
MAX_DIM=6
MAX_DEPTH=3

@dataclass(frozen=True)
class M5Verification:
    accepted: bool
    verdict: str
    detail: str


def _shape(d,keys):
    return type(d) is dict and set(d)==set(keys)


def _r(value):
    if type(value) is not str or not 1<=len(value)<=130:
        raise ValueError('rational must be canonical bounded string')
    q=exact(value)
    if q.numerator.bit_length()>256 or q.denominator.bit_length()>256:
        raise ValueError('rational precision budget exceeded')
    return q


def _axes(raw):
    if type(raw) is not list or not 2<=len(raw)<=MAX_DIM:
        raise ValueError('axis dimension out of range')
    out=[]
    for pair in raw:
        if type(pair) is not list or len(pair)!=2:
            raise ValueError('bad half-open axis record')
        a,b=_r(pair[0]),_r(pair[1])
        if a>=b: raise ValueError('empty half-open axis')
        out.append((a,b))
    return tuple(out)


def _constraints(raw,d):
    if type(raw) is not list or len(raw)>24:
        raise ValueError('too many linear predicates')
    result=[]
    for c in raw:
        if not _shape(c,{'coeffs','bias','relation'}):
            raise ValueError('bad linear source record')
        if type(c['coeffs']) is not list or len(c['coeffs'])!=d:
            raise ValueError('wrong linear coefficient dimension')
        cf=tuple(_r(x) for x in c['coeffs'])
        bias=_r(c['bias'])
        if type(c['relation']) is not str or c['relation'] not in ('lt','le'):
            raise ValueError('bad strict/non-strict relation')
        result.append((cf,bias,c['relation']))
    return tuple(result)


def _certified_interval(constraint,box):
    cf,bias,relation=constraint
    lo=bias;hi=bias
    for j,(start,end) in enumerate(box):
        v=cf[j]
        if v>=0:
            lo+=v*start;hi+=v*end
        else:
            lo+=v*end;hi+=v*start
    return lo,hi


def _affine_excludes(constraint,box):
    low,_=_certified_interval(constraint,box)
    return low>=0 if constraint[2]=='lt' else low>0


def _affine_contains(constraint,box):
    _,high=_certified_interval(constraint,box)
    return high<0 if constraint[2]=='lt' else high<=0


def _point_satisfies(constraint,point):
    cf,bias,relation=constraint
    v=bias
    for a,x in zip(cf,point): v+=a*x
    return v<0 if relation=='lt' else v<=0


def _check_m4(m4,axes,encoded,cell_records,terms,claim,point=None):
    if type(m4) is not dict or not _shape(m4,{'schema','scope','source','mode','claim','witness','evidence','transport'}):
        return False
    x,y=axes[:2]
    ref_source={'grid':{'base':[str(x[0]),str(y[0])],
                        'step':[str(x[1]-x[0]),str(y[1]-y[0])],
                        'level':0,'key':[0,0]},
                'formula':encoded,'microcells':cell_records,
                'pi_terms':terms,'target_center':['0','0'],'target_radius':'1'}
    if m4['source']!=ref_source or m4['claim']!=claim:
        return False
    mode={'EMPTY_PROVED':'EMPTY','FULL_PROVED':'FULL','WITNESS_PROVED':'WITNESS'}[claim]
    if m4['mode']!=mode: return False
    if claim=='WITNESS_PROVED' and m4.get('witness')!=[str(point[0]),str(point[1])]:
        return False
    result=verify_m4_certificate(m4)
    return result.accepted and result.verdict=='ACCEPTED_M4_'+claim


def _check_empty(node,box,source,constraints,depth,budget):
    budget[0]+=1
    if budget[0]>MAX_NODES or type(node) is not dict: return False
    rule=node.get('rule')
    if rule=='LINEAR_EMPTY' and _shape(node,{'rule','index'}):
        i=node['index']
        return type(i) is int and 0<=i<len(constraints) and _affine_excludes(constraints[i],box)
    if rule=='M4_PROJECTED_EMPTY' and _shape(node,{'rule','m4'}):
        return _check_m4(node['m4'],box,source['formula'],source['microcells'],source['pi_terms'],'EMPTY_PROVED')
    if rule=='SPLIT_EMPTY' and _shape(node,{'rule','axis','cut','left','right'}):
        if depth==0: return False
        axis=node['axis']
        if type(axis) is not int or not 0<=axis<len(box): return False
        cut=_r(node['cut'])
        lo,hi=box[axis]
        if not lo<cut<hi: return False
        left=list(box);right=list(box)
        left[axis]=(lo,cut);right[axis]=(cut,hi)
        return (_check_empty(node['left'],tuple(left),source,constraints,depth-1,budget)
                and _check_empty(node['right'],tuple(right),source,constraints,depth-1,budget))
    return False


def _transport(claim,point):
    return {'rule':'SYMBOLIC_H_TIMES_ID','map':'H_ON_FIRST_TWO_AXES_ID_ON_REST',
            'target_domain':'OPEN_DISC_X_REST',
            'target_region':'SYMBOLIC_IMAGE_OF_SOURCE_JOINT_SET',
            'source_claim':claim,'target_claim':claim,
            'symbolic_witness':{'kind':'H_TIMES_ID_SOURCE_POINT','source':point}
                       if claim=='WITNESS_PROVED' else None,
            'numeric_target_coordinates':None,'native_inner_micro_index':'NOT_CERTIFIED',
            'added_boundary_witness':False,
            'homeomorphism_lemma':'AGPM_04_AND_09_PAPER_PROOF_NOT_LEAN_CHECKED'}


def verify_m5_certificate(cert)->M5Verification:
    try:
        if not _shape(cert,{'schema','scope','source','mode','search_depth','claim',
                            'witness','proof','transport'}):
            raise ValueError('unknown M5 certificate fields')
        if cert['schema']!=SCHEMA or cert['scope']!=SCOPE:
            raise ValueError('bad M5 schema/scope')
        raw=cert['source']
        if not _shape(raw,{'axes','formula','microcells','constraints','pi_terms'}):
            raise ValueError('source metadata missing or changed')
        # Fail closed on oversized untrusted trees and source formulas.
        if len(json.dumps(raw,ensure_ascii=False))>18000:
            raise ValueError('source exceeds limited M5 scope')
        box=_axes(raw['axes']);constraints=_constraints(raw['constraints'],len(box))
        expr=decode(raw['formula']);validate_expr(expr,2)
        if encode(expr)!=raw['formula']:
            raise ValueError('formula not in canonical form')
        if type(raw['microcells']) is not list or not 1<=len(raw['microcells'])<=8:
            raise ValueError('bad microcell count')
        cells=tuple(parse_cell(c) for c in raw['microcells'])
        if [c.record() for c in cells]!=raw['microcells']:
            raise ValueError('bad microcell representation')
        terms=raw['pi_terms']
        if type(terms) is not int or not 1<=terms<=32:
            raise ValueError('π precision out of scope')
        depth=cert['search_depth']
        if type(depth) is not int or not 0<=depth<=MAX_DEPTH:
            raise ValueError('search depth out of bounds')
        mode=cert['mode'];claim=cert['claim'];pt=cert['witness'];proof=cert['proof']
        if type(mode) is not str or mode not in ('EMPTY','FULL','WITNESS'):
            raise ValueError('bad proof mode')
        if claim not in ('UNKNOWN','EMPTY_PROVED','FULL_PROVED','WITNESS_PROVED'):
            raise ValueError('unrecognized claim')
        if cert['transport']!=_transport(claim,pt):
            raise ValueError('unverified target/inner-circle claim')
        if claim=='UNKNOWN':
            if proof is not None or pt is not None:
                raise ValueError('unknown cannot contain proof or point')
            return M5Verification(True,'UNRESOLVED_ONLY','no mathematical conclusion asserted')
        if mode=='EMPTY' and claim=='EMPTY_PROVED' and pt is None:
            if _check_empty(proof,box,raw,constraints,depth,[0]):
                return M5Verification(True,'ACCEPTED_M5_EMPTY_PROVED',
                                      'each proof leaf and split partition independently validated')
            raise ValueError('high-dimensional exclusion tree invalid')
        if mode=='FULL' and claim=='FULL_PROVED' and pt is None:
            if not _shape(proof,{'rule','m4'}) or proof['rule']!='ALL_LINEAR_AND_M4_FULL':
                raise ValueError('invalid universal inclusion form')
            if not all(_affine_contains(c,box) for c in constraints):
                raise ValueError('one high-d affine not proved universally')
            if not _check_m4(proof['m4'],box,raw['formula'],raw['microcells'],terms,'FULL_PROVED'):
                raise ValueError('2D M4 full claim fails')
            return M5Verification(True,'ACCEPTED_M5_FULL_PROVED',
                                  'joint source box universally included')
        if mode=='WITNESS' and claim=='WITNESS_PROVED':
            if type(pt) is not list or len(pt)!=len(box):
                raise ValueError('missing high-dimensional source witness')
            p=tuple(_r(x) for x in pt)
            if not all(lo<=x<hi for (lo,hi),x in zip(box,p)):
                raise ValueError('point outside half-open source box')
            if not all(_point_satisfies(c,p) for c in constraints):
                raise ValueError('point fails high-dimensional condition')
            if not _shape(proof,{'rule','m4'}) or proof['rule']!='SOURCE_WITNESS_AND_M4':
                raise ValueError('bad witness proof rule')
            if not _check_m4(proof['m4'],box,raw['formula'],raw['microcells'],terms,'WITNESS_PROVED',p):
                raise ValueError('2D projected witness rejected by M4')
            return M5Verification(True,'ACCEPTED_M5_WITNESS_PROVED',
                                  'same high-dimensional source witness and first-two-axis M4 witness')
        raise ValueError('claim inconsistent with the requested mode')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,
            RecursionError,ArithmeticError) as exc:
        return M5Verification(False,'REJECTED',str(exc)[:250])
