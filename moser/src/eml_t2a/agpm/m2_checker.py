"""AGPM-M2 independent *symbolic-bridge rule checker*.

It reconstructs the grid, source conjunction, and M1 certificate scope,
then delegates SOURCE proof validation to the independent M1 rule checker.
The H-lift is a named mathematical theorem dependency, NOT a numerical H
calculation or a Lean-checked formal proof.  No floating point is accepted.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction as F

from .core import grid_box
from .m1_formula import exact, decode, encode, validate_expr, AllOf, OuterPi, box_encode
from .m1_checker import verify_certificate
from .m2_bridge import SCHEMA, SCOPE, BRIDGE_RULE, _budget_expr


@dataclass(frozen=True)
class BridgeVerification:
    accepted: bool
    verdict: str
    detail: str


def _fields(v, names):
    return type(v) is dict and set(v) == set(names)


def _valid_fraction_str(x):
    if type(x) is not str or len(x) > 128:
        raise ValueError("unbounded / non-string rational")
    return exact(x)


def _pair_of_fractions(x):
    if type(x) is not list or len(x) != 2:
        raise ValueError("expected pair of rationals")
    return tuple(_valid_fraction_str(k) for k in x)


def _grid(g):
    if not _fields(g, ("base", "step", "level", "key")):
        raise ValueError("grid shape mismatch")
    base, step = _pair_of_fractions(g["base"]), _pair_of_fractions(g["step"])
    level, key = g["level"], g["key"]
    if type(level) is not int or not 0 <= level <= 40:
        raise ValueError("grid level outside executable budget")
    if type(key) is not list or len(key) != 2 or any(
        type(k) is not int or abs(k) > 10**9 for k in key
    ):
        raise ValueError("invalid local grid key")
    if any(k <= 0 for k in step):
        raise ValueError("nonpositive grid step")
    return grid_box(key, base, step, level)


def _independent_transport(claim: str, shell: int, witness: list[str] | None) -> dict:
    """M2 checker derives target conclusion without calling producer helper."""
    if claim == "EMPTY_PROVED":
        meaning = "H(Q) intersect H(S) intersect B_n is empty"
        point = None
    elif claim == "FULL_PROVED":
        meaning = "H(Q) is contained in H(S) intersect B_n"
        point = None
    elif claim == "WITNESS_PROVED":
        meaning = "H(w) lies in H(Q) intersect H(S) intersect B_n"
        point = {"kind": "SYMBOLIC_H_OF_SOURCE_WITNESS", "source": witness}
    elif claim == "UNKNOWN":
        meaning = "No target proposition certified"
        point = None
    else:
        raise ValueError("source proof has unsupported claim")
    return {"target_space": "OPEN_DISC_ONLY",
            "target_cell": "H(Q)",
            "target_condition": "H(S)",
            "target_shell": shell,
            "target_point": point,
            "target_micro_index": "NOT_CERTIFIED",
            "boundary_added_as_witness": False,
            "claim": claim,
            "meaning": meaning}


def verify_bridge_certificate(cert: dict) -> BridgeVerification:
    try:
        if not _fields(cert, ("schema", "scope", "source", "rule",
                              "m1_certificate", "transport")):
            raise ValueError("M2 envelope shape mismatch")
        if cert["schema"] != SCHEMA or cert["scope"] != SCOPE:
            raise ValueError("M2 source scope mismatch")
        if cert["rule"] != BRIDGE_RULE:
            raise ValueError("unsupported bridge rule; no projection or boundary extension")
        s = cert["source"]
        if not _fields(s, ("grid", "base_formula", "center", "shell", "target_radius")):
            raise ValueError("M2 source fields differ")
        box = _grid(s["grid"])
        center = _pair_of_fractions(s["center"])
        radius = _valid_fraction_str(s["target_radius"])
        if radius <= 0:
            raise ValueError("target radius must be strictly positive")
        shell = s["shell"]
        if type(shell) is not int or not 0 <= shell <= 256:
            raise ValueError("invalid shell index")
        formula = decode(s["base_formula"])
        validate_expr(formula, 2)
        _budget_expr(formula)
        if encode(formula) != s["base_formula"]:
            raise ValueError("noncanonical base formula")
        src = cert["m1_certificate"]
        if type(src) is not dict:
            raise ValueError("missing M1 proof")
        if src.get("box") != box_encode(box):
            raise ValueError("M1 certificate for another source grid")
        expected_formula = encode(AllOf(formula, OuterPi(center, shell)))
        if src.get("formula") != expected_formula:
            raise ValueError("M1 certificate is not the matching joint condition")
        m1 = verify_certificate(src)
        if not m1.accepted:
            raise ValueError("independent M1 checker rejected: " + m1.detail)
        derived = _independent_transport(src["claim"], shell, src["witness"])
        if cert["transport"] != derived:
            raise ValueError("symbolic transported claim was changed")
        # Accepting UNKNOWN means recognizing the absence of a certified theorem,
        # NOT granting any result about the source or its image.
        if src["claim"] == "UNKNOWN":
            return BridgeVerification(True, "UNRESOLVED_ONLY",
                                      "checked source shape; no existence/exclusion claimed")
        return BridgeVerification(True, "ACCEPTED_SYMBOLIC_" + src["claim"],
                                  "source rule rechecked; radial-homeomorphism lemma assumed as a declared dependency")
    except (TypeError, ValueError, KeyError, IndexError, OverflowError,
            ZeroDivisionError, RecursionError) as exc:
        return BridgeVerification(False, "REJECTED", str(exc)[:220])
