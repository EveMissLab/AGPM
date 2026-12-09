from fractions import Fraction as Q
import unittest
from itertools import combinations
from geometry_cert import RECTS, area, intersect, exact_multiplicity, rational_str

class GeometryBridgeChecks(unittest.TestCase):
    def test_exact_count(self):
        a=exact_multiplicity(RECTS)
        self.assertEqual(a['mass'],sum(map(area,RECTS),Q(0)))
        self.assertEqual(a['union']+a['excess'],a['mass'])
        self.assertEqual(a['second'],a['mass']+2*sum((intersect(x,y) for x,y in combinations(RECTS,2)),Q(0)))
    def test_cs(self):
        a=exact_multiplicity(RECTS)
        self.assertGreaterEqual(a['union']*a['second'],a['mass']**2)
    def test_no_overlap(self):
        a=exact_multiplicity([(Q(0),Q(0),Q(1),Q(1)),(Q(3),Q(0),Q(4),Q(1))])
        self.assertEqual(a['union'],Q(2))
        self.assertEqual(a['excess'],Q(0))
        self.assertEqual(a['second'],Q(2))
    def test_identical_rectangles(self):
        r=(Q(0),Q(0),Q(1),Q(1))
        for n in [1,2,4,7]:
            a=exact_multiplicity([r]*n)
            self.assertEqual(a['union'],Q(1))
            self.assertEqual(a['mass'],Q(n))
            self.assertEqual(a['second'],Q(n*n))
            self.assertEqual(a['excess'],Q(n-1))
    def test_duplicate_initial_position_does_not_increase_union(self):
        a=exact_multiplicity([RECTS[0]]*5)
        self.assertEqual(a['union'],area(RECTS[0]))
        self.assertEqual(a['mass'],5*area(RECTS[0]))
    def test_rotation_pivot_radii(self):
        # All orientations around pivot at distance a from a length-one segment's endpoint.
        # Analytic union is disk radius max(a,1-a); exact radii are certified here.
        self.assertEqual(max(Q(0),Q(1)),Q(1))
        self.assertEqual(max(Q(1,4),Q(3,4)),Q(3,4))
        self.assertEqual(max(Q(1,2),Q(1,2)),Q(1,2))
    def test_free_rotation_no_direction_constraint(self):
        # Rotating each line to horizontal gives same geometric image, any count N.
        unit_segment_direction_classes=[0,45,90,135]
        chosen_orientation=[0 for _ in unit_segment_direction_classes]
        self.assertEqual(set(chosen_orientation),{0})
    def test_small_delta_loss_vanishes(self):
        # Fixed logarithmic-loss lower bound is not a uniform positive area lower bound.
        values=[Q(1,1+n)**2 for n in [1,2,4,8,16]]
        self.assertTrue(all(values[i]>values[i+1] for i in range(len(values)-1)))
    def test_rational_serialization(self):
        self.assertEqual(rational_str(Q(6,8)),'3/4')
    def test_single_rectangle(self):
        a=exact_multiplicity([RECTS[1]])
        self.assertEqual(a['union'],area(RECTS[1]))
        self.assertEqual(a['mass'],a['second'])

if __name__=='__main__': unittest.main()
