"""AGPM-M2 no-network regression tests; no hypothesis-dependent math."""
import copy
import sys
import unittest
from fractions import Fraction as F
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from eml_t2a.agpm.m1_formula import Band, AllOf, AnyOf
from eml_t2a.agpm.m2_bridge import make_bridge_certificate
from eml_t2a.agpm.m2_checker import verify_bridge_certificate

Z = (F(0), F(0))


def make(expr=None, *, key=(4, 0), step=(F(1), F(1)), shell=1,
         center=Z, radius=F(10), witness=None, split_depth=0,
         base=Z, level=0, pi_terms=12):
    if expr is None:
        expr = Band(0, F(-20), F(20))
    return make_bridge_certificate(
        expr, base=base, step=step, level=level, key=key,
        center=center, shell=shell, radius=radius,
        pi_terms=pi_terms, witness=witness, split_depth=split_depth
    )


class M2BridgeTest(unittest.TestCase):
    def verdict(self, cert, expected):
        r = verify_bridge_certificate(cert)
        self.assertTrue(r.accepted, r.detail)
        self.assertEqual(r.verdict, expected)

    def test_m2_full_source_and_inner_shell(self):
        cert = make()
        self.verdict(cert, "ACCEPTED_SYMBOLIC_FULL_PROVED")
        self.assertEqual(cert["transport"]["target_shell"], 1)
        self.assertEqual(cert["transport"]["target_micro_index"], "NOT_CERTIFIED")

    def test_empty_in_distant_shell(self):
        self.verdict(make(key=(0, 0)), "ACCEPTED_SYMBOLIC_EMPTY_PROVED")

    def test_witness_keeps_identical_source_point(self):
        cert = make(Band(0, F(4), F(8)), key=(1, 0), step=(F(4), F(4)),
                    witness=(F(4), F(1)))
        self.verdict(cert, "ACCEPTED_SYMBOLIC_WITNESS_PROVED")
        self.assertEqual(cert["transport"]["target_point"]["source"], ["4", "1"])

    def test_unknown_remains_unknown(self):
        self.verdict(make(key=(3, 0)), "UNRESOLVED_ONLY")

    def test_contradictory_condition_empty_same_cell(self):
        bad = AllOf(Band(0, F(0), F(1, 2)), Band(0, F(1, 2), F(1)))
        self.verdict(make(bad, key=(0, 0), shell=0), "ACCEPTED_SYMBOLIC_EMPTY_PROVED")

    def test_split_full_with_half_open_partition(self):
        disj = AnyOf(Band(0, F(0), F(1, 2)), Band(0, F(1, 2), F(1)))
        self.verdict(make(disj, key=(0, 0), shell=0, split_depth=1),
                     "ACCEPTED_SYMBOLIC_FULL_PROVED")

    def test_level_one_half_open_coordinates(self):
        # Grid key 8 at level 1 corresponds to original x=4.0..4.5.
        c = make(Band(0, F(4), F(5)), key=(8, 0), level=1)
        self.verdict(c, "ACCEPTED_SYMBOLIC_FULL_PROVED")
        self.assertEqual(c["m1_certificate"]["box"], [["4", "9/2"], ["0", "1/2"]])

    def test_shifted_center(self):
        # Q around (10,0), center (6,0), so radial [4,sqrt(26)) -> outer n=1.
        c = make(key=(10, 0), center=(F(6), F(0)))
        self.verdict(c, "ACCEPTED_SYMBOLIC_FULL_PROVED")

    def test_full_for_target_radius_any_positive(self):
        for R in [F(1, 100), F(1), F(3, 2), F(10), F(1000)]:
            self.verdict(make(radius=R), "ACCEPTED_SYMBOLIC_FULL_PROVED")

    def test_grid_negative_address_still_correct(self):
        self.verdict(make(key=(-1, -1), shell=0), "ACCEPTED_SYMBOLIC_FULL_PROVED")

    def test_center_is_a_valid_source_point_without_angle(self):
        # The H map at c is defined as c, no angular branch needed.
        c = make(Band(0, F(0), F(1)), key=(0, 0), shell=0,
                 witness=(F(0), F(0)))
        self.verdict(c, "ACCEPTED_SYMBOLIC_WITNESS_PROVED")

    def test_wrong_source_grid_key_rejected(self):
        c = make(); c["source"]["grid"]["key"] = [5, 0]
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_wrong_source_formula_rejected(self):
        c = make(); c["source"]["base_formula"] = {"tag":"band", "axis":0,"lower":"1","upper":"2"}
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_wrong_source_shell_rejected(self):
        c = make(); c["source"]["shell"] = 2
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_wrong_source_center_rejected(self):
        c = make(); c["source"]["center"] = ["1", "0"]
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_tampered_m1_claim_rejected(self):
        c = make(); c["m1_certificate"]["claim"] = "EMPTY_PROVED"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_tampered_m1_witness_rejected(self):
        c = make(Band(0, F(4), F(8)), key=(1, 0), step=(F(4), F(4)),
                 witness=(F(4), F(1)))
        c["m1_certificate"]["witness"] = ["8", "1"]
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_tampered_transport_status_rejected(self):
        c = make(key=(3, 0))
        c["transport"]["claim"] = "WITNESS_PROVED"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_forged_numeric_target_coordinates_rejected(self):
        c = make()
        c["transport"]["numeric_x"] = "0.5"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_cannot_claim_boundary_witness(self):
        c = make()
        c["transport"]["boundary_added_as_witness"] = True
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_cannot_copy_micro_address(self):
        c = make()
        c["transport"]["target_micro_index"] = 1
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_projections_cannot_replace_bijection(self):
        c = make()
        c["rule"] = "RADIUS_ONLY_PROJECTION"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_float_cannot_sneak_into_grid(self):
        c = make(); c["source"]["grid"]["base"][0] = 0.0
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_noncanonical_rational_is_rejected(self):
        c = make(); c["source"]["target_radius"] = "10/1"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_zero_radius_rejected(self):
        c = make(); c["source"]["target_radius"] = "0"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_full_does_not_imply_source_box_has_finite_point_address_in_target(self):
        c = make()
        self.assertIsNone(c["transport"]["target_point"])
        self.assertFalse(c["transport"]["boundary_added_as_witness"])

    def test_source_m1_scope_must_match(self):
        c = make(); c["m1_certificate"]["scope"] = "OTHER_SOURCE"
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_outer_radius_is_never_target_coordinate(self):
        c = make()
        self.assertEqual(c["transport"]["target_cell"], "H(Q)")
        self.assertNotIn("target_xy", c["transport"])

    def test_invalid_grid_level_type(self):
        c = make(); c["source"]["grid"]["level"] = True
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_budget_rejects_huge_ring_index(self):
        with self.assertRaises(ValueError): make(shell=257)
        c = make(); c["source"]["shell"] = 257
        self.assertFalse(verify_bridge_certificate(c).accepted)

    def test_unchanged_source_conclusion_across_radius_choices(self):
        first = make(radius=F(1))
        second = make(radius=F(100))
        self.assertEqual(first["m1_certificate"], second["m1_certificate"])
        self.assertEqual(first["transport"]["claim"], second["transport"]["claim"])

    def test_verifier_rejects_wrong_source_m1_box(self):
        c = make(); c["m1_certificate"]["box"][0][0] = "5"
        self.assertFalse(verify_bridge_certificate(c).accepted)


if __name__ == "__main__":
    unittest.main()
