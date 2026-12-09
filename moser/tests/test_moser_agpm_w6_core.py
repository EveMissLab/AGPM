"""W6 no-float rational scale geometry, bracket search and safety guards."""
from __future__ import annotations
import copy,json,unittest
from fractions import Fraction as F
from pathlib import Path
from eml_t2a.agpm import moser_w6_core as w6
from eml_t2a.agpm import moser_w0_core as w0
from eml_t2a.agpm import moser_w3_core as w3
from eml_t2a.agpm import moser_w5_core as w5
ROOT=Path(__file__).resolve().parents[1]

class W6CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources=json.loads((ROOT/'examples/agpm_moser_w6_homothetic_cases.json').read_text())['cases']
        cls.src=cls.sources[0]
        cls.poly,cls.n,cls.q,cls.budget,cls.policy,cls.cells,cls.lo,cls.hi,cls.steps=w6.read_source(cls.src)
        cls.paths=w3.grid_dictionary(cls.n,cls.q)
        cls.search=w6.search(cls.src)

    def change(self,**kw):
        t=copy.deepcopy(self.src);t.update(kw);return t
    def test_01_pinned_w5_source(self):self.assertEqual(w0.digest(self.src['base_w5_source']),w6.BASE_SOURCE_SHA)
    def test_02_strict_fraction(self):self.assertEqual(w0.polygon_area(self.poly),F(2145,512))
    def test_03_grid_full(self):self.assertEqual(len(self.paths),1089)
    def test_04_source_policy(self):self.assertEqual(self.policy,'SE2_ONLY')
    def test_05_source_cells(self):self.assertEqual(len(self.cells),4)
    def test_06_valid_bracket(self):self.assertEqual((self.lo,self.hi,self.steps),(960,1024,6))
    def test_07_exact_scaling(self):self.assertEqual(w6.scale_polygon(((F(2),F(3)),),512),((F(1),F(3,2)),))
    def test_08_scale_factor(self):self.assertEqual(F(994,1024),F(497,512))
    def test_09_area_homogeneity(self):self.assertEqual(w0.polygon_area(w6.scale_polygon(self.poly,994)),F(529834305,134217728))
    def test_10_exact_reduction(self):self.assertEqual(F(2145,512)-F(529834305,134217728),F(32464575,134217728))
    def test_11_relative_reduction(self):self.assertEqual(1-F(497,512)**2,F(15135,262144))
    def test_12_baseline_gap(self):self.assertEqual(self.search['baseline_lower']['first_catalog_gap_path'],0)
    def test_13_baseline_cover(self):self.assertTrue(self.search['baseline_upper']['catalog_complete'])
    def test_14_threshold(self):self.assertEqual((self.search['final_lower'],self.search['final_upper']),(993,994))
    def test_15_threshold_converged(self):self.assertTrue(self.search['grid_converged'])
    def test_16_steps(self):self.assertEqual(len(self.search['trials']),6)
    def test_17_some_failing_trials(self):self.assertTrue(any(not z['catalog_complete'] for z in self.search['trials']))
    def test_18_some_passing_trials(self):self.assertTrue(any(z['catalog_complete'] for z in self.search['trials']))
    def test_19_area_improved(self):self.assertLess(F(self.search['best_area_exact']),F(self.search['baseline_area_exact']))
    def test_20_bad_denominator(self):
        with self.assertRaises(ValueError):w6.read_source(self.change(scale_denominator=1000))
    def test_21_float_denominator(self):
        with self.assertRaises(ValueError):w6.read_source(self.change(scale_denominator=1024.0))
    def test_22_bad_lower(self):
        with self.assertRaises(ValueError):w6.read_source(self.change(lower_numerator=0))
    def test_23_bad_upper(self):
        with self.assertRaises(ValueError):w6.read_source(self.change(upper_numerator=1023))
    def test_24_bad_steps(self):
        with self.assertRaises(ValueError):w6.read_source(self.change(max_bisections=0))
    def test_25_boolean_steps_rejected(self):
        with self.assertRaises(ValueError):w6.read_source(self.change(max_bisections=True))
    def test_26_case_tamper_rejected(self):
        o=copy.deepcopy(self.src);o['base_w5_source']['container_polygon'][0][0]='-2'
        with self.assertRaises(ValueError):w6.read_source(o)
    def test_27_e2_policy_rejected(self):
        o=copy.deepcopy(self.src);o['base_w5_source']['orientation_policy']='E2_ALLOWED'
        with self.assertRaises(ValueError):w6.read_source(o)
    def test_28_budget_partial_rejected(self):
        o=copy.deepcopy(self.src);o['base_w5_source']['path_budget']=40
        with self.assertRaises(ValueError):w6.read_source(o)
    def test_29_unexpected_source_key_rejected(self):
        o=self.change();o['free_optimum_claim']=True
        with self.assertRaises(ValueError):w6.read_source(o)
    def test_30_scale_zero_rejected(self):
        with self.assertRaises(ValueError):w6.scale_polygon(self.poly,0)
    def test_31_scale_beyond_denominator_rejected(self):
        with self.assertRaises(ValueError):w6.scale_polygon(self.poly,1025)
    def test_32_float_scale_rejected(self):
        with self.assertRaises(ValueError):w6.scale_polygon(self.poly,994.0)
    def test_33_epsilon(self):self.assertEqual(F(1,2*self.n)+self.q,F(1,2))
    def test_34_not_literature_bound(self):self.assertGreater(F(self.search['best_area_exact']),3)
    def test_35_scaled_source(self):
        raw=w6.scaled_source(self.src['base_w5_source'],w6.scale_polygon(self.poly,994))
        self.assertEqual(w5.read_source(raw)[4],'SE2_ONLY')
    def test_36_budgeted_search(self):
        r=w6.search(self.sources[1]);self.assertFalse(r['grid_converged']);self.assertEqual(r['final_upper'],1000)
    def test_37_monotone_existing_cert(self):
        eps=F(1,2)
        for k in (994,1000,1024):
            self.assertTrue(w6.assess(self.poly,self.cells,self.paths,eps,k)['catalog_complete'])

if __name__=='__main__':unittest.main()
