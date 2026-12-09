"""W4 exact core tests. Tested objects are bounded toy nets, not optimum curves."""
import unittest
from fractions import Fraction as F
from copy import deepcopy
from eml_t2a.agpm import moser_w4_core as w4
from eml_t2a.agpm import moser_w3_core as w3


class W4Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rect=((F(-9,8),F(-7,8)),(F(9,8),F(-7,8)),(F(9,8),F(7,8)),(F(-9,8),F(7,8)))
        cls.rots=((F(1),F(0),1),(F(0),F(1),1),(F(7,25),F(-24,25),1),(F(7,25),F(24,25),1))
        cls.source={
            'id':'test_w4','container_polygon':[['-9/8','-7/8'],['9/8','-7/8'],['9/8','7/8'],['-9/8','7/8']],
            'mesh_intervals':2,'grid_step':'1/4','path_budget':2000,
            'curve_class':w3.CURVE_CLASS,'tube_metric':w3.TUBE_METRIC,
            'orientation_policy':'SE2_ONLY','rotations':[
              {'cos':str(c),'sin':str(s),'handedness':e} for c,s,e in cls.rots]}
        cls.paths=w3.grid_dictionary(2,F(1,4))

    def bad(self,changes):
        x=deepcopy(self.source);x.update(changes)
        with self.assertRaises((ValueError,TypeError)):
            w4.read_source(x)

    def test_exact_source_accepted(self):
        poly,n,q,budget,policy,rots=w4.read_source(self.source)
        self.assertEqual((poly,n,q,budget,policy,rots),(self.rect,2,F(1,4),2000,'SE2_ONLY',self.rots))
    def test_path_count(self):self.assertEqual(len(self.paths),1089)
    def test_unit_orthogonality(self):
        for c,s,e in self.rots:self.assertEqual(c*c+s*s,1)
    def test_source_reject_additional_key(self):self.bad({'extra':0})
    def test_source_reject_missing_key(self):
        x=deepcopy(self.source);del x['rotations']
        with self.assertRaises(ValueError):w4.read_source(x)
    def test_invalid_id(self):self.bad({'id':'../out'})
    def test_no_polygon(self):self.bad({'container_polygon':[]})
    def test_triangle_not_rectangle(self):self.bad({'container_polygon':[['0','0'],['1','0'],['0','1']]})
    def test_rectangle_wrong_corner_order(self):self.bad({'container_polygon':[['9/8','-7/8'],['9/8','7/8'],['-9/8','7/8'],['-9/8','-7/8']]})
    def test_n_zero(self):self.bad({'mesh_intervals':0})
    def test_n_four(self):self.bad({'mesh_intervals':4})
    def test_n_bool(self):self.bad({'mesh_intervals':True})
    def test_step_float(self):self.bad({'grid_step':0.25})
    def test_step_wrong(self):self.bad({'grid_step':'1/9'})
    def test_budget_zero(self):self.bad({'path_budget':0})
    def test_budget_huge(self):self.bad({'path_budget':20001})
    def test_budget_bool(self):self.bad({'path_budget':True})
    def test_curve_class_changed(self):self.bad({'curve_class':'SAMPLED_CURVES_ONLY'})
    def test_metric_changed(self):self.bad({'tube_metric':'HAUSDORFF_ASSUMED'})
    def test_policy_invalid(self):self.bad({'orientation_policy':'NO_REFLECTIONS_BUT_E2'})
    def test_no_rotations(self):self.bad({'rotations':[]})
    def test_too_many_rotations(self):self.bad({'rotations':[self.source['rotations'][0]]*33})
    def test_duplicate_rotations(self):self.bad({'rotations':[self.source['rotations'][0]]*2})
    def test_rotation_not_unit(self):self.bad({'rotations':[{'cos':'1/2','sin':'1/2','handedness':1}]})
    def test_rotation_float(self):self.bad({'rotations':[{'cos':1.0,'sin':'0','handedness':1}]})
    def test_rotation_bool(self):self.bad({'rotations':[{'cos':'1','sin':'0','handedness':True}]})
    def test_rotation_reversing_in_se2(self):self.bad({'rotations':[{'cos':'1','sin':'0','handedness':-1}]})
    def test_reversing_valid_in_e2(self):
        x=deepcopy(self.source);x['orientation_policy']='E2_ALLOWED';x['rotations']=[{'cos':'1','sin':'0','handedness':-1}]
        self.assertEqual(w4.read_source(x)[-1],((F(1),F(0),-1),))
    def test_extra_rotation_key(self):self.bad({'rotations':[{'cos':'1','sin':'0','handedness':1,'tx':'0'}]})
    def test_translate_centered(self):
        path=((F(0),F(0)),(F(1,2),F(0)),(F(1),F(0)))
        tx,ty,q=w4.placement(path,self.rots[0],self.rect,F(1,2))
        self.assertEqual((tx,ty),(F(-1,2),F(0)))
        self.assertEqual(q[0],(F(-1,2),F(0)))
        self.assertEqual(q[-1],(F(1,2),F(0)))
    def test_direct_margins(self):
        for p in self.paths:
            choice=w4.choose(p,self.rots,self.rect,F(1,2))
            self.assertIsNotNone(choice)
            for x,y in choice[1][-1]:
                self.assertLessEqual(abs(x),F(5,8))
                self.assertLessEqual(abs(y),F(3,8))
    def test_rotation_not_only_identity(self):
        counts=[0]*4
        for p in self.paths:counts[w4.choose(p,self.rots,self.rect,F(1,2))[0]]+=1
        self.assertEqual(counts,[957,116,8,8])
    def test_width_insufficient(self):
        thin=((F(-3,4),F(-3,4)),(F(3,4),F(-3,4)),(F(3,4),F(3,4)),(F(-3,4),F(3,4)))
        path=((F(0),F(0)),(F(1,2),F(0)),(F(1),F(0)))
        self.assertIsNone(w4.choose(path,self.rots,thin,F(1,2)))
    def test_reflection_isometry(self):
        path=((F(0),F(0)),(F(1,2),F(1,2)))
        square=((F(-1),F(-1)),(F(1),F(-1)),(F(1),F(1)),(F(-1),F(1)))
        self.assertIsNotNone(w4.placement(path,(F(1),F(0),-1),square,F(1,2)))
    def test_radius_cannot_drop(self):
        path=((F(0),F(0)),(F(1),F(0)))
        self.assertIsNone(w4.placement(path,(F(1),F(0),1),self.rect,F(1)))
    def test_dictionary_rounding_completeness_illustration(self):
        # A finite illustrative snapped straight unit line is present in the complete net.
        straight=((F(0),F(0)),(F(1,2),F(0)),(F(1),F(0)))
        self.assertIn(straight,self.paths)

if __name__=='__main__':unittest.main()
