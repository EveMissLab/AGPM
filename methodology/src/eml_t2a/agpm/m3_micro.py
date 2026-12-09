"""AGPM-M3 candidate geometric certificate producer.

Do not trust this module's claims without m3_checker.verify_m3_certificate.
No transcendental target coordinates, no RH data, no numerical root-finding.
"""
from __future__ import annotations
from fractions import Fraction as F
from .core import certified_pi
from .m3_types import (SCHEMA, SCOPE, Cell, PiMicroCell, CenterPoint,
                       rational_pair, check_cells)


# Return values below are source point membership evidence, not global occupancy.
MEMBER = 'MEMBER_PROVED'
OUTSIDE = 'POINT_OUTSIDE_PROVED'
UNKNOWN = 'UNKNOWN'


def projective_direction(point: tuple[F,F], center: tuple[F,F]) -> F:
    """Return exact counterclockwise angular chart t/4 in [0,1).

    This is projective L1 parameterization, NOT theta/(2*pi).
    Axes are at 0, 1/4, 1/2, 3/4, independent of atan.
    """
    x, y = point[0] - center[0], point[1] - center[1]
    if x == 0 and y == 0:
        raise ValueError('center has no direction; CENTER_POINT is the only representation')
    if x > 0 and y >= 0:
        t = y / (x + y)
    elif y > 0 and x <= 0:
        t = F(1) + (-x)/(y-x)
    elif x < 0 and y <= 0:
        t = F(2) + (-y)/(-x-y)
    else:
        t = F(3) + x/(x-y)
    if not (0 <= t < 4):
        raise ArithmeticError('invalid projective angular chart')
    return t/4


def point_cell_status(cell: Cell, point: tuple[F,F], pi_terms=12) -> str:
    rational_pair(point)
    if type(cell) is CenterPoint:
        return MEMBER if point == cell.center else OUTSIDE
    if type(cell) is not PiMicroCell:
        raise TypeError('unknown source cell')
    if point == cell.center:
        return OUTSIDE
    frac = projective_direction(point, cell.center)
    alo, ahi = cell.angular_interval()
    if not (alo <= frac < ahi):
        return OUTSIDE
    if type(pi_terms) is not int or not 1 <= pi_terms <= 32:
        raise ValueError('pi series terms outside M3 budget')
    pi = certified_pi(pi_terms)
    lower, upper = cell.radial_coefficients()
    r2 = sum((x-c)**2 for x,c in zip(point,cell.center))
    if r2 < (lower*pi.lower)**2 or r2 >= (upper*pi.upper)**2:
        return OUTSIDE
    if r2 >= (lower*pi.upper)**2 and r2 < (upper*pi.lower)**2:
        return MEMBER
    return UNKNOWN


def _distance2(a,b):
    return sum((x-y)**2 for x,y in zip(a,b))


def _disjoint_interval(a,b):
    return max(a[0],b[0]) >= min(a[1],b[1])


def _candidate_rule(cells, pi_terms, weights):
    pi=certified_pi(pi_terms)
    # ZERO-DIMENSIONAL exact point cases.
    for i,a in enumerate(cells):
        if type(a) is not CenterPoint:
            continue
        for j,b in enumerate(cells):
            if i == j:
                continue
            if type(b) is CenterPoint and a.center != b.center:
                return 'DIFFERENT_CENTER_POINTS', [i,j]
            if type(b) is PiMicroCell and a.center == b.center:
                return 'CENTER_EXCLUDED_FROM_MICRO', [i,j]
            if point_cell_status(b,a.center,pi_terms) == OUTSIDE:
                return 'CENTER_OUTSIDE_OTHER_CELL', [i,j]
    # Pairwise exact or conservative geometric disjointness.
    for i,a in enumerate(cells):
        if type(a) is not PiMicroCell: continue
        for j in range(i+1,len(cells)):
            b=cells[j]
            if type(b) is not PiMicroCell: continue
            if a.center == b.center:
                if _disjoint_interval(a.radial_coefficients(),b.radial_coefficients()):
                    return 'CONCENTRIC_RADIAL_DISJOINT', [i,j]
                if _disjoint_interval(a.angular_interval(),b.angular_interval()):
                    return 'CONCENTRIC_SECTORS_DISJOINT', [i,j]
            d2=_distance2(a.center,b.center)
            a0,a1=a.radial_coefficients(); b0,b1=b.radial_coefficients()
            if d2 >= ((a1+b1)*pi.upper)**2:
                return 'FAR_CENTERS_OUTER_DISJOINT', [i,j]
            if a0 > b1 and d2 <= ((a0-b1)*pi.lower)**2:
                return 'NESTED_RADIUS_DISJOINT', [i,j]
            if b0 > a1 and d2 <= ((b0-a1)*pi.lower)**2:
                return 'NESTED_RADIUS_DISJOINT', [i,j]
    # Convex variance test can prove empty even if every pair intersects.
    if len(cells)>=2 and all(type(c) is PiMicroCell for c in cells):
        if weights is None:
            weights=tuple(F(1,len(cells)) for _ in cells)
        if len(weights)!=len(cells) or any(type(w) is not F or w<0 for w in weights) or sum(weights)!=1:
            raise ValueError('convex weights must be nonnegative fractions summing to one')
        bar=tuple(sum((w*c.center[i] for w,c in zip(weights,cells)),F(0)) for i in range(2))
        variance=sum((w*_distance2(c.center,bar) for w,c in zip(weights,cells)),F(0))
        bound=sum((w*c.radial_coefficients()[1]**2 for w,c in zip(weights,cells)),F(0))
        if variance >= (pi.upper**2)*bound:
            return 'CONVEX_VARIANCE_DISJOINT', list(range(len(cells)))
    return 'UNRESOLVED', []


def make_m3_certificate(mode: str, cells: tuple[Cell,...], *,
                        pi_terms: int=12, point: tuple[F,F] | None=None,
                        weights: tuple[F,...] | None=None) -> dict:
    cells=check_cells(cells)
    if type(pi_terms) is not int or not 1 <= pi_terms <= 32:
        raise ValueError('certified_pi terms must be 1..32')
    if mode == 'JOINT_WITNESS':
        if point is None or weights is not None:
            raise ValueError('witness mode requires a rational source point but no weights')
        rational_pair(point)
        statuses=[point_cell_status(c,point,pi_terms) for c in cells]
        if OUTSIDE in statuses:
            outcome='POINT_REJECTED'
        elif all(s==MEMBER for s in statuses):
            outcome='WITNESS_PROVED'
        else:
            outcome='UNKNOWN'
        rule='SOURCE_POINT_ALL_CELLS'
        indices=[]
        used_weights=None
    elif mode == 'JOINT_EMPTY':
        if point is not None:
            raise ValueError('emptiness mode does not use a point')
        if weights is not None:
            if type(weights) not in (tuple,list) or any(type(w) is not F for w in weights):
                raise ValueError('weights must be Fraction')
            if len(weights) != len(cells) or sum(weights)!=1 or any(w<0 for w in weights):
                raise ValueError('weights must be a convex vector')
        rule,indices=_candidate_rule(cells,pi_terms,weights)
        outcome='EMPTY_PROVED' if rule!='UNRESOLVED' else 'UNKNOWN'
        used_weights=weights if rule=='CONVEX_VARIANCE_DISJOINT' and weights is not None else (
            tuple(F(1,len(cells)) for _ in cells) if rule=='CONVEX_VARIANCE_DISJOINT' else None)
    else:
        raise ValueError('unknown M3 proof mode')
    return {'schema':SCHEMA,'scope':SCOPE,'mode':mode,
            'cells':[c.record() for c in cells], 'pi_terms':pi_terms,
            'point':[str(v) for v in point] if point is not None else None,
            'weights':[str(v) for v in used_weights] if used_weights is not None else None,
            'rule':rule,'indices':indices,'claim':outcome,
            'inner_transport':{
                'kind':'SYMBOLIC_H_OF_SOURCE_REGION_ONLY',
                'native_inner_micro_index':'NOT_CERTIFIED',
                'new_boundary_point_witness':False,
            },
            'claim_scope':'SOURCE_R2_ONLY; NO_RH_NO_GRH'}
