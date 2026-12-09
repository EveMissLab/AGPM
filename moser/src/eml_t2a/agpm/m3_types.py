"""AGPM-M3 canonical source-level microcell types (no proof claims).

Angular coordinate is a monotone *rational L1 projective chart*, not
an equal-angle arclength coordinate. Noncenter point directions are
partitioned into exact rational wedges. All microcells exclude center;
a distinct CENTER_POINT type represents it.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from typing import Union

SCHEMA = 'agpm-m3-rational-microcell-v1'
SCOPE = 'R2_RATIONAL_SOURCE_L1_ANGLE_PI_SHELL_NO_RH'
ANGULAR_SCHEME = 'L1_PROJECTIVE_CCW_NOT_EQUAL_ANGLE'
MAX_SHELL = 256
MAX_SUBDIVISION = 16


def rational_pair(pair):
    if type(pair) not in (tuple, list) or len(pair) != 2 or any(type(v) is not F for v in pair):
        raise TypeError('source coordinate must be a pair of Fraction values; no floats or implicit casts')
    return tuple(pair)


def _small_nonnegative_int(value, maximum, name):
    if type(value) is not int or not (0 <= value <= maximum):
        raise ValueError(f'{name} outside bounded M3 scope')


@dataclass(frozen=True)
class PiMicroCell:
    center: tuple[F, F]
    shell: int
    radial_level: int
    radial_index: int
    angular_level: int
    angular_index: int

    def __post_init__(self):
        rational_pair(self.center)
        _small_nonnegative_int(self.shell, MAX_SHELL, 'shell')
        _small_nonnegative_int(self.radial_level, MAX_SUBDIVISION, 'radial_level')
        _small_nonnegative_int(self.angular_level, MAX_SUBDIVISION, 'angular_level')
        _small_nonnegative_int(self.radial_index, (1 << self.radial_level)-1, 'radial_index')
        _small_nonnegative_int(self.angular_index, (1 << self.angular_level)-1, 'angular_index')

    def radial_coefficients(self) -> tuple[F, F]:
        div = 1 << self.radial_level
        return (F(self.shell) + F(self.radial_index, div),
                F(self.shell) + F(self.radial_index + 1, div))

    def angular_interval(self) -> tuple[F, F]:
        div = 1 << self.angular_level
        return F(self.angular_index, div), F(self.angular_index+1, div)

    def record(self):
        return dict(kind='PI_MICRO', center=list(map(str,self.center)),
                    shell=self.shell, radial_level=self.radial_level,
                    radial_index=self.radial_index, angular_level=self.angular_level,
                    angular_index=self.angular_index, angular_scheme=ANGULAR_SCHEME)


@dataclass(frozen=True)
class CenterPoint:
    center: tuple[F, F]

    def __post_init__(self):
        rational_pair(self.center)

    def record(self):
        return {'kind':'CENTER_POINT','center':list(map(str,self.center))}


Cell = Union[PiMicroCell, CenterPoint]


def _parse_fraction(value):
    if type(value) is not str or not 1 <= len(value) <= 100:
        raise ValueError('expected a bounded canonical rational string')
    # Fraction parses integers, n/d and decimal strings; only standard n/d is canonical.
    a = F(value)
    if value != str(a):
        raise ValueError('noncanonical rational; use Fraction string form')
    if a.numerator.bit_length() > 512 or a.denominator.bit_length() > 512:
        raise ValueError('M3 source rational exceeds local bit budget')
    return a


def _parse_center(obj):
    if type(obj) is not list or len(obj) != 2:
        raise ValueError('expected coordinate pair')
    return tuple(_parse_fraction(v) for v in obj)


def parse_cell(obj: dict) -> Cell:
    if type(obj) is not dict or 'kind' not in obj:
        raise ValueError('invalid cell record')
    if obj['kind'] == 'CENTER_POINT':
        if set(obj) != {'kind', 'center'}:
            raise ValueError('center record fields changed')
        cell = CenterPoint(_parse_center(obj['center']))
    elif obj['kind'] == 'PI_MICRO':
        if set(obj) != {'kind','center','shell','radial_level','radial_index',
                         'angular_level','angular_index','angular_scheme'}:
            raise ValueError('microcell record fields changed')
        if obj['angular_scheme'] != ANGULAR_SCHEME:
            raise ValueError('unsupported angle representation')
        cell = PiMicroCell(_parse_center(obj['center']), obj['shell'],
                           obj['radial_level'], obj['radial_index'],
                           obj['angular_level'], obj['angular_index'])
    else:
        raise ValueError('unknown cell kind')
    if cell.record() != obj:
        raise ValueError('not a canonical cell record')
    return cell


def parse_point(obj):
    return _parse_center(obj)


def _fraction_bit_budget(a):
    if a.numerator.bit_length() > 512 or a.denominator.bit_length() > 512:
        raise ValueError('source rational exceeds bit budget')


def check_cells(cells):
    if type(cells) not in (tuple, list) or not 1 <= len(cells) <= 24:
        raise ValueError('M3 expects 1..24 source cells')
    for cell in cells:
        if type(cell) not in (PiMicroCell, CenterPoint):
            raise ValueError('not an M3 source cell')
        for c in cell.center:
            _fraction_bit_budget(c)
    return tuple(cells)
