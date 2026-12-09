"""Exact W19 source, local bound and deterministic proof scheduler tests."""
from __future__ import annotations
import unittest,json,sys,hashlib
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w19_core as w19,moser_w18_core as w18
from eml_t2a.agpm.moser_w16_checker import digest

class W19Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt=json.loads((ROOT/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.full=cls.receipt['profiles'][0]['certificate']
        cls.prefix=cls.receipt['profiles'][1]['certificate']

    def test_original_assignment_fingerprint(self):
        raw=w19.canonical_assignment(self.full['source']['w15_original_angle_map_hex'])
        self.assertEqual(len(raw),677)
        self.assertEqual(Counter(raw),Counter({0:495,8:170,16:6,24:6}))
        self.assertEqual(hashlib.sha256(bytes(raw)).hexdigest(),w19.ASSIGNMENT_SHA)

    def test_budget_only_first_40(self):
        self.assertEqual(self.prefix['angle_usage'],{'0':33,'8':6,'16':1,'24':0})
        self.assertFalse(self.prefix['dictionary_exhausted'])
        self.assertEqual(self.prefix['examined_paths'],40)

    def test_full_path_coverage_is_contiguous_from_original_w16(self):
        self.assertEqual(len(self.full['path_atlas']),677)
        self.assertEqual(len({x['path_index'] for x in self.full['path_atlas']}),677)
        self.assertTrue(self.full['dictionary_exhausted'])
        self.assertEqual(self.full['original_full_retained'],677)

    def test_no_new_container_or_area(self):
        self.assertEqual(self.full['new_container_area_exact'],self.full['parent_w18_certificate']['new_area_exact'])
        self.assertEqual(self.full['new_container_polygon'],self.full['parent_w18_certificate']['new_polygon'])
        self.assertFalse(self.full['scope_guards']['new_common_container_area_proved'])
        self.assertFalse(self.full['scope_guards']['advisory_actions_are_feasible_placements'])

    def test_rare_cell_top_priority(self):
        first=self.full['reported_actions'][0]
        self.assertEqual(first['reassignment_cells'],[16,24])
        self.assertEqual(first['affected_paths'],12)
        self.assertEqual(first['hypothetical_envelope_gain_exact'],'31385/1048576')
        self.assertEqual(first['facet_index'],0)

    def test_binding_cells(self):
        f=self.full['facet_grid_bounds']
        self.assertEqual(f[0]['binding_cells'],[24])
        self.assertEqual(f[2]['binding_cells'],[24])
        self.assertEqual(f[1]['binding_cells'],[8])
        self.assertEqual(f[3]['binding_cells'],[0,8])

    def test_cost_proxy_not_runtime(self):
        self.assertEqual(self.full['cost_proxy']['local_cell_quadratic_obligations'],128)
        self.assertEqual(self.full['cost_proxy']['path_facet_lookups'],5416)
        self.assertEqual(self.prefix['cost_proxy']['path_facet_lookups'],320)
        self.assertIs(self.full['cost_proxy']['claimed_cpu_time_or_speedup'],False)

    def test_path_overhang_sum_not_area(self):
        s=sum((F(r['sum_individual_envelope_savings_exact']) for r in self.full['path_atlas']),F(0))
        self.assertEqual(str(s),self.full['total_pathwise_envelope_overhang_exact'])
        self.assertNotEqual(s,F(self.full['new_container_area_exact']))

    def test_not_universal_angle_scope(self):
        self.assertFalse(self.full['scope_guards']['all_se2_angles_exhausted'])
        self.assertFalse(self.full['scope_guards']['new_moser_optimum_proved'])
        self.assertFalse(self.full['scope_guards']['lean_coq_checked'])

    def test_core_reject_invalid_map(self):
        s=self.full['source']['w15_original_angle_map_hex']
        with self.assertRaises(ValueError):w19.canonical_assignment(s[:-2]+'ff')
        with self.assertRaises(ValueError):w19.canonical_assignment(s[:-2]+'FF')
        with self.assertRaises(ValueError):w19.canonical_assignment(s[:-1])

    def test_core_reject_wrong_precision(self):
        s=dict(self.full['source']);s['local_grid_bits']=12
        with self.assertRaises(ValueError):w19.build_atlas(self.full['parent_w18_certificate'],s,list(range(677)))

    def test_nonnegative_cell_savings(self):
        self.assertEqual(len(self.full['facet_grid_bounds']),8)
        for row in self.full['facet_grid_bounds']:
            self.assertTrue(all(F(z)>=0 for z in row['cell_savings_exact']))

    def test_bad_budget_rejected(self):
        source=dict(self.full['source']);source['source_paths_prefix']=678
        with self.assertRaises(ValueError):
            w19.build_atlas(self.full['parent_w18_certificate'],source,list(range(677)))


def add_method(name,fn):
    if hasattr(W19Core,name):raise RuntimeError('test collision')
    setattr(W19Core,name,fn)

for j in range(8):
    for cell in (0,8,16,24):
        def cell_proof(self,j=j,cell=cell):
            row=self.full['facet_grid_bounds'][j]
            loc=next(x for x in row['cells'] if x['cell_index']==cell)
            K=F(loc['local_bound_exact'])
            n=tuple(F(x) for x in row['normal_exact'])
            vals=[w19.min_quadratic(n,K,cell,s,t)[0] for s in (-1,1) for t in (-1,1)]
            self.assertGreaterEqual(min(vals),F(0))
            w=loc['previous_grid_counterexample']
            lower=F(loc['local_numerator']-1,1<<20)
            val=w19.min_quadratic(n,lower,cell,w['sign_x'],w['sign_y'])[0]
            self.assertLess(val,F(0))
        add_method(f'test_cell_bound_f{j}_c{cell}',cell_proof)

for j in range(8):
    def binding_formula(self,j=j):
        row=self.full['facet_grid_bounds'][j]
        limit=F(row['uniform_bound_exact'])
        self.assertEqual(limit,max(F(c['local_bound_exact']) for c in row['cells']))
        self.assertEqual(row['binding_cells'],[c['cell_index'] for c in row['cells'] if F(c['local_bound_exact'])==limit])
    add_method(f'test_exact_binding_f{j}',binding_formula)

if __name__=='__main__':unittest.main()
