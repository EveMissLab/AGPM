"""M15 exact rational proof system: regression, adversarial, and consistency tests."""
from __future__ import annotations
import copy
import tempfile
import subprocess
import json
import sys
import unittest
from pathlib import Path
from fractions import Fraction as F
from random import Random
ROOT=Path(__file__).resolve().parents[2]
D=ROOT/'M15_DELTA_ONLY'
sys.path.insert(0,str(D/'src'))
from agpm_m15.producer import produce,parse_source,sturm_chain,count,Q,canon
from agpm_m15.independent_checker import verify,checked
from agpm_m15.adapter_m14 import produce_bridge,convert_source
from agpm_m15.adapter_checker import verify_bridge

FIXTURES=sorted((D/'fixtures').glob('*.json'))


def fixture(name):return json.loads((D/'fixtures'/(name+'.json')).read_text('utf-8'))


def basic(name='S',polys=((-2,0,1),),rels=('=',),kind='EXISTS'):
    return {'schema':'agpm-m15-univariate-source-v1','source_id':name,'variable':'x','quantifier':kind,
            'atoms':[{'coeffs':[str(v) for v in p],'relation':r} for p,r in zip(polys,rels)],
            'domain':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
            'formula':{'atom':0}}


class TestCore(unittest.TestCase):
    def test_fixture_count(self):self.assertEqual(len(FIXTURES),30)
    def test_roundtrip_canonical(self):
        for p in FIXTURES:
            s=json.loads(p.read_text('utf-8'))['source']
            self.assertEqual(json.loads(canon(s).decode()),s)
    def test_sturm_known_count(self):
        v={(-2,0,1):2,(1,0,1):0,(0,0,1):1,(-1,0,1):2,(-1,0,0,1):1,(0,-1,0,1):3}
        for coeffs,expected in v.items():
            p=tuple(F(x) for x in coeffs)
            self.assertEqual(count(sturm_chain(p),F(-8),F(8)),expected)
    def test_checker_is_independent_module(self):
        import inspect,agpm_m15.independent_checker as m
        s=inspect.getsource(m)
        self.assertNotIn('from .producer',s)
        self.assertNotIn('import agpm_m15.producer',s)
    def test_no_floating_point(self):
        source=basic();source['atoms'][0]['coeffs']=[-2.0,'0','1']
        with self.assertRaises((ValueError,TypeError)):produce(source)
    def test_negative_zero_rejected(self):
        source=basic();source['atoms'][0]['coeffs']=['-0','0','1']
        with self.assertRaises(ValueError):produce(source)
    def test_degenerate_domain_rejected(self):
        src=basic();src['domain'].update(lower='1',upper='1',lower_closed=True,upper_closed=True)
        with self.assertRaises(ValueError):produce(src)
    def test_empty_polynomial_array_rejected(self):
        src=basic();src['atoms'][0]['coeffs']=[]
        with self.assertRaises(ValueError):produce(src)
    def test_noncanonical_trailing_zero(self):
        src=basic();src['atoms'][0]['coeffs']=['1','0']
        with self.assertRaises(ValueError):produce(src)
    def test_bool_atom_index_rejected(self):
        src=basic();src['formula']={'atom':True}
        with self.assertRaises(ValueError):produce(src)
    def test_malformed_formula_rejected(self):
        for f in ({'or':[{'atom':0}]},{'all':[]},{'atom':3},{'not':5}):
            src=basic();src['formula']=f
            with self.subTest(f=f), self.assertRaises(ValueError):produce(src)
    def test_closed_infinity_rejected(self):
        src=basic();src['domain']['lower_closed']=True
        with self.assertRaises(ValueError):produce(src)
    def test_false_guard_bool_rejected(self):
        x=produce(basic());x['scope_guards']['rh_proved']=0
        self.assertFalse(verify(x).accepted)
    def test_schema_source_tamper(self):
        x=produce(basic());x['source']['atoms'][0]['coeffs'][0]='-3'
        self.assertFalse(verify(x).accepted)
    def test_proof_incomplete(self):
        x=produce(basic());x['proof']['root_intervals'].pop()
        self.assertFalse(verify(x).accepted)
    def test_wrong_root_interval(self):
        x=produce(basic());x['proof']['root_intervals'][0]['left']='0'
        self.assertFalse(verify(x).accepted)
    def test_false_nonzero_root_sign(self):
        x=produce(basic());x['proof']['cells'][1]['signs'][0]=1
        self.assertFalse(verify(x).accepted)
    def test_boolean_type_attack(self):
        x=produce(basic());x['result']['truth']=1
        self.assertFalse(verify(x).accepted)
    def test_false_root_count_type(self):
        x=produce(basic());x['proof']['root_intervals'][0]['root_count']=True
        self.assertFalse(verify(x).accepted)
    def test_illegal_root_bound(self):
        x=produce(basic());x['proof']['root_bound']='2'
        self.assertFalse(verify(x).accepted)
    def test_bad_sample(self):
        x=produce(basic());x['proof']['cells'][0]['sample']='3'
        self.assertFalse(verify(x).accepted)
    def test_result_claim_reversal(self):
        x=produce(basic());x['result']['truth']=False
        self.assertFalse(verify(x).accepted)
    def test_forall_wrong_quantifier(self):
        x=produce(basic());x['result']['quantifier']='FORALL'
        self.assertFalse(verify(x).accepted)
    def test_deterministic_producer(self):
        x=basic();self.assertEqual(canon(produce(x)),canon(produce(x)))
    def test_reject_injected_lean_claim(self):
        x=produce(basic());x['scope_guards']['lean_coq_checked']=True
        self.assertFalse(verify(x).accepted)
    def test_cli_prove_verify_cycle(self):
        with tempfile.TemporaryDirectory() as temporary:
            a=Path(temporary)/'source.json';b=Path(temporary)/'receipt.json'
            a.write_bytes(canon(basic()))
            cli=D/'scripts'/'m15_cli.py'
            out=subprocess.run([sys.executable,str(cli),'prove',str(a),'--out',str(b)],capture_output=True,text=True)
            self.assertEqual(out.returncode,0,out.stderr)
            self.assertTrue(b.is_file())
            chk=subprocess.run([sys.executable,str(cli),'verify',str(b)],capture_output=True,text=True)
            self.assertEqual(chk.returncode,0,chk.stderr)
    def test_cli_no_silent_overwrite(self):
        with tempfile.TemporaryDirectory() as temporary:
            a=Path(temporary)/'src.json';b=Path(temporary)/'output.json'
            a.write_bytes(canon(basic()));b.write_text('protected',encoding='utf-8')
            out=subprocess.run([sys.executable,str(D/'scripts'/'m15_cli.py'),'prove',str(a),'--out',str(b)],capture_output=True,text=True)
            self.assertNotEqual(out.returncode,0)
            self.assertEqual(b.read_text('utf-8'),'protected')
    def test_cli_rejects_invalid_receipt(self):
        with tempfile.TemporaryDirectory() as temporary:
            a=Path(temporary)/'tampered.json';doc=produce(basic());doc['result']['truth']=False
            a.write_bytes(canon(doc))
            out=subprocess.run([sys.executable,str(D/'scripts'/'m15_cli.py'),'verify',str(a)],capture_output=True,text=True)
            self.assertNotEqual(out.returncode,0)
    def test_decisive_boolean_index_rejected(self):
        x=produce(basic());x['result']['decisive_cell_index']=True
        self.assertFalse(verify(x).accepted)
    def test_combined_degree_too_large(self):
        x=basic(polys=((1,0,0,0,0,0,1),)*3,rels=('>=','>=','>='))
        with self.assertRaises(ValueError):produce(x)


class TestAdapter(unittest.TestCase):
    PARENT=Path('/mnt/data/AGPM_M14_Semialgebraic_Proof_Gateway_2026-11-15/M14_DELTA_ONLY/fixtures')
    def test_adapter_independent(self):
        import inspect,agpm_m15.adapter_checker as a
        self.assertNotIn('adapter_m14',inspect.getsource(a))
    def test_adapter_semantics_not_flag(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'HALFLINE','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':1,
           'source_constraints':[[{'exp':[1],'coeff':'1'}]],
           'projection':[[{'exp':[1],'coeff':'1'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        b=produce_bridge(m)
        self.assertTrue(b['m15_receipt']['result']['truth'])
        self.assertTrue(verify_bridge(b).accepted)
        b['m15_receipt']['result']['truth']=False
        self.assertFalse(verify_bridge(b).accepted)
    def test_adapter_nonidentity_composition(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'SQUARE','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':1,
           'source_constraints':[],
           'projection':[[{'exp':[2],'coeff':'1'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        b=produce_bridge(m)
        self.assertEqual(b['m15_receipt']['source']['atoms'][0]['coeffs'],['0','0','1'])
        self.assertTrue(verify_bridge(b).accepted)
    def test_adapter_falsified_implication(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'FALSITY','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':1,
           'source_constraints':[], 'projection':[[{'exp':[1],'coeff':'1'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        b=produce_bridge(m)
        self.assertFalse(b['m15_receipt']['result']['truth'])
        self.assertTrue(verify_bridge(b).accepted)
    def test_adapter_reject_two_dimensions(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'DIM2','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':2,
           'source_constraints':[], 'projection':[[{'exp':[1,0],'coeff':'1'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        with self.assertRaises(ValueError):produce_bridge(m)
    def test_adapter_reject_noncanonical_term(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'BAD','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':1,
           'source_constraints':[], 'projection':[[{'exp':[1],'coeff':'0'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        with self.assertRaises(ValueError):produce_bridge(m)
    def test_adapter_tamper_m14_provenance(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'P','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':1,
           'source_constraints':[], 'projection':[[{'exp':[1],'coeff':'1'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        b=produce_bridge(m);b['m14_source']['target_constraints'][0][0]['coeff']='-1'
        self.assertFalse(verify_bridge(b).accepted)
    def test_adapter_tamper_m15_formula(self):
        m={'schema':'agpm-m14-semi-source-v1','source_id':'P','theory':'REAL_SEMIALGEBRAIC','scope':'ALL_REAL_VECTORS','dimension':1,
           'source_constraints':[], 'projection':[[{'exp':[1],'coeff':'1'}]],
           'target_constraints':[[{'exp':[1],'coeff':'1'}]]}
        b=produce_bridge(m);b['m15_receipt']['source']['formula']={'not':{'atom':0}}
        self.assertFalse(verify_bridge(b).accepted)


class TestRandom(unittest.TestCase):
    def make_random_test(seed):
        def inner(self):
            rng=Random(seed)
            count=rng.randint(1,3);polys=[];rels=[]
            for _ in range(count):
                degree=rng.randint(0,4)
                coeff=[rng.randint(-5,5) for _ in range(degree+1)]
                if degree>0 and not coeff[-1]:coeff[-1]=1
                polys.append(tuple(coeff));rels.append(rng.choice(['<','<=','=','!=','>=','>']))
            src=basic(name='RAND'+str(seed),polys=polys,rels=rels,kind=rng.choice(('EXISTS','FORALL')))
            lower=rng.choice((None,None,'-2','-1','0'))
            upper=rng.choice((None,None,'1','2','3'))
            if lower is not None and upper is not None and F(lower)>=F(upper):upper=None
            src['domain']={'lower':lower,'upper':upper,'lower_closed':lower is not None and bool(rng.randrange(2)),'upper_closed':upper is not None and bool(rng.randrange(2))}
            src['formula']=rng.choice([{'atom':0},{'not':{'atom':0}},{'all':[{'atom':i} for i in range(count)]},{'any':[{'atom':i} for i in range(count)]}])
            receipt=produce(src)
            v=verify(receipt)
            self.assertTrue(v.accepted,msg=f'seed {seed}: {v.detail}')
            self.assertEqual(receipt['result']['quantifier'],src['quantifier'])
        return inner

for path in FIXTURES:
    nm=path.stem
    def valid(self,p=path):
        ref=json.loads(p.read_text('utf-8'))
        cert=produce(ref['source'])
        res=verify(cert)
        self.assertTrue(res.accepted,res.detail)
        self.assertEqual(cert['result']['truth'],ref['expected_truth'])
    def reject_tamper(self,p=path):
        src=json.loads(p.read_text('utf-8'))['source']
        cert=produce(src); cert['proof']['cells'][0]['in_domain']=not cert['proof']['cells'][0]['in_domain']
        self.assertFalse(verify(cert).accepted)
    setattr(TestCore,'test_reference_'+nm,valid)
    setattr(TestCore,'test_bad_domain_'+nm,reject_tamper)

for seed in range(120):
    setattr(TestRandom,f'test_random_{seed:03d}',TestRandom.make_random_test(seed))

if __name__=='__main__':unittest.main()
