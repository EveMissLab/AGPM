"""Exact, adversarial, compatibility and falsification checks for M19."""
from __future__ import annotations
import copy,json,unittest,hashlib,inspect
from fractions import Fraction as Q
from pathlib import Path
from agpm_m19 import producer,independent_checker as checker
from agpm_m18 import engine as original
from agpm_m18 import independent_checker as old
from agpm_m18.producer_free_json import canonical

ROOT=Path(__file__).resolve().parents[1]
RECEIPTS=json.loads((ROOT/'evidence/M19_REFERENCE_RECEIPTS.json').read_text('utf8'))
BYID={c['source_id']:c['receipt'] for c in RECEIPTS['cases']}
IDLIST=sorted(BYID)
THREE=('UNKNOWN_GLOBAL_FACTOR_SHARED','UNKNOWN_IDENTICAL_DISCRIMINANT','UNKNOWN_REPEATED_QUADRATIC')

class Meta(unittest.TestCase):
    def test_exact_69_source_inventory(self):
        self.assertEqual(len(BYID),69)
        self.assertEqual(len(RECEIPTS['cases']),69)
    def test_three_old_unknown_resolved(self):
        for name in THREE:
            with self.subTest(name=name):
                r=BYID[name]
                self.assertTrue(checker.verify(r).accepted)
                self.assertTrue(r['result']['truth'])
    def test_36_38_prior_truth_parity(self):
        upstream=json.loads((ROOT/'references/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))
        self.assertEqual(len(upstream['cases']),38)
        for item in upstream['cases']:
            with self.subTest(old=item['source_id']):
                oldr=item['receipt'];newr=BYID[item['source_id']]
                self.assertTrue(old.verify(oldr).accepted)
                self.assertEqual(oldr['result']['truth'],newr['result']['truth'])
                self.assertEqual(oldr['source'],newr['source'])
    def test_checker_not_importing_m19_producer(self):
        self.assertNotIn('from agpm_m19 import producer',inspect.getsource(checker))
        self.assertNotIn('import agpm_m19.producer',inspect.getsource(checker))
    def test_root_ledger_not_declaring_general_cad(self):
        for rec in BYID.values():
            self.assertIs(rec['scope_guards']['general_cad'],False)
            self.assertIs(rec['scope_guards']['lean_coq_checked'],False)
    def test_new_cases_include_negative_truths(self):
        new=[r for r in RECEIPTS['cases'] if r['group']=='m19_new']
        self.assertEqual(len(new),28)
        self.assertGreater(sum(not r['receipt']['result']['truth'] for r in new),7)
    def test_discriminant_identically_zero_proof(self):
        obj=BYID['UNKNOWN_REPEATED_QUADRATIC']['proof']['degeneracy_ledger']
        self.assertEqual(len(obj['repeated_discriminants']),1)
    def test_shared_two_quadratics_proof(self):
        obj=BYID['UNKNOWN_GLOBAL_FACTOR_SHARED']['proof']['degeneracy_ledger']
        self.assertEqual(obj['shared_resultants'][0]['kind'],'QUADRATIC_SHARED_LINEAR')
    def test_canonical_source_bytes(self):
        for name in THREE:
            row=BYID[name]
            self.assertEqual(row['source_sha256'],hashlib.sha256(canonical(row['source'])).hexdigest())
    def test_producer_invalid_source_is_rejected_not_unknown(self):
        r=copy.deepcopy(BYID['UNKNOWN_GLOBAL_FACTOR_SHARED']['source'])
        r['atoms'][0]['c']=['0','0','1','1','1']
        self.assertEqual(producer.status(r)['status'],'REJECTED_SOURCE')


def source_method(name):
    def test(self):
        ref=BYID[name]
        src=ref['source']
        out=producer.status(src)
        self.assertEqual(out['status'],'CERTIFIED')
        rec=out['receipt']
        self.assertEqual(canonical(rec),canonical(ref))
        check=checker.verify(rec)
        self.assertTrue(check.accepted,check.detail)
    test.__name__='test_certified_'+name.lower()
    return test
for _id in IDLIST:setattr(Meta,'test_certified_'+_id.lower(),source_method(_id))


def mod_field(rec,mode):
    d=copy.deepcopy(rec);pr=d['proof']
    if mode=='schema':d['schema']='wrong'
    elif mode=='method':d['method']='pretend';
    elif mode=='claim_scope':d['scope_guards']['general_cad']=True
    elif mode=='claim_leancoq':d['scope_guards']['lean_coq_checked']=True
    elif mode=='claim_boolean_int':d['scope_guards']['general_cad']=0
    elif mode=='wrong_hash':d['source_sha256']='0'*64
    elif mode=='wrong_quantifier':d['result']['quantifier']='FORALL' if d['result']['quantifier']=='EXISTS' else 'EXISTS'
    elif mode=='wrong_truth':d['result']['truth']=not d['result']['truth']
    elif mode=='wrong_bool_type':d['result']['truth']=int(d['result']['truth'])
    elif mode=='wrong_decisive':d['result']['decisive_cell']=[-1,-1]
    elif mode=='missing_projection':pr['projection_factors']=pr['projection_factors'][:-1] if pr['projection_factors'] else [['0','1']]
    elif mode=='wrong_critical':pr['critical_squarefree']=['0','1']
    elif mode=='root_bound':pr['root_bound']='999'
    elif mode=='missing_x_cell':pr['x_cells']=pr['x_cells'][:-1]
    elif mode=='missing_y_cell':pr['x_cells'][0]['cells']=pr['x_cells'][0]['cells'][:-1]
    elif mode=='wrong_cell_truth':pr['x_cells'][0]['cells'][0]['formula_truth']=not pr['x_cells'][0]['cells'][0]['formula_truth']
    elif mode=='wrong_cell_bool_type':pr['x_cells'][0]['cells'][0]['formula_truth']=int(pr['x_cells'][0]['cells'][0]['formula_truth'])
    elif mode=='wrong_cell_signs':pr['x_cells'][0]['cells'][0]['equation_signs'][0]*=-1
    elif mode=='bad_root_count':
        if pr['x_root_intervals']:pr['x_root_intervals'][0]['count']=False
        else:pr['x_root_intervals'].append({'left':'0','right':'1','count':1})
    elif mode=='swap_root_bounds':
        if pr['x_root_intervals']:
            a=pr['x_root_intervals'][0];a['left'],a['right']=a['right'],a['left']
        else:pr['root_bound']='0'
    elif mode=='degen_missing':
        pr['degeneracy_ledger']={'repeated_discriminants':[],'shared_resultants':[]}
    elif mode=='degen_kind':
        led=pr['degeneracy_ledger']
        if led['shared_resultants']:led['shared_resultants'][0]['kind']='GENERIC_PROPORTIONAL'
        elif led['repeated_discriminants']:led['repeated_discriminants'][0]['kind']='SIMPLE_QUADRATIC'
        else:pr['degeneracy_ledger']=None
    elif mode=='fake_shared_factor':
        led=pr['degeneracy_ledger']
        if led['shared_resultants']:led['shared_resultants'][0]['factor_v']=['1']
        elif led['repeated_discriminants']:led['repeated_discriminants'][0]['factor_u']=['1']
        else:pr['degeneracy_ledger']=None
    elif mode=='new_extra_field':d['global_RH_proved']=True
    elif mode=='changed_source_atom':d['source']['atoms'][0]['relation']='<' if d['source']['atoms'][0]['relation']=='=' else '='
    elif mode=='fake_x_open_sample':
        if pr['x_cells'][0]['kind']=='open_x':pr['x_cells'][0]['x_sample']='1000'
    elif mode=='insert_unchecked_y_sample':
        first=pr['x_cells'][0]['cells'][0]
        if first['kind']=='open_y':first['y_sample']='1/7'
    elif mode=='source_type_bool':d['source']['atoms'][0]['b'][0]=False
    else:raise AssertionError(mode)
    return d

_MUTATIONS=['schema','method','claim_scope','claim_leancoq','claim_boolean_int','wrong_hash',
'wrong_quantifier','wrong_truth','wrong_bool_type','wrong_decisive','missing_projection','wrong_critical',
'root_bound','missing_x_cell','missing_y_cell','wrong_cell_truth','wrong_cell_bool_type',
'wrong_cell_signs','bad_root_count','swap_root_bounds','degen_missing','degen_kind','fake_shared_factor',
'new_extra_field','changed_source_atom','fake_x_open_sample','insert_unchecked_y_sample','source_type_bool']

class Adversarial(unittest.TestCase):
    pass

def mutate_test(name,mode):
    def run(self):
        orig=BYID[name]
        changed=mod_field(orig,mode)
        self.assertFalse(checker.verify(changed).accepted,'FORGED_RECEIPT_ACCEPTED: '+name+':'+mode)
    return run
for name in THREE:
    for mode in _MUTATIONS:
        setattr(Adversarial,'test_'+name.lower()+'_'+mode,mutate_test(name,mode))

class Logic(unittest.TestCase):
    def test_source_x_domain_is_not_ignored(self):
        self.assertFalse(BYID['NULLIFIED_IRRATIONAL_X_EXCLUDED']['result']['truth'])
        self.assertTrue(BYID['NULLIFIED_IRRATIONAL_X']['result']['truth'])
    def test_forall_vs_exists_preserved(self):
        self.assertTrue(BYID['REP_ZERO_GLOBAL_NONNEG']['result']['truth'])
        self.assertFalse(BYID['REP_ZERO_STRICT_GT_FALSE']['result']['truth'])
        # A globally zero input polynomial must not be turned into a finite-root set.
        for rel,quant,expected in [('=', 'FORALL', True), ('!=', 'EXISTS', False)]:
            original=copy.deepcopy(BYID['REP_ZERO_EQ']['source'])
            original['source_id']='GLOBAL_ZERO_'+quant
            original['atoms'][0].update({'b':['0'],'a':['0'],'c':['0'],'relation':rel})
            ans=producer.status(original)
            self.assertEqual(ans['status'],'CERTIFIED')
            self.assertTrue(checker.verify(ans['receipt']).accepted)
            self.assertIs(ans['receipt']['result']['truth'],expected)
    def test_open_closed_y_boundary(self):
        self.assertFalse(BYID['REP_SHIFT_OPEN_ENDPOINT']['result']['truth'])
        self.assertTrue(BYID['REP_SHIFT_CLOSED_ENDPOINT']['result']['truth'])
    def test_generic_y_polynomial_proportionality(self):
        rec=BYID['PROPORTIONAL_VARIABLE_MULTIPLIER']
        self.assertFalse(rec['result']['truth'])
        self.assertGreater(len(rec['proof']['degeneracy_ledger']['shared_resultants']),0)
    def test_extra_domain_constraints_on_nullification(self):
        self.assertTrue(BYID['REPEATED_NULLIFIED_IRRATIONAL_X']['result']['truth'])
        self.assertFalse(BYID['REPEATED_NULLIFIED_IRRATIONAL_X_FORALL']['result']['truth'])
    def test_resultant_subresultant_turns(self):
        rec=BYID['SHARED_SUBRESULTANT_TURN']
        self.assertGreater(len(rec['proof']['x_root_intervals']),0)
        self.assertTrue(checker.verify(rec).accepted)
        # A linear fiber sharing the repeated root of a quadratic is not a
        # nonzero resultant case, and must be audited with a true factor.
        src=copy.deepcopy(BYID['REP_SHIFT_CLOSED_ENDPOINT']['source'])
        src['source_id']='GENERIC_LINEAR_QUADRATIC_SHARED_ON_BOUNDARY'
        src['atoms'].append({'a':['1'],'b':['1'],'c':['0'],'relation':'='})
        src['formula']={'all':[{'atom':0},{'atom':1}]}
        ans=producer.status(src)
        self.assertEqual(ans['status'],'CERTIFIED')
        self.assertTrue(checker.verify(ans['receipt']).accepted)
        self.assertTrue(ans['receipt']['result']['truth'])
        types=[row['kind'] for row in ans['receipt']['proof']['degeneracy_ledger']['shared_resultants']]
        self.assertTrue(any('SHARED' in t for t in types))
    def test_m18_original_three_unknown_are_distinct(self):
        old_unknown=json.loads((ROOT/'references/M18_UNKNOWN_RECEIPTS.json').read_text('utf8'))
        self.assertEqual(set(x['source_id'] for x in old_unknown['cases']),set(THREE))
    def test_no_entire_global_cad_claim(self):
        self.assertTrue(all(not row['receipt']['scope_guards']['general_cad'] for row in RECEIPTS['cases']))

if __name__=='__main__':unittest.main()
