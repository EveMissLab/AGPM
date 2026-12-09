"""Fail-closed independent M23 checker; does NOT import M23 producer.

Recomputes sign strata and cross-products directly from source, then checks
all local Bernstein certificates and complete closed-box coverage.
Shared exact sparse arithmetic/Bernstein lemma in poly.py is declared trust base.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from . import poly as p

SOURCE_SCHEMA='agpm-m23-glued-geometric-certificate-v1'
METHOD='PARAMETRIC_SIGN_STRATIFIED_FM_TENSOR_BERNSTEIN_V1'
GUARDS={'general_cad':False,'complete_multivariate_qe':False,'unbounded_base_proved':False,
        'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
        'numeric_sampling_as_proof':False,'m22_checker_replayed_by_this_package':False}
MODES={
 'PROJECT':('POINTWISE_EQUIVALENCE_ONLY',None),
 'GLOBAL_INCLUDED':('GLOBAL_INCLUDED',True),
 'GLOBAL_DISJOINT':('GLOBAL_DISJOINT',False),
 'UNIFORM_WITNESS':('GLOBAL_INCLUDED_BY_WITNESS',True),
 'SOURCE_WITNESS':('SOURCE_EXISTENCE_WITNESS',True),
}

@dataclass(frozen=True)
class Verdict:
    accepted:bool
    detail:str


def typed(a,b):return p.encoded(a)==p.encoded(b)


def _rebuilt(source):
    n,axes,grid,(zl,zu),base,fiber=p.parse(source)
    clauses=[]
    # Rebuild using constraint reduction and positive-denominator cross-products.
    for dirs in product(('-', '0', '+'), repeat=len(fiber)):
        tests=[]
        for poly,relation in base:tests.append(p.signed_test(poly,'<' if relation=='lt' else '<='))
        lower=[(p.const(n,zl),p.const(n,1),False)]
        upper=[(p.const(n,zu),p.const(n,1),True)]
        for k,(a,b,rel) in enumerate(fiber):
            direction=dirs[k]
            if direction=='0':
                tests.extend((p.signed_test(a,'=='),p.signed_test(b,'<' if rel=='lt' else '<=')))
            elif direction=='-':
                tests.append(p.signed_test(a,'<'))
                lower.append((b,p.scale(a,-1),rel=='lt'))
            else:
                tests.append(p.signed_test(a,'>'))
                upper.append((p.scale(b,-1),a,rel=='lt'))
        for ln,ld,ls in lower:
            for un,ud,us in upper:
                tests.append(p.signed_test(p.add(p.mul(ln,ud),p.scale(p.mul(un,ld),-1)),
                                           '<' if ls or us else '<='))
        clauses.append({'signs':''.join(dirs),'tests':tests})
    return clauses


def _check_claim(atom,t,desired):
    p.exact(atom,('poly','rel'))
    f=p.parsepoly(atom['poly'],len(t),False)
    bounds=p.bernstein(f,t)
    if not p.proves(bounds[0],bounds[1],atom['rel'],desired):raise ValueError('BERNSTEIN_PROOF_NOT_STRONG_ENOUGH')


def _tiles_check(rows,grids):
    ts=list(p.tiles(grids))
    if type(rows) is not list or len(rows)!=len(ts):raise ValueError('TILES_INCOMPLETE_OR_EXTRA')
    for row,t in zip(rows,ts):
        if type(row) is not dict or 'tile' not in row or not typed(row['tile'],p.tile_enc(t)):
            raise ValueError('FALSE_TILE_OR_COVERAGE_GAP')
    return ts


def audit(rec):
    p.exact(rec,('schema','source','source_sha256','method','mode','proof','result','scope_guards'))
    if rec['schema']!=SOURCE_SCHEMA or rec['method']!=METHOD or not typed(rec['scope_guards'],GUARDS):
        raise ValueError('SCHEMA_METHOD_OR_SCOPE_PROMOTION')
    mode=rec['mode']
    if type(mode) is not str or mode not in MODES:raise ValueError('UNSUPPORTED_CERTIFICATE_MODE')
    if rec['source_sha256']!=p.sha(rec['source']):raise ValueError('SOURCE_FINGERPRINT_MISMATCH')
    n,axes,grids,(zl,zu),bases,zrows=p.parse(rec['source'])
    proof=rec['proof'];p.exact(proof,('branches','patches','uniform_z','source_point'))
    branches=_rebuilt(rec['source'])
    if not typed(proof['branches'],branches):raise ValueError('PROJECTION_DNF_CHANGED')
    res=rec['result'];p.exact(res,('kind','truth'))
    if not typed(res,{'kind':MODES[mode][0],'truth':MODES[mode][1]}):
        raise ValueError('CLAIM_OR_BOOLEAN_TYPE_CHANGED')
    patches=proof['patches']
    if mode=='PROJECT':
        if patches or proof['uniform_z'] is not None or proof['source_point'] is not None:raise ValueError('PROJECT_HAS_UNTRUSTED_GLOBAL_CLAIM')
        return 0,len(branches),None
    if mode in ('GLOBAL_INCLUDED','GLOBAL_DISJOINT'):
        if proof['uniform_z'] is not None or proof['source_point'] is not None:raise ValueError('EXTRA_UNTRUSTED_WITNESS')
        tiles=_tiles_check(patches,grids)
        for row,t in zip(patches,tiles):
            if mode=='GLOBAL_INCLUDED':
                p.exact(row,('tile','branch'))
                i=row['branch']
                if type(i) is not int or not 0<=i<len(branches):raise ValueError('FALSE_BRANCH_ID')
                for atom in branches[i]['tests']:_check_claim(atom,t,True)
            else:
                p.exact(row,('tile','refutations'))
                a=row['refutations']
                if type(a) is not list or len(a)!=len(branches):raise ValueError('UNCLOSED_DNF_BRANCHES')
                for idx,entry in enumerate(a):
                    if type(entry) is not list or len(entry)!=2 or type(entry[0]) is not int or entry[0]!=idx or type(entry[1]) is not int or not 0<=entry[1]<len(branches[idx]['tests']):
                        raise ValueError('REFUTATION_INDEX_OR_COVERAGE')
                    _check_claim(branches[idx]['tests'][entry[1]],t,False)
        return len(tiles),len(branches),res['truth']
    if mode=='UNIFORM_WITNESS':
        if proof['source_point'] is not None:raise ValueError('SOURCE_WITNESS_IN_UNIFORM')
        z=p.q(proof['uniform_z'])
        if not zl<=z<zu:raise ValueError('UNIFORM_Z_OUTSIDE_DOMAIN')
        tiles=_tiles_check(patches,grids)
        for row,t in zip(patches,tiles):
            p.exact(row,('tile',))
            for f,op in bases:_check_claim(p.signed_test(f,'<' if op=='lt' else '<='),t,True)
            for a,b,op in zrows:
                f=p.add(p.scale(a,z),b)
                _check_claim(p.signed_test(f,'<' if op=='lt' else '<='),t,True)
        return len(tiles),len(branches),True
    if patches or proof['uniform_z'] is not None:raise ValueError('SOURCE_POINT_HAS_EXTRA_PATCHES')
    coords=proof['source_point']
    if type(coords) is not list or len(coords)!=n+1:raise ValueError('BAD_SOURCE_POINT_DIMENSION')
    vals=[p.q(v) for v in coords]
    if any(not left<=v<=right for v,(left,right) in zip(vals,axes)) or not zl<=vals[-1]<zu:
        raise ValueError('SOURCE_POINT_NOT_IN_DOMAIN')
    for f,op in bases:
        if not p.relation(p.evalpoly(f,vals[:n]),op):raise ValueError('SOURCE_POINT_BASE_FALSE')
    for a,b,op in zrows:
        if not p.relation(p.evalpoly(a,vals[:n])*vals[-1]+p.evalpoly(b,vals[:n]),op):
            raise ValueError('SOURCE_POINT_FIBER_FALSE')
    return 0,len(branches),True


def verify(rec):
    try:
        n,b,v=audit(rec)
        return Verdict(True,f'ACCEPTED | patches={n} sign_strata={b} truth={v}')
    except (TypeError,ValueError,KeyError,ArithmeticError,OverflowError,ZeroDivisionError,IndexError,AssertionError,RecursionError,AttributeError) as err:
        return Verdict(False,'REJECTED | '+str(err))
