#!/usr/bin/env python3
"""R01 finite exact arithmetic demonstration (NOT a universal theorem prover).

Pure Python standard-library, exact Fraction arithmetic only.
The mathematical all-real theorems remain proved in the Markdown source.
"""
from __future__ import annotations
import argparse
import json
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
from itertools import combinations


@dataclass(frozen=True)
class Rect:
    x0: F
    y0: F
    x1: F
    y1: F

    def __post_init__(self):
        if not self.x0 < self.x1 or not self.y0 < self.y1:
            raise ValueError('nonpositive rectangle')

    def contains(self, x: F, y: F) -> bool:
        return self.x0 < x < self.x1 and self.y0 < y < self.y1

    @property
    def area(self) -> F:
        return (self.x1 - self.x0) * (self.y1 - self.y0)


def fraction(x: F) -> str:
    return str(x)


def pivot_radius(a: F, length: F = F(1)) -> F:
    if not (F(0) <= a <= length and length > 0):
        raise ValueError('pivot must lie on a positive-length segment')
    return max(a, length - a)


def lifted_radius(h: F, length: F = F(1)) -> F:
    if not F(0) <= h <= F(1):
        raise ValueError('depth outside [0,1]')
    return length * (1 + h) / 2


def area_coefficient(h: F, length: F = F(1)) -> F:
    """area / pi, NOT area itself."""
    r = lifted_radius(h, length)
    return r*r


def volume_coefficient(length: F = F(1), height: F = F(1)) -> F:
    """volume / pi, via exact integration of r(h)^2.

    r(h)^2 = length^2/4 * (1 + 2 h + h^2).
    Integral from 0 to 1 = length^2/4 * (1 + 1 + 1/3).
    """
    if length <= 0 or height <= 0:
        raise ValueError('positive length and display height required')
    return height * length*length * (F(1) + F(1) + F(1,3)) / 4


def center_square(side: F) -> Rect:
    return Rect(-side/2, -side/2, side/2, side/2)


def overlaps_exact(rects: tuple[Rect, ...]) -> dict[str, F]:
    """Refine by all rational endpoints; integrate multiplicity on each cell."""
    if not rects:
        raise ValueError('nonempty collection required')
    xs = sorted(set(r.x0 for r in rects) | set(r.x1 for r in rects))
    ys = sorted(set(r.y0 for r in rects) | set(r.y1 for r in rects))
    union = F(0)
    first_moment = F(0)
    second_moment = F(0)
    for lx, ux in zip(xs, xs[1:]):
        for ly, uy in zip(ys, ys[1:]):
            area = (ux-lx)*(uy-ly)
            mx, my = (lx+ux)/2, (ly+uy)/2
            multiplicity = sum(int(r.contains(mx, my)) for r in rects)
            if multiplicity:
                union += area
            first_moment += area * multiplicity
            second_moment += area * multiplicity * multiplicity
    return {
        'union': union,
        'sum_area': first_moment,
        'overcount': first_moment - union,
        'moment2': second_moment,
        'cs_lower_bound': first_moment*first_moment / second_moment,
    }


def interval_intersection(intervals: list[tuple[F,F]]) -> tuple[F,F] | None:
    """Intersection of finitely many closed rational intervals."""
    if not intervals:
        return None
    if any(a>b for a,b in intervals):
        raise ValueError('invalid closed interval')
    lo=max(a for a,_ in intervals)
    hi=min(b for _,b in intervals)
    return (lo,hi) if lo<=hi else None


def are_pairwise_intersecting(intervals: list[tuple[F,F]]) -> bool:
    return all(interval_intersection([a,b]) is not None for a,b in combinations(intervals,2))


def boxes_pairwise_overlap_but_no_common() -> bool:
    """Closed *sets* in H, not intervals: pairwise intersections need not yield FIP.

    A=[0,3/5], B=[2/5,1], C=[0,1/4] union [3/4,1].
    """
    A = [(F(0), F(3,5))]
    B = [(F(2,5), F(1))]
    C = [(F(0), F(1,4)), (F(3,4), F(1))]

    def intersects(X, Y):
        return any(interval_intersection([a,b]) is not None for a in X for b in Y)

    def triple_intersects(X,Y,Z):
        return any(interval_intersection([a,b,c]) is not None for a in X for b in Y for c in Z)

    return (intersects(A,B) and intersects(A,C) and intersects(B,C)
            and not triple_intersects(A,B,C))


def certificate() -> dict:
    rects = tuple(center_square(side) for side in [F(2), F(3,2), F(1)])
    m = overlaps_exact(rects)
    example_intervals=[(F(1,10),F(7,10)),(F(2,5),F(4,5)),(F(1,2),F(9,10))]
    meeting=interval_intersection(example_intervals)
    assert meeting is not None
    return {
        'identity': 'AGPM-MOSER-ADS-R01/FINITE-EXACT-EXAMPLES',
        'status': 'FINITE-EXAMPLE-ONLY_NOT-FORMAL-PROOF',
        'circle': {
            'length': '1',
            'pivot_at_endpoint_r': fraction(pivot_radius(F(0))),
            'pivot_at_quarter_r': fraction(pivot_radius(F(1,4))),
            'pivot_at_midpoint_r': fraction(pivot_radius(F(1,2))),
            'center_area_over_pi': fraction(area_coefficient(F(0))),
            'middle_slice_area_over_pi': fraction(area_coefficient(F(1,2))),
            'outer_area_over_pi': fraction(area_coefficient(F(1))),
            'frustum_volume_over_pi_per_unit_height': fraction(volume_coefficient()),
        },
        'nested_square_slices': {k:fraction(v) for k,v in m.items()},
        'interval_helly_toy': {
            'pairwise_intersect': are_pairwise_intersecting(example_intervals),
            'common_intersection': [fraction(v) for v in meeting],
            'pairwise_closed_sets_not_enough': boxes_pairwise_overlap_but_no_common(),
        }
    }


def render(cert: dict) -> bytes:
    return (json.dumps(cert,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode('utf-8')


def verify_core() -> dict:
    assert pivot_radius(F(0))==1
    assert pivot_radius(F(1,4))==F(3,4)
    assert pivot_radius(F(1,2))==F(1,2)
    assert area_coefficient(F(0))==F(1,4)
    assert area_coefficient(F(1,2))==F(9,16)
    assert area_coefficient(F(1))==1
    assert volume_coefficient()==F(7,12)
    rects=tuple(center_square(s) for s in [F(2),F(3,2),F(1)])
    overlap=overlaps_exact(rects)
    assert overlap == {
        'union': F(4), 'sum_area': F(29,4),
        'overcount': F(13,4), 'moment2': F(63,4),
        'cs_lower_bound': F(841,252)
    }
    assert boxes_pairwise_overlap_but_no_common()
    assert are_pairwise_intersecting([(F(0),F(1,2)), (F(1,2),F(1))])
    assert interval_intersection([(F(0),F(1,2)), (F(1,2),F(1))])==(F(1,2),F(1,2))
    assert interval_intersection([(F(0),F(1,3)), (F(2,3),F(1))]) is None
    return certificate()


def main() -> None:
    ap=argparse.ArgumentParser()
    ap.add_argument('--write',action='store_true',help='write deterministic exact certificate')
    ap.add_argument('--verify',action='store_true',help='require existing certificate to match')
    args=ap.parse_args()
    cert=verify_core()
    target=Path(__file__).resolve().parent.parent/'certificates'/'exact_demo.json'
    content=render(cert)
    if args.write:
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(content)
        print('CERTIFICATE_WRITTEN', target)
    if args.verify:
        if not target.exists() or target.read_bytes()!=content:
            raise SystemExit('CERTIFICATE_MISMATCH')
        print('CERTIFICATE_VERIFIED', target)
    print('EXACT_RATIONAL_CORE_OK')

if __name__=='__main__':
    main()
