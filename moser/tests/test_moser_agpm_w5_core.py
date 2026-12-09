"""W5 source, exact Cayley interval hull, convex polygon and adversarial tests."""
import json
from pathlib import Path
from fractions import Fraction as F
import unittest
from copy import deepcopy
from eml_t2a.agpm import moser_w0_core as w0,moser_w3_core as w3,moser_w5_core as w5

ROOT=Path(__file__).resolve().parents[1]

class W5Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cases=json.loads((ROOT/'examples/agpm_moser_w5_angle_cells.json').read_text(encoding='utf-8'))['cases']
        cls.source=cls.cases[0]
        cls.poly,cls.n,cls.q,cls.budget,cls.policy,cls.cells=w5.read_source(cls.source)
        cls.paths=w3.grid_dictionary(cls.n,cls.q)
    def bad(self,key,value):
        src=deepcopy(self.source)
        src[key]=value
        with self.assertRaises((TypeError,ValueError)):w5.read_source(src)
    def test_polygon_eight_edges(self):self.assertEqual(len(self.poly),8)
    def test_area_exact(self):self.assertEqual(w0.polygon_area(self.poly),F(2145,512))
    def test_polygon_not_rectangle(self):self.assertNotEqual(len(self.poly),4)
    def test_all_dictionary_paths(self):self.assertEqual(len(self.paths),1089)
    def test_catalog_policy(self):self.assertEqual(self.policy,'SE2_ONLY')
    def test_cells_count(self):self.assertEqual(len(self.cells),4)
    def test_cayley_zero_midpoint(self):self.assertEqual(w5.midpoint_rotation(F(0)),(1,0))
    def test_cayley_quarter_turn_midpoint(self):self.assertEqual(w5.midpoint_rotation(F(1)),(0,1))
    def test_cayley_pythagorean_midpoint(self):self.assertEqual(w5.midpoint_rotation(F(-3,4)),(F(7,25),-F(24,25)))
    def test_cayley_identity_for_100_rationals(self):
        for k in range(-50,50):
            c,s=w5.midpoint_rotation(F(k,37))
            self.assertEqual(c*c+s*s,F(1))
    def test_interval_encloses_dense_exact_samples(self):
        for t,h,e in self.cells:
            ci,si=w5.trig_interval(t,h)
            for j in range(17):
                u=t-h+F(j,8)*h
                c,s=w5.midpoint_rotation(u)
                self.assertLessEqual(ci[0],c);self.assertLessEqual(c,ci[1])
                self.assertLessEqual(si[0],s);self.assertLessEqual(s,si[1])
    def test_interval_nonzero(self):
        c,s=w5.trig_interval(F(0),F(1,2048))
        self.assertLess(c[0],c[1]);self.assertLess(s[0],s[1])
    def test_all_paths_cover_wide_octagon(self):
        counts=[0]*4
        for path in self.paths:
            choice=w5.choose(path,self.cells,self.poly,F(1,2))
            self.assertIsNotNone(choice)
            counts[choice[0]]+=1
            self.assertLessEqual(choice[1][3],F(0))
        self.assertEqual(counts,[957,116,8,8])
    def test_reflection_only_complete(self):
        poly,n,q,budget,policy,cells=w5.read_source(self.cases[3])
        self.assertEqual(policy,'E2_ALLOWED')
        self.assertEqual(cells[0][2],-1)
        for p in self.paths:
            self.assertIsNotNone(w5.choose(p,cells,poly,F(1,2)))
    def test_thin_octagon_is_not_complete(self):
        poly,n,q,budget,policy,cells=w5.read_source(self.cases[2])
        self.assertTrue(any(w5.choose(p,cells,poly,F(1,2)) is None for p in self.paths))
    def test_real_cell_explicit_endpoint_checks(self):
        path=((F(0),F(0)),(F(1,2),F(1,4)),(F(1),F(1,2)))
        t,h,e=self.cells[0]
        placed=w5.certified_interval_placement(path,(t,h,e),self.poly,F(1,2))
        self.assertIsNotNone(placed)
        for u in (t-h,t,t+h):
            c,s=w5.midpoint_rotation(u)
            tx,ty=placed[:2]
            for x,y in path:
                point=(c*x-s*y+tx,s*x+c*y+ty)
                self.assertGreaterEqual(w3.clearance(self.poly,point),F(1,2))
    def test_triangle_accepted_as_general_poly(self):
        source=deepcopy(self.source)
        source['container_polygon']=[['-5','-5'],['5','-5'],['0','8']]
        self.assertEqual(len(w5.read_source(source)[0]),3)
    def test_invalid_source_unknown_field(self):
        source=deepcopy(self.source);source['foo']=2
        with self.assertRaises(ValueError):w5.read_source(source)
    def test_invalid_source_missing_field(self):
        source=deepcopy(self.source);source.pop('angle_cells')
        with self.assertRaises(ValueError):w5.read_source(source)
    def test_invalid_case_id(self):self.bad('id','../../bad')
    def test_invalid_polygon_self_cross(self):self.bad('container_polygon',[['0','0'],['2','2'],['0','2'],['2','0']])
    def test_invalid_polygon_collinear(self):self.bad('container_polygon',[['0','0'],['1','0'],['2','0'],['2','2'],['0','2']])
    def test_invalid_polygon_repeated_vertex(self):self.bad('container_polygon',[['0','0'],['1','0'],['1','1'],['0','0']])
    def test_invalid_polygon_float(self):self.bad('container_polygon',[[0.0,0],['1','0'],['0','1']])
    def test_invalid_polygon_reverse_order(self):self.bad('container_polygon',list(reversed(self.source['container_polygon'])))
    def test_invalid_mesh_zero(self):self.bad('mesh_intervals',0)
    def test_invalid_mesh_big(self):self.bad('mesh_intervals',4)
    def test_invalid_mesh_bool(self):self.bad('mesh_intervals',True)
    def test_invalid_step_nonreciprocal(self):self.bad('grid_step','2/5')
    def test_invalid_step_out_of_range(self):self.bad('grid_step','1/9')
    def test_invalid_step_float(self):self.bad('grid_step',0.25)
    def test_invalid_budget_zero(self):self.bad('path_budget',0)
    def test_invalid_budget_huge(self):self.bad('path_budget',20001)
    def test_invalid_budget_bool(self):self.bad('path_budget',True)
    def test_invalid_class(self):self.bad('curve_class','SAMPLE_ONLY')
    def test_invalid_metric(self):self.bad('tube_metric','HAUSDORFF_UNCERTIFIED')
    def test_invalid_policy(self):self.bad('orientation_policy','SE2_OR_E2')
    def test_catalog_empty(self):self.bad('angle_cells',[])
    def test_catalog_too_many(self):self.bad('angle_cells',self.source['angle_cells']*9)
    def test_catalog_duplicate(self):self.bad('angle_cells',[self.source['angle_cells'][0]]*2)
    def test_catalog_malformed(self):self.bad('angle_cells',[{'half_angle_center':'0','half_angle_radius':'1/2048'}])
    def test_catalog_extra_key(self):self.bad('angle_cells',[dict(self.source['angle_cells'][0],foo=0)])
    def test_radius_zero_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_radius']='0';self.bad('angle_cells',[c])
    def test_radius_negative_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_radius']='-1/64';self.bad('angle_cells',[c])
    def test_radius_too_large_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_radius']='1/63';self.bad('angle_cells',[c])
    def test_angle_outside_domain_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_center']='2';self.bad('angle_cells',[c])
    def test_angle_float_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_center']=0.0;self.bad('angle_cells',[c])
    def test_angle_noncanonical_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_center']='0/1';self.bad('angle_cells',[c])
    def test_hand_bool_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['handedness']=True;self.bad('angle_cells',[c])
    def test_hand_bad_integer_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['handedness']=0;self.bad('angle_cells',[c])
    def test_reflection_in_se2_reject(self):
        c=deepcopy(self.source['angle_cells'][0]);c['handedness']=-1;self.bad('angle_cells',[c])
    def test_reflection_in_e2_accept(self):
        self.assertEqual(w5.read_source(self.cases[3])[-1][0][-1],-1)
    def test_zero_length_cell_not_allowed(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_radius']='0';self.bad('angle_cells',[c])
    def test_shape_with_wider_radius_still_valid(self):
        c=deepcopy(self.source['angle_cells'][0]);c['half_angle_radius']='1/64'
        obj=deepcopy(self.source);obj['angle_cells']=[c]
        self.assertEqual(w5.read_source(obj)[-1][0][1],F(1,64))

if __name__=='__main__':unittest.main()
