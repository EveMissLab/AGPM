from __future__ import annotations
from pathlib import Path
import json,shutil,tempfile,sys,unittest
from fractions import Fraction as Q

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'code'))
import independent_checker as CH

class CrossAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ref=CH.check()
    def test_exact_all_o2_unsat(self):self.assertEqual(self.ref['verdict'],'CERTIFIED_ALL_O2_E2_UNSAT')
    def test_27_proof_leaves(self):self.assertEqual(self.ref['positive_dyadic_leaves'],27)
    def test_four_orientation_charts(self):self.assertEqual(len(self.ref['chart_counts']),4)
    def test_explicit_robustness_constant(self):self.assertGreater(Q(self.ref['robust_outer_Hausdorff_epsilon_lb_exact']),Q(1,3000))
    def test_exact_unit_length(self):self.assertEqual(self.ref['curve_total_arclength'],'1/1')
    def test_exact_area(self):self.assertEqual(self.ref['hull_area_exact'],'50485813/200000000')

    def _tampered(self,which,mut):
        with tempfile.TemporaryDirectory(prefix='cross_audit_') as t:
            d=Path(t)
            for fn in ['fbe_r00_hull_52e6856.json','candidate_adversarial_unit_worm.json','all_se2_unsat_certificate.json']:
                shutil.copy(ROOT/'data'/fn,d/fn)
            p=d/which;j=json.loads(p.read_text('utf-8'));mut(j);p.write_text(json.dumps(j),encoding='utf-8')
            with self.assertRaises((ValueError,KeyError,IndexError,AssertionError)):
                CH.check(d)
    def test_reject_changed_area(self):self._tampered('fbe_r00_hull_52e6856.json',lambda x:x.update(hull_area_exact='1/4'))
    def test_reject_moved_hull_vertex(self):self._tampered('fbe_r00_hull_52e6856.json',lambda x:x['hull_vertices_exact'][1].__setitem__(0,'0/1'))
    def test_reject_shortened_worm(self):self._tampered('candidate_adversarial_unit_worm.json',lambda x:x['segment_lengths'].__setitem__(0,'1/10'))
    def test_reject_moved_worm_vertex(self):self._tampered('candidate_adversarial_unit_worm.json',lambda x:x['vertices'][3].__setitem__(0,'0/1'))
    def test_reject_missing_leaf(self):self._tampered('all_se2_unsat_certificate.json',lambda x:x['leaves'].pop())
    def test_reject_duplicate_leaf(self):self._tampered('all_se2_unsat_certificate.json',lambda x:x['leaves'].append(dict(x['leaves'][0])))
    def test_reject_wrong_witness(self):self._tampered('all_se2_unsat_certificate.json',lambda x:x['leaves'][0].__setitem__('curve_vertices',[0,0,0]))
    def test_reject_wrong_facet(self):self._tampered('all_se2_unsat_certificate.json',lambda x:x['leaves'][0].__setitem__('facets',[0,1,2]))
    def test_reject_wrong_mirror(self):self._tampered('all_se2_unsat_certificate.json',lambda x:x['leaves'][0].__setitem__('mirror',-1))
    def test_reject_wrong_orientation_chart(self):self._tampered('all_se2_unsat_certificate.json',lambda x:x['leaves'][0].__setitem__('chart',-1))
    def test_reject_unsupported_source_commit(self):self._tampered('fbe_r00_hull_52e6856.json',lambda x:x.update(source_commit='unverified'))
    def test_reject_noncanonical_fraction(self):self._tampered('candidate_adversarial_unit_worm.json',lambda x:x['segment_lengths'].__setitem__(0,'90/200'))

if __name__=='__main__':unittest.main()
