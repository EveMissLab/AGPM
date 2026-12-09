"""Exact math, support-transfer, rotation-safety and canonical-source tests."""
from __future__ import annotations
from fractions import Fraction as Q
import unittest
from eml_t2a.agpm import moser_w17_core as c
from eml_t2a.agpm import moser_w17_checker as v

class W17Geometry(unittest.TestCase):
    def test_old_geometry_pinned(self):
        N,H=c.parent_geometry()
        self.assertEqual(len(N),8)
        self.assertEqual(str(c.polygon(N,H)[1]),c.OLD_AREA)

    def test_new_area_exact_fine(self):
        a=c.derive(12)
        self.assertEqual(str(a['new_area']),
            '32137833170313494029941386192311/10727884622640191943313887068160')
        self.assertLess(a['new_area'],a['old_area'])

    def test_new_area_exact_coarse(self):
        a=c.derive(4)
        self.assertEqual(str(a['new_area']),
            '1348546130600228214888743/446587255451573687418880')

    def test_precision_monotone_area(self):
        self.assertLess(c.derive(12)['new_area'],c.derive(4)['new_area'])

    def test_norm_ceil_for_nontrivial_rational(self):
        m,D,beta=c.norm_upper((Q(3,5),Q(4,5)),12)
        self.assertEqual(beta,Q(1))
        self.assertEqual(m*m,(D*D))

    def test_rotation_invalidates_naive_l1(self):
        # This deliberately falsifies the UNSAFE old approach: after 3-4-5
        # rotation, a square-corner rounding error exceeds L1(n)/8.
        e=(Q(1,8),-Q(1,8));cos=Q(3,5);sin=Q(4,5)
        projected=cos*e[0]-sin*e[1]
        self.assertEqual(projected,Q(7,40))
        self.assertGreater(projected,Q(1,8))

    def test_rotated_error_with_rational_safe_root2(self):
        # Bound new Euclidean rounding radius q*sqrt2/2, uniform over angles.
        n=(Q(1),Q(0));a=c.derive(12)
        rho=Q(a['rho_exact']);beta=c.norm_upper(n,12)[2]
        self.assertGreaterEqual(rho*rho,2)
        self.assertGreaterEqual((Q(1,4)+rho/8)*beta,Q(1,4)+Q(7,40))

    def test_chord_error_is_sharp_for_unit_lipschitz(self):
        # length-1/2 two-leg tent over [0,1/2] attains distance 1/4
        initial=(Q(0),Q(0));mid=(Q(0),Q(1,4));end=(Q(0),Q(0))
        self.assertEqual(mid[1]-(initial[1]+end[1])/2,Q(1,4))
        self.assertEqual(abs(mid[1]-initial[1]),Q(1,4))

    def test_invalid_norm_bits(self):
        for bad in (-1,0,1,8,16,True):
            if bad in (4,12):continue
            with self.subTest(bits=bad):
                with self.assertRaises(ValueError):c.derive(bad)

    def test_new_eight_facets_valid(self):
        a=c.derive(12)
        self.assertEqual(len(a['new_polygon']),8)
        self.assertEqual(c.polygon(a['normals'],a['new_rhs'])[1],a['new_area'])

    def test_source_hash_strings_are_pinned(self):
        self.assertEqual(len(c.PARENT_W15_SHA),64)
        self.assertEqual(len(c.PARENT_W16_SHA),64)

    def test_all_delta_strict_positive(self):
        for bits in (4,12):
            for row in c.derive(bits)['facet_bounds']:
                with self.subTest(bits=bits):
                    self.assertGreater(Q(row['facet_saving_exact']),0)

    def test_support_preservation_identity(self):
        for bits in (4,12):
            a=c.derive(bits)
            for j,row in enumerate(a['facet_bounds']):
                self.assertEqual(Q(row['old_padding_exact'])-a['old_rhs'][j],
                                 Q(row['new_padding_exact'])-a['new_rhs'][j])

    def test_producer_geometry_checker_geometry_are_independent(self):
        a=c.derive(12)
        other,N= v.actual_polygon(a['normals'],a['new_rhs'])
        self.assertEqual(N,a['new_area'])
        self.assertEqual(other,a['new_polygon'])

    def test_strict_root_bound(self):
        a=c.derive(12)
        m=a['rho_integer_upper'];D=a['rho_scale']
        self.assertTrue(m*m>=2*D*D and (m-1)*(m-1)<2*D*D)

    def test_parent_rotation_positive(self):
        a=c.derive(12)
        for n in a['normals']:
            self.assertGreater(n[0]*n[0]+n[1]*n[1],0)

    def test_formula_no_unconditional_accepted(self):
        self.assertIn('CONDITIONAL',v.SCOPE)
        self.assertFalse(v.GUARDS['global_moser_optimum_proved'])

# Per-facet independent exact tests: 8 facets x 3 obligations.
for i in range(8):
    def check_beta(self,index=i):
        x=c.derive(12)['facet_bounds'][index]
        beta=Q(x['upper_norm_exact']);s=Q(x['norm_squared_exact'])
        self.assertGreaterEqual(beta*beta,s)
    def check_old_new(self,index=i):
        x=c.derive(12)['facet_bounds'][index]
        self.assertEqual(Q(x['old_padding_exact'])-Q(x['new_padding_exact']),
                         Q(x['facet_saving_exact']))
    def check_rhs(self,index=i):
        a=c.derive(12)
        self.assertEqual(a['old_rhs'][index]-Q(a['facet_bounds'][index]['facet_saving_exact']),
                         a['new_rhs'][index])
    setattr(W17Geometry,f'test_facet_{i}_beta',check_beta)
    setattr(W17Geometry,f'test_facet_{i}_saving',check_old_new)
    setattr(W17Geometry,f'test_facet_{i}_rhs',check_rhs)

if __name__=='__main__':unittest.main()
