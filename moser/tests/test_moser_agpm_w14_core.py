"""W14 pure exact-rational necessary-liftability and motion tests."""
from __future__ import annotations
import unittest,copy,json
from fractions import Fraction as F
from pathlib import Path
from eml_t2a.agpm import moser_w14_core as c,moser_w14_checker as v
from eml_t2a.agpm import moser_w10_core as w10,moser_w13_core as w13

class W14Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.paths,cls.kept,cls.excluded=c.net()
        cls.exclusion_map={x['path_index']:x for x in cls.excluded}
    def test_001_total(self):self.assertEqual(len(self.paths),1089)
    def test_002_retained(self):self.assertEqual(len(self.kept),725)
    def test_003_pruned(self):self.assertEqual(len(self.excluded),364)
    def test_004_disjoint(self):self.assertFalse(set(self.kept)&set(self.exclusion_map))
    def test_005_union(self):self.assertEqual(set(self.kept)|set(self.exclusion_map),set(range(1089)))
    def test_006_in_order(self):self.assertEqual(self.kept,sorted(self.kept))
    def test_007_exclusions_in_order(self):self.assertEqual(list(self.exclusion_map),sorted(self.exclusion_map))
    def test_008_independent_partition(self):
        a,b=v.independent_partition(self.paths)
        self.assertEqual(a,self.kept);self.assertEqual(b,self.excluded)
    def test_009_original_impossible_diagonal(self):self.assertIn(0,self.exclusion_map)
    def test_010_critical_w13_paths_removed(self):
        critical=[0,36,126,167,198,240,344,392,696,744,848,890,921,962,1052,1088]
        self.assertTrue(all(i in self.exclusion_map for i in critical))
    def test_011_each_rejected_by_strict_distance(self):
        for r in self.excluded:
            i,j=r['pair'];self.assertGreater(F(r['distance_squared']),F(r['allowed_squared']))
            self.assertEqual(r['distance_squared'],str(v._gap(self.paths[r['path_index']],i,j)[2]))
    def test_012_origin_no_rounding_error(self):
        q=c.QSTEP
        self.assertEqual(c.separation(((F(0),F(0)),(q,q)),0,1)[0],q/2)
    def test_013_two_rounded_sample_error(self):
        path=((F(0),F(0)),(F(-1,2),F(0)),(F(1,2),F(0)))
        self.assertEqual(c.separation(path,1,2)[0],F(3,4))
    def test_014_strict_exclusion_only(self):
        # at the limit, equality cannot exclude the rounded path
        path=((F(0),F(0)),(F(5,8),F(0)),(F(0),F(0)))
        self.assertEqual(c.separation(path,0,1)[2],F(1,4))
        self.assertEqual(c.separation(path,0,1)[3],F(1,4))
    def test_015_full_kinematics_certificate(self):
        p,a=w10.polygon(c.TARGET_STEP);_,old=w10.polygon(c.PARENT_STEP)
        self.assertGreater(old,a)
    def test_016_target_is_rational(self):self.assertEqual(c.TARGET_STEP,2048)
    def test_017_step_is_dyadic(self):self.assertEqual(F(c.TARGET_STEP,c.DEN),F(1,32))
    def test_018_angle_list(self):self.assertEqual(len(w13.cells()),65)
    def test_019_4segment_motion_first_path(self):
        parent=json.loads((Path(__file__).resolve().parents[1]/'evidence/AGPM_MOSER_W13_REFERENCE_REPLAY.json').read_text('utf8'))
        src=parent['profiles'][0]['certificate'];idx=self.kept[0]
        rhs=tuple(h-F(2048,65536) for h in w10.SUPPORTS)
        j=src['placements'][idx]['angle_cell_index'];move=c.motion_for(self.paths[idx],w13.cells()[j],4,rhs)
        self.assertIsNotNone(move);self.assertEqual(len(move),5)
    def test_020_invalid_segment_count(self):
        rhs=tuple(h-F(2048,65536) for h in w10.SUPPORTS)
        self.assertIsNone(c.motion_for(self.paths[self.kept[0]],w13.cells()[0],3,rhs))
    def test_021_no_other_orientation(self):
        rhs=tuple(h-F(2048,65536) for h in w10.SUPPORTS)
        self.assertIsNone(c.motion_for(self.paths[self.kept[0]],(F(0),F(1,64),-1),2,rhs))
    def test_022_no_w3_dictionary_modification(self):
        self.assertEqual(self.paths,w10.dictionary())
    def test_023_nonzero_area_delta(self):
        prev=w10.polygon(136)[1];now=w10.polygon(2048)[1]
        self.assertEqual(prev-now,F('57057885342219832414517/251205331191510199173120'))
    def test_024_error_radius_preserved(self):self.assertEqual(c.w12.EPS,F(1,2))

# Round a straight valid 1-Lipschitz line to its nearest-grid samples; ties are
# chosen down. Every such path must survive necessary-liftability exclusion.
def nearest(x,q):
    f=x//q;r=x-f*q
    return (f+(1 if 2*r>q else 0))*q

def line_test(self,velocity):
    q=F(1,4)
    pts=tuple((nearest(F(i,2)*velocity[0],q),nearest(F(i,2)*velocity[1],q))
              for i in range(3))
    self.assertIn(pts,w10.dictionary())
    self.assertIsNone(c.classify(pts))

for k,vel in enumerate([(F(0),F(0)),(F(1),F(0)),(F(-1),F(0)),
                         (F(3,5),F(4,5)),(F(-3,5),F(-4,5)),
                         (F(5,13),F(12,13)),(F(-5,13),F(12,13)),
                         (F(1,2),F(1,2)),(F(1,2),-F(1,2)),
                         (F(4,5),-F(3,5))]):
    def make_test(vv=vel):
        def t(self):line_test(self,vv)
        return t
    setattr(W14Core,f'test_025_valid_lipschitz_rounding_{k:02d}',make_test())

if __name__=='__main__':unittest.main()
