"""Independent M13 exact-rational source-to-geometry checker.

NEVER imports the producer, does not accept asserted predicates/flags as proofs.
Farkas multipliers are independently checked against original rational constraints.
No claims for nonlinear constraints, strict boundaries, integers over infinite
ranges, complex analysis, general geometry, or formalized kernel verification.
"""
from __future__ import annotations
from fractions import Fraction
from dataclasses import dataclass
import hashlib
import json

SOURCE_SCHEMA='agpm-m13-geometry-source-v1'
RECEIPT_SCHEMA='agpm-m13-geometry-proof-gateway-v1'
CLAIMS={
  'GLOBAL_DISJOINT':'NO_SOURCE_POINT_MAPS_INTO_TARGET',
  'GLOBAL_INCLUDED':'ALL_SOURCE_FEASIBLE_POINTS_MAP_INTO_TARGET',
  'GLOBAL_WITNESS':'ONE_EXPLICIT_RATIONAL_SOURCE_WITNESS',
  'FINITE_AUDIT':'EXACT_ON_DECLARED_FINITE_SOURCE_ONLY'
}
GUARDS={'rh_proved':False,'grh_proved':False,
        'unrestricted_geometric_theorem':False,
        'external_formalization_recompiled':False}

@dataclass(frozen=True)
class Decision:
    accepted:bool
    status:str
    reason:str


def _keys(obj, expected):
    if type(obj) is not dict or set(obj)!=set(expected):
        raise ValueError('FIELDS_MISMATCH')


def _q(s):
    if type(s) is not str or not 1<=len(s)<=130:
        raise ValueError('NON_RATIONAL_STRING')
    v=Fraction(s)
    if str(v)!=s or v.numerator.bit_length()>256 or v.denominator.bit_length()>256:
        raise ValueError('NONCANONICAL_OR_EXCESSIVE_FRACTION')
    return v


def _vector(raw,n):
    if type(raw) is not list or len(raw)!=n:raise ValueError('VECTOR_SHAPE')
    return tuple(_q(t) for t in raw)


def _rows(rows,d,max_rows=20):
    if type(rows) is not list or len(rows)>max_rows: raise ValueError('ROW_COUNT')
    out=[]
    for row in rows:
        _keys(row,('coeffs','bound'))
        out.append((_vector(row['coeffs'],d),_q(row['bound'])))
    return out


def _matmul(b,a):
    return tuple(tuple(sum((brow[k]*a[k][j] for k in range(len(a))),Fraction(0))
                       for j in range(len(a[0]))) for brow in b)


def _mv(A,x):
    return tuple(sum((a*v for a,v in zip(row,x)),Fraction(0)) for row in A)


def _parse_source(s):
    _keys(s,('schema','source_id','theory','dimension','points','constraints','projection_chain','target','scope'))
    if s['schema']!=SOURCE_SCHEMA or type(s['source_id']) is not str or not (1<=len(s['source_id'])<=100) or not s['source_id'].isascii():
        raise ValueError('SCHEMA_OR_IDENTIFIER')
    d=s['dimension']
    if type(d) is not int or not 1<=d<=8:raise ValueError('DIMENSION')
    if s['theory'] not in ('REAL_AFFINE','FINITE_RATIONAL'):raise ValueError('UNSUPPORTED_THEORY')
    if s['scope']!=('ALL_REALS' if s['theory']=='REAL_AFFINE' else 'DECLARED_FINITE_SET'):
        raise ValueError('FALSE_SCOPE')
    a=_rows(s['constraints'],d)
    chain=s['projection_chain']
    if type(chain) is not list or not 1<=len(chain)<=6:raise ValueError('CHAIN_LENGTH')
    cumulative=tuple(tuple(Fraction(int(i==j)) for j in range(d)) for i in range(d))
    k=d
    for stage in chain:
        _keys(stage,('name','matrix'))
        if type(stage['name']) is not str or not 1<=len(stage['name'])<=50 or not stage['name'].isascii():
            raise ValueError('MAP_NAME')
        mat=stage['matrix']
        if type(mat) is not list or not 1<=len(mat)<=8:raise ValueError('MAP_DIMENSION')
        m=tuple(_vector(row,k) for row in mat)
        cumulative=_matmul(m,cumulative)
        k=len(m)
    target=_rows(s['target'],k)
    if not target:raise ValueError('NONEMPTY_TARGET_DESCRIPTION_REQUIRED')
    pts=s['points']
    if s['theory']=='REAL_AFFINE':
        if pts is not None:raise ValueError('REAL_DOMAIN_NO_FINITE_POINTS')
        points=None
    else:
        if type(pts) is not list or not 1<=len(pts)<=128:raise ValueError('FINITE_POINTS_REQUIRED')
        points=tuple(_vector(p,d) for p in pts)
        if len(set(points))!=len(points):raise ValueError('DUPLICATE_SOURCE_POINTS')
    return d,k,a,cumulative,target,points


def _sat(rows, v):
    return all(sum((a*x for a,x in zip(c,v)),Fraction(0))<=b for c,b in rows)


def _composed(target,P):
    return [(tuple(sum((v*P[t][j] for t,v in enumerate(c)),Fraction(0))
                   for j in range(len(P[0]))),b) for c,b in target]


def _weighted(multipliers,rows,d):
    ws=_vector(multipliers,len(rows))
    if any(w<0 for w in ws):raise ValueError('NEGATIVE_MULTIPLIER')
    c=tuple(sum((w*r[0][j] for w,r in zip(ws,rows)),Fraction(0)) for j in range(d))
    b=sum((w*r[1] for w,r in zip(ws,rows)),Fraction(0))
    return c,b


def _finite_audit(a,P,target,pts):
    images=tuple(_mv(P,p) for p in pts)
    target_images={im for im in images if _sat(target,im)}
    qualified=[i for i,p in enumerate(pts) if _sat(a,p) and images[i] in target_images]
    good_images={im for i,im in enumerate(images) if _sat(a,pts[i])}
    fiber_flags={}
    for im,p in zip(images,pts):
        fiber_flags.setdefault(im,set()).add(_sat(a,p))
    return {'image_full':all(im in good_images for im in target_images),
            'source_full':all(_sat(a,p) for i,p in enumerate(pts) if images[i] in target_images),
            'empty':not qualified,
            'saturated':all(len(flags)==1 for flags in fiber_flags.values()),
            'witness_index':qualified[0] if qualified else None,
            'fiber_count':len(fiber_flags),
            'target_address_count':len(target_images),
            'matching_points':len(qualified),
            'fiber_collision':len(fiber_flags)<len(pts)}


def check(source,receipt):
    try:
        d,k,a,P,target,pts=_parse_source(source)
        _keys(receipt,('schema','source_sha256','mode','claim','proof','scope_guards'))
        if receipt['schema']!=RECEIPT_SCHEMA or receipt['mode'] not in CLAIMS or receipt['claim']!=CLAIMS[receipt['mode']]:
            raise ValueError('BAD_RECEIPT_TYPE')
        if (type(receipt['scope_guards']) is not dict
            or set(receipt['scope_guards'])!=set(GUARDS)
            or any(receipt['scope_guards'][key] is not False for key in GUARDS)):
            raise ValueError('FORBIDDEN_PROOF_PROMOTION')
        actual=hashlib.sha256(json.dumps(source,ensure_ascii=False,sort_keys=True,
                      separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()
        if receipt['source_sha256']!=actual:raise ValueError('SOURCE_PROVENANCE_MISMATCH')
        mode=receipt['mode']
        proof=receipt['proof']
        if mode=='FINITE_AUDIT':
            if pts is None:raise ValueError('FINITE_REQUIRED')
            expected=_finite_audit(a,P,target,pts)
            if type(proof) is not dict or set(proof)!=set(expected):
                raise ValueError('FINITE_PROOF_FIELDS')
            bools=('image_full','source_full','empty','saturated','fiber_collision')
            counts=('fiber_count','target_address_count','matching_points')
            if any(type(proof[b]) is not bool for b in bools) or any(type(proof[c]) is not int for c in counts):
                raise ValueError('FINITE_PROOF_FIELD_TYPES')
            if proof['witness_index'] is not None and type(proof['witness_index']) is not int:
                raise ValueError('FINITE_WITNESS_INDEX_TYPE')
            if proof!=expected:raise ValueError('FINITE_MODEL_AUDIT_MISMATCH')
        else:
            if pts is not None:raise ValueError('REAL_DOMAIN_REQUIRED')
            if type(proof) is not dict:raise ValueError('PROOF_SHAPE')
            gp=_composed(target,P)
            if mode=='GLOBAL_DISJOINT':
                _keys(proof,('nonnegative_multipliers',))
                c,b=_weighted(proof['nonnegative_multipliers'],a+gp,d)
                if any(c) or not b<0:raise ValueError('FARKAS_NO_CONTRADICTION')
            elif mode=='GLOBAL_INCLUDED':
                _keys(proof,('row_multipliers',))
                rows=proof['row_multipliers']
                if type(rows) is not list or len(rows)!=len(gp):raise ValueError('IMPLICATION_ROWS')
                for mult,(goal,upper) in zip(rows,gp):
                    c,b=_weighted(mult,a,d)
                    if c!=goal or b>upper:raise ValueError('IMPLICATION_NOT_DERIVED')
            elif mode=='GLOBAL_WITNESS':
                _keys(proof,('source_point',))
                x=_vector(proof['source_point'],d)
                if not _sat(a,x) or not _sat(target,_mv(P,x)):
                    raise ValueError('INVALID_SOURCE_WITNESS')
            else:raise ValueError('UNSUPPORTED_MODE')
        return Decision(True,'ACCEPTED_IN_DECLARED_SCOPE','EXACT_RATIONAL_CHECK_PASS')
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,OverflowError,ZeroDivisionError,AssertionError) as exc:
        return Decision(False,'REJECTED',str(exc))
