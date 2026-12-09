"""Independent M12 cost ledger checker: never imports M12 producer.

M10/M11 certificates are independently reconstructed by their already
separate checkers. The cross-policy ledger is independently recalculated here.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from .m10_checker import verify_m10_certificate
from .m11_checker import verify_m11_certificate

SCHEMA='agpm-m12-cross-strategy-cost-audit-v1'
SCOPE='RATIONAL_AFFINE_BOUNDED_SAME_SOURCE_THREE_POLICIES_NO_RH'
PROXY='ROWS_PLUS_FM_PAIRS_PLUS_CEIL_COEFF_BITS_DIV_64'
METHODS=('DIRECT','BUDGETED','EXHAUSTIVE')

@dataclass(frozen=True)
class M12Verification:
    accepted: bool
    verdict: str
    detail: str


def _exact_keys(obj,keys):
    return type(obj) is dict and set(obj)==set(keys)


def _encoded(obj):
    return json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')


def _unit(cost):
    if not _exact_keys(cost,('total_rows','peak_rows','coefficient_bits','fm_pairs')):
        raise ValueError('invalid cost vector shape')
    if any(type(v) is not int or v<0 for v in cost.values()):
        raise ValueError('cost vector must contain nonnegative integers')
    return cost['total_rows']+cost['fm_pairs']+(cost['coefficient_bits']+63)//64


def _payback(search,base,target):
    if base is None or target is None or target>=base:return None
    return search//(base-target)+1


def _audit(d,b,x,h):
    ds=d['selection'];bs=b['selection']
    if ds['reuse_horizon_assumption']!=h or bs['reuse_horizon_assumption']!=h:
        raise ValueError('horizon mismatch')
    exact=[p for p in x['plans'] if p['status']=='EXACT']
    ex_cost=None
    for p in exact:
        if p['order']==x['selected_order']:
            if ex_cost is not None:raise ValueError('duplicate exhaustive selected plan')
            ex_cost=_unit(p['cost'])
    if x['selected_order'] is not None and ex_cost is None:
        raise ValueError('exhaustive selected order missing')
    if x['selected_order'] is None and ex_cost is not None:
        raise ValueError('exhaustive selected order inconsistent')
    spending=sum(_unit(p['cost']) for p in exact)
    du=ds['selected_units'];bu=bs['selected_units']
    if du is not None and (type(du) is not int or du<0):raise ValueError('bad direct cost')
    if bu is not None and (type(bu) is not int or bu<0):raise ValueError('bad budget cost')
    if type(bs['search_units']) is not int or bs['search_units']<0:
        raise ValueError('bad budget planning cost')
    observed={
        'DIRECT':{'planning_units':0,'execution_units_per_query':du,
                  'model_total_units':None if du is None else h*du,
                  'legal_plans_inspected':ds['probed']},
        'BUDGETED':{'planning_units':bs['search_units'],'execution_units_per_query':bu,
                    'model_total_units':None if bu is None else bs['search_units']+h*bu,
                    'legal_plans_inspected':bs['probed']},
        'EXHAUSTIVE':{'planning_units':spending,'execution_units_per_query':ex_cost,
                      'model_total_units':None if ex_cost is None else spending+h*ex_cost,
                      'legal_plans_inspected':len(x['plans'])},
    }
    allvalid=all(v['model_total_units'] is not None for v in observed.values())
    champion=min(METHODS,key=lambda t:(observed[t]['model_total_units'],METHODS.index(t))) if allvalid else None
    return {'proxy_type':PROXY,'reuses_hypothetical':h,
            'observations':observed,'all_routes_have_exact_selected_plan':allvalid,
            'least_modeled_cost_if_comparable':champion,
            'budget_vs_direct_breakeven_reuses':_payback(bs['search_units'],du,bu),
            'exhaustive_vs_direct_breakeven_reuses':_payback(spending,du,ex_cost),
            'budget_model_better_than_direct':None if not allvalid else observed['BUDGETED']['model_total_units']<observed['DIRECT']['model_total_units'],
            'exhaustive_model_better_than_direct':None if not allvalid else observed['EXHAUSTIVE']['model_total_units']<observed['DIRECT']['model_total_units'],
            'modeled_totals_are_measured_time':False,'global_optimality_claim':False,
            'end_to_end_speedup_claim':False}


def verify_m12_receipt(record):
    try:
        keys=('schema','scope','input_fingerprint_sha256','context','methods','audit','status','scope_guards')
        if not _exact_keys(record,keys):raise ValueError('M12 receipt has unexpected keys')
        if record['schema']!=SCHEMA or record['scope']!=SCOPE or record['status']!='DETERMINISTIC_FINITE_PROXY_AUDIT_ONLY':
            raise ValueError('unlicensed schema or evidence status')
        if len(_encoded(record))>3_000_000:raise ValueError('M12 receipt too large')
        guard={'rh_grh_proved':False,'lean_machine_checked':False,'measured_runtime_claim':False,
               'physical_performance_inference':False,'unknown_is_proof':False}
        if record['scope_guards']!=guard:raise ValueError('unsupported scientific claim')
        ctx=record['context']
        if not _exact_keys(ctx,('prefix','mode','search_depth','probe_limit','reuse_horizon')):
            raise ValueError('M12 input context invalid')
        h=ctx['reuse_horizon'];cap=ctx['probe_limit']
        if type(h) is not int or not 1<=h<=10000 or type(cap) is not int or not 1<=cap<=8:
            raise ValueError('policy budget invalid')
        if type(ctx['search_depth']) is not int or not 0<=ctx['search_depth']<=2:
            raise ValueError('search depth invalid')
        if type(ctx['mode']) is not str or ctx['mode'] not in ('PROJECT','ALL_BASE','NO_BASE','SOURCE_POINT'):
            raise ValueError('mode not shared by M10 and M11')
        methods=record['methods']
        if not _exact_keys(methods,METHODS):raise ValueError('method routes incomplete')
        direct,budget,exhaustive=(methods[t] for t in METHODS)
        if direct['source']!=budget['source'] or direct['source']!=exhaustive['source']:
            raise ValueError('cross-policy source mismatch')
        for c in methods.values():
            for key,expected in (('prefix',ctx['prefix']),('mode',ctx['mode']),('search_depth',ctx['search_depth'])):
                if c[key]!=expected:raise ValueError('cross-policy context mismatch')
        if direct['policy']!={'strategy':'DIRECT','requested_probes':1,
             'reuse_horizon':h,'proxy':PROXY}:
            raise ValueError('nonbaseline direct policy')
        if budget['policy']!={'strategy':'BUDGETED','requested_probes':cap,
             'reuse_horizon':h,'proxy':PROXY}:
            raise ValueError('mismatch in budget strategy')
        valid_d=verify_m11_certificate(direct)
        valid_b=verify_m11_certificate(budget)
        valid_x=verify_m10_certificate(exhaustive)
        if not all(z.accepted for z in (valid_d,valid_b,valid_x)):
            raise ValueError('one or more underlying independent checkers rejected certificates')
        fp=hashlib.sha256(_encoded({'source':direct['source'],'prefix':ctx['prefix'],
                 'mode':ctx['mode'],'depth':ctx['search_depth']})).hexdigest()
        if record['input_fingerprint_sha256']!=fp:
            raise ValueError('source fingerprint mismatch')
        audit=_audit(direct,budget,exhaustive,h)
        if record['audit']!=audit:raise ValueError('proxy cost audit is not independently reproducible')
        return M12Verification(True,'ACCEPTED_M12_COST_AUDIT',
              'all underlying math receipts rechecked; only exact proxy accounting is accepted, not measured speedup')
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError,
            RecursionError,AssertionError,ZeroDivisionError) as exc:
        return M12Verification(False,'REJECTED',str(exc))
