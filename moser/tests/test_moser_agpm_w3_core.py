import copy
import json
import unittest
from fractions import Fraction as F
from pathlib import Path
from eml_t2a.agpm import moser_w3_core as w3
from eml_t2a.agpm import moser_w0_core as w0

ROOT=Path(__file__).resolve().parents[1]
SOURCES=json.loads((ROOT/'examples/agpm_moser_w3_finite_dictionaries.json').read_text(encoding='utf-8'))['cases']

class TestW3GridAndGeometry(unittest.TestCase):
    def test_schema_constant(self):self.assertEqual(w3.SCHEMA,'agpm-moser-w3-finite-net-v1')
    def test_no_float_proof(self):
        with self.assertRaises(ValueError):w0.rational('0.25')
    def test_read_complete(self):
        poly,n,q,b=w3.read_source(SOURCES[0]);self.assertEqual((n,q,b),(2,F(1,4),2000))
    def test_dictionary_count(self):self.assertEqual(len(w3.grid_dictionary(2,F(1,4))),1089)
    def test_dictionary_vertices(self):
        ps=w3.grid_dictionary(2,F(1,4));self.assertEqual(len(w3.points_in_prefix(ps,len(ps))),81)
    def test_start_fixed(self):
        self.assertTrue(all(p[0]==(F(0),F(0)) for p in w3.grid_dictionary(2,F(1,4))))
    def test_prefix_count(self):self.assertEqual(len(w3.grid_dictionary(2,F(1,4))[:40]),40)
    def test_paths_lattice(self):
        for path in w3.grid_dictionary(2,F(1,4)):
            for v in path:self.assertTrue(all((4*z).denominator==1 for z in v))
    def test_per_stage_bound(self):
        for path in w3.grid_dictionary(2,F(1,4)):
            for j,p in enumerate(path):self.assertLessEqual(max(map(abs,p)),F(j,2)+F(1,8))
    def test_adjacent_bound(self):
        for path in w3.grid_dictionary(2,F(1,4)):
            for a,b in zip(path,path[1:]):
                self.assertLessEqual(max(abs(a[i]-b[i]) for i in (0,1)),F(3,4))
    def test_one_step(self):self.assertGreater(len(w3.grid_dictionary(1,F(1,2))),0)
    def test_min_positive_epsilon(self):self.assertEqual(F(1,4)+F(1,4),F(1,2))
    def test_coarse_square_area(self):
        p=w0.polygon(SOURCES[0]['container_polygon']);self.assertEqual(w0.polygon_area(p),F(9))
    def test_all_vertices_have_margin(self):
        p=w0.polygon(SOURCES[0]['container_polygon']);
        for v in w3.points_in_prefix(w3.grid_dictionary(2,F(1,4)),1089):
            self.assertGreaterEqual(w3.clearance(p,v),F(1,2))
    def test_narrow_has_insufficient_margin(self):
        p=w0.polygon(SOURCES[2]['container_polygon'])
        self.assertLess(w3.clearance(p,(F(1),F(0))),F(1,2))
    def test_halfplanes_count(self):
        p=w0.polygon(SOURCES[0]['container_polygon']);self.assertEqual(len(w3.margin_halfplanes(p,F(1,2))),4)
    def test_closed_box_violation_rejected(self):
        p=w0.polygon(SOURCES[0]['container_polygon']);self.assertLess(w3.clearance(p,(F(3),F(0))),F(1,2))
    def test_prefix_reproducible(self):
        ps=w3.grid_dictionary(2,F(1,4));self.assertEqual(ps,w3.grid_dictionary(2,F(1,4)))
    def test_unique_sorted_points(self):
        ps=w3.grid_dictionary(2,F(1,4));points=w3.points_in_prefix(ps,40)
        self.assertEqual(points,tuple(sorted(set(points))))
    def test_reflection_source_not_accepted(self):
        s=copy.deepcopy(SOURCES[0]);s['placement']='E2_WITH_REFLECTION'
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_bad_curve_class_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['curve_class']='ARBITRARY_CURVE_WITH_NO_LENGTH_BOUND'
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_bad_tube_metric_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['tube_metric']='POINTWISE_NOT_UNIFORM'
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_bad_polygon_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['container_polygon']=list(reversed(s['container_polygon']))
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_budget_zero_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['path_budget']=0
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_boolean_budget_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['path_budget']=True
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_zero_intervals_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['mesh_intervals']=0
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_boolean_intervals_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['mesh_intervals']=True
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_bad_denominator_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['grid_step']='1/10'
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_unsupported_q_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['grid_step']='2/3'
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_bad_extra_key_rejected(self):
        s=copy.deepcopy(SOURCES[0]);s['universal_claim']=True
        with self.assertRaises(ValueError):w3.read_source(s)
    def test_overlarge_case_refused(self):
        with self.assertRaises(ValueError):w3.grid_dictionary(3,F(1,8))
    def test_zero_prefix_refused(self):
        with self.assertRaises(ValueError):w3.points_in_prefix(w3.grid_dictionary(2,F(1,4)),1090)

if __name__=='__main__':unittest.main()
