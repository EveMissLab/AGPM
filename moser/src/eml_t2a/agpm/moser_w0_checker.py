"""Independent Moser W0 checker: reconstruct geometry; invoke AGPM M1 checker.

Does NOT import the W0 producer or W0 geometry core. It shares the explicit
mathematical interpretation of convexity/linearity, not the producer's code.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
import hashlib
import json
import re
from .m1_formula import Affine, AllOf, encode, exact
from .m1_checker import verify_certificate

SCHEMA="agpm-moser-w0-finite-placement-v1"
SCOPE="FINITE_RATIONAL_POLYLINE_SAMPLE_PLACEMENTS_ONLY"
BRIDGE="CONVEX_POLYGON_CONTAINS_SEGMENTS_FROM_CONTAINED_VERTICES"

@dataclass(frozen=True)
class CheckResult:
    accepted: bool
    verdict: str
    detail: str


def _must(condition, message):
    if not condition: raise ValueError(message)


def _keys(obj, names):
    _must(type(obj) is dict and set(obj)==set(names),"invalid record fields")


def _q(s):
    _must(type(s) is str and 0<len(s)<=100,"invalid rational encoding")
    v=exact(s)
    _must(v.numerator.bit_length()<=512 and v.denominator.bit_length()<=512,"rational exceeds budget")
    return v


def _p(x):
    _must(type(x) is list and len(x)==2,"bad 2D point")
    return (_q(x[0]),_q(x[1]))


def _cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def _polygon(raw):
    _must(type(raw) is list and 3<=len(raw)<=16,"invalid polygon vertex count")
    v=tuple(_p(z) for z in raw)
    _must(len(set(v))==len(v),"polygon repeated point")
    n=len(v)
    twice=sum((v[i][0]*v[(i+1)%n][1]-v[i][1]*v[(i+1)%n][0]
               for i in range(n)),F(0))
    _must(twice>0,"polygon must be CCW and have positive area")
    for i in range(n):
        a,b,c=v[i],v[(i+1)%n],v[(i+2)%n]
        _must(_cross(a,b,c)>0,"polygon contains flat or reflex consecutive vertices")
        _must(all(_cross(a,b,z)>=0 for z in v),"polygon is not convex")
    return v,twice/2


def _formula(v):
    atoms=[]
    for k in range(len(v)):
        x,y=v[k]; p,q=v[(k+1)%len(v)]
        dx=p-x;dy=q-y
        atoms.append(Affine((dy,-dx),dx*y-dy*x,"le"))
    f=atoms[0]
    for a in atoms[1:]: f=AllOf(f,a)
    return encode(f)


def _source(src):
    _keys(src,{"polygon","cases"})
    v,area=_polygon(src["polygon"])
    cases=src["cases"]
    _must(type(cases) is list and 1<=len(cases)<=32,"invalid case count")
    names=set();result=[]
    for c in cases:
        _keys(c,{"id","polyline","lengths","motion"})
        nm=c["id"]
        _must(type(nm) is str and re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,47}",nm) is not None,
              "invalid case name")
        _must(nm not in names,"duplicate case ID")
        names.add(nm)
        pts=c["polyline"]
        lens=c["lengths"]
        _must(type(pts) is list and 2<=len(pts)<=64,"invalid polyline")
        _must(type(lens) is list and len(lens)==len(pts)-1,"invalid lengths")
        p=tuple(_p(z) for z in pts)
        lengths=tuple(_q(z) for z in lens)
        for i,L in enumerate(lengths):
            dx=p[i+1][0]-p[i][0];dy=p[i+1][1]-p[i][1]
            _must(L>0 and L**2==dx**2+dy**2,"length not exact")
        _must(sum(lengths,F(0))==1,"curve must have total length exactly 1")
        m=c["motion"]
        _keys(m,{"cos","sin","tx","ty","handedness"})
        a,b,tx,ty=(_q(m[z]) for z in ("cos","sin","tx","ty"))
        e=m["handedness"]
        _must(type(e) is int and e in (-1,1) and a*a+b*b==1,"not a Euclidean isometry")
        placed=tuple((a*x-e*b*y+tx,b*x+e*a*y+ty) for x,y in p)
        for x,y in placed:
            for k in range(len(v)):
                u,w=v[k],v[(k+1)%len(v)]
                _must(_cross(u,w,(x,y))>=0,"placement leaves polygon")
        result.append((nm,placed))
    return v,area,result


def verify(cert: dict)->CheckResult:
    try:
        _keys(cert,{"schema","scope","bridge","source","source_sha256",
                    "polygon_area_exact","case_count","cases","claim",
                    "global_moser_proved","external_bound_improved","lean_machine_checked"})
        _must(cert["schema"]==SCHEMA and cert["scope"]==SCOPE,"wrong schema or scope")
        _must(cert["bridge"]==BRIDGE,"unsupported mathematical lemma")
        _must(cert["claim"]=="FINITE_SAMPLE_PLACEMENTS_CERTIFIED","unrecognized claim")
        _must(cert["global_moser_proved"] is False and cert["external_bound_improved"] is False
              and cert["lean_machine_checked"] is False,"forbidden global or formal claims")
        v,area,items=_source(cert["source"])
        digest=hashlib.sha256((json.dumps(cert["source"],sort_keys=True,
                ensure_ascii=False,separators=(",",":"))+"\n").encode("utf-8")).hexdigest()
        _must(cert["source_sha256"]==digest,"source SHA mismatch")
        _must(cert["polygon_area_exact"]==str(area),"polygon area mismatch")
        _must(type(cert["case_count"]) is int and cert["case_count"]==len(items),"case count mismatch")
        records=cert["cases"]
        _must(type(records) is list and len(records)==len(items),"case receipt count mismatch")
        formula=_formula(v)
        rad=F(1,4)
        accepted_points=0
        for rec,(name,pts) in zip(records,items):
            _keys(rec,{"id","transformed_vertices","m1_vertex_receipts"})
            _must(rec["id"]==name,"case ordering or identifier mismatch")
            _must(rec["transformed_vertices"]==[[str(x),str(y)] for x,y in pts],"transformed geometry mismatch")
            receipts=rec["m1_vertex_receipts"]
            _must(type(receipts) is list and len(receipts)==len(pts),"vertex receipt count mismatch")
            for m1,(x,y) in zip(receipts,pts):
                _must(type(m1) is dict,"bad M1 certificate")
                _must(m1.get("formula")==formula,"AGPM predicate does not describe supplied polygon")
                _must(m1.get("box")==[[str(x-rad),str(x+rad)],
                                        [str(y-rad),str(y+rad)]],"M1 box differs from expected source")
                _must(m1.get("claim")=="WITNESS_PROVED", "M1 vertex must have exact witness")
                _must(m1.get("witness")==[str(x),str(y)],"witness differs from geometric point")
                checked=verify_certificate(m1)
                _must(checked.accepted and checked.verdict=="ACCEPTED_WITNESS_PROVED",
                      "AGPM M1 independent checker rejected receipt")
                accepted_points+=1
        return CheckResult(True,"ACCEPTED_FINITE_PLACEMENTS",
                f"exact polygon, {len(items)} unit polylines, {accepted_points} M1 witnesses; NO universal claim")
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,RecursionError) as ex:
        return CheckResult(False,"REJECTED",str(ex)[:200])
