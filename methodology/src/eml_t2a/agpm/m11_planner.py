"""AGPM-M11: budgeted cost-aware plan *candidate* producer.

This file does not make a claim of global optimality or physical runtime gain.
M10 affine/FM arithmetic is reused; separate m11_checker rebuilds reductions
through M10's independent implementation and checks the proposed policy.
"""
from __future__ import annotations

import json
from fractions import Fraction as F
from .m1_formula import encode, validate_expr
from .m3_types import check_cells
from .m5_search import LinearBound
from .m7_continuum import _axes, _pair, _q, _all, _point_satisfies
from .m10_tree import (M10Affine, _bounded, _calc_plan, _plans,
                       _m5, _search_no, _transport)

SCHEMA = 'agpm-m11-cost-aware-bounded-plan-v1'
SCOPE = 'RATIONAL_AFFINE_2_TO_4_REAL_FIBERS_PLAN_PORTFOLIO_NO_RH'
MAX_PROBES = 8
MAX_HORIZON = 10000
MAX_INPUT = 12
MAX_RECEIPT_BYTES = 1_500_000
PROXY = 'ROWS_PLUS_FM_PAIRS_PLUS_CEIL_COEFF_BITS_DIV_64'
MODES = {
    'PROJECT': 'EXACT_BOUNDED_PREFIX_PROJECTION_ONLY',
    'ALL_BASE': 'ALL_BASE_PREFIX_PROVED',
    'NO_BASE': 'ALL_BASE_PREFIX_IMPOSSIBLE_PROVED',
    'SOURCE_POINT': 'EXISTS_BASE_PREFIX_PROVED',
}


def _unit(metric):
    return metric['total_rows'] + metric['fm_pairs'] + (metric['coefficient_bits'] + 63) // 64


def _policy_result(probes, legal_count, probe_cap, horizon):
    # Deterministic policy; the search-cost gate is an *event proxy*, not timing.
    valid = [p for p in probes if p['status'] == 'EXACT']
    base = probes[0] if probes[0]['status'] == 'EXACT' else None
    search_units = sum(p['work_units'] for p in valid)
    failed = [p for p in probes if p['status'] != 'EXACT']
    chosen = None
    decision = 'NO_CERTIFIED_PLAN'
    estimated_net = None
    if valid:
        candidate = min(valid, key=lambda p: (p['work_units'], p['cost']['peak_rows'], tuple(p['order'])))
        if base is None:
            chosen = candidate
            decision = 'BUDGET_FALLBACK_NO_SAVINGS_CLAIM'
        elif candidate['work_units'] < base['work_units'] and not failed and horizon * (base['work_units'] - candidate['work_units']) > search_units:
            chosen = candidate
            decision = 'PROXY_AMORTIZED_ALTERNATIVE'
        else:
            chosen = base
            decision = 'BASELINE_NO_CERTIFIED_PAYBACK'
        if base is not None:
            estimated_net = horizon * base['work_units'] - (search_units + horizon * chosen['work_units'])
    return {
        'decision': decision,
        'selected_order': None if chosen is None else list(chosen['order']),
        'probed': len(probes),
        'legal_count': legal_count,
        'probe_cap': probe_cap,
        'reuse_horizon_assumption': horizon,
        'search_units': search_units,
        'baseline_units': None if base is None else base['work_units'],
        'selected_units': None if chosen is None else chosen['work_units'],
        'net_proxy_units_after_search': estimated_net,
        'global_optimality_claim': False,
        'wall_time_speedup_claim': False,
        'budget_failure_count': len(failed),
    }


def make_m11_certificate(formula, *, base_axes, fiber_intervals, cells, constraints=(),
                         prefix='EEE', mode='PROJECT', policy='BUDGETED', probe_limit=4,
                         reuse_horizon=16, depth=1, pi_terms=12, base_point=None):
    box = _axes(base_axes, low=2, high=4)
    if type(fiber_intervals) not in (list, tuple) or not 2 <= len(fiber_intervals) <= 4:
        raise ValueError('requires two to four bounded continuous real fibers')
    intervals = tuple(_pair(x) for x in fiber_intervals)
    k, d = len(intervals), len(box)
    validate_expr(formula, 2)
    cells = check_cells(cells)
    if not 1 <= len(cells) <= 8:
        raise ValueError('requires 1..8 source microcells')
    if type(prefix) is not str or len(prefix) != k or any(x not in 'EA' for x in prefix):
        raise ValueError('invalid mixed quantifier prefix')
    if type(mode) is not str or mode not in MODES:
        raise ValueError('unsupported M11 proof claim mode')
    if type(policy) is not str or policy not in ('DIRECT', 'BUDGETED'):
        raise ValueError('unsupported plan strategy')
    if type(probe_limit) is not int or not 1 <= probe_limit <= MAX_PROBES:
        raise ValueError('probe limit out of range')
    if type(reuse_horizon) is not int or not 1 <= reuse_horizon <= MAX_HORIZON:
        raise ValueError('reuse horizon out of scope')
    if type(depth) is not int or not 0 <= depth <= 2 or type(pi_terms) is not int or not 1 <= pi_terms <= 32:
        raise ValueError('depth or pi budget out of range')
    if type(constraints) not in (list, tuple) or len(constraints) > MAX_INPUT:
        raise ValueError('affine source input budget exceeded')
    raw_rows = []
    for c in constraints:
        if type(c) not in (LinearBound, M10Affine) or len(c.coeffs) != d + k:
            raise ValueError('affine arity or type mismatch')
        raw_rows.append((tuple(_bounded(x) for x in c.coeffs), _bounded(c.bias), c.relation))
    if not raw_rows:
        raw_rows = [((F(0),) * (d + k), F(0), 'le')]
    if (mode == 'SOURCE_POINT') != (base_point is not None):
        raise ValueError('source point required only for SOURCE_POINT')
    if base_point is not None:
        if type(base_point) not in (tuple, list) or len(base_point) != d:
            raise ValueError('wrong source witness arity')
        base_point = tuple(_q(x) for x in base_point)

    legal = _plans(prefix)
    requested = 1 if policy == 'DIRECT' or reuse_horizon == 1 else probe_limit
    limit = min(len(legal), requested)
    traces = {}
    probes = []
    for order in legal[:limit]:
        try:
            stages, metric = _calc_plan(raw_rows, intervals, prefix, order, d)
            probes.append({'order': list(order), 'status': 'EXACT',
                           'cost': metric, 'work_units': _unit(metric)})
            traces[order] = stages
        except ValueError as exc:
            if 'budget' not in str(exc):
                raise
            probes.append({'order': list(order), 'status': 'BUDGET_EXCEEDED',
                           'cost': None, 'work_units': None})
    decision = _policy_result(probes, len(legal), limit, reuse_horizon)
    order = decision['selected_order']
    stages = None if order is None else traces[tuple(order)]
    proof = None
    witness = None
    if stages is not None:
        projected = stages[-1]['rows']
        if mode == 'PROJECT':
            proof = {'rule': 'CERTIFIED_PREFIX_PROJECTION_ONLY'}
        elif mode == 'ALL_BASE':
            if all(_all(LinearBound(tuple(F(v) for v in rec['coeffs']),
                                    F(rec['bias']), rec['relation']), box) for rec in projected):
                m5 = _m5(formula, box, cells, pi_terms, 'FULL')
                if m5['claim'] == 'FULL_PROVED':
                    proof = {'rule': 'ALL_SOURCE_FULL', 'm5': m5}
        elif mode == 'NO_BASE':
            proof = _search_no(formula, box, cells, pi_terms, projected, depth, [0])
        elif mode == 'SOURCE_POINT':
            if all(a <= v < b for v, (a, b) in zip(base_point, box)) and all(
                _point_satisfies(LinearBound(tuple(F(t) for t in rec['coeffs']),
                                             F(rec['bias']), rec['relation']), base_point)
                for rec in projected
            ):
                m5 = _m5(formula, box, cells, pi_terms, 'WITNESS', base_point)
                if m5['claim'] == 'WITNESS_PROVED':
                    proof = {'rule': 'SOURCE_WITNESS', 'm5': m5}
                    witness = {'base': [str(v) for v in base_point]}
    source = {
        'base_axes': [[str(a), str(b)] for a, b in box],
        'fiber_intervals': [[str(a), str(b)] for a, b in intervals],
        'formula': encode(formula),
        'microcells': [c.record() for c in cells],
        'constraints': [{'coeffs': [str(x) for x in a], 'bias': str(b), 'relation': r}
                        for a, b, r in raw_rows],
        'pi_terms': pi_terms,
        'quantified_axes': 'CONTINUOUS_REAL_HALF_OPEN_SOURCE_ORDER',
    }
    record = {
        'schema': SCHEMA, 'scope': SCOPE, 'source': source,
        'prefix': prefix, 'mode': mode, 'search_depth': depth,
        'policy': {'strategy': policy, 'requested_probes': probe_limit,
                   'reuse_horizon': reuse_horizon, 'proxy': PROXY},
        'probes': probes, 'selection': decision,
        'stages': stages, 'claim': MODES[mode] if proof is not None else 'UNKNOWN',
        'proof': proof, 'witness': witness,
        'transport': _transport(k),
        'assurance': 'BOUNDED_EXACT_RULES_PROXY_COST_NOT_MACHINE_FORMALIZED',
    }
    if len(json.dumps(record, sort_keys=True, ensure_ascii=False)) > MAX_RECEIPT_BYTES:
        raise ValueError('M11 certificate byte budget exceeded')
    return record
