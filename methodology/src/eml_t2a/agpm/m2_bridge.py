"""AGPM-M2 (producer): exact joint grid/annulus source certificate, symbolic H lift.

The target position H(x) is *not* evaluated with floating point.  A checked
M1 proof of Q ∩ S ∩ A_n(c) is transported to the bounded open disc using
an explicitly stated, already-established radial homeomorphism lemma:

    H_{c,R}(x) = c + [R(1 - pi^(-||x-c||/pi)) / ||x-c||] * (x-c)

for x != c, H(c)=c, mapping A_n(c) bijectively onto B_n(c,R).

This module never claims to implement the transcendental map numerically or
verify the mathematical lemma in Lean.  It is an offline reference producer;
all generated certificates must be independently checked by m2_checker.
"""
from __future__ import annotations

from fractions import Fraction as F
import json
from typing import Sequence

from .core import grid_box
from .m1_formula import Expr, OuterPi, InnerPi, AllOf, AnyOf, Negate, encode, validate_expr
from .m1_prover import make_certificate

SCHEMA = "agpm-m2-symbolic-h-bridge-v1"
SCOPE = "R2_IDENTITY_SOURCE_EXACT_GRID_SYMBOLIC_H_OPEN_DISC"
BRIDGE_RULE = "RADIAL_HOMEOMORPHISM_H_MAPS_OUTER_PI_SHELL_TO_INNER_PI_SHELL"


def _fraction(value: F) -> F:
    if type(value) is not F:
        raise TypeError("M2 inputs must be Fraction; floats/ints are not accepted as coordinates")
    return value


def _budget_expr(expr: Expr, depth: int = 0) -> None:
    """Bound executable work; limits are not mathematical claims about infinity."""
    if depth > 24:
        raise ValueError("M2 formula exceeds local recursion budget")
    if isinstance(expr, (OuterPi, InnerPi)) and expr.shell > 256:
        raise ValueError("formula has an annular index above M2 execution budget")
    if isinstance(expr, (AllOf, AnyOf)):
        _budget_expr(expr.left, depth + 1)
        _budget_expr(expr.right, depth + 1)
    if isinstance(expr, Negate):
        _budget_expr(expr.child, depth + 1)
    if len(json.dumps(encode(expr), ensure_ascii=False)) > 12000:
        raise ValueError("M2 formula exceeds source size budget")


def _grid_record(base: Sequence[F], step: Sequence[F], level: int,
                 key: Sequence[int]) -> dict:
    if len(base) != 2 or len(step) != 2 or len(key) != 2:
        raise ValueError("M2 requires exactly two source coordinates")
    if type(level) is not int or not 0 <= level <= 40:
        raise ValueError("M2 executable reference supports grid levels 0..40")
    if any(type(k) is not int or abs(k) > 10**9 for k in key):
        raise ValueError("grid key outside local executable budget")
    if any(_fraction(x) <= 0 for x in step):
        raise ValueError("grid step must be positive")
    for x in base:
        _fraction(x)
    return {"base": [str(x) for x in base],
            "step": [str(x) for x in step],
            "level": level, "key": list(key)}


def expected_transport(m1_claim: str, shell: int, witness: list[str] | None) -> dict:
    """Deterministic symbolic conclusion (not numerical target coordinates)."""
    interpretations = {
        "EMPTY_PROVED": "H(Q) intersect H(S) intersect B_n is empty",
        "FULL_PROVED": "H(Q) is contained in H(S) intersect B_n",
        "WITNESS_PROVED": "H(w) lies in H(Q) intersect H(S) intersect B_n",
        "UNKNOWN": "No target proposition certified",
    }
    if m1_claim not in interpretations:
        raise ValueError("unsupported M1 claim")
    return {
        "target_space": "OPEN_DISC_ONLY",
        "target_cell": "H(Q)",
        "target_condition": "H(S)",
        "target_shell": shell,
        "target_point": {"kind": "SYMBOLIC_H_OF_SOURCE_WITNESS", "source": witness}
        if m1_claim == "WITNESS_PROVED" else None,
        "target_micro_index": "NOT_CERTIFIED",
        "boundary_added_as_witness": False,
        "claim": m1_claim,
        "meaning": interpretations[m1_claim],
    }


def make_bridge_certificate(base_formula: Expr, *, base: Sequence[F],
                            step: Sequence[F], level: int, key: Sequence[int],
                            center: tuple[F, F], shell: int, radius: F,
                            pi_terms: int = 12, split_depth: int = 0,
                            witness: tuple[F, F] | None = None) -> dict:
    """Produces a source M1 certificate and its symbolic inner-shell transport.

    Claim scope: original V=R^2, identity coding, and predicate S given by
    base_formula.  Cannot be used to prove a statement about non-injective
    observations, arbitrary high-dimensional coordinates, RH, or new boundary.
    """
    g = _grid_record(base, step, level, key)
    if len(center) != 2:
        raise ValueError("two-dimensional center required")
    for x in center:
        _fraction(x)
    _fraction(radius)
    if radius <= 0:
        raise ValueError("target disc radius must be strictly positive")
    if type(shell) is not int or not 0 <= shell <= 256:
        raise ValueError("invalid shell index or executable budget")
    validate_expr(base_formula, 2)
    _budget_expr(base_formula)
    cell = grid_box(tuple(key), tuple(base), tuple(step), level)
    source_formula = AllOf(base_formula, OuterPi(center, shell))
    source_cert = make_certificate(source_formula, cell, pi_terms=pi_terms,
                                   split_depth=split_depth, witness=witness)
    return {
        "schema": SCHEMA,
        "scope": SCOPE,
        "source": {
            "grid": g,
            "base_formula": encode(base_formula),
            "center": [str(c) for c in center],
            "shell": shell,
            "target_radius": str(radius),
        },
        "rule": BRIDGE_RULE,
        "m1_certificate": source_cert,
        "transport": expected_transport(source_cert["claim"], shell, source_cert["witness"]),
    }
