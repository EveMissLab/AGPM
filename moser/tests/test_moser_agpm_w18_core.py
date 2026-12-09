"""W18 source mathematics: exact rational Cayley L1 and support transfer."""
from __future__ import annotations
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import sys,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w18_core as c
from eml_t2a.agpm import moser_w18_checker as v
from eml_t2a.agpm import moser_w16_checker as p16
from eml_t2a.agpm import moser_w17_core as p17

PARENT=json.loads((ROOT/'evidence/AGPM_MOSER_W17_REFERENCE_REPLAY.json').read_text('utf-8'))

class CoreTests(unittest.TestCase):
    def test_four_selected_closed_cells(self):
        self.assertEqual(tuple(i for i,t,h,hand in c.ANGLE_CELLS),(0,8,16,24))
        self.assertTrue(all(hand==1 and h>0 for _,t,h,hand in c.ANGLE_CELLS))
    def test_full_original_histogram(self):
        self.assertEqual(sum(c.FULL_USAGE.values()),677)
    def test_budget_original_histogram(self):
        self.assertEqual(sum(c.PREFIX_USAGE.values()),40)
    def test_quadratic_min_endpoint(self):
        self.assertEqual(c.quadratic_min(F(0),F(1),F(0),F(0),F(1)),(F(0),F(0)))
    def test_quadratic_min_interior(self):
        self.assertEqual(c.quadratic_min(F(1),F(-1),F(0),F(0),F(1)),(F(-1,4),F(1,2)))
    def test_quadratic_negative_opening(self):
        self.assertEqual(c.quadratic_min(F(-1),F(0),F(0),F(-1),F(1))[0],F(-1))
    def test_no_float_curve_parameters(self):
        with self.assertRaises(ValueError):c.exact_grid_upper((F(1),F(0)),True)
    def test_correct_rotation_formula(self):
        n=(F(1),F(0));t=F(3,5)
        K=F(1)
        z=v.eval_signed(n,K,1,-1,t)
        co=(1-t*t)/(1+t*t);si=2*t/(1+t*t)
        self.assertEqual(z,(1+t*t)*(K-co-si))
    def test_all_signs_necessary(self):
        n=(F(1),F(0));M=F(6,5)
        self.assertFalse(c.all_nonnegative(n,M))
    def test_off_selected_angles_not_covered(self):
        # t = 2/5 near a 45-degree rotation is outside selected cells.
        # A cell-restricted certificate must never claim all rotations.
        n=(F(1),F(0));k=F(1300677,1048576) # approx 1.2404
        t=F(2,5)
        self.assertLess(v.eval_signed(n,k,1,-1,t),0)
    def test_nonnegative_quadratic_consistency(self):
        n=(F(1),F(-1));M=F(2)
        self.assertTrue(all(z[-1]>=0 for z in c.rows(n,M)))
    def test_producer_checker_independent_quadratic(self):
        for n in ((F(1),F(0)),(F(1),F(-1)),(F(1),F(1))):
            M,K,_=c.exact_grid_upper(n,20)
            self.assertTrue(M>=1)
            for idx,t,h,hand in c.ANGLE_CELLS:
                for sx,sy in product((-1,1),repeat=2):
                    self.assertGreaterEqual(v.min_poly(n,K,sx,sy,t-h,t+h),0)
    def test_bad_bits_fail(self):
        for bad in (0,1,8,16,24,-1,'20',True):
            with self.assertRaises(ValueError):c.exact_grid_upper((F(1),F(0)),bad)
    def test_w17_parent_normals_unchanged(self):
        for profile in PARENT['profiles']:
            c17=profile['certificate']
            a=c.derive(c17,20 if c17['transferred_paths_count']==677 else 12)
            n,_=p17.parent_geometry()
            self.assertEqual(tuple(tuple(F(t) for t in pair) for pair in c17['facet_normals']),n)
            self.assertEqual(len(a['new_polygon']),8)
    def test_area_smaller_full(self):
        a=c.derive(PARENT['profiles'][0]['certificate'],20)
        self.assertEqual(str(a['new_area']),
            '36041562793343973785749301/12504443152644063247728640')
        self.assertLess(a['new_area'],a['old_area'])
    def test_area_smaller_budget(self):
        a=c.derive(PARENT['profiles'][1]['certificate'],12)
        self.assertEqual(str(a['new_area']),
            '7378288574651970566803939/2557727008495376573399040')
        self.assertLess(a['new_area'],a['old_area'])
    def test_savings_from_angle_projection_not_wrong_l1(self):
        a=c.derive(PARENT['profiles'][0]['certificate'],20)
        # Axis normals gain more because W15 selected angles avoid 45 degrees.
        self.assertGreater(F(a['facet_bounds'][0]['support_saving_exact']),F(1,100))
        self.assertLess(F(a['facet_bounds'][1]['support_saving_exact']),F(1,100))
    def test_new_area_is_not_competitive_bound(self):
        a=c.derive(PARENT['profiles'][0]['certificate'],20)
        self.assertGreater(a['new_area'],F(1))
        self.assertIn('NOT claimed',c.NOTE)

for i in range(8):
    def check_facet_upper(self,j=i):
        raw=PARENT['profiles'][0]['certificate']
        d=c.derive(raw,20);n=tuple(F(v) for v in raw['facet_normals'][j])
        K=F(d['facet_bounds'][j]['angle_l1_upper_exact'])
        for idx,t,r,hand in c.ANGLE_CELLS:
            for sx,sy in product((-1,1),repeat=2):
                self.assertGreaterEqual(v.min_poly(n,K,sx,sy,t-r,t+r),0)
    def check_grid_minimality(self,j=i):
        d=c.derive(PARENT['profiles'][0]['certificate'],20)
        row=d['facet_bounds'][j]
        w=row['previous_grid_counterexample']
        self.assertLess(F(w['negative_gap_exact']),0)
    def check_facet_transfer_identity(self,j=i):
        d=c.derive(PARENT['profiles'][0]['certificate'],20)
        row=d['facet_bounds'][j]
        self.assertEqual(F(row['old_error_exact'])-F(row['new_error_exact']),F(row['support_saving_exact']))
        self.assertGreater(F(row['support_saving_exact']),0)
    setattr(CoreTests,f'test_facet_{i}_angle_bound',check_facet_upper)
    setattr(CoreTests,f'test_facet_{i}_grid_minimality',check_grid_minimality)
    setattr(CoreTests,f'test_facet_{i}_transfer',check_facet_transfer_identity)

if __name__=='__main__':unittest.main()
