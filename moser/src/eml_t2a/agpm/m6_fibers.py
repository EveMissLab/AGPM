"""AGPM-M6 bounded finite-fiber quantifier certificate *producer*.

This is NOT quantifier elimination over a continuum of y values.
Free/base variables range continuously over a rational half-open box;
the final quantified coordinate ranges ONLY over an explicit finite set F.
All atomic geometry remains in the first two free variables.

The independent M6 checker never imports this module.
"""
from __future__ import annotations
from fractions import Fraction as F
from .m1_formula import validate_expr, encode
from .m3_types import check_cells
from .m5_search import LinearBound, make_m5_certificate

SCHEMA = 'agpm-m6-finite-fiber-quantifiers-v1'
SCOPE = 'CONTINUOUS_RATIONAL_BASE_FINITE_EXPLICIT_LAST_AXIS_FIBER_NO_RH'
MAX_BASE_DIM = 5
MAX_FIBERS = 8
MAX_SPLIT_DEPTH = 3
MAX_NODES = 63
MODES = ('ALL_PAIR', 'NO_PAIR', 'SOME_PAIR', 'SOME_ALL', 'ALL_SOME')
CLAIM = {
    'ALL_PAIR': 'ALL_BASE_ALL_FIBERS_PROVED',
    'NO_PAIR': 'ALL_BASE_NO_FIBER_PROVED',
    'SOME_PAIR': 'EXISTS_PAIR_PROVED',
    'SOME_ALL': 'EXISTS_BASE_ALL_FIBERS_PROVED',
    'ALL_SOME': 'ALL_BASE_SOME_FIBER_PROVED',
}


def _fraction(value):
    if type(value) is not F or value.numerator.bit_length() > 256 or value.denominator.bit_length() > 256:
        raise ValueError('M6 requires bounded exact Fraction, floats forbidden')
    return value


def _validate(base_axes, fibers, constraints, formula, cells, pi_terms, depth):
    if type(base_axes) not in (list, tuple) or not 2 <= len(base_axes) <= MAX_BASE_DIM:
        raise ValueError('M6 base dimension must be 2..5')
    result = []
    for pair in base_axes:
        if type(pair) not in (tuple, list) or len(pair) != 2:
            raise ValueError('bad half-open free-axis interval')
        lo, hi = map(_fraction, pair)
        if lo >= hi:
            raise ValueError('empty free-axis interval')
        result.append((lo, hi))
    if type(fibers) not in (tuple, list) or not 1 <= len(fibers) <= MAX_FIBERS:
        raise ValueError('must declare nonempty finite fiber domain')
    if any(type(y) is not F for y in fibers):
        raise ValueError('fibers must be exact rational')
    fibers = tuple(_fraction(y) for y in fibers)
    if tuple(sorted(set(fibers))) != fibers:
        raise ValueError('fiber domain must be strictly increasing with no repetitions')
    if type(constraints) not in (list, tuple) or len(constraints) > 24:
        raise ValueError('too many source affine constraints')
    constraints = tuple(constraints)
    for bound in constraints:
        if type(bound) is not LinearBound or len(bound.coeffs) != len(result)+1:
            raise ValueError('source constraint dimension must include quantified last axis')
    validate_expr(formula, 2)
    cells = check_cells(cells)
    if len(cells) > 8:
        raise ValueError('too many M6 source microcells')
    if type(pi_terms) is not int or not 1 <= pi_terms <= 32:
        raise ValueError('pi precision budget out of scope')
    if type(depth) is not int or not 0 <= depth <= MAX_SPLIT_DEPTH:
        raise ValueError('search depth out of scope')
    return tuple(result), fibers, constraints, tuple(cells)


def _substitute(constraints, y):
    """Exact substitution of last coordinate into the affine source language."""
    return tuple(LinearBound(c.coeffs[:-1], c.bias+c.coeffs[-1]*y, c.relation)
                 for c in constraints)


def _m5(formula, box, cells, constraints, y, terms, mode, point=None, depth=0):
    return make_m5_certificate(formula, axes=box, cells=cells,
        constraints=_substitute(constraints, y), mode=mode,
        witness=point, depth=depth, pi_terms=terms)


def _endpoints(constraints, fibers, box):
    """Untrusted candidate cuts from one-variable affine roots, not proof rules."""
    candidates = set()
    for y in fibers:
        for c in constraints:
            nonzero = [i for i,a in enumerate(c.coeffs[:-1]) if a != 0]
            if len(nonzero) == 1:
                axis = nonzero[0]
                cut = -(c.bias+c.coeffs[-1]*y) / c.coeffs[axis]
                if box[axis][0] < cut < box[axis][1]:
                    candidates.add((axis, cut))
    return sorted(candidates, key=lambda a: (a[0],a[1]))


def _split(box, axis, cut):
    left = list(box); right = list(box)
    left[axis] = (box[axis][0],cut)
    right[axis] = (cut,box[axis][1])
    return tuple(left),tuple(right)


def _cover(formula, box, cells, constraints, fibers, terms, depth, nodes):
    nodes[0] += 1
    if nodes[0] > MAX_NODES:
        return None
    # A single finite fiber value proves ∀ x∈box ∃ y∈F, if full across box.
    for y in fibers:
        c = _m5(formula,box,cells,constraints,y,terms,'FULL')
        if c['claim'] == 'FULL_PROVED':
            return {'rule':'CONSTANT_FIBER_SECTION','fiber':str(y),'m5':c}
    if depth == 0:
        return None
    for axis,cut in _endpoints(constraints,fibers,box):
        left,right = _split(box,axis,cut)
        l = _cover(formula,left,cells,constraints,fibers,terms,depth-1,nodes)
        if l is None:
            continue
        r = _cover(formula,right,cells,constraints,fibers,terms,depth-1,nodes)
        if r is not None:
            return {'rule':'SPLIT_COVER','axis':axis,'cut':str(cut),'left':l,'right':r}
    return None


def make_m6_certificate(formula, *, base_axes, fibers, cells, constraints=(),
                        mode='ALL_SOME', depth=2, pi_terms=12,
                        point=None, selected_fiber=None):
    box,fibers,constraints,cells = _validate(base_axes,fibers,constraints,formula,cells,pi_terms,depth)
    if type(mode) is not str or mode not in MODES:
        raise ValueError('unknown quantified task')
    if point is not None:
        if type(point) not in (tuple,list) or len(point) != len(box):
            raise ValueError('base witness dimension mismatch')
        point = tuple(map(_fraction,point))
    if mode in ('SOME_PAIR','SOME_ALL'):
        if point is None:
            raise ValueError('existential base point must be supplied')
    elif point is not None:
        raise ValueError('base point is only permitted for existential-base modes')
    if mode=='SOME_PAIR':
        if type(selected_fiber) is not F or selected_fiber not in fibers:
            raise ValueError('selected fiber must belong to explicit finite domain')
    elif selected_fiber is not None:
        raise ValueError('unexpected selected fiber')
    proof=None; witness=None
    if mode in ('ALL_PAIR','NO_PAIR'):
        m5_mode = 'FULL' if mode=='ALL_PAIR' else 'EMPTY'
        needed = 'FULL_PROVED' if mode=='ALL_PAIR' else 'EMPTY_PROVED'
        records=[]
        for y in fibers:
            cert=_m5(formula,box,cells,constraints,y,pi_terms,m5_mode,depth=depth)
            if cert['claim'] != needed:
                break
            records.append({'fiber':str(y),'m5':cert})
        if len(records)==len(fibers):
            proof={'rule':'FINITE_FIBER_ALL' if mode=='ALL_PAIR' else 'FINITE_FIBER_NONE',
                   'records':records}
    elif mode=='SOME_PAIR':
        cert=_m5(formula,box,cells,constraints,selected_fiber,pi_terms,'WITNESS',point=point)
        if cert['claim']=='WITNESS_PROVED':
            witness={'base_point':[str(x) for x in point], 'fiber':str(selected_fiber)}
            proof={'rule':'EXPLICIT_PAIR_WITNESS','m5':cert}
    elif mode=='SOME_ALL':
        records=[]
        for y in fibers:
            cert=_m5(formula,box,cells,constraints,y,pi_terms,'WITNESS',point=point)
            if cert['claim']!='WITNESS_PROVED':
                break
            records.append({'fiber':str(y),'m5':cert})
        if len(records)==len(fibers):
            witness={'base_point':[str(x) for x in point]}
            proof={'rule':'SAME_BASE_WITNESS_ALL_FIBERS','records':records}
    else:
        proof=_cover(formula,box,cells,constraints,fibers,pi_terms,depth,[0])
    claim=CLAIM[mode] if proof is not None else 'UNKNOWN'
    return {
        'schema':SCHEMA,'scope':SCOPE,'finite_fiber_only':True,
        'source':{
            'base_axes':[[str(lo),str(hi)] for lo,hi in box],
            'fiber_values':[str(y) for y in fibers],
            'formula':encode(formula),
            'microcells':[c.record() for c in cells],
            'constraints':[c.record() for c in constraints],
            'pi_terms':pi_terms,
            'quantified_axis':'LAST_AXIS_EXPLICIT_FINITE_SET',
        },
        'mode':mode,'search_depth':depth,'claim':claim,
        'witness':witness,'proof':proof,
        'transport':{
            'rule':'SYMBOLIC_H_TIMES_ID_ON_BASE_ONLY',
            'domain':'OPEN_DISC_X_REMAINING_BASE_AXES_X_FINITE_FIBER',
            'numeric_target_coordinates':None,
            'added_boundary_witness':False,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'global_continuous_fiber_claim':False,
            'homeomorphism_lemma':'AGPM_04_AND_09_PAPER_PROOF_NOT_LEAN_CHECKED',
        },
    }
