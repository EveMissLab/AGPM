"""W16 constructive-lift core: theorem-level arithmetic and source identity tests."""
from pathlib import Path
import sys,unittest
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w16_core as c
from eml_t2a.agpm import moser_w16_checker as chk

class CoreCases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths,cls.pair,cls.dual,cls.kept=c.source_partition()
        cls.receipt=c.build(677)

    def test_dictionary_size(self):self.assertEqual(len(self.paths),1089)
    def test_pair_count(self):self.assertEqual(len(self.pair),364)
    def test_dual_count(self):self.assertEqual(len(self.dual),48)
    def test_kept_count(self):self.assertEqual(len(self.kept),677)
    def test_exclusion_disjoint(self):self.assertFalse(set(self.pair)&set(self.dual))
    def test_partition_covers(self):self.assertEqual(set(self.pair)|set(self.dual)|set(self.kept),set(range(1089)))
    def test_checker_partition_equal(self):
        _,a,b,r=chk.partition();self.assertEqual((a,b,r),(self.pair,self.dual,self.kept))
    def test_closure_exact_count(self):self.assertEqual(len(self.receipt['witnesses']),677)
    def test_strict_selected_count(self):self.assertEqual(self.receipt['boundary_witnesses'],160)
    def test_coarse_search_budget_40(self):
        self.assertEqual(len(c.build(40)['witnesses']),40)
    def test_bad_budget_bool(self):
        with self.assertRaises(ValueError):c.build(True)
    def test_bad_budget_41(self):
        with self.assertRaises(ValueError):c.build(41)
    def test_time_step(self):self.assertEqual(F(1,2)**2,F(1,4))
    def test_quantization_halfwidth(self):self.assertEqual(F(1,4)/2,F(1,8))
    def test_grid_divisibility(self):self.assertEqual(F(1,8)/F(1,128),16)
    def test_sampled_witnesses_rational(self):
        for row in self.receipt['witnesses']:
            for p in (row['sample_at_half'],row['sample_at_one']):
                self.assertTrue(all((F(v)*128).denominator==1 for v in p))
    def test_source_box_safe(self):
        for row in self.receipt['witnesses']:
            path=self.paths[row['path_index']]
            for j in (0,1):
                self.assertLessEqual(abs(F(row['sample_at_half'][j])-path[1][j]),F(1,8))
                self.assertLessEqual(abs(F(row['sample_at_one'][j])-path[2][j]),F(1,8))
    def test_squared_lengths_safe(self):
        for row in self.receipt['witnesses']:
            self.assertLessEqual(F(row['first_squared_distance']),F(1,4))
            self.assertLessEqual(F(row['second_squared_distance']),F(1,4))
    def test_w15_dual_excluded_not_retained(self):
        for i in self.dual:self.assertNotIn(i,self.kept)
    def test_w14_pair_excluded_not_retained(self):
        for i in self.pair:self.assertNotIn(i,self.kept)
    def test_origin_rounding_exact(self):
        self.assertTrue(all(x[0]==(F(0),F(0)) for x in self.paths))
    def test_squared_detour_leg_formula(self):
        L=F(1,2)
        for d2 in (F(0),F(1,64),F(1,16),F(1,8),F(1,4)):
            h2=(L*L-d2)/4
            self.assertGreaterEqual(h2,0)
            self.assertEqual(d2/4+h2,F(1,16))
    def test_no_unsupported_area_gain(self):
        self.assertEqual(c.OLD_AREA,chk.OLD_AREA)
    def test_pinned_w15_checksum(self):
        self.assertEqual(c.PARENT_SHA,chk.PARENT_SHA)

# Independent individual-path regression tests, including boundary and interior cases.
for number in (0,1,2,3,4,5,6,7,8,9,10,15,20,21,29,30,39,40,70,80,100,199,250,300,400,500,600,676):
    def t(self,k=number):
        idx=self.kept[k];path=self.paths[idx]
        samples=c.witness(path)
        self.assertIsNotNone(samples)
        a,b=samples
        self.assertTrue(all(abs(a[j]-path[1][j])<=F(1,8) and
                            abs(b[j]-path[2][j])<=F(1,8) for j in (0,1)))
        self.assertLessEqual(sum(v*v for v in a),F(1,4))
        self.assertLessEqual(sum((b[j]-a[j])**2 for j in (0,1)),F(1,4))
    setattr(CoreCases,'test_40_witness_rank_%03d'%number,t)

if __name__=='__main__':unittest.main()
