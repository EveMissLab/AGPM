from __future__ import annotations
import sys,json,copy,unittest,hashlib,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor'),str(ROOT/'scripts')]
from agpm_m26.independent_checker import verify,audit_nodes,digest,GUARDS,PARENT
from agpm_m26.export_checker import verify_export
from agpm_m26.producer import Builder
from verify_parent import check as parent_check

REF=json.loads((ROOT/'evidence/M26_REFERENCE_RECEIPTS.json').read_text('utf8'))['cases']
INDEX=json.loads((ROOT/'evidence/M26_CASE_INDEX.json').read_text('utf8'))['cases']
KEYS=('schema','method','parent_commit','graph_id','nodes','root','scope_guards')

def reseal(rec):
    rec['graph_sha256']=digest({k:rec[k] for k in KEYS})
    rec['export']['parent_graph_sha256']=rec['graph_sha256']
    rec['export']['export_sha256']=digest({k:v for k,v in rec['export'].items() if k!='export_sha256'})
    return rec

class TestFocused(unittest.TestCase):
    def test_parent_vendor_pin(self):self.assertEqual(parent_check(),35)
    def test_cases_count(self):self.assertEqual(len(REF),43)
    def test_closed_count(self):self.assertEqual(sum(c['summary']['status']=='CLOSED' for c in REF),41)
    def test_conditional_count(self):self.assertEqual(sum(c['summary']['status']=='CONDITIONAL' for c in REF),2)
    def test_total_pruned(self):self.assertEqual(sum(c['summary']['pruned'] for c in REF),1393)
    def test_parent_commit(self):self.assertEqual(PARENT,'947a6fe66ddb2b4a89751c7fc35e725d54c89c47')
    def test_guards_are_false(self):self.assertTrue(all(v is False for v in GUARDS.values()))

    def test_unknown_node_not_accessible(self):
        rec=copy.deepcopy(REF[0]['receipt'])
        rec['nodes'][-1]['deps']=['UNDEFINED'];reseal(rec)
        self.assertFalse(verify(rec).accepted)

    def test_reordered_nodes_not_topological(self):
        rec=copy.deepcopy(REF[3]['receipt'])
        rec['nodes'].reverse();reseal(rec)
        self.assertFalse(verify(rec).accepted)

    def test_scope_promotion_fails_even_if_rehashed(self):
        rec=copy.deepcopy(REF[3]['receipt']);rec['scope_guards']['general_cad']=True;reseal(rec)
        self.assertFalse(verify(rec).accepted)

    def test_digest_string_is_not_semantic_proof(self):
        rec=copy.deepcopy(REF[3]['receipt']);rec['nodes'][0]['payload']['nodes'][0]['claim']['open_assumptions']=['X']
        reseal(rec)
        self.assertFalse(verify(rec).accepted)

    def test_absent_dep_in_export(self):
        rec=copy.deepcopy(REF[0]['receipt'])
        rec['export']['nodes']=rec['export']['nodes'][-1:]
        rec['export']['export_sha256']=digest({k:v for k,v in rec['export'].items() if k!='export_sha256'})
        self.assertFalse(verify_export(rec['export']).accepted)

    def test_isolated_m25_leaf_tamper(self):
        rec=copy.deepcopy(REF[0]['receipt']);rec['nodes'][0]['payload']['proof_status']='CONDITIONAL'
        reseal(rec)
        self.assertFalse(verify(rec).accepted)

    def test_false_literal_is_signed_fact_not_failure(self):
        rec=REF[0]['receipt'];self.assertTrue(verify(rec).accepted)
        f=rec['root_claim']['formula']
        # M25's valid formula may contain facts asserting that a quantified
        # predicate is false; this does not mean checker failure.
        def walk(t):
            if t['tag']=='literal':return [t['value']]
            if t['tag']=='and':return sum((walk(x) for x in t['parts']),[])
            return walk(t['antecedent'])+walk(t['consequent'])
        self.assertIn(False,walk(f))

    def test_open_native_is_not_unconditionally_closed(self):
        obj=next(c['receipt'] for c in REF if c['receipt']['proof_status']=='CONDITIONAL')
        self.assertEqual(verify(obj).status,'CONDITIONAL')
        self.assertEqual(len(obj['assumption_ledger']),1)
        self.assertEqual(obj['assumption_ledger'][0]['id'],'SEED::H')

    def test_derived_tautology_from_unverified_literal_is_explicit(self):
        f=REF[0]['receipt']['root_claim']['formula']
        # Select a grounded signed literal from the existing certified proof.
        literal=f['parts'][0] if f['tag']=='and' else f
        b=Builder('M26_FORMULA_ASSUMPTION'); b.native('BASE',REF[0]['receipt']['nodes'][0]['payload'])
        b.assume('H',literal);b.conj('JOINT',['BASE','H']);b.implies('THM','JOINT','H')
        out=b.finish('THM')
        self.assertTrue(verify(out).accepted)
        self.assertEqual(out['proof_status'],'CLOSED')
        self.assertEqual(out['root_claim']['formula']['tag'],'implies')

    def test_m25_scoped_assumption_discharge(self):
        f=next(r for r in REF if r['case'].startswith('M26_SCOPED_') and r['receipt']['proof_status']=='CLOSED')
        self.assertTrue(verify(f['receipt']).accepted)
        self.assertEqual(f['receipt']['assumption_ledger'],[])

    def test_export_self_contained(self):
        src=REF[-1]['receipt']['export']
        raw=json.loads(json.dumps(src))
        self.assertTrue(verify_export(raw).accepted)
        self.assertEqual(len(raw['nodes']),385)

    def test_max_node_cap(self):
        base=REF[0]['receipt']['nodes'][0]['payload']
        b=Builder('M26_TOO_MANY');b.native('N',base)
        p='N'
        for i in range(2048):p=b.alias('L'+str(i),p)
        rec=b.finish(p)
        self.assertFalse(verify(rec).accepted)

    def test_bad_assumption_type(self):
        f=REF[1]['receipt']['root_claim']['formula']
        if f['tag']!='literal':
            f=REF[2]['receipt']['root_claim']['formula']
        b=Builder('M26_INVALID_BOOL');b.native('N',REF[1]['receipt']['nodes'][0]['payload'])
        bad=copy.deepcopy(f);bad['value']=1
        b.assume('H',bad)
        rec=b.finish('H')
        self.assertFalse(verify(rec).accepted)

    def test_conjunction_elimination_keeps_dependencies(self):
        obj=next(r['receipt'] for r in REF if 'CROSS_CONJ_0' in r['case'])
        self.assertEqual(len(obj['export']['nodes']),len(obj['nodes']))
        self.assertTrue(verify(obj).accepted)

    def test_no_global_shortest_claim(self):
        rec=copy.deepcopy(REF[0]['receipt']);rec['export']['minimality']='GLOBAL_SHORTEST'
        reseal(rec)
        self.assertFalse(verify(rec).accepted)

    def test_export_parent_graph_sha_is_not_native_authority(self):
        expo=copy.deepcopy(REF[3]['receipt']['export']);expo['parent_graph_sha256']='f'*64
        expo['export_sha256']=digest({k:v for k,v in expo.items() if k!='export_sha256'})
        self.assertTrue(verify_export(expo).accepted)  # provenance changed, mathematics unchanged
        doc=copy.deepcopy(REF[3]['receipt']);doc['export']=expo
        self.assertFalse(verify(doc).accepted)  # full graph binds the provenance exactly

    def test_scoped_assumption_id_cannot_disappear(self):
        doc=copy.deepcopy(next(r['receipt'] for r in REF if r['receipt']['proof_status']=='CONDITIONAL'))
        doc['assumption_ledger']=[]
        self.assertFalse(verify(doc).accepted)

    def test_orphan_nodes_must_still_be_validated(self):
        doc=copy.deepcopy(REF[-1]['receipt'])
        q=next(n for n in doc['nodes'] if n['id']=='SIDE')
        q['payload']['graph_sha256']='f'*64
        reseal(doc)
        self.assertFalse(verify(doc).accepted)

# Every fixture is verified both as a full graph and as a standalone stripped core.
def fixture_test(i,kind):
    def test(self):
        rec=REF[i]['receipt']
        if kind=='full':
            v=verify(rec);self.assertTrue(v.accepted,v.detail)
        elif kind=='export':
            v=verify_export(rec['export']);self.assertTrue(v.accepted,v.detail)
        elif kind=='compression':
            e=rec['export'];got=len(rec['nodes'])-len(e['nodes'])
            self.assertEqual(got,REF[i]['summary']['pruned'])
            self.assertEqual(rec['root_claim'],e['root_claim'])
            self.assertEqual(rec['assumption_ledger'],e['assumption_ledger'])
        elif kind=='tampered_node':
            bad=copy.deepcopy(rec)
            bad['nodes'][0]['claim']['open_assumptions']=['INTRUDER']
            reseal(bad)
            self.assertFalse(verify(bad).accepted)
        elif kind=='tampered_export':
            bad=copy.deepcopy(rec)
            bad['export']['proof_status']='CONDITIONAL' if rec['proof_status']=='CLOSED' else 'CLOSED'
            reseal(bad)
            self.assertFalse(verify(bad).accepted)
        elif kind=='tampered_status':
            bad=copy.deepcopy(rec)
            bad['proof_status']='CONDITIONAL' if rec['proof_status']=='CLOSED' else 'CLOSED'
            self.assertFalse(verify(bad).accepted)
        elif kind=='minimal_export':
            e=rec['export']; full=audit_nodes(e['nodes'],e['root'],strict_connected=True)
            self.assertEqual(full['count'],len(e['nodes']))
    return test

for i in range(len(REF)):
    for kind in ('full','export','compression','tampered_node','tampered_export','tampered_status','minimal_export'):
        setattr(TestFocused,f'test_fixture_{i:02d}_{kind}',fixture_test(i,kind))

if __name__=='__main__':unittest.main()
