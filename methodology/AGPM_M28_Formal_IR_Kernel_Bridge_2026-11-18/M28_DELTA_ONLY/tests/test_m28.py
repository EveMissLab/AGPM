from __future__ import annotations
import unittest,sys,json,copy,hashlib,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m28.formal_ir import transform,canonical
from agpm_m28.independent_checker import verify as independent,fingerprint
from agpm_m28.lean_emitter import generate,prop,literal,quote
from agpm_m27.independent_checker import verify as original_m27
from agpm_m26 import independent_checker as original_m26

FIXTURES=sorted((ROOT/'fixtures/m26_exports').glob('*.json'),key=lambda p:p.name)

def docs(path):
    old=json.loads(path.read_text('utf-8'))
    ir=json.loads((ROOT/'fixtures/formal_ir'/path.name).read_text('utf-8'))
    return old,ir

def tamper(ir,i):
    k=i%14
    if k==0:ir['formal_kernel_status']='LEAN_KERNEL'
    elif k==1:ir['parent_commit']='f'*40
    elif k==2:ir['bridge_level']='FORMAL_SOURCE_THEOREM'
    elif k==3:ir['m26_export_sha256']='0'*64
    elif k==4:ir['native_leaf_contracts'][0]['payload_sha256']='0'*64
    elif k==5:ir['native_leaf_contracts'][0]['node_id']='FORGED'
    elif k==6:ir['nodes'][0]['id']='FORGED'
    elif k==7:ir['source_semantics']='NUMERIC_GEOMETRY_PROVED'
    elif k==8:ir['nodes'][0]['claim']['open_assumptions'].append('FORGED')
    elif k==9:ir['root_claim']['open_assumptions'].append('FORGED')
    elif k==10:ir['root_assumption_ledger'].append({'id':'NEW','formula':ir['root_claim']['formula']})
    elif k==11:ir['m26_python_status']='CLOSED' if ir['m26_python_status']=='CONDITIONAL' else 'CONDITIONAL'
    elif k==12:ir['native_leaf_contracts'][0]['formula']={'tag':'literal','system':'FORGED','source_sha256':'0'*64,'quantifier':'EXISTS','value':True}
    elif k==13:ir['nodes'][0]['rule']='ASSUME_LITERAL'
    ir['ir_sha256']=fingerprint({k:v for k,v in ir.items() if k!='ir_sha256'})

class CoreTests(unittest.TestCase):
    def test_expected_count(self):self.assertEqual(len(FIXTURES),13)
    def test_all_8_m26_rules_covered(self):
        rules={x['rule'] for f in FIXTURES for x in json.loads(f.read_text(encoding='utf-8'))['nodes']}
        self.assertEqual(rules,original_m26.RULES)
    def test_canonical_bytes_roundtrip(self):
        for f in FIXTURES:
            old,ir=docs(f)
            self.assertEqual((ROOT/'fixtures/formal_ir'/f.name).read_bytes(),canonical(ir))
            self.assertEqual(ir['ir_sha256'],fingerprint({k:v for k,v in ir.items() if k!='ir_sha256'}))
    def test_independent_does_not_import_emitter(self):
        src=(ROOT/'src/agpm_m28/independent_checker.py').read_text('utf-8')
        self.assertNotIn('lean_emitter',src)
        self.assertNotIn('formal_ir import',src)
    def test_native_params_never_disappear(self):
        for f in FIXTURES:
            old,ir=docs(f);code=generate(ir,old)
            self.assertEqual(code.count('(native_'),len(ir['native_leaf_contracts']))
            self.assertIn('SOURCE SEMANTICS OPAQUE',code)
            self.assertIn('#print axioms m28_',code)
    def test_no_lean_proof_holes(self):
        for f in (ROOT/'lean').rglob('*.lean'):
            src=f.read_text('utf-8')
            code='\n'.join(x.split('--',1)[0] for x in src.splitlines())
            for bad in (r'\bsorry\b',r'\baxiom\s+[A-Za-z]',r'\bnative_decide\b'):
                self.assertNotRegex(code,bad)
    def test_source_type_is_opaque(self):
        self.assertIn('SourceLiteral', (ROOT/'lean/AGPMFormalM28/Basic.lean').read_text(encoding='utf-8'))
        self.assertNotIn('Mathlib', (ROOT/'lean/AGPMFormalM28/Basic.lean').read_text(encoding='utf-8'))
    def test_python_version_not_kernel_receipt(self):
        j=json.loads((ROOT/'evidence/M28_REFERENCE_INDEX.json').read_text('utf-8'))
        self.assertFalse(j['summary']['kernel_executed'])
        self.assertTrue(all(q['formal_status']=='KERNEL_PENDING_NATIVE_CONDITIONAL' for q in j['cases']))
    def test_disallow_unicode_math_roundtrip(self):
        self.assertRaises(ValueError,quote,'π')
    def test_no_native_leaves_implicit(self):
        _,ir=docs(FIXTURES[0]);self.assertTrue(ir['native_leaf_contracts'])
    def test_all_conditional_have_explicit_ledger(self):
        for f in FIXTURES:
            _,ir=docs(f)
            self.assertEqual(ir['m26_python_status']=='CONDITIONAL',bool(ir['root_assumption_ledger']))
    def test_case_root_in_export(self):
        for f in FIXTURES:
            old,ir=docs(f)
            self.assertIn(ir['m26_root'],[n['id'] for n in old['nodes']])
    def test_m27_pin_matches_vendor_directory(self):
        j=json.loads((ROOT/'references/M27_PARENT_SHA256_PIN.json').read_text('utf-8'))
        self.assertEqual(len(j['files']),43)
        for q in j['files']:
            b=(ROOT/q['bundle_path']).read_bytes()
            self.assertEqual(len(b),q['bytes'])
            self.assertEqual(hashlib.sha256(b).hexdigest(),q['sha256'])
    def test_m27_patched_source_reference(self):
        j=json.loads((ROOT/'references/M27_PARENT_SHA256_PIN.json').read_text('utf-8'))
        self.assertEqual(j['windows_test_patch']['sha256'],'f84932c6e4f2fdd1830982aae0446e033a8bad4bfe9b83a5b118a367b24bb72a')

for idx,path in enumerate(FIXTURES):
    def make_valid(f):
        def test(self):
            old,ir=docs(f)
            self.assertTrue(independent(ir,old).accepted)
            self.assertEqual(generate(ir,old).encode('utf-8'),(ROOT/'lean/AGPMFormalM28/Certificates'/(f.stem+'.lean')).read_bytes())
        return test
    setattr(CoreTests,'test_valid_'+path.stem,make_valid(path))

for i in range(112):
    def make_attack(idx):
        def test(self):
            f=FIXTURES[idx%len(FIXTURES)];old,ir=docs(f)
            tamper(ir,idx)
            self.assertFalse(independent(ir,old).accepted)
            with self.assertRaises(ValueError):generate(ir,old)
        return test
    setattr(CoreTests,'test_forged_rehashed_'+str(i).zfill(3),make_attack(i))

for p in sorted((ROOT/'fixtures/m27_pairs').glob('*.json')):
    def make_m27(f):
        def test(self):
            r=json.loads(f.read_text('utf-8'))
            self.assertTrue(original_m27(r).accepted)
        return test
    setattr(CoreTests,'test_m27_original_'+p.stem,make_m27(p))

class NegativeTests(unittest.TestCase):
    def test_wrong_case_id_rejected(self):
        old,_=docs(FIXTURES[0])
        with self.assertRaises(ValueError):transform('unsafe-name',old)
    def test_wrong_m26_parent_rejected(self):
        old,_=docs(FIXTURES[0]);old=copy.deepcopy(old)
        old['parent_commit']='0'*40
        with self.assertRaises(ValueError):transform(FIXTURES[0].stem,old)
    def test_wrong_m26_export_sha_rejected(self):
        old,_=docs(FIXTURES[0]);old=copy.deepcopy(old)
        old['export_sha256']='0'*64
        with self.assertRaises(ValueError):transform(FIXTURES[0].stem,old)
    def test_false_native_hash_promotion_rejected(self):
        old,ir=docs(FIXTURES[0]);ir['formal_kernel_status']='LEAN_KERNEL'
        ir['ir_sha256']=fingerprint({k:v for k,v in ir.items() if k!='ir_sha256'})
        self.assertFalse(independent(ir,old).accepted)
    def test_generated_proof_uses_exact_trusted_native(self):
        old,ir=docs(FIXTURES[0]);bad=copy.deepcopy(old)
        bad['nodes'][0]['payload']['root_claim']['formula']={'tag':'implies','antecedent':ir['root_claim']['formula'],'consequent':ir['root_claim']['formula']}
        with self.assertRaises(ValueError):generate(ir,bad)
    def test_wrong_literal_boolean_changes_formal_key(self):
        old,ir=docs(FIXTURES[0]);f=old['root_claim']['formula']
        if f['tag']=='literal':
            f1=copy.deepcopy(f);f1['value']=not f1['value']
            self.assertNotEqual(literal(f),literal(f1))
    def test_least_fixed_dependency_not_global_shortest(self):
        old,_=docs(FIXTURES[0])
        self.assertEqual(old['minimality'],'EXACT_FIXED_DEPENDENCY_ANCESTOR_CLOSURE')

if __name__=='__main__':unittest.main()
