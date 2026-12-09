"""Generate auditable *candidates*; independent_checker checks them afterward."""
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parents[2]
DELTA=ROOT/'M14_DELTA_ONLY'
sys.path.insert(0,str(DELTA/'src'))
from agpm_m14 import arith as A
from agpm_m14 import producer
from agpm_m14.independent_checker import check
from fractions import Fraction as Q


def polynomial(n,*spec):
    return A.dump(dict(spec))

def square(weight,p):
    return {'weight':str(Q(weight)),'poly':A.dump(p)}

def term(subset,*squares):
    return {'subset':list(subset),'squares':list(squares)}

def source(sid,n,constraints,images,targets):
    return {'schema':'agpm-m14-semi-source-v1','source_id':sid,
            'theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS',
            'dimension':n,'source_constraints':[A.dump(g) for g in constraints],
            'projection':[A.dump(f) for f in images],
            'target_constraints':[A.dump(f) for f in targets]}


def examples():
    out=[]
    def add(name,s,m,proof):
        cert=producer.make(s,m,proof)
        decision=check(s,cert)
        if not decision.accepted:raise AssertionError((name,decision.reason))
        out.append((name,{'source':s,'receipt':cert}))
    c=lambda v,n:A.const(v,n)
    X=A.var(0,1);X2=A.mul(X,X)
    x=A.var(0,2);y=A.var(1,2)
    x2=A.mul(x,x);y2=A.mul(y,y)
    radius=A.add(x2,y2)
    one=c(1,2)
    onez=c(1,1);z=A.var(0,1)
    # 1: global nonnegativity without any source constraints, nonlinear map.
    add('global_sos_squares',source('GLOBAL_SOS_SQUARES',2,[],[radius],[z]),
        'GLOBAL_INCLUDED',{'derivations':[[term([],square(1,x),square(1,y))]]})
    # 2: true inclusion for curved disk, quadratic projection.
    disk=A.add(one,A.scale(radius,Q(-1)))
    add('nonlinear_disk_inclusion',source('DISK_TO_INTERVAL',2,[disk],[radius],[A.add(onez,A.scale(z,Q(-1)))]),
        'GLOBAL_INCLUDED',{'derivations':[[term([0],square(1,one))]]})
    # 3: preordering (not merely quadratic module) handles x(1-x) on [0,1].
    interval=[X,A.add(c(1,1),A.scale(X,Q(-1)))]
    zz=A.add(z,A.scale(A.mul(z,z),Q(-1)))
    add('interval_preordering_product',source('INTERVAL_PRODUCT',1,interval,[X],[zz]),
        'GLOBAL_INCLUDED',{'derivations':[[term([0,1],square(1,c(1,1)))]]})
    # 4: unbounded domain x>=0 and odd cubic nonnegativity.
    add('unbounded_cubic',source('UNBOUNDED_CUBIC',1,[X],[X],[A.mul(z,A.mul(z,z))]),
        'GLOBAL_INCLUDED',{'derivations':[[term([0],square(1,X))]]})
    # 5: two incompatible quadratic constraints, -1 = (-x^2)+(x^2-1).
    sx=A.scale(X2,Q(-1))
    go=A.add(A.mul(z,z),c(-1,1))
    add('quadratic_disjoint',source('QUADRATIC_DISJOINT',1,[sx],[X],[go]),
        'GLOBAL_DISJOINT',{'terms':[term([0],square(1,c(1,1))),term([1],square(1,c(1,1)))]})
    # 6: annulus exterior r^2>=4 and inner disk r^2<=1 cannot intersect.
    external=A.add(radius,c(-4,2))
    target=A.add(onez,A.scale(z,Q(-1)))
    add('annulus_disk_disjoint',source('ANNULUS_DISJOINT',2,[external],[radius],[target]),
        'GLOBAL_DISJOINT',{'terms':[term([0],square(Q(1,3),one)),term([1],square(Q(1,3),one))]})
    # 7: a rational boundary witness on disk mapped by x^2.
    bounded=A.add(c(1,1),A.scale(X2,Q(-1)))
    tgt=A.add(z,c(Q(-1,4),1))
    s=source('NONLINEAR_POINT',1,[bounded],[X2],[tgt])
    add('nonlinear_witness',s,'SOURCE_WITNESS',{'source_point':['1/2']})
    # 8: explicit source counterexample, same source and projection.
    add('inclusion_counterexample',s,'INCLUSION_COUNTEREXAMPLE',{'source_point':['0']})
    # 9: a quartic SOS identity on all R^2.
    quartic=A.mul(radius,radius)
    add('global_quartic_sos',source('QUARTIC_GLOBAL',2,[],[radius],[A.mul(z,z)]),
        'GLOBAL_INCLUDED',{'derivations':[[term([],square(1,radius))]]})
    # 10: inconsistent source (hence disjoint) with a nonlinear target.
    add('source_already_inconsistent',source('EMPTY_SOURCE',1,[c(-1,1)],[X2],[z]),
        'GLOBAL_DISJOINT',{'terms':[term([0],square(1,c(1,1)))]})
    # 11: rational weighted SOS multiplier, not restricted to unit coefficient.
    h=A.scale(X2,Q(3,2))
    add('weighted_global_sos',source('WEIGHTED_SOS',1,[],[X],[A.scale(A.mul(z,z),Q(3,2))]),
        'GLOBAL_INCLUDED',{'derivations':[[term([],square(Q(3,2),X))]]})
    # 12: identity output nonnegative for all feasible points, including x=0.
    add('identity_nonnegative_halfline',source('HALFLINE_NONNEGATIVE',1,[X],[X],[z]),
        'GLOBAL_INCLUDED',{'derivations':[[term([0],square(1,c(1,1)))]]})
    return out


def main():
    fixtures=DELTA/'fixtures';fixtures.mkdir(parents=True,exist_ok=True)
    values=examples()
    for name,item in values:(fixtures/(name+'.json')).write_bytes(producer.canonical(item))
    receipt={'schema':'agpm-m14-fixture-index-v1','cases':[],'rh_proved':False,'complete_solve':False}
    import hashlib
    for name,item in values:
        receipt['cases'].append({'name':name,'mode':item['receipt']['mode'],
                                 'file':'fixtures/'+name+'.json',
                                 'source_sha256':item['receipt']['source_sha256'],
                                 'file_sha256':hashlib.sha256((fixtures/(name+'.json')).read_bytes()).hexdigest()})
    (DELTA/'evidence'/'M14_REFERENCE_RECEIPTS.json').write_bytes(producer.canonical(receipt))
    print('M14_FIXTURES: GENERATED | certificates='+str(len(values)))
if __name__=='__main__':main()
