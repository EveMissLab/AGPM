"""Independent arithmetic/geometry input contracts for W9 (no Moser optimum claim)."""
import unittest,json
from pathlib import Path
from fractions import Fraction as F
from eml_t2a.agpm import moser_w9_core as w9
from eml_t2a.agpm import moser_w8_checker as w8c
from eml_t2a.agpm.moser_w0_core import polygon_area,digest
ROOT=Path(__file__).resolve().parents[1]

class W9CoreTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples=json.loads((ROOT/'examples/agpm_moser_w9_joint_cases.json').read_text(encoding='utf-8'))['cases']
        cls.prior=json.loads((ROOT/'evidence/AGPM_MOSER_W8_REFERENCE_REPLAY.json').read_text(encoding='utf-8'))
        cls.parent=cls.prior['profiles'][0]['certificate']
        cls.data=w9.placements(cls.samples[0],cls.parent)
    def test_01_parent_sha(self): self.assertEqual(digest(self.prior),w9.PARENT_REPLAY_SHA)
    def test_02_parent_main_sha(self): self.assertEqual(digest(self.parent),w9.PARENT_MAIN_SHA)
    def test_03_parent_independent(self): self.assertTrue(w8c.verify(self.parent).accepted)
    def test_04_policy(self): self.assertEqual(w9.parse_source(self.samples[0]),17)
    def test_05_noncanonical_source(self):
        with self.assertRaises(ValueError):w9.parse_source(dict(self.samples[0],untrusted=True))
    def test_06_bad_parent_hash(self):
        with self.assertRaises(ValueError):w9.parse_source({**self.samples[0],'parent_w8_replay_sha256':'0'*64})
    def test_07_bad_denominator(self):
        with self.assertRaises(ValueError):w9.parse_source({**self.samples[0],'support_inward_denominator':256})
    def test_08_bad_support_count(self):
        with self.assertRaises(ValueError):w9.parse_source({**self.samples[0],'support_inward_steps':36})
    def test_09_bad_catalog_budget(self):
        with self.assertRaises(ValueError):w9.parse_source({**self.samples[0],'max_catalog_candidates':18})
    def test_10_budget_parses(self): self.assertEqual(w9.parse_source(self.samples[1]),4)
    def test_11_variants_distinct(self):
        c=w9.catalog(self.parent['chosen_signed_tilt_steps']);self.assertEqual(len(c),17)
        self.assertEqual(len(set(p for i,p in c)),17)
    def test_12_catalog_index(self):
        self.assertEqual(self.data['chosen_index'],15)
        self.assertEqual(self.data['steps'],(0,12,0,0,0,0,0,-1))
    def test_13_area_strict(self): self.assertLess(self.data['new_area'],self.data['old_area'])
    def test_14_area_exact(self):
        self.assertEqual(str(self.data['new_area']),'830330978200443183710333/211541331529692799303680')
    def test_15_polygon_valid(self):
        pts,area=w9.shape(self.data['rhs'],self.data['steps'])
        self.assertEqual(pts,self.data['new_polygon']);self.assertEqual(area,polygon_area(pts))
    def test_16_positive_slack(self): self.assertGreater(self.data['min_slack'],F(0))
    def test_17_all_paths(self):self.assertEqual(len(self.data['placements']),1089)
    def test_18_midpoint_set(self):self.assertEqual(len(self.data['points']),1939)
    def test_19_se2_cells(self):
        self.assertTrue(all(cell[2]==1 for cell in w9.reference(self.parent)[-1]))
    def test_20_both_signs(self):
        variants=w9.catalog([0]*8)
        self.assertEqual(variants[15][1][-1],-1)
        self.assertEqual(variants[16][1][-1],1)
    def test_21_blank_vertices(self):
        self.assertIsNone(w9.pick_translation(((F(1),F(0)),(F(-1),F(0))), (F(-1),F(-1))))
    def test_22_unit_square(self):
        pts=w9.pick_translation(((F(1),F(0)),(F(0),F(1)),(F(-1),F(0)),(F(0),F(-1))), (F(1),)*4)
        self.assertEqual(pts,(F(0),F(0)))
    def test_23_deterministic(self):
        again=w9.placements(self.samples[0],self.parent)
        self.assertEqual(again['steps'],self.data['steps'])
        self.assertEqual(again['placements'],self.data['placements'])
    def test_24_bounds_sample(self):
        paths=((F(0),F(0)),(F(1,2),F(-1,2)))
        normals=((F(1),F(0)),)
        cell=(F(0),F(1,2048),1)
        bound=w9.project_upper(paths,cell,normals,F(1,2))[0]
        self.assertGreaterEqual(bound,F(1))
    def test_25_scope_has_no_optimum(self):
        self.assertIn('not',w9.NOTE.lower())

if __name__=='__main__':unittest.main()
