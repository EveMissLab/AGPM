"""Independent positive and adversarial tests for exact R04 verifier."""
import copy,hashlib,json,sys,unittest
from fractions import Fraction as F
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
import verify_r04 as vr

class R04Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parent,cls.H,cls.old_shapes,cls.sigs,cls.points,_=vr.verify_parent(ROOT)
        cls.cert=json.loads((ROOT/'certificates/CERTIFICATE_FBE_R04.json').read_text('utf-8'))
        cls.place=json.loads((ROOT/'certificates/PLACEMENT_FBE_R04.json').read_text('utf-8'))
    def test_01_parent_hash_exact(self):
        self.assertEqual(vr.verify_parent(ROOT)[-1],vr.PARENT_ZIP_SHA256)
    def test_02_all_old_shapes_and_hull(self):
        self.assertEqual(len(self.old_shapes),19);self.assertEqual(len(self.sigs),19)
        self.assertEqual(vr.polyarea(self.H),F(self.parent['hull_area_exact']))
    def test_03_four_rotation_charts_and_full_intervals(self):
        *_,eps=vr.verify_certificate(self.cert,self.H)
        self.assertGreater(eps,F(1,6000))
    def test_04_new_21_curve_exact_hull(self):
        res=vr.verify_placement(self.place,self.cert,self.H,self.sigs,self.points)
        self.assertEqual(len(res[1]),11);self.assertLess(res[0],F(223,71*12))
    def test_05_total_replay(self):
        v=vr.verify(ROOT);self.assertEqual(v['verdict'],'PASS');self.assertEqual(v['all_o2_farkas_leaves'],39)
    def test_06_unsafe_original_length_rejected(self):
        x=copy.deepcopy(self.cert);x['worm_lengths'][0]='1/2'
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_07_witness_vertex_corruption_rejected(self):
        x=copy.deepcopy(self.cert);x['worm_vertices_exact'][2][0]='100/1'
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_08_fake_lambda_rejected(self):
        x=copy.deepcopy(self.cert);x['leaves'][0]['lambda_positive'][0]='1/1'
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_09_unsafe_quadratic_coeff_rejected(self):
        x=copy.deepcopy(self.cert);x['leaves'][0]['quadratic_coeff'][0]='1/1'
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_10_gapped_quadtree_rejected(self):
        x=copy.deepcopy(self.cert);x['leaves'][0]['binary_path']='0'
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_11_wrong_mirror_rejected(self):
        x=copy.deepcopy(self.cert);x['leaves'][0]['mirror']=-x['leaves'][0]['mirror']
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_12_unjustified_robustness_rejected(self):
        x=copy.deepcopy(self.cert);x['l_infinity_robust_expansion_bound']='1/1'
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_13_shape_uniqueness_overclaim_rejected(self):
        x=copy.deepcopy(self.cert);x['guards']['shape_uniqueness_proved']=True
        with self.assertRaises(AssertionError):vr.verify_certificate(x,self.H)
    def test_14_placement_tamper_rejected(self):
        x=copy.deepcopy(self.place);x['new_worm_placements'][0]['translation'][1]='0/1'
        with self.assertRaises(AssertionError):vr.verify_placement(x,self.cert,self.H,self.sigs,self.points)
    def test_15_placement_area_inflation_rejected(self):
        x=copy.deepcopy(self.place);x['new_hull_area_exact']='1/3'
        with self.assertRaises(AssertionError):vr.verify_placement(x,self.cert,self.H,self.sigs,self.points)
    def test_16_wrong_count_rejected(self):
        x=copy.deepcopy(self.place);x['total_curve_count']=20
        with self.assertRaises(AssertionError):vr.verify_placement(x,self.cert,self.H,self.sigs,self.points)
    def test_17_foil_reflect_rule_rejected(self):
        x=copy.deepcopy(self.place);x['new_worm_placements'][1]['mirror']=1
        with self.assertRaises(AssertionError):vr.verify_placement(x,self.cert,self.H,self.sigs,self.points)
    def test_18_farkas_exact_polynomial_min(self):
        self.assertEqual(vr.quadratic_min((F(1),F(-2),F(1)),F(0),F(2)),(F(1),F(0)))
        self.assertEqual(vr.quadratic_min((F(3),F(2),F(-1)),F(0),F(1)),(F(0),F(3)))
    def test_19_source_has_zero_floats_or_external_math_imports(self):
        s=(ROOT/'code/verify_r04.py').read_text('utf-8')
        self.assertNotIn('import scipy',s);self.assertNotIn('import numpy',s)
        self.assertNotIn('float(',s);self.assertNotIn('import build_',s)

if __name__=='__main__':unittest.main()
