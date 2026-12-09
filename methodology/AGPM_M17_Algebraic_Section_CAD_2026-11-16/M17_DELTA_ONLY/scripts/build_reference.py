"""Deterministic R17-style finite source receipts; not a global CAD proof."""
from __future__ import annotations
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m17 import producer as m17
from agpm_m17 import independent_checker as checker
from agpm_m17 import _m16_producer_ref as m16
from agpm_m17 import _m16_checker_ref as m16checker
from agpm_m17.m15_bridge import produce_bridge
from agpm_m17.m15_bridge_checker import verify_bridge

BRIDGE_NAMES=['irrational_pair_cross','nonrational_x_zero','alg_quartic_cross','alg_rational_nondyadic',
              'alg_full_nullification','bounded_parabola_band','alg_x_irrational_witness',
              'rational_curve_cross','nullified_x_section']

def canon(doc):return (json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
def write(name,doc):
    path=ROOT/'evidence'/name;path.write_bytes(canon(doc))


def make():
    rs=[];index=[];truthM16=[];unknown=[];receipts={}
    for p in sorted((ROOT/'fixtures').glob('*.json')):
        source=json.loads(p.read_text('utf-8'))
        result=m17.produce(source)
        verdict=checker.verify(result)
        if not verdict.accepted:raise ValueError(f'M17 failed: {p.stem}: {verdict.detail}')
        receipts[p.stem]=result
        data=canon(result)
        rs.append({'case_id':p.stem,'receipt':result})
        index.append({'case_id':p.stem,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                      'receipt_sha256':hashlib.sha256(data).hexdigest(),
                      'real_projection_roots':len(result['proof']['x_root_intervals']),
                      'two_dimensional_cells':sum(len(c['cells']) for c in result['proof']['x_cells']),
                      'truth':result['result']['truth']})
        if not p.stem.startswith('alg_'):
            try:
                old=m16.produce(source)
                if not m16checker.verify(old).accepted:raise ValueError('M16 original checker rejected its receipt')
                if old['result']['truth']!=result['result']['truth']:raise ValueError('M16_M17_PARITY_FAILURE')
                truthM16.append(p.stem)
            except m16.Unknown:
                unknown.append(p.stem)
    if len(rs)!=56 or len(truthM16)!=42 or sorted(unknown)!=['irrational_pair_cross','nonrational_x_zero']:
        raise ValueError('CASE_INVENTORY_CHANGED')
    bridges=[]
    for name in BRIDGE_NAMES:
        m17receipt=receipts[name]
        bridge=produce_bridge(m17receipt)
        accepted,why=verify_bridge(m17receipt,bridge)
        if not accepted:raise ValueError('M15_BRIDGE_'+why)
        bridges.append({'case_id':name,'bridge':bridge})
    write('M17_REFERENCE_RECEIPTS.json',{'schema':'agpm-m17-reference-receipts-v1','cases':rs})
    write('M17_CASE_INDEX.json',{'schema':'agpm-m17-case-index-v1','cases':index,
          'r16_original_semantic_parity_count':42,'r16_original_unknown_resolved':sorted(unknown),
          'm17_independent_receipts':len(rs)})
    write('M17_M15_BRIDGE_RECEIPTS.json',{'schema':'agpm-m17-m15-bridge-receipts-v1','entries':bridges,
         'strict_nonclaim':{'m15_proves_two_dimensional_cad':False,'general_cad':False}})
    write('M17_M16_PARITY.json',{'schema':'agpm-m17-original-m16-parity-v1','accepted_42':truthM16,
         'm16_unknown_2':sorted(unknown),'status':'M16_ORIGINAL_CHECKER_RERUN_ON_SHARED_SOURCE'})
    print('M17_BUILD: PASS | sources=56 | fully_verified=56 | M16_parity=42 | M16_unknown_resolved=2 | M15_bridge=9')

if __name__=='__main__':make()
