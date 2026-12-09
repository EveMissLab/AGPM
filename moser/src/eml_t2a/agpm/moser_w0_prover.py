"""Untrusted AGPM-M1-backed finite Moser placement certificate producer.

Requires the unchanged upstream AGPM M1 modules.  Does not conclude that an
unprovided curve, an infinite family, or *every* length-one curve is covered.
"""
from __future__ import annotations
from fractions import Fraction as F
from .core import RationalBox
from .m1_formula import Affine, AllOf
from .m1_prover import make_certificate
from . import moser_w0_core as g


def polygon_formula(vertices):
    constraints = [Affine((a,b),c,"le") for a,b,c in g.halfplanes(vertices)]
    expr = constraints[0]
    for atom in constraints[1:]:
        expr = AllOf(expr, atom)
    return expr


def issue(source: dict) -> dict:
    v, cases = g.source_geometry(source)
    expr = polygon_formula(v)
    results = []
    delta = F(1, 4)  # small rational witness host box; never claims whole-box fullness
    for case_id, points in cases:
        certs=[]
        for x,y in points:
            b=RationalBox(((x-delta,x+delta),(y-delta,y+delta)))
            cert=make_certificate(expr,b,witness=(x,y))
            if cert["claim"] != "WITNESS_PROVED":
                raise AssertionError("AGPM-M1 failed to certify a source point")
            certs.append(cert)
        results.append({"id":case_id,"transformed_vertices":[[str(x),str(y)] for x,y in points],
                        "m1_vertex_receipts":certs})
    return {
        "schema":g.SCHEMA,
        "scope":g.SCOPE,
        "bridge":g.BRIDGE,
        "source":source,
        "source_sha256":g.digest(source),
        "polygon_area_exact":str(g.polygon_area(v)),
        "case_count":len(results),
        "cases":results,
        "claim":"FINITE_SAMPLE_PLACEMENTS_CERTIFIED",
        "global_moser_proved":False,
        "external_bound_improved":False,
        "lean_machine_checked":False,
    }
