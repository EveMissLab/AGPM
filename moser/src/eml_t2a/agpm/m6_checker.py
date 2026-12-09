"""Independent AGPM-M6 finite-fiber quantified-domain certificate checker.

Never imports M6 producer or trusts its cut selection.  Independently
reconstructs each substituted M5 source and asks the existing independent
M5 checker to recheck the actual geometric/affine proof.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import json
from .m1_formula import decode, encode, validate_expr, exact
from .m3_types import parse_cell
from .m5_checker import verify_m5_certificate

SCHEMA = 'agpm-m6-finite-fiber-quantifiers-v1'
SCOPE = 'CONTINUOUS_RATIONAL_BASE_FINITE_EXPLICIT_LAST_AXIS_FIBER_NO_RH'
MODES = {
    'ALL_PAIR':'ALL_BASE_ALL_FIBERS_PROVED',
    'NO_PAIR':'ALL_BASE_NO_FIBER_PROVED',
    'SOME_PAIR':'EXISTS_PAIR_PROVED',
    'SOME_ALL':'EXISTS_BASE_ALL_FIBERS_PROVED',
    'ALL_SOME':'ALL_BASE_SOME_FIBER_PROVED',
}

@dataclass(frozen=True)
class M6Verification:
    accepted: bool
    verdict: str
    detail: str


def _shape(value, fields):
    return type(value) is dict and set(value) == set(fields)


def _r(value):
    if type(value) is not str or len(value)>130:
        raise ValueError('bounded canonical rational string required')
    q=exact(value)
    if q.numerator.bit_length()>256 or q.denominator.bit_length()>256:
        raise ValueError('rational precision budget exceeded')
    return q


def _source(raw):
    fields={'base_axes','fiber_values','formula','microcells','constraints',
            'pi_terms','quantified_axis'}
    if not _shape(raw,fields):
        raise ValueError('bad M6 source schema')
    if raw['quantified_axis']!='LAST_AXIS_EXPLICIT_FINITE_SET':
        raise ValueError('source quantifier type corrupted')
    b=raw['base_axes']
    if type(b) is not list or not 2<=len(b)<=5:
        raise ValueError('source base dimension out of range')
    base=[]
    for axis in b:
        if type(axis) is not list or len(axis)!=2:
            raise ValueError('invalid source half-open axis')
        lo,hi=map(_r,axis)
        if lo>=hi: raise ValueError('nonpositive base interval')
        base.append((lo,hi))
    raw_fibers=raw['fiber_values']
    if type(raw_fibers) is not list or not 1<=len(raw_fibers)<=8:
        raise ValueError('must specify an explicit nonempty finite domain')
    fibers=tuple(_r(v) for v in raw_fibers)
    if tuple(sorted(set(fibers)))!=fibers:
        raise ValueError('not sorted unique finite-domain values')
    expr=decode(raw['formula']);validate_expr(expr,2)
    if encode(expr)!=raw['formula']:
        raise ValueError('noncanonical M1 source formula')
    cells=raw['microcells']
    if type(cells) is not list or not 1<=len(cells)<=8:
        raise ValueError('bad M3 source microcells')
    parsed=[parse_cell(cell) for cell in cells]
    if [x.record() for x in parsed] != cells:
        raise ValueError('noncanonical M3 source microcells')
    cn=raw['constraints']
    if type(cn) is not list or len(cn)>24:
        raise ValueError('source affine constraint count out of bounds')
    constraints=[]
    for item in cn:
        if not _shape(item,{'coeffs','bias','relation'}):
            raise ValueError('invalid affine source record')
        if type(item['coeffs']) is not list or len(item['coeffs'])!=len(base)+1:
            raise ValueError('quantified last axis missing in source constraint')
        coeffs=tuple(_r(t) for t in item['coeffs'])
        bias=_r(item['bias'])
        relation=item['relation']
        if type(relation) is not str or relation not in ('lt','le'):
            raise ValueError('invalid affine relation')
        constraints.append((coeffs,bias,relation))
    terms=raw['pi_terms']
    if type(terms) is not int or not 1<=terms<=32:
        raise ValueError('pi precision budget invalid')
    return tuple(base),fibers,tuple(constraints)


def _substitute(records,y):
    # Checker recomputes substitution without invoking M6 producer.
    result=[]
    for coeffs,bias,relation in records:
        result.append({'coeffs':[str(z) for z in coeffs[:-1]],
                       'bias':str(bias+coeffs[-1]*y), 'relation':relation})
    return result


def _check_m5(m5,raw,box,source_constraints,y,expected_claim,point=None):
    if type(m5) is not dict:
        return False
    expected_source={'axes':[[str(lo),str(hi)] for lo,hi in box],
                     'formula':raw['formula'],
                     'microcells':raw['microcells'],
                     'constraints':_substitute(source_constraints,y),
                     'pi_terms':raw['pi_terms']}
    if m5.get('source')!=expected_source or m5.get('claim')!=expected_claim:
        return False
    mode={'EMPTY_PROVED':'EMPTY','FULL_PROVED':'FULL','WITNESS_PROVED':'WITNESS'}[expected_claim]
    if m5.get('mode')!=mode:
        return False
    if expected_claim=='WITNESS_PROVED':
        if point is None or m5.get('witness')!=[str(q) for q in point]:
            return False
    elif m5.get('witness') is not None:
        return False
    result=verify_m5_certificate(m5)
    return result.accepted and result.verdict=='ACCEPTED_M5_'+expected_claim


def _enumerate(record,raw,box,constraints,fibers,kind,point=None):
    if not _shape(record,{'rule','records'}) or record['rule']!=kind:
        return False
    records=record['records']
    if type(records) is not list or len(records)!=len(fibers):
        return False
    for entry,y in zip(records,fibers):
        if not _shape(entry,{'fiber','m5'}) or entry['fiber']!=str(y):
            return False
        expect={'FINITE_FIBER_ALL':'FULL_PROVED','FINITE_FIBER_NONE':'EMPTY_PROVED',
                'SAME_BASE_WITNESS_ALL_FIBERS':'WITNESS_PROVED'}[kind]
        if not _check_m5(entry['m5'],raw,box,constraints,y,expect,point):
            return False
    return True


def _cover(node,raw,box,constraints,fibers,depth,budget):
    budget[0]+=1
    if budget[0]>63 or type(node) is not dict:
        return False
    rule=node.get('rule')
    if rule=='CONSTANT_FIBER_SECTION' and _shape(node,{'rule','fiber','m5'}):
        y=_r(node['fiber'])
        return y in fibers and _check_m5(node['m5'],raw,box,constraints,y,'FULL_PROVED')
    if rule=='SPLIT_COVER' and _shape(node,{'rule','axis','cut','left','right'}):
        if depth==0: return False
        axis=node['axis']
        if type(axis) is not int or not 0<=axis<len(box): return False
        cut=_r(node['cut']);lo,hi=box[axis]
        if not lo<cut<hi: return False
        l=list(box);r=list(box);l[axis]=(lo,cut);r[axis]=(cut,hi)
        return (_cover(node['left'],raw,tuple(l),constraints,fibers,depth-1,budget)
                and _cover(node['right'],raw,tuple(r),constraints,fibers,depth-1,budget))
    return False


def _expected_transport():
    return {
        'rule':'SYMBOLIC_H_TIMES_ID_ON_BASE_ONLY',
        'domain':'OPEN_DISC_X_REMAINING_BASE_AXES_X_FINITE_FIBER',
        'numeric_target_coordinates':None,'added_boundary_witness':False,
        'native_inner_micro_index':'NOT_CERTIFIED',
        'global_continuous_fiber_claim':False,
        'homeomorphism_lemma':'AGPM_04_AND_09_PAPER_PROOF_NOT_LEAN_CHECKED',
    }


def verify_m6_certificate(cert)->M6Verification:
    try:
        if not _shape(cert,{'schema','scope','finite_fiber_only','source','mode',
                            'search_depth','claim','witness','proof','transport'}):
            raise ValueError('M6 certificate has missing/unknown fields')
        if cert['schema']!=SCHEMA or cert['scope']!=SCOPE or cert['finite_fiber_only'] is not True:
            raise ValueError('bad schema or false continuous-domain claim')
        raw=cert['source']
        if len(json.dumps(raw,ensure_ascii=False))>18000:
            raise ValueError('source too large')
        box,fibers,constraints=_source(raw)
        mode=cert['mode']
        if type(mode) is not str or mode not in MODES:
            raise ValueError('bad quantifier order/task')
        depth=cert['search_depth']
        if type(depth) is not int or not 0<=depth<=3:
            raise ValueError('bad bounded search depth')
        if cert['transport']!=_expected_transport():
            raise ValueError('unjustified geometric/continuous transfer claim')
        claim,proof,witness=cert['claim'],cert['proof'],cert['witness']
        if claim=='UNKNOWN':
            if proof is not None or witness is not None:
                raise ValueError('UNKNOWN must not carry a purported proof')
            return M6Verification(True,'UNRESOLVED_ONLY','no quantified result proved')
        if type(claim) is not str or claim!=MODES[mode]:
            raise ValueError('claim does not match quantifier mode')
        ok=False
        if mode=='ALL_PAIR':
            if witness is None:
                ok=_enumerate(proof,raw,box,constraints,fibers,'FINITE_FIBER_ALL')
        elif mode=='NO_PAIR':
            if witness is None:
                ok=_enumerate(proof,raw,box,constraints,fibers,'FINITE_FIBER_NONE')
        elif mode=='SOME_PAIR':
            if _shape(witness,{'base_point','fiber'}) and _shape(proof,{'rule','m5'}):
                if proof['rule']=='EXPLICIT_PAIR_WITNESS' and type(witness['base_point']) is list:
                    p=tuple(_r(x) for x in witness['base_point'])
                    y=_r(witness['fiber'])
                    ok=(len(p)==len(box) and y in fibers and
                        _check_m5(proof['m5'],raw,box,constraints,y,'WITNESS_PROVED',p))
        elif mode=='SOME_ALL':
            if _shape(witness,{'base_point'}) and type(witness['base_point']) is list:
                p=tuple(_r(x) for x in witness['base_point'])
                if len(p)==len(box):
                    ok=_enumerate(proof,raw,box,constraints,fibers,
                                  'SAME_BASE_WITNESS_ALL_FIBERS',p)
        elif mode=='ALL_SOME':
            if witness is None:
                ok=_cover(proof,raw,box,constraints,fibers,depth,[0])
        if not ok:
            raise ValueError('quantified proof/tree or embedded M5 source is invalid')
        return M6Verification(True,'ACCEPTED_M6_'+claim,
                              'finite explicit fiber and source box semantics rechecked')
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, ZeroDivisionError, RecursionError) as exc:
        return M6Verification(False,'REJECTED',str(exc))
