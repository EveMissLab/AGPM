"""Exact source/semantic checks, rejection mutations, parity, and falsification sampling."""
from __future__ import annotations
import copy,hashlib,json,random,unittest
from pathlib import Path
from fractions import Fraction as Q
from agpm_m17 import producer as pr
from agpm_m17 import independent_checker as ck
from agpm_m17 import _m16_producer_ref as m16pr
from agpm_m17 import _m16_checker_ref as m16ck

ROOT=Path(__file__).resolve().parents[1]
FIXTURES={p.stem:json.loads(p.read_text('utf-8')) for p in sorted((ROOT/'fixtures').glob('*.json'))}
ORIGINS={p.stem for p in (ROOT/'fixtures').glob('*.json') if not p.stem.startswith('alg_')}
CACHE={}

def proof(key):
    if key not in CACHE:CACHE[key]=pr.produce(FIXTURES[key])
    return copy.deepcopy(CACHE[key])

class StaticTests(unittest.TestCase):
    def test_fixtures_56(self):self.assertEqual(len(FIXTURES),56)
    def test_m16_origins_44(self):self.assertEqual(len(ORIGINS),44)
    def test_two_historical_unknowns_are_now_accepted(self):
        for k in ['nonrational_x_zero','irrational_pair_cross']:
            with self.subTest(k=k):
                self.assertTrue(ck.verify(proof(k)).accepted)
                with self.assertRaises(m16pr.Unknown):m16pr.produce(FIXTURES[k])
    def test_m16_truth_parity_for_supported_cases(self):
        results=[]
        for key in sorted(ORIGINS):
            try:old=m16pr.produce(FIXTURES[key])
            except m16pr.Unknown:continue
            self.assertTrue(m16ck.verify(old).accepted,key)
            self.assertEqual(old['result']['truth'],proof(key)['result']['truth'],key)
            results.append(key)
        self.assertEqual(len(results),42)
    def test_irreducible_algebraic_witnesses(self):
        for key in ['alg_x_irrational_witness','alg_quartic_cross','alg_rational_nondyadic','alg_full_nullification']:
            with self.subTest(k=key):
                self.assertTrue(ck.verify(proof(key)).accepted)
                self.assertTrue(proof(key)['result']['truth'])
    def test_forall_semantics_and_half_open(self):
        self.assertTrue(proof('alg_universal_tautology')['result']['truth'])
        self.assertFalse(proof('alg_universal_missing_curve')['result']['truth'])
        self.assertTrue(proof('alg_irr_x_and_y_closed')['result']['truth'])
        self.assertFalse(proof('alg_irr_x_and_y_open')['result']['truth'])
    def test_not_allow_y_squared(self):
        v=proof('alg_x_irrational_witness')['source']
        v['atoms'][0]['y_degree']=2
        with self.assertRaises(ValueError):pr.produce(v)
    def test_forged_bool_zero_guard_rejected(self):
        v=proof('alg_x_irrational_witness');v['scope_guards']['rh_proved']=0
        self.assertFalse(ck.verify(v).accepted)
    def test_swapped_boolean_quantifier_duality(self):
        for key in sorted(FIXTURES):
            s=copy.deepcopy(FIXTURES[key]);s['formula']={'not':s['formula']}
            s['quantifier']='FORALL' if s['quantifier']=='EXISTS' else 'EXISTS'
            s['source_id']='DUAL_'+s['source_id'][:57]
            with self.subTest(key=key):
                try:d=pr.produce(s)
                except pr.Unknown:continue
                self.assertTrue(ck.verify(d).accepted)
                self.assertEqual(d['result']['truth'],not proof(key)['result']['truth'])
    def test_sampled_falsification_only(self):
        rng=random.Random(20261116)
        n=0
        for key,src in FIXTURES.items():
            r=proof(key)['result']['truth']
            if (src['quantifier']=='EXISTS' and r) or (src['quantifier']=='FORALL' and not r):continue
            parsed,dx,dy=m16pr.parse(src)
            for _ in range(15):
                x=Q(rng.randint(-10,10),3);y=Q(rng.randint(-10,10),3)
                if not (m16pr.on_domain(x,dx) and m16pr.on_domain(y,dy)):continue
                values=[m16pr.sign(m16pr.polyval(a,x)*y+m16pr.polyval(b,x)) for a,b in parsed]
                truth=m16pr.bool_formula(src['formula'],values,src['atoms'])
                if src['quantifier']=='EXISTS':self.assertFalse(truth,key)
                else:self.assertTrue(truth,key)
                n+=1
        self.assertGreater(n,40)


def _make(key,mutation):
    def run(self):
        p=proof(key)
        mutation(p)
        self.assertFalse(ck.verify(p).accepted,key)
    return run

def _setwrongtruth(p):p['result']['truth']=not p['result']['truth']
def _setfalseguard(p):p['scope_guards']['general_cad']=True
def _mutatehash(p):p['source_sha256']='0'*64
def _mutatebase(p):p['proof']['global_squarefree'].append('0')
def _mutate_cell(p):
    c=p['proof']['x_cells'][0]['cells'][0]
    c['formula_truth']=not c['formula_truth']
def _mutate_interval(p):
    if p['proof']['x_root_intervals']:
        p['proof']['x_root_intervals'].pop()
    else:
        p['proof']['x_root_intervals'].append({'left':'-1','right':'1','root_count':1})
def _mutate_algebraic_sections(p):
    xs=[r for r in p['proof']['x_cells'] if r['kind']=='algebraic_x_section']
    if xs:
        xs[0]['cells'][0]['atom_signs']=[7]*len(xs[0]['cells'][0]['atom_signs'])
    else:_mutate_cell(p)

for key in sorted(FIXTURES):
    def _accept(self,key=key):
        c=proof(key)
        self.assertTrue(ck.verify(c).accepted,key)
    setattr(StaticTests,'test_accept_'+key,_accept)
    for name,mut in [('wrong_truth',_setwrongtruth),('false_guard',_setfalseguard),('source_digest',_mutatehash),
                     ('wrong_projection',_mutatebase),('wrong_y_cell',_mutate_cell),('root_omission',_mutate_interval),
                     ('algebraic_y_sign',_mutate_algebraic_sections)]:
        setattr(StaticTests,'test_reject_'+name+'_'+key,_make(key,mut))

if __name__=='__main__':unittest.main()
