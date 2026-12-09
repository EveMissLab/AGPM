"""Offline regression tests. Run with unittest; no GitHub Actions required."""
from __future__ import annotations
from fractions import Fraction as F
from pathlib import Path
from copy import deepcopy
import random
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from eml_t2a.agpm.core import RationalBox,certified_pi
from eml_t2a.agpm.m1_formula import (Band,Affine,OuterPi,InnerPi,AllOf,AnyOf,Negate,
                                       encode,decode,exact,validate_expr)
from eml_t2a.agpm.m1_prover import make_certificate,point_truth,split_box
from eml_t2a.agpm.m1_checker import verify_certificate

zero=(F(0),F(0))
unit=RationalBox(((F(0),F(1)),(F(0),F(1))))
def box(ax,ay): return RationalBox((tuple(F(x) for x in ax),tuple(F(y) for y in ay)))

class AGPMM1Test(unittest.TestCase):
    def assert_proved(self,expr,b,status,**kw):
        c=make_certificate(expr,b,**kw)
        self.assertEqual(c["claim"],status)
        checked=verify_certificate(c)
        self.assertTrue(checked.accepted,checked)
        return c

    def test_pi_bound_checker_agrees_at_all_small_precisions(self):
        from eml_t2a.agpm.m1_checker import _pi_bounds
        for n in (1,2,3,5,12,24,48):
            source=certified_pi(n)
            self.assertEqual((source.lower,source.upper),_pi_bounds(n))

    def test_fraction_codec_and_float_rejected(self):
        self.assertEqual(exact("-3/7"),F(-3,7))
        for bad in ("0.5","01","2/4","1/0","+1","-0",1,0.5):
            with self.assertRaises(ValueError):exact(bad)
        with self.assertRaises(TypeError):Band(0,0.1,F(1))
        with self.assertRaises(ValueError):validate_expr(Band(3,F(0),F(1)),2)

    def test_codec_roundtrip(self):
        formula=Negate(AnyOf(AllOf(OuterPi(zero,1),Band(0,F(1),F(8))),
                             InnerPi(zero,F(2),3)))
        self.assertEqual(decode(encode(formula)),formula)

    def test_band_full_and_empty_with_half_open_boundary(self):
        self.assert_proved(Band(0,F(0),F(1)),unit,"FULL_PROVED")
        self.assert_proved(Band(0,F(1),F(2)),unit,"EMPTY_PROVED")
        self.assert_proved(Band(0,F(-1),F(0)),unit,"EMPTY_PROVED")

    def test_disjoint_bands_in_same_large_cell(self):
        a=Band(0,F(0),F(1,2));b=Band(0,F(1,2),F(1))
        c=self.assert_proved(AllOf(a,b),unit,"EMPTY_PROVED")
        self.assertEqual(c["proof"]["rule"],"BAND_DISJOINT")
        self.assertEqual(make_certificate(a,unit)["claim"],"UNKNOWN")
        self.assertEqual(make_certificate(b,unit)["claim"],"UNKNOWN")

    def test_complement_contradiction_and_tautology_on_unresolved_pi(self):
        p=OuterPi(zero,1)
        self.assert_proved(AllOf(p,Negate(p)),unit,"EMPTY_PROVED")
        self.assert_proved(AnyOf(p,Negate(p)),unit,"FULL_PROVED")
        # Tautology has classical set semantics; it does not identify where p holds.

    def test_affine_strict_and_nonstrict(self):
        b=box((2,3),(0,1))
        self.assert_proved(Affine((F(1),F(0)),F(-1),"le"),b,"EMPTY_PROVED")
        self.assert_proved(Affine((F(1),F(0)),F(-4),"lt"),b,"FULL_PROVED")
        self.assert_proved(Affine((F(0),F(0)),F(0),"lt"),b,"EMPTY_PROVED")
        self.assert_proved(Affine((F(0),F(0)),F(0),"le"),b,"FULL_PROVED")

    def test_outer_shell_and_conjunction(self):
        b=box((4,5),(0,1))
        self.assert_proved(OuterPi(zero,1),b,"FULL_PROVED")
        self.assert_proved(AllOf(OuterPi(zero,1),Affine((F(1),F(0)),F(-6),"lt")),b,"FULL_PROVED")
        self.assert_proved(OuterPi(zero,1),unit,"EMPTY_PROVED")

    def test_inner_shell_in_bounded_disc(self):
        b=box((0,F(1,4)),(0,F(1,4)))
        self.assert_proved(InnerPi(zero,F(1),0),b,"FULL_PROVED")
        self.assert_proved(InnerPi(zero,F(1),1),b,"EMPTY_PROVED")

    def test_witness_same_source_point_in_cell_and_annulus(self):
        b=box((4,8),(0,4));f=AllOf(OuterPi(zero,1),Band(0,F(4),F(8)))
        c=self.assert_proved(f,b,"WITNESS_PROVED",witness=(F(4),F(1)))
        self.assertEqual(c["witness"],["4","1"])
        tamper=deepcopy(c);tamper["witness"]=["8","1"]
        self.assertFalse(verify_certificate(tamper).accepted)
        self.assertNotEqual(make_certificate(f,b,witness=(F(8),F(1)))["claim"],"WITNESS_PROVED")

    def test_not_formula(self):
        c=self.assert_proved(Negate(Band(0,F(4),F(5))),unit,"FULL_PROVED")
        self.assertEqual(c["proof"]["rule"],"NOT_FULL")
        self.assert_proved(Negate(Band(0,F(0),F(1))),unit,"EMPTY_PROVED")

    def test_split_full_requires_two_valid_child_proofs(self):
        f=AnyOf(Band(0,F(0),F(1,2)), Band(0,F(1,2),F(1)))
        self.assertEqual(make_certificate(f,unit)["claim"],"UNKNOWN")
        c=self.assert_proved(f,unit,"FULL_PROVED",split_depth=1)
        self.assertEqual(c["proof"]["rule"],"SPLIT_FULL")
        self.assertEqual(c["proof"]["cut"],"1/2")
        tamper=deepcopy(c);tamper["proof"]["cut"]="3/4"
        self.assertFalse(verify_certificate(tamper).accepted)
        tamper=deepcopy(c);tamper["proof"]["left"]={"rule":"ATOM"}
        self.assertFalse(verify_certificate(tamper).accepted)

    def test_split_cannot_force_proof_when_children_disagree(self):
        c=make_certificate(Band(0,F(0),F(1,2)),unit,split_depth=2)
        self.assertEqual(c["claim"],"UNKNOWN")
        self.assertEqual(verify_certificate(c).verdict,"UNRESOLVED_ONLY")

    def test_split_children_exact_partition(self):
        left,right=split_box(unit,0,F(1,2))
        self.assertFalse(left.contains((F(1,2),F(0))))
        self.assertTrue(right.contains((F(1,2),F(0))))
        self.assertEqual(left.axes[0][1],right.axes[0][0])
        with self.assertRaises(ValueError):split_box(unit,0,F(1))

    def test_tamper_claim_or_scope_rejected(self):
        c=make_certificate(Band(0,F(0),F(1)),unit)
        tamper=deepcopy(c);tamper["claim"]="EMPTY_PROVED"
        self.assertFalse(verify_certificate(tamper).accepted)
        tamper=deepcopy(c);tamper["scope"]="NONINJECTIVE_PROJECTION"
        self.assertFalse(verify_certificate(tamper).accepted)
        tamper=deepcopy(c);tamper["formula"]["lower"]="0.01"
        self.assertFalse(verify_certificate(tamper).accepted)

    def test_invalid_witness_not_accepted_even_if_formula_unknown(self):
        p=OuterPi(zero,1)
        pi=certified_pi(1)
        uncertain=(pi.lower+pi.upper)/2
        b=box((F(3),F(4)),(F(0),F(1)))
        self.assertEqual(point_truth(p,(uncertain,F(0)),1),"UNKNOWN")
        cert=make_certificate(p,b,pi_terms=1,witness=(uncertain,F(0)))
        self.assertNotEqual(cert["claim"],"WITNESS_PROVED")

    def test_malformed_certificate_input(self):
        self.assertFalse(verify_certificate({}).accepted)
        self.assertFalse(verify_certificate({"schema":"hijack"}).accepted)

    def test_sample_consistency_varied_cases(self):
        rng=random.Random(11012026)
        leaves=[]
        for i in range(-3,4):
            leaves.append(Band(0,F(i,2),F(i+1,2)))
            leaves.append(Affine((F(1),F(-1)),F(i,2),"le"))
        leaves.extend([OuterPi(zero,0),OuterPi(zero,1),InnerPi(zero,F(4),0),InnerPi(zero,F(4),1)])
        accepted=0
        for i in range(240):
            x=rng.randint(-5,5);y=rng.randint(-5,5)
            b=box((x,x+1),(y,y+1))
            a=rng.choice(leaves);c=rng.choice(leaves)
            expr=rng.choice((AllOf(a,c),AnyOf(a,c),Negate(a),a))
            cert=make_certificate(expr,b,pi_terms=8,split_depth=i%2)
            verdict=verify_certificate(cert)
            self.assertTrue(verdict.accepted,(i,cert,verdict))
            if cert["claim"] not in ("FULL_PROVED","EMPTY_PROVED"):
                continue
            accepted+=1
            expected="IN" if cert["claim"]=="FULL_PROVED" else "OUT"
            for ix in range(1,5):
                for iy in range(1,5):
                    p=(F(x)+F(ix,5),F(y)+F(iy,5))
                    self.assertEqual(point_truth(expr,p,8),expected,(i,cert,p))
        self.assertGreater(accepted,20)

if __name__=="__main__":unittest.main()
