"""Moser x AGPM W1: exact affine-in-parameter unit-polyline families.

Untrusted source normalizer/producer geometry; independent semantic checking is
in moser_w1_checker.  A family is NOT the space of all unit-length curves.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0

SCHEMA = 'agpm-moser-w1-affine-family-v1'
SCOPE = 'ALL_REAL_PARAMETERS_IN_LISTED_AFFINE_UNIT_POLYLINE_FAMILIES_ONLY'
BRIDGE = 'CONVEX_ENDPOINT_INTERPOLATION_WITH_CELLWISE_AFFINE_ISOMETRIC_PLACEMENTS'
CLAIM = 'AFFINE_FAMILY_PARAMETER_PLACEMENTS_CERTIFIED'


def affine(raw):
    if type(raw) is not list or len(raw) != 2:
        raise ValueError('affine scalar must be [intercept,slope]')
    return w0.rational(raw[0]),w0.rational(raw[1])


def eval_affine(ab, t: F) -> F:
    return ab[0]+ab[1]*t


def affine_vec(raw):
    if type(raw) is not list or len(raw) != 2:
        raise ValueError('affine point requires two affine coordinate functions')
    return affine(raw[0]),affine(raw[1])


def interval(raw):
    if type(raw) is not list or len(raw) != 2:
        raise ValueError('closed parameter interval must be [low, high]')
    a,b=w0.rational(raw[0]),w0.rational(raw[1])
    if not a<b: raise ValueError('parameter interval must have positive width')
    return a,b


def _keys(o,keys,name):
    if type(o) is not dict or set(o) != set(keys):
        raise ValueError('unexpected '+name+' fields')


def parse_family(raw):
    _keys(raw,{'id','parameter_interval','base_point_affine','links','placement_cells'},'family')
    name=raw['id']
    if type(name) is not str or w0._NAME.fullmatch(name) is None:
        raise ValueError('invalid family identifier')
    domain=interval(raw['parameter_interval'])
    base=affine_vec(raw['base_point_affine'])
    links=raw['links']
    if type(links) is not list or not 1<=len(links)<=32:
        raise ValueError('links must have length 1..32')
    parsed_links=[]
    for lnk in links:
        _keys(lnk,{'unit_direction','length_affine'},'link')
        unit=w0.pair(lnk['unit_direction'])
        if unit[0]*unit[0]+unit[1]*unit[1]!=1:
            raise ValueError('link direction must be an exact rational unit vector')
        length=affine(lnk['length_affine'])
        if min(eval_affine(length,t) for t in domain)<=0:
            raise ValueError('every link must have positive length on entire domain')
        parsed_links.append((unit,length))
    if sum((ln[1][0] for ln in parsed_links),F(0))!=1 or sum((ln[1][1] for ln in parsed_links),F(0))!=0:
        raise ValueError('total curve arclength must be identically 1')
    pcs=raw['placement_cells']
    if type(pcs) is not list or not 1<=len(pcs)<=16:
        raise ValueError('need 1..16 placement parameter cells')
    parsed=[]
    expected=domain[0]
    for c in pcs:
        _keys(c,{'interval','motion'},'cell')
        x,y=interval(c['interval'])
        if x!=expected or y>domain[1]:
            raise ValueError('cells must be exact increasing partition with shared endpoints')
        expected=y
        m=c['motion']
        _keys(m,{'cos','sin','handedness','translation_affine'},'motion')
        a=w0.rational(m['cos']);b=w0.rational(m['sin']);e=m['handedness']
        if a*a+b*b != 1 or type(e) is not int or e not in (-1,1):
            raise ValueError('rotation or reflection matrix is not an exact isometry')
        tr=affine_vec(m['translation_affine'])
        parsed.append(((x,y),(a,b,e,tr)))
    if expected != domain[1]:
        raise ValueError('placement cells do not cover the parameter domain')
    return name,domain,base,tuple(parsed_links),tuple(parsed)


def moved_vertices(fam,t,rotation_and_translation):
    _,_,base,links,_=fam
    x=eval_affine(base[0],t);y=eval_affine(base[1],t)
    coords=[(x,y)]
    for u,l in links:
        s=eval_affine(l,t)
        x+=s*u[0];y+=s*u[1]
        coords.append((x,y))
    a,b,e,tr=rotation_and_translation
    tx=eval_affine(tr[0],t);ty=eval_affine(tr[1],t)
    return tuple((a*x-e*b*y+tx,b*x+e*a*y+ty) for x,y in coords)


def source_geometry(source):
    _keys(source,{'polygon','families'},'source')
    shape=w0.polygon(source['polygon'])
    fs=source['families']
    if type(fs) is not list or not 1<=len(fs)<=16:
        raise ValueError('source must provide 1..16 families')
    seen=set();result=[]
    for raw in fs:
        fam=parse_family(raw)
        if fam[0] in seen:raise ValueError('duplicate family identifier')
        seen.add(fam[0])
        cells=[]
        for (a,b),motion in fam[4]:
            endpoints=[]
            for t in (a,b):
                verts=moved_vertices(fam,t,motion)
                if not all(w0.inside(shape,z) for z in verts):
                    raise ValueError('a cell endpoint is not within convex polygon')
                endpoints.append((t,verts))
            cells.append(((a,b),tuple(endpoints)))
        result.append((fam[0],tuple(cells)))
    return shape,tuple(result)
