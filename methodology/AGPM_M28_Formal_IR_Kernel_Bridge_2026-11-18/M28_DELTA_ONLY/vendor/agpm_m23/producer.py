"""Untrusted M23 generator: parametric strict-FM, closed-tile gluing.

A producer failure / UNKNOWN is not a counterexample or proof of falsity.
"""
from __future__ import annotations
from fractions import Fraction as F
from itertools import product
from . import poly as p

SCHEMA='agpm-m23-glued-geometric-certificate-v1'
METHOD='PARAMETRIC_SIGN_STRATIFIED_FM_TENSOR_BERNSTEIN_V1'
GUARDS={'general_cad':False,'complete_multivariate_qe':False,'unbounded_base_proved':False,
        'rh_proved':False,'grh_proved':False,'bsd_proved':False,'lean_coq_checked':False,
        'numeric_sampling_as_proof':False,'m22_checker_replayed_by_this_package':False}

class Unknown(Exception):pass


def projected(source):
    n,axes,grids,(zl,zu),bases,zrows=p.parse(source)
    result=[]
    for pattern in product(('-', '0', '+'),repeat=len(zrows)):
        conditions=[p.signed_test(a,'<' if op=='lt' else '<=') for a,op in bases]
        lower=[(p.const(n,zl),p.const(n,1),False)]
        upper=[(p.const(n,zu),p.const(n,1),True)]
        for direction,(a,b,op) in zip(pattern,zrows):
            if direction=='+':
                conditions.append(p.signed_test(a,'>'))
                upper.append((p.scale(b,-1),a,op=='lt'))
            elif direction=='-':
                conditions.append(p.signed_test(a,'<'))
                lower.append((b,p.scale(a,-1),op=='lt'))
            else:
                conditions.append(p.signed_test(a,'=='))
                conditions.append(p.signed_test(b,'<' if op=='lt' else '<='))
        for nlo,dlo,strictlo in lower:
            for nhi,dhi,stricthi in upper:
                q=p.sub(p.mul(nlo,dhi),p.mul(nhi,dlo))
                conditions.append(p.signed_test(q,'<' if (strictlo or stricthi) else '<='))
        result.append({'signs':''.join(pattern),'tests':conditions})
    return result


def _patch(t,branches,desired):
    if desired:
        for i,branch in enumerate(branches):
            ok=True
            for atom in branch['tests']:
                x=p.bernstein(p.parsepoly(atom['poly'],len(t),False),t)
                if not p.proves(*x,atom['rel'],True):ok=False;break
            if ok:return {'tile':p.tile_enc(t),'branch':i}
        raise Unknown('NO_COMPLETE_BERNSTEIN_TRUE_BRANCH_ON_TILE')
    ref=[]
    for i,branch in enumerate(branches):
        found=None
        for j,atom in enumerate(branch['tests']):
            x=p.bernstein(p.parsepoly(atom['poly'],len(t),False),t)
            if p.proves(*x,atom['rel'],False):found=j;break
        if found is None:raise Unknown('NOT_ALL_SIGN_BRANCHES_REFUTABLE_ON_TILE')
        ref.append([i,found])
    return {'tile':p.tile_enc(t),'refutations':ref}


def _witness_patch(t,z,bases,zrows):
    for a,op in bases:
        if not p.proves(*p.bernstein(a,t),'<' if op=='lt' else '<=',True):
            raise Unknown('BASE_ATOM_UNPROVED_ON_TILE')
    for a,b,op in zrows:
        f=p.add(p.scale(a,z),b)
        if not p.proves(*p.bernstein(f,t),'<' if op=='lt' else '<=',True):
            raise Unknown('UNIFORM_FIBER_ATOM_UNPROVED_ON_TILE')
    return {'tile':p.tile_enc(t)}


def make(source,mode='PROJECT',witness=None):
    n,axes,grids,(zl,zu),bases,zrows=p.parse(source)
    if mode not in ('PROJECT','GLOBAL_INCLUDED','GLOBAL_DISJOINT','UNIFORM_WITNESS','SOURCE_WITNESS'):
        raise ValueError('UNKNOWN_M23_MODE')
    branches=projected(source)
    proof={'branches':branches,'patches':[],'uniform_z':None,'source_point':None}
    if mode in ('GLOBAL_INCLUDED','GLOBAL_DISJOINT'):
        for t in p.tiles(grids):proof['patches'].append(_patch(t,branches,mode=='GLOBAL_INCLUDED'))
    if mode=='UNIFORM_WITNESS':
        z=p.q(witness)
        if not zl<=z<zu:raise Unknown('Z_OUTSIDE_HALF_OPEN_INTERVAL')
        proof['uniform_z']=str(z)
        for t in p.tiles(grids):proof['patches'].append(_witness_patch(t,z,bases,zrows))
    if mode=='SOURCE_WITNESS':
        if type(witness) is not list or len(witness)!=n+1:raise ValueError('SOURCE_WITNESS_DIMENSION')
        coords=[p.q(q) for q in witness]
        if any(not l<=x<=u for x,(l,u) in zip(coords,axes)) or not zl<=coords[-1]<zu:
            raise Unknown('SOURCE_POINT_OUTSIDE_DOMAIN')
        if not all(p.relation(p.evalpoly(f,coords[:n]),op) for f,op in bases):raise Unknown('SOURCE_POINT_BASE_FAIL')
        if not all(p.relation(p.evalpoly(a,coords[:n])*coords[-1]+p.evalpoly(b,coords[:n]),op)
                   for a,b,op in zrows):raise Unknown('SOURCE_POINT_FIBER_FAIL')
        proof['source_point']=[str(z) for z in coords]
    kind={'PROJECT':'POINTWISE_EQUIVALENCE_ONLY','GLOBAL_INCLUDED':'GLOBAL_INCLUDED',
          'GLOBAL_DISJOINT':'GLOBAL_DISJOINT','UNIFORM_WITNESS':'GLOBAL_INCLUDED_BY_WITNESS',
          'SOURCE_WITNESS':'SOURCE_EXISTENCE_WITNESS'}[mode]
    truth=None if mode=='PROJECT' else False if mode=='GLOBAL_DISJOINT' else True
    return {'schema':SCHEMA,'source':source,'source_sha256':p.sha(source),'method':METHOD,
            'mode':mode,'proof':proof,'result':{'kind':kind,'truth':truth},'scope_guards':dict(GUARDS)}


def status(source,mode='PROJECT',witness=None):
    try:p.parse(source)
    except (ValueError,KeyError,TypeError,ArithmeticError,OverflowError) as e:
        return {'status':'REJECTED_SOURCE','reason':str(e)}
    try:return {'status':'CERTIFIED','receipt':make(source,mode,witness)}
    except (Unknown,ValueError,ArithmeticError,OverflowError,RecursionError,ZeroDivisionError) as e:
        return {'status':'UNKNOWN','reason':str(e)}
