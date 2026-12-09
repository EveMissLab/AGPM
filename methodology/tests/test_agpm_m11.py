"""M11 offline candidate planner and independently reconstructed cost/proof ledger."""
from __future__ import annotations
import copy,json,random,sys,unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from eml_t2a.agpm.m1_formula import Band
from eml_t2a.agpm.m3_types import PiMicroCell
from eml_t2a.agpm.m5_search import LinearBound
from eml_t2a.agpm.m10_tree import make_m10_certificate
from eml_t2a.agpm.m10_checker import verify_m10_certificate
from eml_t2a.agpm.m11_planner import make_m11_certificate
from eml_t2a.agpm.m11_checker import verify_m11_certificate

B=((F(1),F(2)),(F(1),F(2)))
IV=(F(0),F(1))
FORM=Band(0,F(0),F(4))
CELL=(PiMicroCell((F(0),F(0)),0,0,0,2,0),)

def L(a,b=0,relation='le'):
    return LinearBound(tuple(F(t) for t in a),F(b),relation)

OPT3=(L((1,-1,-1,-1,-1),1,'lt'),L((-1,1,1,-1,1)),
      L((-1,2,0,1,1),-1),L((0,-2,1,1,-2)),L((1,-1,1,0,1),1,'lt'))
OPT4=(L((0,-2,0,2,-2,-1),-1,'lt'),L((2,2,-2,0,-1,2),1),
      L((1,0,0,-1,-2,2),2))

def make(prefix='EEE',mode='PROJECT',**override):
    d={'base_axes':B,'fiber_intervals':(IV,)*len(prefix),'cells':CELL,
       'prefix':prefix,'mode':mode,'probe_limit':4,'reuse_horizon':16,
       'depth':1,'pi_terms':12}
    d.update(override)
    return make_m11_certificate(FORM,**d)

def check(record):
    v=verify_m11_certificate(record)
    if not v.accepted:raise AssertionError(v)
    return v.verdict

class M11PlanTests(unittest.TestCase):
    def test_01_known_optimization(self):
        c=make(constraints=OPT3)
        self.assertEqual(c['selection']['selected_order'],[1,2,0])
        self.assertEqual(c['selection']['decision'],'PROXY_AMORTIZED_ALTERNATIVE')
        self.assertEqual(c['probes'][0]['cost']['total_rows'],163)
        self.assertEqual(c['probes'][3]['cost']['total_rows'],88)
        self.assertEqual(c['selection']['net_proxy_units_after_search'],1490)
        check(c)
    def test_02_horizon_one_skips_search(self):
        c=make(constraints=OPT3,reuse_horizon=1)
        self.assertEqual(c['selection']['probed'],1)
        self.assertEqual(c['selection']['selected_order'],[0,1,2])
        check(c)
    def test_03_low_horizon_no_payback(self):
        c=make(constraints=OPT3,reuse_horizon=4)
        self.assertEqual(c['selection']['decision'],'BASELINE_NO_CERTIFIED_PAYBACK')
        self.assertLess(c['selection']['net_proxy_units_after_search'],0)
        check(c)
    def test_04_horizon_threshold(self):
        for n in (7,8,9,16,32):
            c=make(constraints=OPT3,reuse_horizon=n)
            self.assertEqual(c['selection']['decision'],
                             'PROXY_AMORTIZED_ALTERNATIVE' if n>=7 else 'BASELINE_NO_CERTIFIED_PAYBACK')
            check(c)
    def test_05_direct_never_probes_more_than_one(self):
        self.assertEqual(make(constraints=OPT3,policy='DIRECT',probe_limit=8)['selection']['probed'],1)
    def test_06_one_probe_budgeted_baseline(self):
        c=make(constraints=OPT3,probe_limit=1)
        self.assertEqual(c['selection']['selected_order'],[0,1,2]);check(c)
    def test_07_prefix_fixed_mixed(self):
        c=make('EAEA',constraints=(L((0,0,1,-1,1,-1)),))
        self.assertEqual(c['selection']['legal_count'],1)
        check(c)
    def test_08_two_homogeneous_blocks(self):
        c=make('EEAA',constraints=(L((0,0,1,-1,1,-1)),))
        self.assertEqual(c['selection']['legal_count'],4);check(c)
    def test_09_four_e_count_24(self):
        c=make('EEEE',constraints=OPT4)
        self.assertEqual(c['selection']['legal_count'],24)
        self.assertEqual(c['selection']['probed'],4);check(c)
    def test_10_selected_trace_accurate(self):
        c=make(constraints=OPT3)
        self.assertEqual(c['stages'][-1]['rows'][-1]['relation'] in ('lt','le'),True)
        check(c)
    def test_11_proxy_not_wallclock(self):
        c=make(constraints=OPT3)
        self.assertFalse(c['selection']['wall_time_speedup_claim'])
        self.assertFalse(c['selection']['global_optimality_claim'])
    def test_12_no_optimality_from_fewer_probes(self):
        c=make('EEEE',constraints=OPT4,probe_limit=2,reuse_horizon=1000)
        self.assertEqual(c['selection']['probed'],2)
        self.assertEqual(c['selection']['legal_count'],24)
        check(c)
    def test_13_reproducible_bytes(self):
        a=make(constraints=OPT3);b=make(constraints=OPT3)
        self.assertEqual(json.dumps(a,sort_keys=True),json.dumps(b,sort_keys=True))
    def test_14_no_implicit_floats(self):
        c=make('EEE')
        self.assertNotIn('NaN',json.dumps(c));check(c)
    def test_15_no_constraints_is_tautology_row(self):
        c=make('EEA')
        self.assertEqual(c['source']['constraints'][0]['bias'],'0');check(c)
    def test_16_m10_semantics_agree_in_prefixes(self):
        for p in ('EE','EA','AE','AA','EEE','EAE','EEAA','AAAA'):
            a=make(p,probe_limit=4,reuse_horizon=16)
            b=make_m10_certificate(FORM,base_axes=B,fiber_intervals=(IV,)*len(p),
                cells=CELL,prefix=p,mode='PROJECT')
            self.assertTrue(verify_m10_certificate(b).accepted);check(a)
            self.assertEqual(a['stages'][-1]['rows'],b['stages'][-1]['rows'])
    def test_17_m10_semantic_random_crosscheck(self):
        rng=random.Random(100111)
        for _ in range(32):
            prefix=rng.choice(('EE','EA','AE','AA','EEE','EEA','EAE','AAA'))
            k=len(prefix)
            raw=tuple(L([rng.choice((-2,-1,0,1,2)) for _ in range(k+2)],
                        rng.randint(-2,2),rng.choice(('le','lt'))) for j in range(rng.randint(1,3)))
            a=make(prefix,constraints=raw,probe_limit=3,reuse_horizon=100)
            m10=make_m10_certificate(FORM,base_axes=B,fiber_intervals=(IV,)*k,
                                     cells=CELL,prefix=prefix,mode='PROJECT',constraints=raw)
            self.assertTrue(verify_m10_certificate(m10).accepted);check(a)
            for pt in ((F(1),F(1)),(F(3,2),F(3,2)),(F(199,100),F(101,100))):
                def holds(rows):
                    for row in rows:
                        s=F(row['bias'])+sum((F(c)*x for c,x in zip(row['coeffs'],pt)),F(0))
                        if not (s<0 if row['relation']=='lt' else s<=0):return False
                    return True
                self.assertEqual(holds(a['stages'][-1]['rows']),holds(m10['stages'][-1]['rows']))
    def test_18_exact_zero_row_full(self):
        self.assertIn('ACCEPTED',check(make('EEE','ALL_BASE')))
    def test_19_impossible_source_projected(self):
        c=make('EEE','NO_BASE',constraints=(L((0,0,0,0,0),0,'lt'),))
        self.assertIn('ACCEPTED',check(c))
    def test_20_unknown_no_base(self):
        self.assertEqual(check(make('EEE','NO_BASE')),'UNRESOLVED_ONLY')
    def test_21_witness_good(self):
        c=make('EEE','SOURCE_POINT',base_point=(F(3,2),F(3,2)))
        self.assertIn('ACCEPTED',check(c))
    def test_22_witness_on_upper_edge(self):
        self.assertEqual(check(make('EEE','SOURCE_POINT',base_point=(F(2),F(3,2)))),
                         'UNRESOLVED_ONLY')
    def test_23_six_source_and_four_fibers(self):
        from eml_t2a.agpm.m10_tree import M10Affine
        ax=B+((F(0),F(1)),(F(0),F(1)))
        c=make('EEEE','ALL_BASE',base_axes=ax,
            constraints=(M10Affine((F(0),)*8,F(0)),))
        self.assertIn('ACCEPTED',check(c))
    def test_24_unknown_with_limited_geometry(self):
        c=make('EEE','ALL_BASE',base_axes=((F(-10),F(1)),B[1]))
        self.assertEqual(check(c),'UNRESOLVED_ONLY')
    def test_25_strict_boundary_refused(self):
        c=make('EEE','ALL_BASE',constraints=(L((0,0,0,0,0),0,'lt'),))
        self.assertEqual(check(c),'UNRESOLVED_ONLY')
    def test_26_even_valid_opaque_plan_does_not_claim_speed(self):
        c=make('EEE',constraints=OPT3,probe_limit=8,reuse_horizon=1000)
        self.assertFalse(c['selection']['wall_time_speedup_claim']);check(c)

class M11InvalidInputs(unittest.TestCase):
    def test_01_bad_prefix(self):
        with self.assertRaises(ValueError):make('EXE')
    def test_02_too_many_fibers(self):
        with self.assertRaises(ValueError):make('EEEEE')
    def test_03_too_few(self):
        with self.assertRaises(ValueError):make('E')
    def test_04_float_interval(self):
        with self.assertRaises((ValueError,TypeError)):make('EE',fiber_intervals=((F(0),1.0),IV))
    def test_05_negative_probe(self):
        with self.assertRaises(ValueError):make(probe_limit=0)
    def test_06_nine_probes(self):
        with self.assertRaises(ValueError):make(probe_limit=9)
    def test_07_bool_probe(self):
        with self.assertRaises(ValueError):make(probe_limit=True)
    def test_08_negative_horizon(self):
        with self.assertRaises(ValueError):make(reuse_horizon=0)
    def test_09_too_large_horizon(self):
        with self.assertRaises(ValueError):make(reuse_horizon=10001)
    def test_10_float_horizon(self):
        with self.assertRaises(ValueError):make(reuse_horizon=16.0)
    def test_11_bad_strategy(self):
        with self.assertRaises(ValueError):make(policy='RH')
    def test_12_bad_mode(self):
        with self.assertRaises(ValueError):make(mode='PROVED_GRH')
    def test_13_bad_arity(self):
        with self.assertRaises(ValueError):make(constraints=(L((0,0,0)),))
    def test_14_oversized_affines(self):
        with self.assertRaises(ValueError):make(constraints=(L((0,)*5),)*13)
    def test_15_bad_source_witness(self):
        with self.assertRaises(ValueError):make(mode='SOURCE_POINT',base_point=(1.5,F(3,2)))
    def test_16_unexpected_source_witness(self):
        with self.assertRaises(ValueError):make(mode='ALL_BASE',base_point=(F(1),F(1)))
    def test_17_no_source_witness(self):
        with self.assertRaises(ValueError):make(mode='SOURCE_POINT')
    def test_18_invalid_depth(self):
        with self.assertRaises(ValueError):make(depth=3)
    def test_19_bad_pi_terms(self):
        with self.assertRaises(ValueError):make(pi_terms=33)
    def test_20_float_source(self):
        with self.assertRaises((ValueError,TypeError)):make(base_axes=((0.0,F(1)),B[1]))
    def test_21_too_few_base_axes(self):
        with self.assertRaises(ValueError):make(base_axes=(B[0],))
    def test_22_source_wrong_microcells(self):
        with self.assertRaises((ValueError,TypeError)):make(cells=())

class M11Adversarial(unittest.TestCase):
    def setUp(self):
        self.valid=make('EEE','PROJECT',constraints=OPT3,reuse_horizon=16)
        self.assertTrue(verify_m11_certificate(self.valid).accepted)
    def broken(self,fun):
        c=copy.deepcopy(self.valid);fun(c)
        self.assertFalse(verify_m11_certificate(c).accepted)
    def test_01_claim_forged(self):self.broken(lambda c:c.__setitem__('claim','RH_PROVED'))
    def test_02_scope_changed(self):self.broken(lambda c:c.__setitem__('scope','GLOBAL'))
    def test_03_schema_changed(self):self.broken(lambda c:c.__setitem__('schema','agpm-m11-alt'))
    def test_04_extra_fields(self):self.broken(lambda c:c.__setitem__('global_perfect',True))
    def test_05_cost_row_changed(self):self.broken(lambda c:c['probes'][0]['cost'].__setitem__('total_rows',1))
    def test_06_proxy_units_changed(self):self.broken(lambda c:c['probes'][1].__setitem__('work_units',0))
    def test_07_selected_swapped(self):self.broken(lambda c:c['selection'].__setitem__('selected_order',[0,1,2]))
    def test_08_plan_steps_changed(self):self.broken(lambda c:c['stages'][0]['rows'][0].__setitem__('bias','12345'))
    def test_09_second_stage_changed(self):self.broken(lambda c:c['stages'][-1]['rows'][-1].__setitem__('relation','le' if c['stages'][-1]['rows'][-1]['relation']=='lt' else 'lt'))
    def test_10_horizon_changed(self):self.broken(lambda c:c['policy'].__setitem__('reuse_horizon',1))
    def test_11_probe_limit_changed(self):self.broken(lambda c:c['policy'].__setitem__('requested_probes',1))
    def test_12_fake_global_optimality(self):self.broken(lambda c:c['selection'].__setitem__('global_optimality_claim',True))
    def test_13_fake_wall_time(self):self.broken(lambda c:c['selection'].__setitem__('wall_time_speedup_claim',True))
    def test_14_cost_search_changed(self):self.broken(lambda c:c['selection'].__setitem__('search_units',0))
    def test_15_prefix_forged(self):self.broken(lambda c:c.__setitem__('prefix','AEE'))
    def test_16_source_constraint_changed(self):self.broken(lambda c:c['source']['constraints'][0].__setitem__('bias','99'))
    def test_17_source_formula_changed(self):self.broken(lambda c:c['source'].__setitem__('formula',{'tag':'RH'}))
    def test_18_target_numeric_forced(self):self.broken(lambda c:c['transport'].__setitem__('target_numeric_coordinates',[0.0,0.0]))
    def test_19_proof_rule_changed(self):self.broken(lambda c:c['proof'].__setitem__('rule','RH_SOLVED'))
    def test_20_unknown_with_proof(self):self.broken(lambda c:c.__setitem__('claim','UNKNOWN'))
    def test_21_remove_probe(self):self.broken(lambda c:c['probes'].pop())
    def test_22_duplicate_probe(self):self.broken(lambda c:c['probes'].append(copy.deepcopy(c['probes'][-1])))
    def test_23_bad_row_origin(self):self.broken(lambda c:c['stages'][0]['rows'][0].__setitem__('origin',{'source':'FAKE'}))
    def test_24_unlicensed_budget(self):self.broken(lambda c:c['policy'].__setitem__('requested_probes',1000000))

if __name__=='__main__': unittest.main()
