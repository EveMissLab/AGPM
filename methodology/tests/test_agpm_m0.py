"""Run: python -m unittest discover -s tests -p 'test_agpm_m0.py' -v"""
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from eml_t2a.agpm import (RationalBox, certified_pi, grid_index, grid_box,
                          outer_box_shell, outer_point_shell,
                          inner_point_shell, witness_in_box_outer)

class AGPMM0Test(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pi=certified_pi(12)
        cls.zero=(F(0),F(0))

    def test_pi_enclosure_and_nonempty(self):
        self.assertLess(F(314159,100000),self.pi.lower)
        self.assertLess(self.pi.lower,self.pi.upper)
        self.assertLess(self.pi.upper,F(314160,100000))

    def test_grid_negative_and_boundary(self):
        self.assertEqual(grid_index((F(-1,2),F(1)),self.zero,(F(1),F(1)),0),(-1,1))
        self.assertEqual(grid_index(self.zero,self.zero,(F(1),F(1)),2),(0,0))
        box=grid_box((1,2),self.zero,(F(1),F(1)),1)
        self.assertTrue(box.contains((F(1,2),F(1))))
        self.assertFalse(box.contains((F(1),F(1))))

    def test_shell_box_certain_empty(self):
        box=RationalBox(((F(0),F(1)),(F(0),F(1))))
        self.assertEqual(outer_box_shell(box,self.zero,1,self.pi).status,'EMPTY_PROVED')

    def test_shell_box_certain_full(self):
        box=RationalBox(((F(4),F(5)),(F(0),F(1))))
        self.assertEqual(outer_box_shell(box,self.zero,1,self.pi).status,'FULL_PROVED')

    def test_certified_witness_and_rejection(self):
        box=RationalBox(((F(4),F(8)),(F(0),F(4))))
        self.assertEqual(witness_in_box_outer((F(4),F(1)),box,self.zero,1,self.pi).status,'WITNESS_PROVED')
        self.assertEqual(witness_in_box_outer((F(8),F(1)),box,self.zero,1,self.pi).status,'REJECTED')

    def test_center_shell_0_and_not_shell_1(self):
        self.assertEqual(outer_point_shell(self.zero,self.zero,0,self.pi).status,'WITNESS_PROVED')
        self.assertEqual(outer_point_shell(self.zero,self.zero,1,self.pi).status,'EMPTY_PROVED')

    def test_inner_examples(self):
        self.assertEqual(inner_point_shell(self.zero,self.zero,F(1),0,self.pi).status,'WITNESS_PROVED')
        self.assertEqual(inner_point_shell((F(1,2),F(0)),self.zero,F(1),0,self.pi).status,'WITNESS_PROVED')
        self.assertEqual(inner_point_shell((F(4,5),F(0)),self.zero,F(1),1,self.pi).status,'WITNESS_PROVED')
        self.assertEqual(inner_point_shell((F(1),F(0)),self.zero,F(1),10,self.pi).status,'EMPTY_PROVED')

    def test_center_point_not_half_open_box_endpoint(self):
        box=RationalBox(((F(0),F(1)),(F(0),F(1))))
        self.assertEqual(witness_in_box_outer((F(1),F(1)),box,(F(1),F(1)),0,self.pi).status,'REJECTED')

    def test_safe_regular_grid_sample_checks(self):
        # Cross-check certified whole-box claims against all coarse rational
        # samples, and ask the independent point predicate to confirm or reject.
        for i in range(-7,8):
            for j in range(-7,8):
                box=RationalBox(((F(i),F(i+1)),(F(j),F(j+1))))
                for n in range(4):
                    status=outer_box_shell(box,self.zero,n,self.pi).status
                    if status not in ('EMPTY_PROVED','FULL_PROVED'):
                        continue
                    for a in (F(1,7),F(3,7),F(6,7)):
                        for b in (F(1,7),F(3,7),F(6,7)):
                            point=(F(i)+a,F(j)+b)
                            actual=outer_point_shell(point,self.zero,n,self.pi).status
                            if status=='EMPTY_PROVED':
                                self.assertEqual(actual,'EMPTY_PROVED')
                            else:
                                self.assertEqual(actual,'WITNESS_PROVED')

    def test_single_point_address_one_shell_in_finite_window(self):
        pts=[(F(a,3),F(b,3)) for a,b in ((0,0),(1,3),(12,1),(23,4),(31,9),(-9,3))]
        for p in pts:
            statuses=[outer_point_shell(p,self.zero,n,self.pi).status for n in range(5)]
            # At most one shell receives a YES certificate; others may be UNKNOWN.
            self.assertLessEqual(statuses.count('WITNESS_PROVED'),1)

if __name__=='__main__':
    unittest.main()
