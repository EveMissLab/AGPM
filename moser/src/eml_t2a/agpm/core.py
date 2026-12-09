"""AGPM-M0: exact rational cells and conservative pi-annulus certificates.

Status scope is GEOMETRIC only. No unproved conjecture claims.
Portable Python 3.10+, stdlib-only. All coordinate inputs are rational.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from fractions import Fraction as F
from typing import Sequence


@dataclass(frozen=True)
class RationalBox:
    """Cartesian cell; each interval is half-open [lo, hi)."""
    axes: tuple[tuple[F, F], ...]

    def __post_init__(self):
        if not self.axes or any(lo >= hi for lo, hi in self.axes):
            raise ValueError("box requires nonempty [lo, hi) axes")

    def contains(self, point: Sequence[F]) -> bool:
        return len(point) == len(self.axes) and all(
            lo <= x < hi for x, (lo, hi) in zip(point, self.axes)
        )


@dataclass(frozen=True)
class PiInterval:
    lower: F
    upper: F
    terms: int

    def __post_init__(self):
        if not (0 < self.lower < self.upper):
            raise ValueError("invalid certified pi interval")


@dataclass(frozen=True)
class GeoCertificate:
    status: str  # EMPTY_PROVED | FULL_PROVED | WITNESS_PROVED | UNKNOWN | REJECTED
    claim: str
    reason: str
    payload: dict[str, str]

    def as_record(self) -> dict:
        return asdict(self)


def _atan_interval_inv(q: int, terms: int) -> tuple[F, F]:
    """Alternating Taylor bound for arctan(1/q), q>1, terms>=1."""
    if q <= 1 or terms < 1:
        raise ValueError("q>1 and terms>=1 required")
    s = F(0)
    for k in range(terms):
        t = F(1, (2*k+1)*q**(2*k+1))
        s += t if k % 2 == 0 else -t
    next_t = F(1, (2*terms+1)*q**(2*terms+1))
    remainder = next_t if terms % 2 == 0 else -next_t
    return (min(s, s+remainder), max(s, s+remainder))


def certified_pi(terms: int = 12) -> PiInterval:
    """Machin identity pi=16 atan(1/5)-4 atan(1/239), exact rational bounds."""
    a_lo, a_hi = _atan_interval_inv(5, terms)
    b_lo, b_hi = _atan_interval_inv(239, terms)
    return PiInterval(16*a_lo-4*b_hi, 16*a_hi-4*b_lo, terms)


def grid_index(point: Sequence[F], base: Sequence[F], step: Sequence[F], level: int) -> tuple[int,...]:
    if level < 0 or len(point) != len(base) or len(point) != len(step):
        raise ValueError("invalid grid dimensionality or level")
    if any(h <= 0 for h in step):
        raise ValueError("grid step must be positive")
    return tuple(int(((x-b)*2**level)//h) for x,b,h in zip(point,base,step))


def grid_box(key: Sequence[int], base: Sequence[F], step: Sequence[F], level: int) -> RationalBox:
    if level < 0 or len(key)!=len(base) or len(key)!=len(step) or any(h<=0 for h in step):
        raise ValueError("invalid grid parameters")
    axes=[]
    for k,b,h in zip(key,base,step):
        lo = b+F(k)*h/2**level
        hi = b+F(k+1)*h/2**level
        axes.append((lo,hi))
    return RationalBox(tuple(axes))


def _point_radius_squared(point: Sequence[F], center: Sequence[F]) -> F:
    if len(point)!=len(center):
        raise ValueError("center must match point dimension")
    return sum(((x-c)**2 for x,c in zip(point,center)), F(0))


def _closure_squared_radial_bounds(box: RationalBox, center: Sequence[F]) -> tuple[F,F]:
    """Safe radial bounds; uses CLOSED cell hull, never asserts endpoint attainment."""
    if len(box.axes)!=2 or len(center)!=2:
        raise ValueError("M0 annular bounds require exactly 2 coordinates")
    lo_sq=F(0); hi_sq=F(0)
    for (lo,hi),c in zip(box.axes,center):
        if c < lo:
            dmin=lo-c
        elif c > hi:
            dmin=c-hi
        else:
            dmin=F(0)
        dmax=max(abs(lo-c),abs(hi-c))
        lo_sq+=dmin*dmin; hi_sq+=dmax*dmax
    return lo_sq,hi_sq


def _common(n:int, pi: PiInterval) -> tuple[F,F,F,F]:
    if n<0:
        raise ValueError("shell index must be nonnegative")
    return n*pi.lower, n*pi.upper, (n+1)*pi.lower, (n+1)*pi.upper


def outer_box_shell(box: RationalBox, center: Sequence[F], n: int, pi: PiInterval) -> GeoCertificate:
    """Whole-box conservative proof relative to outer shell [n*pi,(n+1)*pi)."""
    dmin,dmax=_closure_squared_radial_bounds(box,center)
    inner_lo,inner_hi,outer_lo,outer_hi=_common(n,pi)
    evidence={'d2_lower':str(dmin),'d2_upper':str(dmax),'n':str(n),'pi_terms':str(pi.terms)}
    if dmax < inner_lo**2:
        return GeoCertificate('EMPTY_PROVED','box ∩ outer annulus = ∅', 'entire closed hull strictly inside inner boundary',evidence)
    if dmin >= outer_hi**2:
        return GeoCertificate('EMPTY_PROVED','box ∩ outer annulus = ∅', 'entire closed hull at or beyond outer boundary',evidence)
    if dmin >= inner_hi**2 and dmax < outer_lo**2:
        return GeoCertificate('FULL_PROVED','box ⊆ outer annulus', 'entire closed hull satisfies both radial conditions',evidence)
    return GeoCertificate('UNKNOWN','box ∩ outer annulus', 'radial hull insufficient; refine or provide exact witness',evidence)


def outer_point_shell(point: Sequence[F], center: Sequence[F], n: int, pi: PiInterval) -> GeoCertificate:
    """Rational point membership decision: a proved YES/NO or UNKNOWN."""
    if len(point)!=2 or len(center)!=2:
        raise ValueError('M0 requires two-dimensional rational points')
    d2=_point_radius_squared(point,center)
    inner_lo,inner_hi,outer_lo,outer_hi=_common(n,pi)
    evidence={'point':repr(tuple(str(x) for x in point)), 'd2':str(d2),'n':str(n),'pi_terms':str(pi.terms)}
    if d2 < inner_lo**2 or d2 >= outer_hi**2:
        return GeoCertificate('EMPTY_PROVED','point ∉ outer annulus','exact squared radius separated from pi-bound',evidence)
    if d2 >= inner_hi**2 and d2 < outer_lo**2:
        return GeoCertificate('WITNESS_PROVED','point ∈ outer annulus','exact squared radius falls within certified interval',evidence)
    return GeoCertificate('UNKNOWN','point ∈ outer annulus','near boundary; pi bound does not decide',evidence)


def witness_in_box_outer(point: Sequence[F], box: RationalBox, center: Sequence[F], n:int, pi:PiInterval)->GeoCertificate:
    if not box.contains(point):
        return GeoCertificate('REJECTED','point ∈ box ∩ outer annulus','source point not in half-open box',{})
    c=outer_point_shell(point,center,n,pi)
    if c.status=='WITNESS_PROVED':
        return GeoCertificate('WITNESS_PROVED','box ∩ outer annulus ≠ ∅','one exact rational point satisfies BOTH predicates',c.payload)
    return GeoCertificate('UNKNOWN','box ∩ outer annulus ≠ ∅','provided point did not receive a positive annulus certificate',c.payload)


def _inner_radius_bounds(n:int, R:F, pi:PiInterval)->tuple[F,F]:
    if n<0 or R<=0:
        raise ValueError('inner shell n>=0 and R>0')
    # r_n=R*(1-pi^-n) is increasing in pi for n>0.
    return (R*(1-pi.lower**(-n)), R*(1-pi.upper**(-n)))


def inner_point_shell(point: Sequence[F],center:Sequence[F],R:F,n:int,pi:PiInterval)->GeoCertificate:
    """Certified rational point membership in bounded inner shell [r_n,r_(n+1))."""
    if len(point)!=2 or len(center)!=2:
        raise ValueError('M0 requires two-dimensional rational points')
    d2=_point_radius_squared(point,center)
    rlo,rhi=_inner_radius_bounds(n,R,pi)
    rnext_lo,rnext_hi=_inner_radius_bounds(n+1,R,pi)
    evidence={'point':repr(tuple(str(x) for x in point)),'d2':str(d2),'R':str(R),'n':str(n),'pi_terms':str(pi.terms)}
    if d2 < rlo**2 or d2 >= rnext_hi**2:
        return GeoCertificate('EMPTY_PROVED','point ∉ inner annulus','certified radial separation',evidence)
    if d2 >= rhi**2 and d2 < rnext_lo**2:
        return GeoCertificate('WITNESS_PROVED','point ∈ inner annulus','certified radial containment',evidence)
    return GeoCertificate('UNKNOWN','point ∈ inner annulus','near boundary; no unsupported membership claim',evidence)
