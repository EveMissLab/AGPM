"""AGPM-M1: deliberately incomplete, sound-by-rule bounded proof producer.

Certificates are untrusted until separately accepted by m1_checker.
"""
from __future__ import annotations
from fractions import Fraction as F
from typing import Sequence
from .core import (RationalBox, certified_pi, outer_box_shell,
                   outer_point_shell, inner_point_shell, _closure_squared_radial_bounds,
                   _inner_radius_bounds)
from .m1_formula import (Band, Affine, OuterPi, InnerPi, AllOf, AnyOf, Negate,
                          Expr, encode, box_encode, validate_expr)

SCHEMA = "agpm-m1-cert-v1"


def split_box(box: RationalBox, axis: int, cut: F) -> tuple[RationalBox, RationalBox]:
    if type(axis) is not int or not 0 <= axis < len(box.axes) or not isinstance(cut, F):
        raise ValueError("invalid split axis/cut")
    lo, hi = box.axes[axis]
    if not lo < cut < hi:
        raise ValueError("split must be strictly inside half-open box")
    left = list(box.axes)
    right = list(box.axes)
    left[axis] = (lo, cut)
    right[axis] = (cut, hi)
    return RationalBox(tuple(left)), RationalBox(tuple(right))


def _affine_range(expr: Affine, box: RationalBox) -> tuple[F, F]:
    low, high = expr.bias, expr.bias
    for coefficient, (lo, hi) in zip(expr.coeffs, box.axes):
        low += coefficient * (lo if coefficient >= 0 else hi)
        high += coefficient * (hi if coefficient >= 0 else lo)
    return low, high


def _inner_box_classify(expr: InnerPi, box: RationalBox, terms: int) -> str:
    p = certified_pi(terms)
    lower_sq, upper_sq = _closure_squared_radial_bounds(box, expr.center)
    r0lo, r0hi = _inner_radius_bounds(expr.shell, expr.radius, p)
    r1lo, r1hi = _inner_radius_bounds(expr.shell + 1, expr.radius, p)
    if upper_sq < r0lo**2 or lower_sq >= r1hi**2:
        return "EMPTY"
    if lower_sq >= r0hi**2 and upper_sq < r1lo**2:
        return "FULL"
    return "UNKNOWN"


def atom_cell(expr: Expr, box: RationalBox, pi_terms: int) -> str:
    if isinstance(expr, Band):
        lo, hi = box.axes[expr.axis]
        if hi <= expr.lower or lo >= expr.upper:
            return "EMPTY"
        if lo >= expr.lower and hi <= expr.upper:
            return "FULL"
        return "UNKNOWN"
    if isinstance(expr, Affine):
        lo, hi = _affine_range(expr, box)
        if expr.relation == "lt":
            if lo >= 0: return "EMPTY"
            if hi < 0: return "FULL"
        else:
            if lo > 0: return "EMPTY"
            if hi <= 0: return "FULL"
        return "UNKNOWN"
    if isinstance(expr, OuterPi):
        c = outer_box_shell(box, expr.center, expr.shell, certified_pi(pi_terms))
        return {"EMPTY_PROVED": "EMPTY", "FULL_PROVED": "FULL"}.get(c.status, "UNKNOWN")
    if isinstance(expr, InnerPi):
        return _inner_box_classify(expr, box, pi_terms)
    raise ValueError("not an atomic predicate")


def point_truth(expr: Expr, point: Sequence[F], pi_terms: int) -> str:
    """IN / OUT / UNKNOWN, with UNKNOWN for unseparated irrational boundaries."""
    if isinstance(expr, Band):
        return "IN" if expr.lower <= point[expr.axis] < expr.upper else "OUT"
    if isinstance(expr, Affine):
        val = expr.bias + sum((a*x for a,x in zip(expr.coeffs,point)),F(0))
        return "IN" if (val < 0 if expr.relation == "lt" else val <= 0) else "OUT"
    if isinstance(expr, OuterPi):
        state=outer_point_shell(point,expr.center,expr.shell,certified_pi(pi_terms)).status
        return {"WITNESS_PROVED":"IN","EMPTY_PROVED":"OUT"}.get(state,"UNKNOWN")
    if isinstance(expr, InnerPi):
        state=inner_point_shell(point,expr.center,expr.radius,expr.shell,certified_pi(pi_terms)).status
        return {"WITNESS_PROVED":"IN","EMPTY_PROVED":"OUT"}.get(state,"UNKNOWN")
    if isinstance(expr, AllOf):
        a,b=point_truth(expr.left,point,pi_terms),point_truth(expr.right,point,pi_terms)
        return "OUT" if "OUT" in (a,b) else ("IN" if a==b=="IN" else "UNKNOWN")
    if isinstance(expr, AnyOf):
        a,b=point_truth(expr.left,point,pi_terms),point_truth(expr.right,point,pi_terms)
        return "IN" if "IN" in (a,b) else ("OUT" if a==b=="OUT" else "UNKNOWN")
    if isinstance(expr, Negate):
        return {"IN":"OUT","OUT":"IN","UNKNOWN":"UNKNOWN"}[point_truth(expr.child,point,pi_terms)]
    raise ValueError("unsupported predicate")


def _complement_pair(a: Expr,b: Expr) -> bool:
    return (isinstance(a,Negate) and a.child==b) or (isinstance(b,Negate) and b.child==a)


def _band_disjoint(a: Expr,b: Expr) -> bool:
    return (isinstance(a,Band) and isinstance(b,Band) and a.axis == b.axis and
            max(a.lower,b.lower) >= min(a.upper,b.upper))


def _derive(expr: Expr,box: RationalBox,pi_terms: int,depth: int,axis: int) -> tuple[str,dict] | None:
    if isinstance(expr,(Band,Affine,OuterPi,InnerPi)):
        state=atom_cell(expr,box,pi_terms)
        return (state,{"rule":"ATOM"}) if state != "UNKNOWN" else None
    if isinstance(expr,AllOf):
        if _complement_pair(expr.left,expr.right):
            return ("EMPTY",{"rule":"CONTRADICTION_IDENTICAL"})
        if _band_disjoint(expr.left,expr.right):
            return ("EMPTY",{"rule":"BAND_DISJOINT"})
        l=_derive(expr.left,box,pi_terms,0,axis)
        if l and l[0]=="EMPTY":
            return ("EMPTY",{"rule":"AND_EMPTY_LEFT","child":l[1]})
        r=_derive(expr.right,box,pi_terms,0,axis)
        if r and r[0]=="EMPTY":
            return ("EMPTY",{"rule":"AND_EMPTY_RIGHT","child":r[1]})
        if l and r and l[0]==r[0]=="FULL":
            return ("FULL",{"rule":"AND_FULL","left":l[1],"right":r[1]})
    if isinstance(expr,AnyOf):
        if _complement_pair(expr.left,expr.right):
            return ("FULL",{"rule":"TAUTOLOGY_COMPLEMENT"})
        l=_derive(expr.left,box,pi_terms,0,axis)
        if l and l[0]=="FULL":
            return ("FULL",{"rule":"OR_FULL_LEFT","child":l[1]})
        r=_derive(expr.right,box,pi_terms,0,axis)
        if r and r[0]=="FULL":
            return ("FULL",{"rule":"OR_FULL_RIGHT","child":r[1]})
        if l and r and l[0]==r[0]=="EMPTY":
            return ("EMPTY",{"rule":"OR_EMPTY","left":l[1],"right":r[1]})
    if isinstance(expr,Negate):
        ch=_derive(expr.child,box,pi_terms,0,axis)
        if ch and ch[0]=="EMPTY":
            return ("FULL",{"rule":"NOT_FULL","child":ch[1]})
        if ch and ch[0]=="FULL":
            return ("EMPTY",{"rule":"NOT_EMPTY","child":ch[1]})
    if depth<=0:
        return None
    cut = sum(box.axes[axis],F(0))/2
    left,right=split_box(box,axis,cut)
    lc=_derive(expr,left,pi_terms,depth-1,(axis+1)%len(box.axes))
    rc=_derive(expr,right,pi_terms,depth-1,(axis+1)%len(box.axes))
    if lc and rc and lc[0]==rc[0]:
        state=lc[0]
        return state,{"rule":"SPLIT_"+state,"axis":axis,"cut":str(cut),
                     "left":lc[1],"right":rc[1]}
    return None


def make_certificate(expr: Expr,box: RationalBox,*,pi_terms:int=12,
                     split_depth:int=0,split_axis:int=0,
                     witness:tuple[F,...]|None=None) -> dict:
    if type(pi_terms) is not int or not 1 <= pi_terms <= 64:
        raise ValueError("pi_terms must be in [1,64]")
    if type(split_depth) is not int or not 0 <= split_depth <= 8:
        raise ValueError("split_depth must be in [0,8]")
    if type(split_axis) is not int or not 0 <= split_axis < len(box.axes):
        raise ValueError("split axis outside dimension")
    validate_expr(expr,len(box.axes))
    base={"schema":SCHEMA,"scope":"IDENTITY_RATIONAL_WITNESS_OVER_REAL_BOX",
          "formula":encode(expr),"box":box_encode(box),"pi_terms":pi_terms,
          "claim":"UNKNOWN","proof":None,"witness":None}
    if witness is not None:
        if (len(witness)==len(box.axes) and all(isinstance(x,F) for x in witness)
                and box.contains(witness) and point_truth(expr,witness,pi_terms)=="IN"):
            base["claim"]="WITNESS_PROVED"
            base["witness"]=[str(x) for x in witness]
            return base
    result=_derive(expr,box,pi_terms,split_depth,split_axis)
    if result is not None:
        state,trace=result
        base["claim"]="EMPTY_PROVED" if state=="EMPTY" else "FULL_PROVED"
        base["proof"]=trace
    return base
