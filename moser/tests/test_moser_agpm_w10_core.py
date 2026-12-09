"""Exact W10 arithmetic/geometry research regression and boundary tests."""
from __future__ import annotations
from fractions import Fraction as F
from unittest import TestCase
from eml_t2a.agpm import moser_w10_core as c
from eml_t2a.agpm import moser_w10_checker as k

class TestW10Core(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths=c.dictionary()
        cls.cells=c.subcells()
        cls.main=c.solve(57,1089,True)

    def test_01_schema(self):self.assertTrue(c.SCHEMA.startswith('agpm-moser-w10-'))
    def test_02_parent_pinned(self):self.assertEqual(len(c.PARENT_SHA),64)
    def test_03_32_subcells(self):self.assertEqual(len(self.cells),32)
    def test_04_se2_only(self):self.assertTrue(all(z[2]==1 for z in self.cells))
    def test_05_positive_width(self):self.assertTrue(all(z[1]>0 for z in self.cells))
    def test_06_subcells_within_base(self):
        for j,(t,r,_) in enumerate(self.cells):
            centre=c.ANGLE_CENTERS[j//8]
            self.assertGreaterEqual(t-r,centre-c.ANGLE_RADIUS)
            self.assertLessEqual(t+r,centre+c.ANGLE_RADIUS)
    def test_07_exact_partition_bounds(self):
        for i,centre in enumerate(c.ANGLE_CENTERS):
            cells=self.cells[i*8:(i+1)*8]
            self.assertEqual(cells[0][0]-cells[0][1],centre-c.ANGLE_RADIUS)
            self.assertEqual(cells[-1][0]+cells[-1][1],centre+c.ANGLE_RADIUS)
            for j in range(7):self.assertEqual(cells[j][0]+cells[j][1],cells[j+1][0]-cells[j+1][1])
    def test_08_deny_wrong_partition(self):
        with self.assertRaises(ValueError):c.subcells(4)
    def test_09_paths_count(self):self.assertEqual(len(self.paths),1089)
    def test_10_path_starts_origin(self):self.assertTrue(all(p[0]==(F(0),F(0)) for p in self.paths))
    def test_11_path_stage_count(self):self.assertTrue(all(len(p)==3 for p in self.paths))
    def test_12_path_grid(self):self.assertTrue(all(x*4==int(x*4) for p in self.paths for pt in p for x in pt))
    def test_13_lipschitz_superset_step(self):
        self.assertTrue(all(max(abs(pt[j]-prev[j]) for j in (0,1))<=F(3,4)
                            for path in self.paths for prev,pt in zip(path,path[1:])))
    def test_14_polygon_count(self):self.assertEqual(len(self.main['polygon']),8)
    def test_15_baseline_area_exact(self):self.assertEqual(c.polygon(0)[1],c.OLD_AREA)
    def test_16_new_area_exact(self):
        self.assertEqual(self.main['area'],F('16483540735186143435863/4206787842920027258880'))
    def test_17_strict_area_decrease(self):self.assertLess(self.main['area'],c.OLD_AREA)
    def test_18_nonzero_reduction(self):self.assertGreater(c.OLD_AREA-self.main['area'],0)
    def test_19_full_1089_placements(self):self.assertEqual(len(self.main['placements']),1089)
    def test_20_usage_sums(self):self.assertEqual(sum(self.main['counts']),1089)
    def test_21_positive_slack(self):self.assertGreaterEqual(self.main['minimum_slack'],0)
    def test_22_next_grid_first_gap(self):self.assertEqual(self.main['next_gap'],5)
    def test_23_four_base_angle_cells(self):self.assertEqual(c.ANGLE_CENTERS,(F(0),F(1),F(-3,4),F(3,4)))
    def test_24_refined_subcell_bounds(self):
        for t,r,hand in self.cells:
            a,b=c.trig_bounds((t,r,hand))
            self.assertLessEqual(a[0],a[1]);self.assertLessEqual(b[0],b[1])
    def test_25_trig_midpoint_in_bounds(self):
        for t,r,hand in self.cells:
            cosine,sine=c.trig_bounds((t,r,hand))
            ct=(1-t*t)/(1+t*t);st=2*t/(1+t*t)
            self.assertLessEqual(cosine[0],ct);self.assertGreaterEqual(cosine[1],ct)
            self.assertLessEqual(sine[0],st);self.assertGreaterEqual(sine[1],st)
    def test_26_zero_translation_valid_for_trivial_bound(self):
        self.assertEqual(c.choose_translation(tuple(F(0) for _ in range(8)),tuple(F(3) for _ in range(8))),(F(0),F(0)))
    def test_27_no_translation_for_empty_axis_box(self):
        bounds=(F(0),)*8
        rhs=(F(-1),)*8
        self.assertIsNone(c.choose_translation(bounds,rhs))
    def test_28_refuse_bad_uniform_step(self):
        for s in (-1,513):
            with self.assertRaises(ValueError):c.solve(s,1)
    def test_29_refuse_zero_budget(self):
        with self.assertRaises(ValueError):c.solve(57,0)
    def test_30_refuse_oversized_budget(self):
        with self.assertRaises(ValueError):c.solve(57,1090)
    def test_31_standalone_checker_same_polygon(self):
        normals,rhs,old=k.source_geometry()
        self.assertEqual(normals,c.NORMALS)
        self.assertEqual(rhs,c.SUPPORTS)
        self.assertEqual(old,c.polygon(0)[0])
    def test_32_independent_dictionary_identical(self):self.assertEqual(k.grid_paths(),self.paths)
    def test_33_independent_cells_identical(self):self.assertEqual(k.angle_subcells(),self.cells)
    def test_34_reject_degenerate_facet(self):
        with self.assertRaises(ValueError):c.intersect((F(1),F(0)),F(1),(F(2),F(0)),F(2))
    def test_35_exact_digest_repeatability(self):
        self.assertEqual(c.digest({'a':['1/2',3],'b':False}),c.digest({'b':False,'a':['1/2',3]}))
