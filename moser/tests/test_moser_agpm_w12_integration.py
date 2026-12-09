"""Independent W12 receipt audit and fail-closed adversarial mutations."""
from __future__ import annotations
from pathlib import Path
from copy import deepcopy
from fractions import Fraction as F
import sys,unittest,json
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w12_prover as p,moser_w12_checker as c

class W12Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        items=json.loads((ROOT/'examples/agpm_moser_w12_affine_cases.json').read_text('utf8'))['cases']
        cls.budget_src=items[1]
        cls.budget=p.issue(cls.budget_src)
        cls.full_src=items[0]
        cls.full=None
    def mutate(self,fn):
        record=deepcopy(self.budget);fn(record)
        self.assertFalse(c.verify(record).accepted)
    def test_01_budget(self):self.assertTrue(c.verify(self.budget).accepted)
    def test_02_budget_count(self):self.assertEqual(self.budget['examined_paths'],40)
    def test_03_budget_not_exhausted(self):self.assertFalse(self.budget['dictionary_exhausted'])
    def test_04_budget_dynamic(self):self.assertGreater(self.budget['nonconstant_affine_placements'],0)
    def test_05_budget_new_angle(self):self.assertGreater(self.budget['new_angle_placements'],0)
    def test_06_complete(self):
        if self.__class__.full is None:self.__class__.full=p.issue(self.full_src)
        z=c.verify(self.full)
        self.assertTrue(z.accepted,z.detail)
        self.assertEqual(self.full['examined_paths'],1089)
        self.assertEqual(self.full['new_angle_placements'],16)
        self.assertGreaterEqual(self.full['nonconstant_affine_placements'],840)
    def test_07_forged_area(self):self.mutate(lambda a:a.update(new_area_exact='1'))
    def test_08_forged_parent(self):self.mutate(lambda a:a.update(parent_w11_replay_sha256='0'*64))
    def test_09_forged_sha(self):self.mutate(lambda a:a.update(source_sha256='0'*64))
    def test_10_forged_global(self):self.mutate(lambda a:a.update(global_moser_optimum_proved=True))
    def test_11_forged_m15(self):self.mutate(lambda a:a.update(native_m15_checker_invoked=True))
    def test_12_forged_lean(self):self.mutate(lambda a:a.update(lean_machine_checked=True))
    def test_13_forged_competitive(self):self.mutate(lambda a:a.update(competitive_new_moser_bound_proved=True))
    def test_14_forged_complete_angle(self):self.mutate(lambda a:a.update(complete_angle_search_proved=True))
    def test_15_forged_orientation(self):self.mutate(lambda a:a.update(orientation_group='E2'))
    def test_16_changed_note(self):self.mutate(lambda a:a.update(note='Moser solved'))
    def test_17_unsupported_source(self):self.mutate(lambda a:a['source'].update(target_inward_step=999))
    def test_18_budget_bool(self):self.mutate(lambda a:a['source'].update(max_paths=True))
    def test_19_removed_path(self):self.mutate(lambda a:a['placements'].pop())
    def test_20_duplicate_path(self):self.mutate(lambda a:a['placements'][1].update(path_index=0))
    def test_21_bad_cell(self):self.mutate(lambda a:a['placements'][0].update(angle_cell_index=63))
    def test_22_changed_cell(self):self.mutate(lambda a:a['angle_cells'][0].__setitem__(0,'-1'))
    def test_23_incorrect_polygon(self):self.mutate(lambda a:a['new_polygon'][0].__setitem__(0,'0'))
    def test_24_modified_normals(self):self.mutate(lambda a:a['facet_normals'][0].__setitem__(0,'1'))
    def test_25_modified_rhs(self):self.mutate(lambda a:a['new_support_rhs'].__setitem__(0,'0'))
    def test_26_wrong_slopes(self):self.mutate(lambda a:a['placements'][0].__setitem__('translation_right',['0','0']))
    def test_27_wrong_left(self):self.mutate(lambda a:a['placements'][0].__setitem__('translation_left',['0','0']))
    def test_28_wrong_counts(self):self.mutate(lambda a:a.update(nonconstant_affine_placements=0))
    def test_29_wrong_new_use(self):self.mutate(lambda a:a.update(new_angle_placements=0))
    def test_30_wrong_dictionary_flag(self):self.mutate(lambda a:a.update(dictionary_exhausted=True))
    def test_31_wrong_bernstein_depth(self):self.mutate(lambda a:a.update(certified_bernstein_subdivision_depth=100))
    def test_32_false_bool(self):self.mutate(lambda a:a.update(lean_machine_checked=0))
    def test_33_fraction_decimal(self):self.mutate(lambda a:a['placements'][0].__setitem__('translation_left',['0.1','0']))
    def test_34_fraction_equivalent_noncanonical(self):self.mutate(lambda a:a['placements'][0].__setitem__('translation_left',['0/2','0']))
    def test_35_new_unsupported_field(self):self.mutate(lambda a:a.update(unknown_certificate_type='CERTIFIED'))
    def test_36_missing_cell_report(self):self.mutate(lambda a:a['used_angle_counts'].pop())
    def test_37_reordered_rows(self):self.mutate(lambda a:a['placements'].reverse())
    def test_38_fake_domain(self):self.mutate(lambda a:a['source'].update(new_cayley_radius='1/1000'))
    def test_39_fake_angle_policy(self):self.mutate(lambda a:a['source'].update(search_policy='GUESS'))
    def test_40_true_full_name_on_budget(self):self.mutate(lambda a:a.update(outcome='CERTIFIED_W12_AFFINE_CAYLEY_FINITE_NET'))
    def test_41_analytic_lemma_guard(self):self.assertIn('W3 continuum bridge',c.NOTE)
    def test_42_no_producer_import(self):
        import inspect
        text=inspect.getsource(c)
        self.assertNotIn('moser_w12_core',text)
        self.assertNotIn('moser_w12_prover',text)

if __name__=='__main__':unittest.main()
