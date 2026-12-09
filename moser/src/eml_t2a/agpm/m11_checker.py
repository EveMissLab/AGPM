"""AGPM-M11 independent bounded cost-aware plan/checker.

Never imports m11_planner or m10_tree. Regenerates evaluated candidates by
M10's independently implemented checker, not a producer's stage calculator.
The cost policy is a *replayable proxy model*, not a benchmark guarantee.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from fractions import Fraction as Q
from .m10_checker import (_input, _all_orders, _run_one, _expected_transport,
                          _no_tree, _is_dict, _check_m5, _q, _at_point, _whole)

SCHEMA = 'agpm-m11-cost-aware-bounded-plan-v1'
SCOPE = 'RATIONAL_AFFINE_2_TO_4_REAL_FIBERS_PLAN_PORTFOLIO_NO_RH'
PROXY = 'ROWS_PLUS_FM_PAIRS_PLUS_CEIL_COEFF_BITS_DIV_64'
CLAIMS = {
    'PROJECT': 'EXACT_BOUNDED_PREFIX_PROJECTION_ONLY',
    'ALL_BASE': 'ALL_BASE_PREFIX_PROVED',
    'NO_BASE': 'ALL_BASE_PREFIX_IMPOSSIBLE_PROVED',
    'SOURCE_POINT': 'EXISTS_BASE_PREFIX_PROVED',
}

@dataclass(frozen=True)
class M11Verification:
    accepted: bool
    verdict: str
    detail: str


def _work(metric):
    return metric['total_rows'] + metric['fm_pairs'] + (metric['coefficient_bits'] + 63) // 64


def _choose(probes, legal_count, limit, horizon):
    passed = [p for p in probes if p['status'] == 'EXACT']
    baseline = probes[0] if probes[0]['status'] == 'EXACT' else None
    spent = sum(p['work_units'] for p in passed)
    fails = sum(p['status'] != 'EXACT' for p in probes)
    chosen = None
    outcome = 'NO_CERTIFIED_PLAN'
    net = None
    if passed:
        candidate = min(passed, key=lambda p: (p['work_units'],p['cost']['peak_rows'],tuple(p['order'])))
        if baseline is None:
            chosen = candidate
            outcome = 'BUDGET_FALLBACK_NO_SAVINGS_CLAIM'
        elif candidate['work_units'] < baseline['work_units'] and not fails and horizon * (baseline['work_units'] - candidate['work_units']) > spent:
            chosen = candidate
            outcome = 'PROXY_AMORTIZED_ALTERNATIVE'
        else:
            chosen = baseline
            outcome = 'BASELINE_NO_CERTIFIED_PAYBACK'
        if baseline is not None:
            net = horizon * baseline['work_units'] - (spent + horizon * chosen['work_units'])
    return {
        'decision': outcome,
        'selected_order': None if chosen is None else chosen['order'],
        'probed': len(probes), 'legal_count': legal_count,
        'probe_cap': limit, 'reuse_horizon_assumption': horizon,
        'search_units': spent,
        'baseline_units': None if baseline is None else baseline['work_units'],
        'selected_units': None if chosen is None else chosen['work_units'],
        'net_proxy_units_after_search': net,
        'global_optimality_claim': False, 'wall_time_speedup_claim': False,
        'budget_failure_count': fails,
    }


def _all_rows_true(rows, box):
    for r in rows:
        if not _whole(tuple(Q(x) for x in r['coeffs']), Q(r['bias']),r['relation'], box):
            return False
    return True


def verify_m11_certificate(record):
    try:
        required=('schema','scope','source','prefix','mode','search_depth','policy','probes',
                  'selection','stages','claim','proof','witness','transport','assurance')
        if not _is_dict(record,required):raise ValueError('unexpected record fields')
        if record['schema']!=SCHEMA or record['scope']!=SCOPE or \
           record['assurance']!='BOUNDED_EXACT_RULES_PROXY_COST_NOT_MACHINE_FORMALIZED':
            raise ValueError('M11 schema or scope incompatible')
        if len(json.dumps(record,sort_keys=True,ensure_ascii=False))>1_500_000:
            raise ValueError('M11 record exceeds byte limit')
        box,intervals,source_rows=_input(record['source'])
        prefix=record['prefix']; k=len(intervals)
        if type(prefix) is not str or len(prefix)!=k or any(x not in 'EA' for x in prefix):
            raise ValueError('quantifier prefix invalid')
        mode=record['mode']; depth=record['search_depth']
        if type(mode) is not str or mode not in CLAIMS or type(depth) is not int or not 0<=depth<=2:
            raise ValueError('mode/depth unsupported')
        if record['transport']!=_expected_transport(k):
            raise ValueError('M10 symbolic transport corrupted')
        policy=record['policy']
        if not _is_dict(policy,('strategy','requested_probes','reuse_horizon','proxy')):
            raise ValueError('M11 policy shape invalid')
        strategy=policy['strategy']; request=policy['requested_probes']; horizon=policy['reuse_horizon']
        if type(strategy) is not str or strategy not in ('DIRECT','BUDGETED') or \
           type(request) is not int or not 1<=request<=8 or \
           type(horizon) is not int or not 1<=horizon<=10000 or policy['proxy']!=PROXY:
            raise ValueError('M11 policy unlicensed')
        legal=_all_orders(prefix)
        limit=min(len(legal),1 if strategy=='DIRECT' or horizon==1 else request)
        probes=record['probes']
        if type(probes) is not list or len(probes)!=limit:
            raise ValueError('probe count mismatch')
        trace={}
        expected=[]
        for order in legal[:limit]:
            try:
                stages,metric=_run_one(source_rows,intervals,prefix,order,len(box))
                expected.append({'order':list(order),'status':'EXACT','cost':metric,
                                 'work_units':_work(metric)})
                trace[order]=stages
            except ValueError as exc:
                if 'budget' not in str(exc):raise
                expected.append({'order':list(order),'status':'BUDGET_EXCEEDED',
                                 'cost':None,'work_units':None})
        if probes!=expected:raise ValueError('M11 probes fail independent exact replay')
        choice=_choose(expected,len(legal),limit,horizon)
        if choice!=record['selection']:raise ValueError('M11 amortized decision or ledger forged')
        chosen=choice['selected_order']
        stages=None if chosen is None else trace[tuple(chosen)]
        if record['stages']!=stages:
            raise ValueError('M11 selected elimination trace does not match independent checker')
        claim=record['claim']; p=record['proof']; witness=record['witness']
        if claim=='UNKNOWN':
            if p is not None or witness is not None:
                raise ValueError('UNKNOWN has unsupported proof')
            return M11Verification(True,'UNRESOLVED_ONLY',
                                   'bounded plan may exist; no original theorem certified')
        if stages is None or claim!=CLAIMS[mode]:
            raise ValueError('unlicensed proof claim or no exact selected projection')
        projected=stages[-1]['rows']
        if mode=='PROJECT':
            valid=witness is None and _is_dict(p,('rule',)) and p['rule']=='CERTIFIED_PREFIX_PROJECTION_ONLY'
        elif mode=='ALL_BASE':
            valid=witness is None and _is_dict(p,('rule','m5')) and p['rule']=='ALL_SOURCE_FULL' and \
                  _all_rows_true(projected,box) and _check_m5(p['m5'],record['source'],box,'FULL_PROVED')
        elif mode=='NO_BASE':
            valid=witness is None and _no_tree(p,record['source'],box,projected,depth,[0])
        else: # SOURCE_POINT
            valid=False
            if _is_dict(witness,('base',)) and type(witness['base']) is list and len(witness['base'])==len(box) and \
               _is_dict(p,('rule','m5')) and p['rule']=='SOURCE_WITNESS':
                v=tuple(_q(x) for x in witness['base'])
                if [str(x) for x in v]==witness['base']:
                    valid=all(a<=x<b for x,(a,b) in zip(v,box)) and \
                          all(_at_point(tuple(Q(x) for x in r['coeffs']),Q(r['bias']),r['relation'],v)
                              for r in projected) and \
                          _check_m5(p['m5'],record['source'],box,'WITNESS_PROVED',v)
        if not valid:raise ValueError('M11 original source proof rule rejected')
        return M11Verification(True,'ACCEPTED_M11_'+claim,
                               'selected exact projection and bounded source proof checked; optimizer not proven globally optimal')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,
            RecursionError,AssertionError,AttributeError) as exc:
        return M11Verification(False,'REJECTED',str(exc))
