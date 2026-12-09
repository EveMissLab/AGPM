"""AGPM-M12 tests: deterministic independent audit, tamper defense, and cost scope."""
from __future__ import annotations
import copy
import json
import random
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m10_tree import M10Affine
from eml_t2a.agpm.m12_cost_audit import make_m12_receipt, canonical
from eml_t2a.agpm.m12_checker import verify_m12_receipt

BASE=((F(1),F(2)),(F(1),F(2)))
IV=(F(0),F(1))
FORM=Band(0,F(0),F(4))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)

def L(a,b=0,r='le'):
    return LinearBound(tuple(F(v) for v in a),F(b),r)

OPT3=(L((1,-1,-1,-1,-1),1,'lt'),L((-1,1,1,-1,1)),
      L((-1,2,0,1,1),-1),L((0,-2,1,1,-2)),L((1,-1,1,0,1),1,'lt'))
OPT4=(L((0,-2,0,2,-2,-1),-1,'lt'),L((2,2,-2,0,-1,2),1),L((1,0,0,-1,-2,2),2))

def create(prefix='EEE',mode='PROJECT',**kw):
    args=dict(base_axes=BASE, fiber_intervals=(IV,)*len(prefix),cells=CELL,
              constraints=(),prefix=prefix,mode=mode,reuse_horizon=16,
              probe_limit=4,pi_terms=12,depth=1)
    args.update(kw)
    return make_m12_receipt(FORM,**args)

def valid(rec):
    r=verify_m12_receipt(rec)
    if not r.accepted:raise AssertionError(r)
    return r

def rejected(rec):
    r=verify_m12_receipt(rec)
    if r.accepted:raise AssertionError('forged certificate accepted')
    return r

class M12AuditTest(unittest.TestCase):
    def test_01_baseline(self):
        rec=create();valid(rec)
        self.assertEqual(rec['audit']['least_modeled_cost_if_comparable'],'DIRECT')
    def test_02_input_same(self):
        rec=create();valid(rec)
        self.assertEqual(rec['methods']['DIRECT']['source'],rec['methods']['EXHAUSTIVE']['source'])
    def test_03_canonical_bytes(self):
        self.assertEqual(canonical(create()),canonical(create()))
    def test_04_no_walltime_in_cert(self):
        rec=create();valid(rec)
        self.assertNotIn('median_ns',canonical(rec).decode())
        self.assertFalse(rec['audit']['end_to_end_speedup_claim'])
    def test_05_optimization_expected(self):
        rec=create(constraints=OPT3);valid(rec)
        self.assertEqual(rec['methods']['BUDGETED']['selection']['decision'],'PROXY_AMORTIZED_ALTERNATIVE')
        self.assertEqual(rec['methods']['BUDGETED']['selection']['selected_order'],[1,2,0])
        self.assertEqual(rec['methods']['DIRECT']['probes'][0]['cost']['total_rows'],163)
        self.assertEqual(rec['methods']['BUDGETED']['probes'][3]['cost']['total_rows'],88)
    def test_06_proxy_payback_integer(self):
        rec=create(constraints=OPT3);valid(rec)
        self.assertEqual(rec['audit']['budget_vs_direct_breakeven_reuses'],7)
    def test_07_horizon4(self):
        rec=create(constraints=OPT3,reuse_horizon=4);valid(rec)
        self.assertEqual(rec['methods']['BUDGETED']['selection']['decision'],'BASELINE_NO_CERTIFIED_PAYBACK')
    def test_08_horizon1_no_extra_probes(self):
        rec=create(constraints=OPT3,reuse_horizon=1);valid(rec)
        self.assertEqual(rec['audit']['observations']['BUDGETED']['legal_plans_inspected'],1)
    def test_09_four_fiber(self):
        valid(create('EEEE',constraints=OPT4))
    def test_10_eaea(self):
        rec=create('EAEA');valid(rec)
        self.assertEqual(rec['audit']['observations']['EXHAUSTIVE']['legal_plans_inspected'],1)
    def test_11_two_fiber_all_prefixes(self):
        for p in ('EE','EA','AE','AA'):
            with self.subTest(p=p):valid(create(p))
    def test_12_three_fiber_all_prefixes(self):
        for p in ('EEE','EEA','EAE','EAA','AEE','AEA','AAE','AAA'):
            with self.subTest(p=p):valid(create(p))
    def test_13_four_fiber_mixed(self):
        for p in ('EEAA','EAEA','AAAA'):
            with self.subTest(p=p):valid(create(p))
    def test_14_all_base(self):
        valid(create(mode='ALL_BASE'))
    def test_15_no_base(self):
        valid(create(mode='NO_BASE',constraints=(L((0,0,0,0,0),0,'lt'),)))
    def test_16_unknown(self):
        valid(create(mode='NO_BASE'))
    def test_17_source_witness(self):
        valid(create(mode='SOURCE_POINT',base_point=(F(3,2),F(3,2))))
    def test_18_reject_float(self):
        with self.assertRaises((TypeError,ValueError)):
            create(base_axes=((1.0, F(2)),BASE[1]))
    def test_19_reject_invalid_horizon(self):
        with self.assertRaises(ValueError):create(reuse_horizon=0)
    def test_20_reject_big_cap(self):
        with self.assertRaises(ValueError):create(probe_limit=9)
    def test_21_reject_mismatched_mode(self):
        with self.assertRaises(ValueError):create(mode='EXPLICIT_TUPLE')
    def test_22_tamper_input_digest(self):
        r=create();r['input_fingerprint_sha256']='0'*64;rejected(r)
    def test_23_tamper_cost_ledger(self):
        r=create();r['audit']['observations']['DIRECT']['planning_units']=1;rejected(r)
    def test_24_tamper_best_strategy(self):
        r=create();r['audit']['least_modeled_cost_if_comparable']='EXHAUSTIVE';rejected(r)
    def test_25_tamper_breakeven(self):
        r=create(constraints=OPT3);r['audit']['budget_vs_direct_breakeven_reuses']=1;rejected(r)
    def test_26_fake_speedup(self):
        r=create();r['audit']['end_to_end_speedup_claim']=True;rejected(r)
    def test_27_fake_measured_time(self):
        r=create();r['audit']['modeled_totals_are_measured_time']=True;rejected(r)
    def test_28_fake_grh(self):
        r=create();r['scope_guards']['rh_grh_proved']=True;rejected(r)
    def test_29_fake_machine_proof(self):
        r=create();r['scope_guards']['lean_machine_checked']=True;rejected(r)
    def test_30_tamper_underlying_m11(self):
        r=create();r['methods']['BUDGETED']['probes'][0]['cost']['fm_pairs']+=1;rejected(r)
    def test_31_tamper_underlying_m10(self):
        r=create();r['methods']['EXHAUSTIVE']['plans'][0]['cost']['total_rows']+=1;rejected(r)
    def test_32_tamper_intervals(self):
        r=create();r['methods']['BUDGETED']['source']['fiber_intervals'][0][1]='3/2';rejected(r)
    def test_33_tamper_mode(self):
        r=create();r['methods']['DIRECT']['mode']='NO_BASE';rejected(r)
    def test_34_tamper_policy(self):
        r=create();r['methods']['DIRECT']['policy']['strategy']='BUDGETED';rejected(r)
    def test_35_tamper_order(self):
        r=create('EEE');r['methods']['EXHAUSTIVE']['plans'][0]['order']=[2,0,1];rejected(r)
    def test_36_tamper_witness(self):
        r=create(mode='SOURCE_POINT',base_point=(F(3,2),F(3,2)))
        r['methods']['DIRECT']['witness']['base'][0]='200';rejected(r)
    def test_37_tamper_stages(self):
        r=create();r['methods']['BUDGETED']['stages'][0]['rows'][0]['bias']='777';rejected(r)
    def test_38_tamper_prefix(self):
        r=create();r['context']['prefix']='AEA';rejected(r)
    def test_39_tamper_cap(self):
        r=create();r['context']['probe_limit']=5;rejected(r)
    def test_40_tamper_horizon(self):
        r=create();r['context']['reuse_horizon']=18;rejected(r)
    def test_41_tamper_scope(self):
        r=create();r['scope']='GENERAL_QUANTIFIER_SOLVER';rejected(r)
    def test_42_tamper_unknown_flag(self):
        r=create();r['scope_guards']['unknown_is_proof']=True;rejected(r)
    def test_43_tamper_extra_key(self):
        r=create();r['wall_time_speedup']='100x';rejected(r)
    def test_44_tamper_delete(self):
        r=create();del r['methods']['EXHAUSTIVE'];rejected(r)
    def test_45_noncanonical_nan(self):
        r=create();r['audit']['probable_gain']=float('nan');rejected(r)
    def test_46_idempotent_oracle(self):
        r=create();self.assertEqual(verify_m12_receipt(r),verify_m12_receipt(r))
    def test_47_bytes_payload(self):
        r=create();self.assertGreater(len(canonical(r)),1000)
    def test_48_reject_mismatch_source(self):
        r=create();r['methods']['EXHAUSTIVE']['source']['pi_terms']=1;rejected(r)
    def test_49_dim8(self):
        axes=BASE+((F(0),F(1)),)*2
        c=(M10Affine((F(0),)*8,F(0)),)
        valid(create('EEEE',base_axes=axes,constraints=c))
    def test_50_budget_failure_does_not_make_theorem(self):
        r=create(mode='NO_BASE');valid(r)
        self.assertNotEqual(r['status'],'PROVED_GENERAL_MATH')

# 24 additional fixed test vectors, deterministic small bounded workloads.
for index in range(24):
    def test(self, i=index):
        rng=random.Random(741+i)
        p=('EE','EA','AE','AA','EEE','EAE','EEA','AAA')[i%8]
        d=2;dim=d+len(p)
        rows=[L(tuple(rng.randint(-2,2) for _ in range(dim)),rng.randint(-2,2),
                ('le','lt')[i%2]) for _ in range(1+i%3)]
        r=create(p,constraints=tuple(rows),reuse_horizon=(1,2,4,16,64)[i%5])
        valid(r)
        self.assertEqual(len(r['methods']),3)
    setattr(M12AuditTest,f'test_random_oracle_{index:02d}',test)

if __name__=='__main__':unittest.main()
