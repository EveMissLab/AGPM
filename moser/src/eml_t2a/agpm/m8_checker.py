"""Independent AGPM-M8 verifier: independently derives FM projection.

NO import from m8_elimination.  Uses the previously checked M7 source parser,
M5 certificate checker, and canonical pi/geometric types.  Checks real, NOT
sampled, interval quantification; does not accept extra/unbounded claims.
"""
from __future__ import annotations
import json
from dataclasses import dataclass
from fractions import Fraction as F
from .m7_checker import (_read_source, _check_m5, _transport,
                         _whole, _nothing, _q)

SCHEMA='agpm-m8-exact-one-real-fiber-fm-v1'
SCOPE='RATIONAL_AFFINE_SINGLE_CONTINUOUS_REAL_FIBER_EXACT_PROJECTION_NO_RH'
CLAIMS={'PROJECT':'EXACT_FM_PROJECTION_ONLY',
        'ALL_SOME':'ALL_BASE_SOME_REAL_FIBER_PROVED',
        'NO_PAIR':'ALL_BASE_NO_REAL_FIBER_PROVED'}

@dataclass(frozen=True)
class M8Verification:
    accepted:bool
    verdict:str
    detail:str


def _strict_fields(record,keys):
    return type(record) is dict and set(record)==set(keys)


def _bounded(v):
    if v.numerator.bit_length()>1024 or v.denominator.bit_length()>1024:
        raise ValueError('FM coefficient resource ceiling')
    return v


def _derive_again(box,fiber,source_rows):
    """Rebuild projected inequalities from ORIGINAL source, not from receipt.

    A condition p(x)+c*y (≤ or <) 0 gives an upper bound when c>0,
    lower bound when c<0, and a direct x-only row when c=0.
    Every lower-upper pair yields L(x) <=/< U(x) with OR strictness.
    """
    d=len(box);zero=(F(0),)*d
    lo=[(zero,fiber[0],False,'DOMAIN_LOWER')]
    up=[(zero,fiber[1],True,'DOMAIN_UPPER')]
    projected=[]
    for index,(a,b,relation) in enumerate(source_rows):
        dy=a[d]
        if dy==0:
            projected.append({'coeffs':[str(v) for v in a[:d]],'bias':str(b),
                              'relation':relation,'origin':{'source':f'INPUT_{index}'}})
        else:
            sign=dy<0
            slopes=tuple(_bounded(-v/dy) for v in a[:d])
            intercept=_bounded(-b/dy)
            (lo if sign else up).append((slopes,intercept,relation=='lt',f'INPUT_{index}'))
    for low in lo:
        for high in up:
            a,lb,ls,li=low;u,ub,us,ui=high
            projected.append({'coeffs':[str(_bounded(v-w)) for v,w in zip(a,u)],
                              'bias':str(_bounded(lb-ub)),
                              'relation':'lt' if (ls or us) else 'le',
                              'origin':{'lower':li,'upper':ui}})
            if len(projected)>180:raise ValueError('FM row budget exceeded')
    return projected


def _row(row):
    coeff=tuple(_q(x) for x in row['coeffs'])
    b=_q(row['bias'])
    return coeff,b,row['relation']


def _prove_no(node,raw,box,rows,depth,nodes):
    nodes[0]+=1
    if nodes[0]>63 or type(node) is not dict:return False
    if _strict_fields(node,{'rule','row_index'}) and node['rule']=='FM_ROW_FALSE':
        i=node['row_index']
        return (type(i) is int and 0<=i<len(rows) and _nothing(*_row(rows[i]),box))
    if _strict_fields(node,{'rule','m5'}) and node['rule']=='M5_SOURCE_EMPTY':
        return _check_m5(node['m5'],raw,box,'EMPTY_PROVED')
    if _strict_fields(node,{'rule','axis','cut','left','right'}) and node['rule']=='FM_SPLIT_NO_PAIR':
        if depth<=0:return False
        axis=node['axis']
        if type(axis) is not int or axis<0 or axis>=len(box):return False
        cut=_q(node['cut']);a,b=box[axis]
        if not a<cut<b:return False
        left=list(box);right=list(box)
        left[axis]=(a,cut);right[axis]=(cut,b)
        return (_prove_no(node['left'],raw,tuple(left),rows,depth-1,nodes)
                and _prove_no(node['right'],raw,tuple(right),rows,depth-1,nodes))
    return False


def verify_m8_certificate(cert)->M8Verification:
    try:
        if not _strict_fields(cert,{'schema','scope','source','mode','search_depth',
                                    'projection','claim','proof','transport','assurance'}):
            raise ValueError('unexpected M8 certificate fields')
        if cert['schema']!=SCHEMA or cert['scope']!=SCOPE or cert['assurance']!='RESTRICTED_EXACT_RULE_CHECKING_NOT_MECHANIZED':
            raise ValueError('bad assurance or unsupported claim scope')
        if len(json.dumps(cert,ensure_ascii=False))>300000:
            raise ValueError('receipt too large')
        raw=cert['source'];box,fiber,source_rows=_read_source(raw)
        if cert['mode'] not in CLAIMS or type(cert['mode']) is not str:
            raise ValueError('invalid requested M8 mode')
        depth=cert['search_depth']
        if type(depth) is not int or depth<0 or depth>3:
            raise ValueError('invalid search depth')
        if cert['transport']!=_transport():
            raise ValueError('unlicensed numerical target or boundary claim')
        expected_rows=_derive_again(box,fiber,source_rows)
        if type(cert['projection']) is not list or cert['projection']!=expected_rows:
            raise ValueError('producer projection differs from independently derived FM rows')
        claim,proof=cert['claim'],cert['proof']
        if claim=='UNKNOWN':
            if proof is not None:raise ValueError('unknown carries a claimed proof')
            return M8Verification(True,'UNRESOLVED_ONLY',
                                  'FM reduction is exact, requested quantified task is unproven')
        if claim!=CLAIMS[cert['mode']]:
            raise ValueError('declared claim does not match mode')
        valid=False
        if cert['mode']=='PROJECT':
            valid=_strict_fields(proof,{'rule'}) and proof['rule']=='FM_FINITE_PAIRWISE_PROJECTION_IDENTITY'
        elif cert['mode']=='ALL_SOME':
            valid=(_strict_fields(proof,{'rule','m5'})
                   and proof['rule']=='FM_ALL_SOURCE_EXISTS_FIBER'
                   and _check_m5(proof['m5'],raw,box,'FULL_PROVED')
                   and all(_whole(*_row(r),box) for r in expected_rows))
        elif cert['mode']=='NO_PAIR':
            valid=_prove_no(proof,raw,box,expected_rows,depth,[0])
        if not valid:raise ValueError('M8 proof not justified by source geometry and FM projection')
        return M8Verification(True,'ACCEPTED_M8_'+claim,
                              'independent rational FM source projection and proof checked')
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OverflowError,
            AttributeError,RecursionError) as exc:
        return M8Verification(False,'REJECTED',str(exc))
