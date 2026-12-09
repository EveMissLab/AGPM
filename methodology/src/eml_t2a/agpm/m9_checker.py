"""Independent checker for M9 two-continuous-fiber mixed-quantifier receipts.

Does not import m9_mixed or trust any producer quantifier claim. Rebuilds
all rational rows from source using independently expressed FM and exact
half-open endpoint reasoning. M5 geometry checked with the existing M5
checker via the M7 source-geometry adapter. No numerical ring imaging.
"""
from __future__ import annotations
import json
from dataclasses import dataclass
from fractions import Fraction as F
from .m1_formula import decode,encode,validate_expr
from .m3_types import parse_cell
from .m7_checker import _q,_check_m5,_whole,_nothing,_at_point

SCHEMA='agpm-m9-two-continuous-fibers-mixed-prefix-v1'
SCOPE='RATIONAL_AFFINE_TWO_REAL_FIBERS_MIXED_PREFIX_NO_RH'
CLAIMS={
    'PROJECT':'EXACT_TWO_FIBER_PREFIX_PROJECTION_ONLY',
    'ALL_BASE':'ALL_BASE_PREFIX_CONDITION_PROVED',
    'NO_BASE':'ALL_BASE_NO_PREFIX_SOLUTION_PROVED',
    'SOURCE_POINT':'EXISTS_BASE_PREFIX_CONDITION_PROVED',
    'EXPLICIT_TRIPLE':'EXISTS_EXPLICIT_SOURCE_Y_Z_PROVED',
}

@dataclass(frozen=True)
class M9Verification:
    accepted:bool
    verdict:str
    detail:str


def _fields(v,cols):return type(v) is dict and set(v)==set(cols)


def _interval(x):
    if type(x) is not list or len(x)!=2:raise ValueError('bad half-open interval')
    a,b=_q(x[0]),_q(x[1])
    if not a<b:raise ValueError('empty half-open fiber or box axis')
    return a,b


def _source(s):
    names={'base_axes','fiber_y','fiber_z','formula','microcells','constraints','pi_terms','quantified_axes'}
    if not _fields(s,names):raise ValueError('unrecognized source fields')
    if s['quantified_axes']!='Y_THEN_Z_TWO_CONTINUOUS_REAL_HALF_OPEN':
        raise ValueError('finite or noncanonical fiber axis declaration')
    if type(s['base_axes']) is not list or not 2<=len(s['base_axes'])<=4:
        raise ValueError('base source must have 2..4 axes')
    box=tuple(_interval(b) for b in s['base_axes'])
    fy=_interval(s['fiber_y']);fz=_interval(s['fiber_z'])
    formula=decode(s['formula']);validate_expr(formula,2)
    if encode(formula)!=s['formula']:raise ValueError('formula encoding not canonical')
    cells=s['microcells']
    if type(cells) is not list or not 1<=len(cells)<=8:
        raise ValueError('requires 1..8 microcell predicates')
    if [parse_cell(c).record() for c in cells]!=cells:
        raise ValueError('microcell source is not canonical')
    raw=s['constraints']
    if type(raw) is not list or len(raw)>14:
        raise ValueError('source affine row budget exceeded')
    inequalities=[]
    for row in raw:
        if not _fields(row,{'coeffs','bias','relation'}):
            raise ValueError('affine row fields invalid')
        if type(row['coeffs']) is not list or len(row['coeffs'])!=len(box)+2:
            raise ValueError('affine row missing two fiber coordinates')
        rel=row['relation']
        if type(rel) is not str or rel not in ('le','lt'):
            raise ValueError('affine relation not supported')
        a=tuple(_q(v) for v in row['coeffs']);b=_q(row['bias'])
        if [str(v) for v in a]!=row['coeffs'] or str(b)!=row['bias']:
            raise ValueError('noncanonical rational record')
        inequalities.append((a,b,rel))
    pt=s['pi_terms']
    if type(pt) is not int or not 1<=pt<=32:
        raise ValueError('invalid pi bounds budget')
    return box,fy,fz,tuple(inequalities)


def _limited(x):
    if max(x.numerator.bit_length(),x.denominator.bit_length())>512:
        raise ValueError('intermediate rational overflow')
    return x


def _out(a,b,rel,source):
    return {'coeffs':[str(_limited(t)) for t in a],
            'bias':str(_limited(b)),'relation':rel,'origin':source}


def _checker_exists(rows,iv,tag,dimension):
    # Derive every affine lower/upper inequality from the original rows.
    lows=[((F(0),)*dimension,iv[0],False,'DOMAIN_'+tag+'_LOWER')]
    highs=[((F(0),)*dimension,iv[1],True,'DOMAIN_'+tag+'_UPPER')]
    same=[]
    for idx,(coeff,bias,relation) in enumerate(rows):
        if len(coeff)!=dimension+1:raise ValueError('FM dimension mismatch')
        t=coeff[-1]
        if t==0:
            same.append(_out(coeff[:-1],bias,relation,{'source':f'INPUT_{idx}'}))
            continue
        slope=tuple(_limited(-v/t) for v in coeff[:-1]);b=_limited(-bias/t)
        item=(slope,b,relation=='lt',f'INPUT_{idx}')
        if t>0:highs.append(item)
        else:lows.append(item)
    for left in lows:
        for right in highs:
            la,lb,ls,li=left;ua,ub,us,ui=right
            same.append(_out(tuple(_limited(t) for t in (p-q for p,q in zip(la,ua))),
                             _limited(lb-ub),'lt' if ls or us else 'le',
                             {'lower':li,'upper':ui}))
            if len(same)>600:raise ValueError('excessive FM row count')
    return same


def _checker_forall(rows,iv,tag,dimension):
    result=[]
    for idx,(a,b,rel) in enumerate(rows):
        if len(a)!=dimension+1:raise ValueError('universal elimination dimension mismatch')
        cy=a[-1]
        if cy>0:
            # For all z<U: strict upper endpoint not attained.
            bias=_limited(b+cy*iv[1]);relation='le';where='OPEN_UPPER'
        elif cy<0:
            bias=_limited(b+cy*iv[0]);relation=rel;where='CLOSED_LOWER'
        else:
            bias=b;relation=rel;where='INDEPENDENT'
        result.append(_out(a[:-1],bias,relation,
                           {'forall':f'INPUT_{idx}','supremum':where}))
        if len(result)>600:raise ValueError('universal row count exceeded')
    return result


def _read_rows(recs):
    return [(tuple(F(x) for x in rec['coeffs']),F(rec['bias']),rec['relation'])
            for rec in recs]


def _derive_independently(original,fy,fz,prefix,d):
    if prefix[1]=='E':
        first=_checker_exists(original,fz,'Z',d+1);type1='FM_EXISTS_Z'
    else:
        first=_checker_forall(original,fz,'Z',d+1);type1='ENDPOINT_FORALL_Z'
    if len(first)>180:raise ValueError('stage1 row resource budget')
    if prefix[0]=='E':
        second=_checker_exists(_read_rows(first),fy,'Y',d);type2='FM_EXISTS_Y'
    else:
        second=_checker_forall(_read_rows(first),fy,'Y',d);type2='ENDPOINT_FORALL_Y'
    if len(second)>600:raise ValueError('stage2 row resource budget')
    return {'stage1_rule':type1,'stage1':first,
            'stage2_rule':type2,'stage2':second}


def _source_only_transport():
    return {'kind':'SYMBOLIC_H_SOURCE_X_FIRST_TWO_COORDS_ONLY',
            'continuous_real_fibers':2,
            'target_numeric_coordinates':None,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'added_boundary_witness':False,
            'rh_claim':False,'mechanized':False}


def _revalidate_no(node,raw,box,rows,depth,visited):
    visited[0]+=1
    if visited[0]>63 or type(node) is not dict:return False
    if _fields(node,{'rule','index'}) and node['rule']=='PROJECTED_ROW_FALSE':
        i=node['index']
        if type(i) is not int or not 0<=i<len(rows):return False
        coeff,bias,relation=_read_rows([rows[i]])[0]
        return _nothing(coeff,bias,relation,box)
    if _fields(node,{'rule','m5'}) and node['rule']=='SOURCE_GEOMETRY_EMPTY':
        return _check_m5(node['m5'],raw,box,'EMPTY_PROVED')
    if _fields(node,{'rule','axis','cut','left','right'}) and node['rule']=='SOURCE_SPLIT_NO':
        if depth==0:return False
        axis=node['axis']
        if type(axis) is not int or not 0<=axis<len(box):return False
        cut=_q(node['cut']);lo,hi=box[axis]
        if not lo<cut<hi:return False
        left=list(box);right=list(box)
        left[axis]=(lo,cut);right[axis]=(cut,hi)
        return _revalidate_no(node['left'],raw,tuple(left),rows,depth-1,visited) and \
               _revalidate_no(node['right'],raw,tuple(right),rows,depth-1,visited)
    return False


def verify_m9_certificate(c)->M9Verification:
    try:
        if not _fields(c,{'schema','scope','source','prefix','mode','search_depth',
                          'reduction','claim','proof','witness','transport','assurance'}):
            raise ValueError('unsupported M9 receipt fields')
        if c['schema']!=SCHEMA or c['scope']!=SCOPE or c['assurance']!='RESTRICTED_EXACT_PAPER_RULES_NOT_LEAN':
            raise ValueError('unsupported M9 scope or assurance')
        if len(json.dumps(c,ensure_ascii=False))>850000:
            raise ValueError('M9 certificate exceeds serialized size budget')
        box,fy,fz,ineq=_source(c['source'])
        prefix=c['prefix'];mode=c['mode']
        if type(prefix) is not str or prefix not in ('EE','EA','AE','AA'):
            raise ValueError('unknown quantifier prefix')
        if type(mode) is not str or mode not in CLAIMS:
            raise ValueError('unknown M9 proof mode')
        depth=c['search_depth']
        if type(depth) is not int or not 0<=depth<=3:
            raise ValueError('invalid proof search-depth certificate')
        if c['transport']!=_source_only_transport():
            raise ValueError('unlicensed target geometry claim')
        derived=_derive_independently(ineq,fy,fz,prefix,len(box))
        if type(c['reduction']) is not dict or c['reduction']!=derived:
            raise ValueError('noncanonical or incorrect mixed quantifier reduction')
        claimed=c['claim'];proof=c['proof'];witness=c['witness']
        if claimed=='UNKNOWN':
            if proof is not None or witness is not None:
                raise ValueError('UNKNOWN must not contain a theorem proof or witness')
            return M9Verification(True,'UNRESOLVED_ONLY',
                                  'exact logical projection, requested region claim unresolved')
        if type(claimed) is not str or claimed!=CLAIMS[mode]:
            raise ValueError('claimed proof mode mismatch')
        rows=derived['stage2'];valid=False
        if mode=='PROJECT':
            valid=witness is None and _fields(proof,{'rule'}) and proof['rule']=='TWO_STAGE_EXACT_PREFIX_IDENTITY'
        elif mode=='ALL_BASE':
            valid=(witness is None and _fields(proof,{'rule','m5'})
                   and proof['rule']=='ALL_SOURCE_PREFIX_FULL'
                   and _check_m5(proof['m5'],c['source'],box,'FULL_PROVED')
                   and all(_whole(*row,box) for row in _read_rows(rows)))
        elif mode=='NO_BASE':
            valid=witness is None and _revalidate_no(proof,c['source'],box,rows,depth,[0])
        elif mode=='SOURCE_POINT':
            if (_fields(witness,{'base'}) and _fields(proof,{'rule','m5'})
                and proof['rule']=='SOURCE_POINT_PREFIX_WITNESS'):
                point=witness['base']
                if type(point) is list and len(point)==len(box):
                    point=tuple(_q(x) for x in point)
                    valid=(all(lo<=x<hi for x,(lo,hi) in zip(point,box))
                           and _check_m5(proof['m5'],c['source'],box,'WITNESS_PROVED',point)
                           and all(_at_point(*row,point) for row in _read_rows(rows)))
        elif mode=='EXPLICIT_TRIPLE':
            if prefix!='EE':raise ValueError('explicit triple available only to EE')
            if (_fields(witness,{'base','y','z'}) and _fields(proof,{'rule','m5'})
                    and proof['rule']=='EXPLICIT_REAL_YZ_WITNESS'):
                p=witness['base']
                if type(p) is list and len(p)==len(box):
                    p=tuple(_q(x) for x in p);y=_q(witness['y']);z=_q(witness['z'])
                    valid=(all(lo<=x<hi for x,(lo,hi) in zip(p,box))
                           and fy[0]<=y<fy[1] and fz[0]<=z<fz[1]
                           and _check_m5(proof['m5'],c['source'],box,'WITNESS_PROVED',p)
                           and all(_at_point(*row,p+(y,z)) for row in ineq))
        if not valid:raise ValueError('M9 proof failed exact independent quantifier and geometry checks')
        return M9Verification(True,'ACCEPTED_M9_'+claimed,
                              'two real-fiber mixed-prefix semantics and geometry independently verified')
    except (ValueError,TypeError,KeyError,IndexError,ZeroDivisionError,OverflowError,
            RecursionError,AttributeError,AssertionError) as exc:
        return M9Verification(False,'REJECTED',str(exc))
