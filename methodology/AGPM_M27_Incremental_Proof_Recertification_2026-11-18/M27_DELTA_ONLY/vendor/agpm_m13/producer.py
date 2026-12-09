"""UNTRUSTED M13 receipt producer; trusted decisions live in independent_checker.

JSON fixtures are explicit mathematical source domains; no automatic solver.
"""
from __future__ import annotations
import hashlib
import json
from fractions import Fraction as Q

SCHEMA = 'agpm-m13-geometry-proof-gateway-v1'
SOURCE_SCHEMA = 'agpm-m13-geometry-source-v1'
CLAIMS = {
  'GLOBAL_DISJOINT': 'NO_SOURCE_POINT_MAPS_INTO_TARGET',
  'GLOBAL_INCLUDED': 'ALL_SOURCE_FEASIBLE_POINTS_MAP_INTO_TARGET',
  'GLOBAL_WITNESS': 'ONE_EXPLICIT_RATIONAL_SOURCE_WITNESS',
  'FINITE_AUDIT': 'EXACT_ON_DECLARED_FINITE_SOURCE_ONLY',
}
GUARDS = {'rh_proved': False, 'grh_proved': False,
          'unrestricted_geometric_theorem': False,
          'external_formalization_recompiled': False}

def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False)+'\n').encode('utf-8')

def digest_source(source):
    return hashlib.sha256(json.dumps(source, ensure_ascii=False, sort_keys=True,
                         separators=(',', ':'), allow_nan=False).encode('utf-8')).hexdigest()

def _vec(v): return [Q(x) for x in v]

def _mul(m, v): return [sum((Q(a)*b for a,b in zip(row,v)), Q(0)) for row in m]

def _project(source, v):
    for stage in source['projection_chain']:
        v = _mul(stage['matrix'],v)
    return tuple(v)

def _holds(rows, v):
    return all(sum((a*b for a,b in zip(_vec(row['coeffs']),v)),Q(0)) <= Q(row['bound']) for row in rows)

def finite_audit(source):
    points = [tuple(_vec(p)) for p in source['points']]
    images = [_project(source,p) for p in points]
    target_addresses = {im for im in images if _holds(source['target'],im)}
    valid_indices = [i for i,p in enumerate(points) if _holds(source['constraints'],p) and images[i] in target_addresses]
    satisfying_images = {images[i] for i in range(len(points)) if _holds(source['constraints'], points[i])}
    fibers = {}
    for im,p in zip(images,points):
        fibers.setdefault(im,set()).add(_holds(source['constraints'],p))
    return {
      'image_full': all(im in satisfying_images for im in target_addresses),
      'source_full': all(_holds(source['constraints'],p) for i,p in enumerate(points) if images[i] in target_addresses),
      'empty': not valid_indices,
      'saturated': all(len(flags)==1 for flags in fibers.values()),
      'witness_index': valid_indices[0] if valid_indices else None,
      'fiber_count':len(fibers),
      'target_address_count':len(target_addresses),
      'matching_points':len(valid_indices),
      'fiber_collision':len(fibers)<len(points)
    }

def make_receipt(source, mode, proof=None):
    if mode not in CLAIMS: raise ValueError('UNSUPPORTED_MODE')
    if mode=='FINITE_AUDIT':
        if source.get('theory')!='FINITE_RATIONAL': raise ValueError('WRONG_DOMAIN')
        proof=finite_audit(source)
    elif proof is None: raise ValueError('PROOF_REQUIRED')
    return {'schema':SCHEMA,'source_sha256':digest_source(source),
            'mode':mode,'claim':CLAIMS[mode], 'proof':proof,
            'scope_guards':GUARDS.copy()}
