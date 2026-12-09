"""AGPM-M1 small independent *rule checker* (not a Lean formal kernel).

It does not trust a producer's rule choice, state labels, pi endpoints, or
witness reports. The source is still Python and its math lemmas need audit.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from functools import lru_cache
from .core import RationalBox
from .m1_formula import (Band, Affine, OuterPi, InnerPi, AllOf, AnyOf, Negate,
                          decode,box_decode,point_decode,exact,validate_expr)

SCHEMA="agpm-m1-cert-v1"

@dataclass(frozen=True)
class Verification:
    accepted: bool
    verdict: str
    detail: str


@lru_cache(maxsize=64)
def _pi_bounds(terms:int)->tuple[F,F]:
    """Independent arithmetic, same mathematical Machin/alternating-series lemma."""
    def atan(q:int):
        acc=F(0)
        for j in range(terms):
            z=F(1,(2*j+1)*(q**(2*j+1)))
            acc=acc+z if j%2==0 else acc-z
        tail=F(1,(2*terms+1)*(q**(2*terms+1)))
        if terms%2==0:
            return acc,acc+tail
        return acc-tail,acc
    x1,y1=atan(5)
    x2,y2=atan(239)
    return 16*x1-4*y2,16*y1-4*x2


def _square_radius(pt,center)->F:
    return sum(((a-b)*(a-b) for a,b in zip(pt,center)),F(0))


def _radial_hull(box,center):
    # Closed hull bounds, not asserting that the extrema lie in half-open cell.
    mi=F(0);ma=F(0)
    for (left,right),c in zip(box.axes,center):
        near=left-c if c<left else (c-right if c>right else F(0))
        far=max(abs(left-c),abs(right-c))
        mi+=near*near
        ma+=far*far
    return mi,ma


def _shell_squares(atom,pi_lo,pi_hi):
    if isinstance(atom,OuterPi):
        n=atom.shell
        return ((n*pi_lo)**2,(n*pi_hi)**2,
                ((n+1)*pi_lo)**2,((n+1)*pi_hi)**2)
    n=atom.shell
    R=atom.radius
    r0lo=R*(1-pi_lo**(-n));r0hi=R*(1-pi_hi**(-n))
    r1lo=R*(1-pi_lo**(-(n+1)));r1hi=R*(1-pi_hi**(-(n+1)))
    return r0lo*r0lo,r0hi*r0hi,r1lo*r1lo,r1hi*r1hi


def _atom_cell(atom,box,terms)->str:
    if isinstance(atom,Band):
        a,b=box.axes[atom.axis]
        if b<=atom.lower or a>=atom.upper: return "EMPTY"
        if a>=atom.lower and b<=atom.upper: return "FULL"
        return "UNKNOWN"
    if isinstance(atom,Affine):
        mn=atom.bias;mx=atom.bias
        for c,(a,b) in zip(atom.coeffs,box.axes):
            mn+=c*(a if c>=0 else b)
            mx+=c*(b if c>=0 else a)
        if atom.relation=="lt":
            if mn>=0: return "EMPTY"
            if mx<0: return "FULL"
        else:
            if mn>0: return "EMPTY"
            if mx<=0: return "FULL"
        return "UNKNOWN"
    if isinstance(atom,(OuterPi,InnerPi)):
        p,q=_pi_bounds(terms)
        lo2,hi2=_radial_hull(box,atom.center)
        a0,b0,a1,b1=_shell_squares(atom,p,q)
        if hi2<a0 or lo2>=b1: return "EMPTY"
        if lo2>=b0 and hi2<a1: return "FULL"
        return "UNKNOWN"
    raise ValueError("unsupported atomic predicate")


def _atom_point(atom,p,terms)->str:
    if isinstance(atom,Band):
        return "IN" if atom.lower<=p[atom.axis]<atom.upper else "OUT"
    if isinstance(atom,Affine):
        v=atom.bias+sum((c*x for c,x in zip(atom.coeffs,p)),F(0))
        return "IN" if (v<0 if atom.relation=="lt" else v<=0) else "OUT"
    if isinstance(atom,(OuterPi,InnerPi)):
        a,b=_pi_bounds(terms)
        lower0,upper0,lower1,upper1=_shell_squares(atom,a,b)
        r2=_square_radius(p,atom.center)
        if r2<lower0 or r2>=upper1: return "OUT"
        if r2>=upper0 and r2<lower1: return "IN"
        return "UNKNOWN"
    raise ValueError("unsupported atomic predicate")


def _truth(expr,pt,terms):
    if isinstance(expr,(Band,Affine,OuterPi,InnerPi)):
        return _atom_point(expr,pt,terms)
    if isinstance(expr,AllOf):
        a=_truth(expr.left,pt,terms);b=_truth(expr.right,pt,terms)
        return "OUT" if (a=="OUT" or b=="OUT") else ("IN" if a==b=="IN" else "UNKNOWN")
    if isinstance(expr,AnyOf):
        a=_truth(expr.left,pt,terms);b=_truth(expr.right,pt,terms)
        return "IN" if (a=="IN" or b=="IN") else ("OUT" if a==b=="OUT" else "UNKNOWN")
    if isinstance(expr,Negate):
        return {"IN":"OUT","OUT":"IN","UNKNOWN":"UNKNOWN"}[_truth(expr.child,pt,terms)]
    raise ValueError("invalid expression")


def _complement(a,b):
    return (isinstance(a,Negate) and a.child==b) or (isinstance(b,Negate) and b.child==a)


def _nonoverlap_bands(a,b):
    return isinstance(a,Band) and isinstance(b,Band) and a.axis==b.axis and max(a.lower,b.lower)>=min(a.upper,b.upper)


def _has(node, *keys):
    return type(node) is dict and set(node)==set(keys)


def _check(expr,box,proof,expected,terms,nodes):
    # No unbounded recursion, no accepting a trace by pattern alone.
    nodes[0]+=1
    if nodes[0]>1500 or type(proof) is not dict: return False
    rule=proof.get("rule")
    if rule=="ATOM" and _has(proof,"rule"):
        return isinstance(expr,(Band,Affine,OuterPi,InnerPi)) and _atom_cell(expr,box,terms)==expected
    if isinstance(expr,AllOf):
        if rule=="CONTRADICTION_IDENTICAL" and _has(proof,"rule"):
            return expected=="EMPTY" and _complement(expr.left,expr.right)
        if rule=="BAND_DISJOINT" and _has(proof,"rule"):
            return expected=="EMPTY" and _nonoverlap_bands(expr.left,expr.right)
        if rule=="AND_EMPTY_LEFT" and _has(proof,"rule","child"):
            return expected=="EMPTY" and _check(expr.left,box,proof["child"],"EMPTY",terms,nodes)
        if rule=="AND_EMPTY_RIGHT" and _has(proof,"rule","child"):
            return expected=="EMPTY" and _check(expr.right,box,proof["child"],"EMPTY",terms,nodes)
        if rule=="AND_FULL" and _has(proof,"rule","left","right"):
            return expected=="FULL" and _check(expr.left,box,proof["left"],"FULL",terms,nodes) and _check(expr.right,box,proof["right"],"FULL",terms,nodes)
    if isinstance(expr,AnyOf):
        if rule=="TAUTOLOGY_COMPLEMENT" and _has(proof,"rule"):
            return expected=="FULL" and _complement(expr.left,expr.right)
        if rule=="OR_FULL_LEFT" and _has(proof,"rule","child"):
            return expected=="FULL" and _check(expr.left,box,proof["child"],"FULL",terms,nodes)
        if rule=="OR_FULL_RIGHT" and _has(proof,"rule","child"):
            return expected=="FULL" and _check(expr.right,box,proof["child"],"FULL",terms,nodes)
        if rule=="OR_EMPTY" and _has(proof,"rule","left","right"):
            return expected=="EMPTY" and _check(expr.left,box,proof["left"],"EMPTY",terms,nodes) and _check(expr.right,box,proof["right"],"EMPTY",terms,nodes)
    if isinstance(expr,Negate):
        if rule=="NOT_EMPTY" and _has(proof,"rule","child"):
            return expected=="EMPTY" and _check(expr.child,box,proof["child"],"FULL",terms,nodes)
        if rule=="NOT_FULL" and _has(proof,"rule","child"):
            return expected=="FULL" and _check(expr.child,box,proof["child"],"EMPTY",terms,nodes)
    if rule in ("SPLIT_EMPTY","SPLIT_FULL") and _has(proof,"rule","axis","cut","left","right"):
        if rule!="SPLIT_"+expected: return False
        axis=proof["axis"]
        if type(axis) is not int or not 0<=axis<len(box.axes): return False
        cut=exact(proof["cut"])
        a,b=box.axes[axis]
        if not a<cut<b: return False
        left=list(box.axes);right=list(box.axes)
        left[axis]=(a,cut);right[axis]=(cut,b)
        return (_check(expr,RationalBox(tuple(left)),proof["left"],expected,terms,nodes)
                and _check(expr,RationalBox(tuple(right)),proof["right"],expected,terms,nodes))
    return False


def verify_certificate(cert:dict)->Verification:
    try:
        if not _has(cert,"schema","scope","formula","box","pi_terms","claim","proof","witness"):
            return Verification(False,"REJECTED","certificate schema fields differ")
        if cert["schema"]!=SCHEMA or cert["scope"]!="IDENTITY_RATIONAL_WITNESS_OVER_REAL_BOX":
            return Verification(False,"REJECTED","unsupported source encoding/scope")
        box=box_decode(cert["box"])
        f=decode(cert["formula"])
        validate_expr(f,len(box.axes))
        terms=cert["pi_terms"]
        if type(terms) is not int or not 1<=terms<=64:
            return Verification(False,"REJECTED","bad pi proof terms")
        claim=cert["claim"]
        if claim in ("EMPTY_PROVED","FULL_PROVED"):
            if cert["witness"] is not None: raise ValueError("extraneous witness")
            expected="EMPTY" if claim=="EMPTY_PROVED" else "FULL"
            if _check(f,box,cert["proof"],expected,terms,[0]):
                return Verification(True,"ACCEPTED_"+claim,"proof tree was independently rechecked")
            return Verification(False,"REJECTED","proof tree fails mathematical rule")
        if claim=="WITNESS_PROVED":
            if cert["proof"] is not None: raise ValueError("witness cannot carry box proof")
            point=point_decode(cert["witness"])
            if box.contains(point) and _truth(f,point,terms)=="IN":
                return Verification(True,"ACCEPTED_WITNESS_PROVED","source rational witness independently checked")
            return Verification(False,"REJECTED","invalid witness or undecided irrational comparison")
        if claim=="UNKNOWN":
            if cert["proof"] is not None or cert["witness"] is not None:
                return Verification(False,"REJECTED","UNKNOWN cannot claim a proof")
            return Verification(True,"UNRESOLVED_ONLY","no mathematical claim certified")
        return Verification(False,"REJECTED","unsupported claim type")
    except (ValueError, TypeError, KeyError, IndexError, OverflowError, RecursionError, ZeroDivisionError) as e:
        return Verification(False,"REJECTED","malformed certificate: "+str(e)[:180])
