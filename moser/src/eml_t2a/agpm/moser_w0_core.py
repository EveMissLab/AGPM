"""Moser x AGPM W0, exact source geometry (no universal covering claim).

This module deliberately depends only on stdlib.  AGPM M1 adapter and its
independent checker live in separate modules.  No floating-point is accepted.
"""
from __future__ import annotations

from fractions import Fraction as F
import hashlib
import json
import re

SCHEMA = "agpm-moser-w0-finite-placement-v1"
SCOPE = "FINITE_RATIONAL_POLYLINE_SAMPLE_PLACEMENTS_ONLY"
BRIDGE = "CONVEX_POLYGON_CONTAINS_SEGMENTS_FROM_CONTAINED_VERTICES"
_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,47}\Z")


def canonical_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def digest(value: object) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def rational(value: str) -> F:
    if type(value) is not str or not value or len(value) > 100:
        raise ValueError("expected bounded canonical rational string")
    try:
        result = F(value)
    except (ValueError, TypeError, ZeroDivisionError) as e:
        raise ValueError("invalid rational") from e
    if str(result) != value:
        raise ValueError("rational must be in canonical Fraction form")
    if result.numerator.bit_length() > 512 or result.denominator.bit_length() > 512:
        raise ValueError("rational exceeds bit budget")
    return result


def pair(obj) -> tuple[F, F]:
    if type(obj) is not list or len(obj) != 2:
        raise ValueError("point must be a 2-element list")
    return rational(obj[0]), rational(obj[1])


def cross(a, b, p) -> F:
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


def polygon_area(vertices) -> F:
    n = len(vertices)
    return sum((vertices[i][0]*vertices[(i+1)%n][1]
                -vertices[i][1]*vertices[(i+1)%n][0]
                for i in range(n)), F(0)) / 2


def polygon(obj):
    if type(obj) is not list or not 3 <= len(obj) <= 16:
        raise ValueError("polygon must have 3..16 vertices")
    v = tuple(pair(p) for p in obj)
    if len(set(v)) != len(v):
        raise ValueError("polygon has repeated vertices")
    if polygon_area(v) <= 0:
        raise ValueError("polygon must be strictly positive-area counterclockwise")
    n = len(v)
    for i in range(n):
        a, b, c = v[i], v[(i+1)%n], v[(i+2)%n]
        if cross(a, b, c) <= 0:
            raise ValueError("polygon must be strictly convex, no collinear adjacent edges")
        if any(cross(a, b, z) < 0 for z in v):
            raise ValueError("polygon is not convex CCW")
    return v


def curve(case):
    if type(case) is not dict or set(case) != {"id", "polyline", "lengths", "motion"}:
        raise ValueError("case has invalid keys")
    if type(case["id"]) is not str or not _NAME.fullmatch(case["id"]):
        raise ValueError("invalid ASCII case id")
    points = case["polyline"]
    lengths = case["lengths"]
    if type(points) is not list or not 2 <= len(points) <= 64:
        raise ValueError("polyline must have 2..64 rational vertices")
    if type(lengths) is not list or len(lengths) != len(points)-1:
        raise ValueError("one exact segment length per consecutive vertex pair required")
    p = tuple(pair(v) for v in points)
    d = tuple(rational(x) for x in lengths)
    for i, ell in enumerate(d):
        dx, dy = p[i+1][0]-p[i][0], p[i+1][1]-p[i][1]
        if ell <= 0 or ell*ell != dx*dx + dy*dy:
            raise ValueError("segment length does not exactly equal Euclidean length")
    if sum(d, F(0)) != 1:
        raise ValueError("polyline total arclength must equal exactly 1")
    return p


def motion(obj):
    if type(obj) is not dict or set(obj) != {"cos", "sin", "tx", "ty", "handedness"}:
        raise ValueError("motion has invalid fields")
    a, b, tx, ty = (rational(obj[k]) for k in ("cos", "sin", "tx", "ty"))
    e = obj["handedness"]
    if type(e) is not int or e not in (-1, 1):
        raise ValueError("motion handedness must be integer -1 or +1")
    if a*a + b*b != 1:
        raise ValueError("cos^2 + sin^2 must equal 1 exactly")
    return (a,b,tx,ty,e)


def moved(p, m):
    a,b,tx,ty,e = m
    return tuple((a*x - e*b*y + tx, b*x + e*a*y + ty) for x,y in p)


def halfplanes(v):
    """CCW polygon interior is (dy*x - dx*y + dx*ay - dy*ax) <= 0."""
    for i in range(len(v)):
        x,y = v[i]
        x1,y1 = v[(i+1)%len(v)]
        dx,dy = x1-x,y1-y
        yield (dy,-dx,dx*y-dy*x)


def inside(v, p) -> bool:
    x,y=p
    return all(a*x+b*y+c <= 0 for a,b,c in halfplanes(v))


def source_geometry(source):
    if type(source) is not dict or set(source) != {"polygon", "cases"}:
        raise ValueError("source must contain exactly polygon and cases")
    v = polygon(source["polygon"])
    cases = source["cases"]
    if type(cases) is not list or not 1 <= len(cases) <= 32:
        raise ValueError("source must contain 1..32 cases")
    ids = set()
    output = []
    for case in cases:
        p=curve(case)
        if case["id"] in ids:
            raise ValueError("case ids must be distinct")
        ids.add(case["id"])
        q=moved(p,motion(case["motion"]))
        if not all(inside(v,z) for z in q):
            raise ValueError("proposed placement not wholly inside polygon: " + case["id"])
        output.append((case["id"],q))
    return v,output
