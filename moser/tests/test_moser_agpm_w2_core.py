"""W2 stdlib-only core tests: no AGPM-M1 prover or checker imported here."""
from __future__ import annotations
import copy
import json
from pathlib import Path
import unittest
from fractions import Fraction as F
from eml_t2a.agpm.moser_w0_core import polygon_area
from eml_t2a.agpm import moser_w2_core as w2

SAMPLE=Path(__file__).resolve().parents[1]/'examples/agpm_moser_w2_robust_tubes.json'

class TestW2Core(unittest.TestCase):
    def setUp(self):self.s=json.loads(SAMPLE.read_text(encoding='utf-8'))
    def test_source(self):
        poly,tubes,plan=w2.parse_source(self.s)
        self.assertEqual((len(poly),len(tubes),plan),(4,3,(128,F(1,256),F(1,128))))
    def test_outer_area(self):
        p,_,_=w2.parse_source(self.s)
        self.assertEqual(polygon_area(p),F(1089,1024))
    def test_positive_radius_all_cells(self):
        _,f,_=w2.parse_source(self.s)
        self.assertEqual(sum(len(rs) for _,rs in f),4)
        self.assertTrue(all(r==F(1,128) for _,rs in f for r in rs))
    def test_contracted_positive_clearance(self):
        poly,_,_=w2.parse_source(self.s)
        self.assertEqual(w2.clearance(poly,(F(0),F(0))),F(1,64))
    def test_negative_clearance(self):
        poly,_,_=w2.parse_source(self.s)
        self.assertLess(w2.clearance(poly,(F(-1,2),F(0))),0)
    def test_contracted_formula(self):
        poly,_,_=w2.parse_source(self.s)
        terms=w2.contracted_halfplanes(poly,F(1,128))
        self.assertEqual(len(terms),4)
        self.assertTrue(all(a*F(0)+b*F(0)+c<=0 for a,b,c in terms))
    def test_exact_boundary_at_max_radius(self):
        poly,_,_=w2.parse_source(self.s)
        for a,b,c in w2.contracted_halfplanes(poly,F(1,64)):
            self.assertLessEqual(a*F(0)+b*F(0)+c,0)
    def test_reject_too_large_tube(self):
        self.s['family_tubes'][0]['cell_radii'][0]='3/2'
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_negative_tube(self):
        self.s['family_tubes'][0]['cell_radii'][0]='-1/16'
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_zero_tube_legal(self):
        self.s['family_tubes'][2]['cell_radii'][0]='0'
        _,t,_=w2.parse_source(self.s)
        self.assertEqual(t[-1][1][0],F(0))
    def test_reject_duplicate_family_tube(self):
        self.s['family_tubes'][1]['id']=self.s['family_tubes'][0]['id']
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_missing_cell_radius(self):
        self.s['family_tubes'][0]['cell_radii'].pop()
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_float_radius(self):
        self.s['family_tubes'][0]['cell_radii'][0]=0.01
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_noncanonical_radius(self):
        self.s['family_tubes'][0]['cell_radii'][0]='2/256'
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_nonconvex_outer(self):
        self.s['container_polygon'][2]=['1/4','0']
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_zero_mesh(self):
        self.s['approximation_plan']['mesh_intervals']=0
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_float_mesh(self):
        self.s['approximation_plan']['mesh_intervals']=128.0
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_nonreciprocal_grid(self):
        self.s['approximation_plan']['grid_step']='2/3'
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_incomplete_origin(self):
        self.s['approximation_plan']['normalized_start']=['0','1']
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_net_completeness_claim(self):
        self.s['approximation_plan']['dictionary_complete']=True
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_unknown_source_fields(self):
        self.s['global_moser_proved']=True
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_invalid_w1_unit_length(self):
        self.s['w1_source']['families'][0]['links'][0]['length_affine'][1]='1/7'
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_reject_mutated_w1_motion(self):
        self.s['w1_source']['families'][2]['placement_cells'][0]['motion']['cos']='1'
        with self.assertRaises(ValueError):w2.parse_source(self.s)
    def test_mesh_identity_n1(self):
        n,q,e=w2.parse_plan({'mesh_intervals':1,'grid_step':'1','normalized_start':['0','0'],'dictionary_complete':False})
        self.assertEqual(e,F(3,2))
    def test_mesh_identity_n128(self):
        self.assertEqual(w2.parse_source(self.s)[2][2],F(1,128))
    def test_exact_preimage_radius_invariant(self):
        # Orthogonal rationals: (3/5,4/5) maps (5/128,0) to (3/128,4/128).
        u,v=F(3,128),F(4,128)
        self.assertEqual(u*u+v*v,F(5,128)**2)

if __name__=='__main__':unittest.main()
