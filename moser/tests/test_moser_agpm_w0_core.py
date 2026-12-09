"""These exact-math tests run even if upstream AGPM M1 is not mounted."""
import copy
from fractions import Fraction as F
import json
from pathlib import Path
import unittest
from eml_t2a.agpm import moser_w0_core as g

SAMPLE=Path(__file__).resolve().parents[1]/"examples/agpm_moser_w0_sample.json"

class TestMoserW0Geometry(unittest.TestCase):
    def setUp(self):
        self.source=json.loads(SAMPLE.read_text(encoding="utf-8"))

    def test_reference_cases(self):
        v,cases=g.source_geometry(self.source)
        self.assertEqual(g.polygon_area(v),F(1))
        self.assertEqual(len(cases),5)
        self.assertTrue(all(g.inside(v,p) for _,points in cases for p in points))

    def test_unit_arc_lengths(self):
        for case in self.source["cases"]: self.assertGreater(len(g.curve(case)),1)

    def test_diagonal_unit_length(self):
        p=g.curve(self.source["cases"][2])
        self.assertEqual((p[1][0]**2+p[1][1]**2),F(1))

    def test_rotation_reflection(self):
        cases=self.source["cases"]
        self.assertEqual(g.moved(g.curve(cases[4]),g.motion(cases[4]["motion"]))[-1],(F(0),F(1)))
        self.assertEqual(g.moved(g.curve(cases[3]),g.motion(cases[3]["motion"]))[-1],(F(3,5),F(0)))

    def test_exact_halfplanes(self):
        v,_=g.source_geometry(self.source)
        self.assertTrue(g.inside(v,(F(1),F(1))))
        self.assertFalse(g.inside(v,(F(1001,1000),F(1,2))))

    def test_area_changes_with_polygon(self):
        self.source["polygon"][1][0]="2"
        v,_=g.source_geometry(self.source)
        self.assertEqual(g.polygon_area(v),F(3,2))

    def test_wrong_segment_length_rejected(self):
        self.source["cases"][1]["lengths"][0]="1/2"
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_wrong_total_length_rejected(self):
        self.source["cases"][0]["polyline"][1][0]="1/2"
        self.source["cases"][0]["lengths"]=["1/2"]
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_shifted_motion_outside_rejected(self):
        self.source["cases"][0]["motion"]["tx"]="1/100"
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_float_rejected(self):
        self.source["polygon"][0][0]=0.0
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_json_decimal_rejected(self):
        self.source["polygon"][0][0]="0.0"
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_nonreduced_fraction_rejected(self):
        self.source["cases"][0]["polyline"][0][0]="0/2"
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_wrong_rotation_rejected(self):
        self.source["cases"][0]["motion"]["cos"]="1/2"
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_bad_handedness_rejected(self):
        self.source["cases"][0]["motion"]["handedness"]=0
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_duplicate_case_rejected(self):
        self.source["cases"][1]["id"]=self.source["cases"][0]["id"]
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_clockwise_rejected(self):
        self.source["polygon"].reverse()
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_nonconvex_rejected(self):
        self.source["polygon"]=[["0","0"],["1","0"],["1/2","1/2"],["1","1"],["0","1"]]
        with self.assertRaises(ValueError):g.source_geometry(self.source)

    def test_boundary_accepted(self):
        v,_=g.source_geometry(self.source)
        self.assertTrue(g.inside(v,(F(0),F(0))))
        self.assertTrue(g.inside(v,(F(1),F(1))))

    def test_hash_deterministic(self):
        self.assertEqual(g.digest(self.source),g.digest(copy.deepcopy(self.source)))
        changed=copy.deepcopy(self.source)
        changed["cases"][0]["id"]="changed"
        self.assertNotEqual(g.digest(changed),g.digest(self.source))

if __name__=="__main__":unittest.main()
