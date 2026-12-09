"""AGPM-M3 independently rederived, exact rational *rule* checker.

Shares only the M3 input data types and the trusted M0 certified_pi bounds;
does not import the M3 prover nor its rule selection or point judge.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from .core import certified_pi
from .m3_types import (SCHEMA,SCOPE,PiMicroCell,CenterPoint,parse_cell,
                       parse_point, check_cells, _parse_fraction)


@dataclass(frozen=True)
class M3Verification:
    accepted: bool
    verdict: str
    detail: str


TRANSPORT = {'kind':'SYMBOLIC_H_OF_SOURCE_REGION_ONLY',
             'native_inner_micro_index':'NOT_CERTIFIED',
             'new_boundary_point_witness':False}


def _sep(u,v):
    return max(u[0],v[0])>=min(u[1],v[1])


def _norm2(a,b):
    return (a[0]-b[0])**2+(a[1]-b[1])**2


def _exact_direction_fraction(point, center):
    # Independent implementation of the four projective L1 quadrant charts.
    dx=point[0]-center[0]
    dy=point[1]-center[1]
    if dx==dy==0:
        raise ValueError('center requires independent CENTER_POINT encoding')
    if dx>0 and dy>=0:
        return dy/(4*(dx+dy))
    if dy>0 and dx<=0:
        return F(1,4)+(-dx)/(4*(dy-dx))
    if dx<0 and dy<=0:
        return F(1,2)+(-dy)/(4*(-dx-dy))
    return F(3,4)+dx/(4*(dx-dy))


def _membership(cell,pt,pi):
    if type(cell) is CenterPoint:
        return 'YES' if pt==cell.center else 'NO'
    if pt==cell.center:
        return 'NO'
    phase=_exact_direction_fraction(pt,cell.center)
    lo,hi=cell.angular_interval()
    if phase<lo or phase>=hi:
        return 'NO'
    a,b=cell.radial_coefficients()
    length2=_norm2(pt,cell.center)
    if length2 < (a*pi.lower)**2 or length2 >= (b*pi.upper)**2:
        return 'NO'
    if length2 >= (a*pi.upper)**2 and length2 < (b*pi.lower)**2:
        return 'YES'
    return 'UNRESOLVED'


def _rule_verified(rule,cells,idx,weights,pi):
    if rule=='CONVEX_VARIANCE_DISJOINT':
        if len(idx)!=len(cells) or idx!=list(range(len(cells))):
            return False
        if not all(type(c) is PiMicroCell for c in cells):
            return False
        if type(weights) is not list or len(weights)!=len(cells):
            return False
        ww=[_parse_fraction(w) for w in weights]
        if any(w<0 for w in ww) or sum(ww,F(0))!=1:
            return False
        m=(sum((w*c.center[0] for w,c in zip(ww,cells)),F(0)),
           sum((w*c.center[1] for w,c in zip(ww,cells)),F(0)))
        spread=sum((w*_norm2(c.center,m) for w,c in zip(ww,cells)),F(0))
        b2=sum((w*c.radial_coefficients()[1]**2 for w,c in zip(ww,cells)),F(0))
        return spread >= pi.upper**2*b2

    if weights is not None or len(idx)!=2:
        return False
    i,j=idx
    a,b=cells[i],cells[j]
    if rule=='DIFFERENT_CENTER_POINTS':
        return type(a) is CenterPoint and type(b) is CenterPoint and a.center!=b.center
    if rule=='CENTER_EXCLUDED_FROM_MICRO':
        return ((type(a) is CenterPoint and type(b) is PiMicroCell and a.center==b.center) or
                (type(b) is CenterPoint and type(a) is PiMicroCell and b.center==a.center))
    if rule=='CENTER_OUTSIDE_OTHER_CELL':
        if type(a) is CenterPoint:
            return _membership(b,a.center,pi)=='NO'
        if type(b) is CenterPoint:
            return _membership(a,b.center,pi)=='NO'
        return False
    if type(a) is not PiMicroCell or type(b) is not PiMicroCell:
        return False
    if rule=='CONCENTRIC_RADIAL_DISJOINT':
        return a.center==b.center and _sep(a.radial_coefficients(),b.radial_coefficients())
    if rule=='CONCENTRIC_SECTORS_DISJOINT':
        return a.center==b.center and _sep(a.angular_interval(),b.angular_interval())
    d2=_norm2(a.center,b.center)
    a0,a1=a.radial_coefficients();b0,b1=b.radial_coefficients()
    if rule=='FAR_CENTERS_OUTER_DISJOINT':
        return d2 >= ((a1+b1)*pi.upper)**2
    if rule=='NESTED_RADIUS_DISJOINT':
        return ((a0>b1 and d2<=((a0-b1)*pi.lower)**2) or
                (b0>a1 and d2<=((b0-a1)*pi.lower)**2))
    return False


def verify_m3_certificate(cert)->M3Verification:
    try:
        required={'schema','scope','mode','cells','pi_terms','point','weights',
                  'rule','indices','claim','inner_transport','claim_scope'}
        if type(cert) is not dict or set(cert)!=required:
            raise ValueError('certificate envelope shape invalid')
        if cert['schema']!=SCHEMA or cert['scope']!=SCOPE:
            raise ValueError('M3 scope/schema mismatch')
        if cert['claim_scope']!='SOURCE_R2_ONLY; NO_RH_NO_GRH':
            raise ValueError('invalid mathematical scope label')
        if cert['inner_transport']!=TRANSPORT:
            raise ValueError('numeric target microcell or boundary witness is not certified')
        pi_terms=cert['pi_terms']
        if type(pi_terms) is not int or not 1<=pi_terms<=32:
            raise ValueError('bad pi precision budget')
        cells_record=cert['cells']
        if type(cells_record) is not list or len(cells_record)>24:
            raise ValueError('cell list invalid')
        cells=check_cells(tuple(parse_cell(x) for x in cells_record))
        pi=certified_pi(pi_terms)
        idx=cert['indices']
        if type(idx) is not list or any(type(i) is not int or i<0 or i>=len(cells) for i in idx):
            raise ValueError('invalid rule indices')
        if len(set(idx))!=len(idx):
            raise ValueError('duplicate proof indices')
        mode=cert['mode']
        if mode=='JOINT_WITNESS':
            if cert['weights'] is not None or idx!=[] or cert['rule']!='SOURCE_POINT_ALL_CELLS':
                raise ValueError('witness proof input fields invalid')
            pt=parse_point(cert['point'])
            state=[_membership(c,pt,pi) for c in cells]
            result=('POINT_REJECTED' if 'NO' in state else
                    'WITNESS_PROVED' if all(v=='YES' for v in state) else 'UNKNOWN')
            if cert['claim']!=result:
                raise ValueError('false source witness claim')
            if result=='WITNESS_PROVED':
                return M3Verification(True,'ACCEPTED_M3_WITNESS_PROVED',
                                      'one rational source point passes every predicate')
            if result=='POINT_REJECTED':
                return M3Verification(True,'REJECTED_POINT_AS_NONWITNESS',
                                      'specified point cannot witness joint membership')
            return M3Verification(True,'UNRESOLVED_ONLY',
                                  'one or more point comparisons remain undecided')
        if mode!='JOINT_EMPTY' or cert['point'] is not None:
            raise ValueError('invalid M3 proof mode')
        rule=cert['rule']
        if rule=='UNRESOLVED':
            if cert['claim']!='UNKNOWN' or idx!=[] or cert['weights'] is not None:
                raise ValueError('unknown outcome must carry no emptiness assertion')
            return M3Verification(True,'UNRESOLVED_ONLY',
                                  'no global emptiness theorem has been certified')
        if cert['claim']!='EMPTY_PROVED' or not _rule_verified(rule,cells,idx,cert['weights'],pi):
            raise ValueError('claimed emptiness does not follow from rechecked exact rule')
        return M3Verification(True,'ACCEPTED_M3_EMPTY_PROVED',
                              'independent rational inequality/interval proof passed: '+rule)
    except (ValueError,TypeError,ArithmeticError,KeyError,ZeroDivisionError,
            OverflowError,RecursionError,IndexError) as e:
        return M3Verification(False,'REJECTED',str(e)[:200])
