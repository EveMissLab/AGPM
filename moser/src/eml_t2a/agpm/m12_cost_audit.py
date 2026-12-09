"""AGPM-M12 additive producer: deterministic cross-policy *proxy* cost audit.

Numerical runtime is deliberately NOT part of the canonical receipt. It belongs
in optional environment-dependent profile_agpm_m12.py observations.
"""
from __future__ import annotations

import hashlib
import json
from .m10_tree import make_m10_certificate
from .m11_planner import make_m11_certificate

SCHEMA = 'agpm-m12-cross-strategy-cost-audit-v1'
SCOPE = 'RATIONAL_AFFINE_BOUNDED_SAME_SOURCE_THREE_POLICIES_NO_RH'
METHODS = ('DIRECT', 'BUDGETED', 'EXHAUSTIVE')
PROXY = 'ROWS_PLUS_FM_PAIRS_PLUS_CEIL_COEFF_BITS_DIV_64'
MAX_RECEIPT_BYTES = 3_000_000


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=False, allow_nan=False).encode('utf-8')


def _unit(metric):
    return metric['total_rows'] + metric['fm_pairs'] + (metric['coefficient_bits']+63)//64


def _break_even(search, direct, alternative):
    """First positive integer H with S + H*A < H*D; None if impossible."""
    if direct is None or alternative is None or alternative >= direct:
        return None
    return search // (direct - alternative) + 1


def _costs(direct, budget, exhaustive, horizon):
    """Only a deterministic surrogate. Not wall-time, bytes, or energy."""
    d = direct['selection']
    b = budget['selection']
    x = exhaustive
    plans = x['plans']
    eligible = [p for p in plans if p['status']=='EXACT']
    selected = None
    if x['selected_order'] is not None:
        matching = [p for p in eligible if p['order']==x['selected_order']]
        if len(matching)!=1:
            raise ValueError('exhaustive selected plan missing from its summaries')
        selected = _unit(matching[0]['cost'])
    search_x = sum(_unit(p['cost']) for p in eligible)
    direct_units = d['selected_units']
    budget_units = b['selected_units']
    if b['reuse_horizon_assumption']!=horizon or d['reuse_horizon_assumption']!=horizon:
        raise ValueError('reuse horizon mismatch')
    rows = {
        'DIRECT': {'planning_units':0, 'execution_units_per_query':direct_units,
                   'model_total_units':None if direct_units is None else horizon*direct_units,
                   'legal_plans_inspected':d['probed']},
        'BUDGETED':{'planning_units':b['search_units'], 'execution_units_per_query':budget_units,
                    'model_total_units':None if budget_units is None else b['search_units']+horizon*budget_units,
                    'legal_plans_inspected':b['probed']},
        'EXHAUSTIVE':{'planning_units':search_x, 'execution_units_per_query':selected,
                      'model_total_units':None if selected is None else search_x+horizon*selected,
                      'legal_plans_inspected':len(plans)},
    }
    compatible = all(v['model_total_units'] is not None for v in rows.values())
    best = (min(METHODS, key=lambda s:(rows[s]['model_total_units'],METHODS.index(s)))
            if compatible else None)
    return {
        'proxy_type':PROXY,
        'reuses_hypothetical':horizon,
        'observations':rows,
        'all_routes_have_exact_selected_plan':compatible,
        'least_modeled_cost_if_comparable':best,
        'budget_vs_direct_breakeven_reuses':_break_even(b['search_units'],direct_units,budget_units),
        'exhaustive_vs_direct_breakeven_reuses':_break_even(search_x,direct_units,selected),
        'budget_model_better_than_direct':None if not compatible else
             rows['BUDGETED']['model_total_units'] < rows['DIRECT']['model_total_units'],
        'exhaustive_model_better_than_direct':None if not compatible else
             rows['EXHAUSTIVE']['model_total_units'] < rows['DIRECT']['model_total_units'],
        'modeled_totals_are_measured_time':False,
        'global_optimality_claim':False,
        'end_to_end_speedup_claim':False,
    }


def make_m12_receipt(formula, *, base_axes, fiber_intervals, cells, constraints=(),
                     prefix='EEE', mode='PROJECT', depth=1, pi_terms=12,
                     base_point=None, reuse_horizon=16, probe_limit=4):
    if type(reuse_horizon) is not int or not 1<=reuse_horizon<=10000:
        raise ValueError('invalid reuse horizon')
    if type(probe_limit) is not int or not 1<=probe_limit<=8:
        raise ValueError('invalid probe limit')
    if mode not in ('PROJECT','ALL_BASE','NO_BASE','SOURCE_POINT'):
        raise ValueError('M12 only compares the common M10/M11 proof modes')
    params = dict(base_axes=base_axes, fiber_intervals=fiber_intervals,
                  cells=cells, constraints=constraints, prefix=prefix,
                  mode=mode, depth=depth, pi_terms=pi_terms, base_point=base_point)
    direct = make_m11_certificate(formula, **params, policy='DIRECT',
                                  probe_limit=1, reuse_horizon=reuse_horizon)
    budget = make_m11_certificate(formula, **params, policy='BUDGETED',
                                  probe_limit=probe_limit, reuse_horizon=reuse_horizon)
    exhaustive = make_m10_certificate(formula, **params)
    if direct['source']!=budget['source'] or direct['source']!=exhaustive['source']:
        raise ValueError('three policies do not encode the same source')
    cost = _costs(direct,budget,exhaustive,reuse_horizon)
    result = {
        'schema':SCHEMA,'scope':SCOPE,'input_fingerprint_sha256':hashlib.sha256(canonical({
            'source':direct['source'],'prefix':prefix,'mode':mode,'depth':depth,
        })).hexdigest(),
        'context':{'prefix':prefix,'mode':mode,'search_depth':depth,
                   'probe_limit':probe_limit,'reuse_horizon':reuse_horizon},
        'methods':{'DIRECT':direct,'BUDGETED':budget,'EXHAUSTIVE':exhaustive},
        'audit':cost,
        'status':'DETERMINISTIC_FINITE_PROXY_AUDIT_ONLY',
        'scope_guards':{'rh_grh_proved':False,'lean_machine_checked':False,
                        'measured_runtime_claim':False,'physical_performance_inference':False,
                        'unknown_is_proof':False},
    }
    if len(canonical(result))>MAX_RECEIPT_BYTES:
        raise ValueError('M12 receipt exceeds size budget')
    return result
