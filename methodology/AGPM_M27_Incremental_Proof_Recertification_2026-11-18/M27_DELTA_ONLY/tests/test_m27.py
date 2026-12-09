"""M27 executable audit tests: actual M26 graphs and adversarial rehashing."""
from __future__ import annotations
import unittest,json,copy
from pathlib import Path
from unittest.mock import patch
from agpm_m26 import independent_checker as parent
from agpm_m27 import independent_checker as check
from agpm_m27.producer import make,status

ROOT=Path(__file__).resolve().parents[1]
CASES=json.loads((ROOT/'evidence/M27_REFERENCE_RECEIPTS.json').read_text('utf8'))['cases']
BY_NAME={x['case']:x for x in CASES}
TINY=BY_NAME['M27_FIXED_01']['receipt']
CONDITIONAL=BY_NAME['M27_STATUS_CLOSED_TO_CONDITIONAL']['receipt']
EDIT=BY_NAME['M27_NATIVE_EDIT_00']['receipt']


def rehash(doc,after=False):
    if after:
        graph=doc['after']
        fields=('schema','method','parent_commit','graph_id','nodes','root','scope_guards')
        graph['graph_sha256']=parent.digest({k:graph[k] for k in fields})
        expo=graph['export'];expo['parent_graph_sha256']=graph['graph_sha256']
        expo['export_sha256']=parent.digest({k:v for k,v in expo.items() if k!='export_sha256'})
    doc['receipt_sha256']=check.sha({k:v for k,v in doc.items() if k!='receipt_sha256'})
    return doc


def corrupt(doc,k):
    d=copy.deepcopy(doc);g=d['after'];e=g['export']
    if k==0:d['result']['after_status']='CONDITIONAL' if d['result']['after_status']=='CLOSED' else 'CLOSED'
    if k==1:d['diff']['reused'].append('FAKE')
    if k==2:d['reuse_ledger'][0]['verified_claim_sha256']='f'*64
    if k==3:d['trust_epoch']='0'*64
    if k==4:d['scope_guards']['general_cad']=True
    if k==5:d['parent_commit']='0'*40
    if k==6:g['graph_id']='UntrustedIdentity'
    if k==7:g['nodes'][-1]['deps']=['NOT_THERE']
    if k==8:g['nodes'][0]['claim']['open_assumptions']=['FORGED']
    if k==9:d['before']['root_claim']['open_assumptions']=['FAKE']
    if k==10:e['nodes']=[]
    if k==11:g['scope_guards']['general_cad']=True
    if k==12:g['root']='MISSING_ROOT'
    if k==13:g['nodes'][0]['id']='WRONG_ID'
    if k==14:
        native=next((n for n in g['nodes'] if n['rule']=='M25_NATIVE'),None)
        if native is not None:native['payload']['graph_sha256']='0'*64
        else:g['nodes'][0]['claim']['open_assumptions']=['NOPE']
    if k==15:g['root_claim']['open_assumptions']=['FORGED']
    if k==16:e['root_claim']['open_assumptions']=['FORGED']
    if k==17:d['result']['recomputed_count']+=1
    if k==18:d['reuse_ledger'][0]['node_sha256']='0'*64
    if k==19:d['before']['export']['proof_status']='NOT_CLOSED'
    if k==20:d['diff']['recomputed']=['fake']
    if k==21:d['result']['changed_m25_leaf_replays']+=1
    if k==22:g['nodes'].append({'id':'INJECT','rule':'ALIAS','deps':['NONE'],
                               'payload':None,'params':None,'claim':g['root_claim']})
    if k==23:g['nodes'][0]['rule']='UNKNOWN_RULENAME'
    if k==24:d['result']['after_root_claim']={'formula':{},'open_assumptions':[]}
    if k==25:e['assumption_ledger']=[{'id':'X','formula':{}}]
    if k==26:e['parent_graph_sha256']='0'*64
    if k==27:d['scope_guards']['hash_only_semantic_reuse']=True
    if k==28:d['diff']['modified']=['SIDE_CHANNEL']
    if k==29:g['nodes'][0]['payload']='BAD'
    if k==30:d['trust_epoch']='F'*64
    if k==31:d['schema']='agpm-m27-elevated-claim-v99'
    return rehash(d,after=(6<=k<=16 or k in (22,23,29)))

class CoreTests(unittest.TestCase):
    def test_exact_63_cases(self):self.assertEqual(len(CASES),63)
    def test_summary_arithmetic(self):
        s=json.loads((ROOT/'evidence/M27_CASE_INDEX.json').read_text('utf8'))['summary']
        self.assertEqual(s['recomputed']+s['reused'],s['new_nodes'])
        self.assertEqual(s['cases'],63)
        self.assertGreater(s['reused'],s['recomputed'])
        self.assertEqual(s['status_changes'],2)
        self.assertEqual(s['modified_native'],12)
    def test_parent_pin_39_files(self):self.assertEqual(check.trusted_epoch(),check.TRUST_EPOCH)
    def test_reject_vendor_byte_drift(self):
        real=Path.read_bytes
        def patch_bytes(p):
            if p.as_posix().endswith('vendor/agpm_m26/independent_checker.py'):return b'changed source!'
            return real(p)
        with patch.object(Path,'read_bytes',autospec=True,side_effect=patch_bytes):
            self.assertFalse(check.verify(TINY).accepted)
    def test_root_status_is_not_truth_promotion(self):
        r=CONDITIONAL['result'];self.assertEqual((r['before_status'],r['after_status']),('CLOSED','CONDITIONAL'))
        self.assertEqual(r['recomputed_count'],0)
    def test_discharge_dep_added(self):
        r=BY_NAME['M27_STATUS_CONDITIONAL_TO_CLOSED']['receipt']
        self.assertEqual((r['result']['before_status'],r['result']['after_status']),('CONDITIONAL','CLOSED'))
        self.assertEqual(r['diff']['added'],['DISCHARGE'])
    def test_edge_change_same_claim_dirty(self):
        r=BY_NAME['M27_EDGE_RETARGET']['receipt']
        self.assertTrue(check.same(r['before']['root_claim'],r['after']['root_claim']))
        self.assertIn('B',r['diff']['recomputed'])
        self.assertIn('B',r['diff']['modified'])
    def test_independent_topo_reorder_reused(self):
        r=BY_NAME['M27_TOPO_REORDER']['receipt']
        self.assertEqual(r['result']['recomputed_count'],0)
        self.assertEqual(r['result']['reused_count'],3)
    def test_fully_identical_rec_reuse(self):
        rs=[z for z in CASES if z['kind']=='IDENTICAL_RECERTIFICATION']
        self.assertTrue(rs)
        for z in rs:
            self.assertEqual(z['receipt']['result']['recomputed_count'],0)
    def test_source_replacement_dep_propagates(self):
        self.assertIn('BASE',EDIT['diff']['recomputed'])
        self.assertGreater(EDIT['result']['changed_m25_leaf_replays'],0)
    def test_unverified_old_graph_rejected(self):
        d=copy.deepcopy(TINY)
        d['before']['root_claim']['formula']={'tag':'INVALID'}
        rehash(d)
        self.assertFalse(check.verify(d).accepted)
    def test_unchanged_graph_still_needs_old_replay(self):
        d=copy.deepcopy(BY_NAME['M27_FIXED_05']['receipt'])
        self.assertEqual(d['result']['recomputed_count'],0)
        d['before']['export']['proof_status']='INVALID'
        rehash(d)
        self.assertFalse(check.verify(d).accepted)
    def test_out_of_scope_source_identity_change(self):
        d=copy.deepcopy(TINY);d['after']['graph_id']='DifferentTheorem'
        self.assertFalse(check.verify(rehash(d,after=True)).accepted)
    def test_producer_cannot_certify_false_new_claim(self):
        d=copy.deepcopy(TINY['after']);d['nodes'][-1]['claim']['open_assumptions']=['FAKE']
        self.assertEqual(status(TINY['before'],d)['status'],'UNKNOWN')


def _per_case(i):
    def test(self):
        r=CASES[i]['receipt'];v=check.verify(r)
        self.assertTrue(v.accepted,(CASES[i]['case'],v.detail))
        self.assertEqual(v.status,r['result']['after_status'])
    return test

def _per_oracle(i):
    def test(self):
        r=CASES[i]['receipt'];w=parent.verify(r['after'])
        self.assertTrue(w.accepted,(CASES[i]['case'],w.detail))
        self.assertEqual(w.status,r['result']['after_status'])
    return test

def _per_inventory(i):
    def test(self):
        r=CASES[i]['receipt'];delta=r['diff'];result=r['result']
        self.assertEqual(len(delta['reused']),result['reused_count'])
        self.assertEqual(len(delta['recomputed']),result['recomputed_count'])
        self.assertEqual(len(delta['reused'])+len(delta['recomputed']),result['new_node_count'])
    return test

def _per_attack(i):
    def test(self):
        # Every hostile sample is fully rehashed; the checker must not trust it.
        target=CONDITIONAL if i%11==10 else TINY
        if i%32 in (2,18) and not target['reuse_ledger']:
            target=TINY
        d=corrupt(target,i%32)
        v=check.verify(d)
        self.assertFalse(v.accepted,(i,v.detail))
    return test

for i in range(len(CASES)):
    setattr(CoreTests,f'test_100_fixed_{i:02d}',_per_case(i))
    setattr(CoreTests,f'test_200_full_after_oracle_{i:02d}',_per_oracle(i))
    setattr(CoreTests,f'test_300_inventory_{i:02d}',_per_inventory(i))
for i in range(160):
    setattr(CoreTests,f'test_400_forged_rehashed_{i:03d}',_per_attack(i))

if __name__=='__main__':unittest.main()
