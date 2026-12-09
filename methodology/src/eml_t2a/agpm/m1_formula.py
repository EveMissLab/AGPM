"""AGPM-M1 grammar and strict portable exact-rational codec.

V = R^d with the identity geometric encoding. No non-injective source lifting.
Only pure set predicates are accepted. No floats or arbitrary Python expressions.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import re
from typing import Union

_FRAC_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:/[1-9][0-9]*)?\Z")


def exact(value: str) -> F:
    if not isinstance(value, str) or _FRAC_RE.fullmatch(value) is None:
        raise ValueError(f"non-canonical exact rational: {value!r}")
    result = F(value)
    if str(result) != value:
        raise ValueError(f"fraction is not canonical: {value!r}")
    return result


def _fraction_type(value: F) -> None:
    if not isinstance(value, F):
        raise TypeError("all numeric inputs must be Fraction (no floats)")


@dataclass(frozen=True)
class Band:
    axis: int
    lower: F
    upper: F
    def __post_init__(self):
        if type(self.axis) is not int or self.axis < 0:
            raise ValueError("invalid coordinate axis")
        _fraction_type(self.lower); _fraction_type(self.upper)
        if self.lower >= self.upper:
            raise ValueError("invalid band")


@dataclass(frozen=True)
class Affine:
    coeffs: tuple[F, ...]
    bias: F
    relation: str  # lt or le: sum(coeff_i*x_i) + bias < 0 / <= 0
    def __post_init__(self):
        if not self.coeffs or any(not isinstance(x, F) for x in self.coeffs):
            raise ValueError("nonempty exact-rational coefficients required")
        _fraction_type(self.bias)
        if self.relation not in ("lt", "le"):
            raise ValueError("relation must be lt or le")


@dataclass(frozen=True)
class OuterPi:
    center: tuple[F, F]
    shell: int
    def __post_init__(self):
        if len(self.center) != 2 or any(not isinstance(x, F) for x in self.center):
            raise ValueError("2D exact center required")
        if type(self.shell) is not int or self.shell < 0:
            raise ValueError("nonnegative shell required")


@dataclass(frozen=True)
class InnerPi:
    center: tuple[F, F]
    radius: F
    shell: int
    def __post_init__(self):
        if len(self.center) != 2 or any(not isinstance(x, F) for x in self.center):
            raise ValueError("2D exact center required")
        _fraction_type(self.radius)
        if self.radius <= 0 or type(self.shell) is not int or self.shell < 0:
            raise ValueError("positive radius and nonnegative shell required")


@dataclass(frozen=True)
class AllOf:
    left: Expr
    right: Expr


@dataclass(frozen=True)
class AnyOf:
    left: Expr
    right: Expr


@dataclass(frozen=True)
class Negate:
    child: Expr


Expr = Union[Band, Affine, OuterPi, InnerPi, AllOf, AnyOf, Negate]
_ATOMS = (Band, Affine, OuterPi, InnerPi)


def validate_expr(expr: Expr, dimension: int, depth: int = 0) -> None:
    if depth > 60:
        raise ValueError("formula nesting exceeds limit")
    if isinstance(expr, Band):
        if expr.axis >= dimension:
            raise ValueError("band axis outside dimension")
    elif isinstance(expr, Affine):
        if len(expr.coeffs) != dimension:
            raise ValueError("affine dimension mismatch")
    elif isinstance(expr, (OuterPi, InnerPi)):
        if dimension != 2:
            raise ValueError("pi shell predicates require two dimensions")
    elif isinstance(expr, (AllOf, AnyOf)):
        validate_expr(expr.left, dimension, depth + 1)
        validate_expr(expr.right, dimension, depth + 1)
    elif isinstance(expr, Negate):
        validate_expr(expr.child, dimension, depth + 1)
    else:
        raise ValueError("unsupported predicate")


def encode(expr: Expr) -> dict:
    if isinstance(expr, Band):
        return {"tag": "band", "axis": expr.axis, "lower": str(expr.lower), "upper": str(expr.upper)}
    if isinstance(expr, Affine):
        return {"tag": "affine", "coeffs": [str(x) for x in expr.coeffs],
                "bias": str(expr.bias), "relation": expr.relation}
    if isinstance(expr, OuterPi):
        return {"tag": "outer_pi", "center": [str(x) for x in expr.center], "shell": expr.shell}
    if isinstance(expr, InnerPi):
        return {"tag": "inner_pi", "center": [str(x) for x in expr.center],
                "radius": str(expr.radius), "shell": expr.shell}
    if isinstance(expr, AllOf):
        return {"tag": "and", "left": encode(expr.left), "right": encode(expr.right)}
    if isinstance(expr, AnyOf):
        return {"tag": "or", "left": encode(expr.left), "right": encode(expr.right)}
    if isinstance(expr, Negate):
        return {"tag": "not", "child": encode(expr.child)}
    raise TypeError("unsupported formula")


def _keys(d: dict, *names: str) -> None:
    if type(d) is not dict or set(d) != set(names):
        raise ValueError("invalid fields in predicate")


def decode(d: dict) -> Expr:
    if type(d) is not dict:
        raise ValueError("predicate must be dict")
    tag = d.get("tag")
    if tag == "band":
        _keys(d, "tag", "axis", "lower", "upper")
        return Band(d["axis"], exact(d["lower"]), exact(d["upper"]))
    if tag == "affine":
        _keys(d, "tag", "coeffs", "bias", "relation")
        if type(d["coeffs"]) is not list:
            raise ValueError("coeffs must be list")
        return Affine(tuple(exact(x) for x in d["coeffs"]), exact(d["bias"]), d["relation"])
    if tag == "outer_pi":
        _keys(d, "tag", "center", "shell")
        if type(d["center"]) is not list or len(d["center"]) != 2:
            raise ValueError("center length must be 2")
        return OuterPi(tuple(exact(x) for x in d["center"]), d["shell"])
    if tag == "inner_pi":
        _keys(d, "tag", "center", "radius", "shell")
        if type(d["center"]) is not list or len(d["center"]) != 2:
            raise ValueError("center length must be 2")
        return InnerPi(tuple(exact(x) for x in d["center"]), exact(d["radius"]), d["shell"])
    if tag == "and":
        _keys(d, "tag", "left", "right")
        return AllOf(decode(d["left"]), decode(d["right"]))
    if tag == "or":
        _keys(d, "tag", "left", "right")
        return AnyOf(decode(d["left"]), decode(d["right"]))
    if tag == "not":
        _keys(d, "tag", "child")
        return Negate(decode(d["child"]))
    raise ValueError("unrecognized formula tag")


def box_encode(box) -> list[list[str]]:
    return [[str(lo), str(hi)] for lo, hi in box.axes]


def box_decode(value):
    from .core import RationalBox
    if type(value) is not list or not value or len(value) > 16:
        raise ValueError("invalid box dimension")
    axes = []
    for axis in value:
        if type(axis) is not list or len(axis) != 2:
            raise ValueError("invalid box axis")
        axes.append((exact(axis[0]), exact(axis[1])))
    return RationalBox(tuple(axes))


def point_decode(value):
    if type(value) is not list:
        raise ValueError("point must be an array")
    return tuple(exact(x) for x in value)
