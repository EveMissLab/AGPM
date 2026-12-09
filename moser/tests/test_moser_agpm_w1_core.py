"""W1 arithmetic/parameter domain tests; stdlib-only and no AGPM M1 needed."""
from __future__ import annotations
import copy
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from eml_t2a.agpm import moser_w1_core as w1
from eml_t2a.agpm import moser_w0_core as w0

SAMPLE=Path(__file__).resolve().parents[1]/'examples/agpm_moser_w1_affine_families.json'

class TestW1Core(unittest.TestCase):
    def setUp(self):self.source=json.loads(SAMPLE.read_text(encoding='utf-8'))
    def reject(self,mutator):
        s=copy.deepcopy(self.source)
        mutator(s)
        with self.assertRaises((ValueError,TypeError)):
            w1.source_geometry(s)
    def test_sample_has_three_continuum_families(self):
        polygon,fams=w1.source_geometry(self.source)
        self.assertEqual(len(polygon),4)
        self.assertEqual(len(fams),3)
        self.assertEqual(sum(len(cells) for _,cells in fams),4)
        self.assertEqual(sum(len(points) for _,cells in fams for _,ep in cells for _,points in ep),28)
    def test_all_arclengths_identically_one(self):
        for raw in self.source['families']:
            fam=w1.parse_family(raw)
            for t in (F(0),F(1,3),F(1,2),F(2,3),F(1)):
                if fam[1][0] <= t <= fam[1][1]:
                    self.assertEqual(sum((w1.eval_affine(length,t) for _,length in fam[3]),F(0)),1)
    def test_all_declared_cell_interior_parameters_inside(self):
        shape,_=w1.source_geometry(self.source)
        for raw in self.source['families']:
            fam=w1.parse_family(raw)
            for (a,b),motion in fam[4]:
                for t in (a,(a+b)/2,(a+2*b)/3,b):
                    self.assertTrue(all(w0.inside(shape,p) for p in w1.moved_vertices(fam,t,motion)))
    def test_two_cells_touch_at_half(self):
        f=w1.parse_family(self.source['families'][0]);self.assertEqual(f[4][0][0][1],f[4][1][0][0])
    def test_affine_eval_is_exact(self):
        self.assertEqual(w1.eval_affine((F(1,8),F(3,8)),F(2,3)),F(3,8))
    def test_reject_noncanonical_rational(self):self.reject(lambda s:s['families'][0]['links'][0]['length_affine'].__setitem__(0,'0.25'))
    def test_reject_float(self):self.reject(lambda s:s['families'][0]['links'][0]['length_affine'].__setitem__(0,0.25))
    def test_reject_bad_unit_direction(self):self.reject(lambda s:s['families'][0]['links'][0].__setitem__('unit_direction',['1','1']))
    def test_reject_wrong_length_constant(self):self.reject(lambda s:s['families'][0]['links'][0]['length_affine'].__setitem__(0,'1/3'))
    def test_reject_wrong_length_slope(self):self.reject(lambda s:s['families'][0]['links'][0]['length_affine'].__setitem__(1,'1/4'))
    def test_reject_nonpositive_edge(self):self.reject(lambda s:s['families'][0]['links'][1]['length_affine'].__setitem__(0,'0'))
    def test_reject_invalid_domain(self):self.reject(lambda s:s['families'][0].__setitem__('parameter_interval',['1','0']))
    def test_reject_gap_between_cells(self):self.reject(lambda s:s['families'][0]['placement_cells'][1].__setitem__('interval',['3/4','1']))
    def test_reject_overlap_between_cells(self):self.reject(lambda s:s['families'][0]['placement_cells'][1].__setitem__('interval',['1/4','1']))
    def test_reject_uncovered_domain_tail(self):self.reject(lambda s:s['families'][0]['placement_cells'][1].__setitem__('interval',['1/2','3/4']))
    def test_reject_invalid_rotation(self):self.reject(lambda s:s['families'][2]['placement_cells'][0]['motion'].__setitem__('cos','1/2'))
    def test_reject_invalid_handedness(self):self.reject(lambda s:s['families'][2]['placement_cells'][0]['motion'].__setitem__('handedness',0))
    def test_reject_bool_handedness(self):self.reject(lambda s:s['families'][2]['placement_cells'][0]['motion'].__setitem__('handedness',True))
    def test_reject_escaping_polygon(self):self.reject(lambda s:s['families'][1]['placement_cells'][0]['motion']['translation_affine'][0].__setitem__(0,'3'))
    def test_reject_duplicate_ids(self):self.reject(lambda s:s['families'][1].__setitem__('id',s['families'][0]['id']))
    def test_reject_extra_source_key(self):self.reject(lambda s:s.__setitem__('unproved',True))
    def test_reject_curved_polygon_nonconvex(self):self.reject(lambda s:s.__setitem__('polygon',[['0','0'],['1','0'],['1/4','1/4'],['1','1'],['0','1']]))
    def test_reject_missing_links(self):self.reject(lambda s:s['families'][0].__setitem__('links',[]))
    def test_reject_unbounded_cells(self):self.reject(lambda s:s['families'][0].__setitem__('placement_cells',s['families'][0]['placement_cells']*9))

if __name__=='__main__':unittest.main()
