"""M25 fail-closed tests: real original native checkers, typed conditions, rehashed forgeries."""
from __future__ import annotations
import copy,hashlib,json,sys,unittest
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m25.independent_checker import verify,audit,GUARDS
from agpm_m25.producer import status
from agpm_m25.semantics import m15_to_m22,m15_to_m13,typed_equal
from agpm_m24.semantics import canonical

J=json.loads((ROOT/'evidence/M25_REFERENCE_GRAPHS.json').read_text('utf-8'))
ROWS=J['cases']
PASS={r['case']:r['graph'] for r in ROWS if r['status']=='CERTIFIED'}
UNKNOWN={r['case']:r for r in ROWS if r['status']=='UNKNOWN'}
FIX={p.stem:json.loads(p.read_text('utf-8')) for p in (ROOT/'fixtures').glob('*.json')}

def rehash(d):
    tmp=dict(d);tmp.pop('graph_sha256',None)
    d['graph_sha256']=hashlib.sha256(canonical(tmp)).hexdigest()
    return d

class TestM25ScientificEdges(unittest.TestCase):
    def test_expected_aggregate(self):
        self.assertEqual(len(PASS),28)
        self.assertEqual(len(UNKNOWN),3)
        self.assertEqual(sum(g['proof_status']=='CONDITIONAL' for g in PASS.values()),4)
        self.assertEqual(len(GUARDS),12)
    def test_every_unverified_assumption_is_open(self):
        for name,g in PASS.items():
            h=g['nodes'][0]
            self.assertEqual(h['rule'],'ASSUME_M15')
            self.assertEqual(h['claim']['open_assumptions'],['H'])
            if g['proof_status']=='CONDITIONAL':
                self.assertEqual(g['root_claim']['open_assumptions'],['H'])
            else:self.assertEqual(g['root_claim']['open_assumptions'],[])
    def test_all_native_systems_are_present(self):
        rules={n['rule'] for g in PASS.values() for n in g['nodes']}
        self.assertTrue({'M13_NATIVE','M15_NATIVE','M22_NATIVE','M24_NATIVE',
                         'M13_TO_M15','M15_TO_M22','IMPLIES_INTRO','MODUS_PONENS'}.issubset(rules))
    def test_finite_samples_cannot_change_proof_status(self):
        g=copy.deepcopy(next(iter(PASS.values())))
        g['scope_guards']['finite_sampling_is_proof']=True
        self.assertFalse(verify(rehash(g)).accepted)
    def test_no_unbounded_domain_translation(self):
        f=FIX['M25_UNBOUNDED_X']
        self.assertEqual(status(f['source'])['status'],'UNKNOWN')
    def test_open_boundary_never_promoted_to_closed(self):
        f=FIX['M25_OPEN_X']
        self.assertEqual(status(f['source'])['status'],'UNKNOWN')
    def test_cubic_not_pretended_to_fit_quadratic_limit(self):
        f=FIX['M25_DEGREE3']
        self.assertEqual(status(f['source'])['status'],'UNKNOWN')
    def test_native_parent_commit_pinned(self):
        for g in PASS.values():self.assertEqual(g['parent_commit'],'46144a6bcf695b1b91702a38b354898630812162')


def valid_case(name):
    def run(self):
        g=PASS[name]; v=verify(g)
        self.assertTrue(v.accepted,v.detail)
        self.assertEqual(g['proof_status'],v.status)
    return run

def regenerate_case(name):
    def run(self):
        f=FIX[name]
        args={k:f[k] for k in ('style','m24_mode','m24_witness','m13_mode','m13_proof','hypothesis_value')}
        args['graph_id']=name
        ret=status(f['source'],**args)
        self.assertEqual(ret['status'],'CERTIFIED',ret.get('reason'))
        self.assertEqual(canonical(ret['graph']),canonical(PASS[name]))
    return run

def partial_case(name):
    def run(self):
        f=FIX[name];args={k:f[k] for k in ('style','m24_mode','m24_witness','m13_mode','m13_proof','hypothesis_value')}
        args['graph_id']=name
        v=status(f['source'],**args)
        self.assertEqual(v['status'],'UNKNOWN')
        self.assertNotIn('graph',v)
    return run

for name in sorted(PASS):
    setattr(TestM25ScientificEdges,'test_verify_'+name,valid_case(name))
    setattr(TestM25ScientificEdges,'test_reproduce_'+name,regenerate_case(name))
for name in sorted(UNKNOWN):setattr(TestM25ScientificEdges,'test_unknown_'+name,partial_case(name))


def attack(g,index):
    r=copy.deepcopy(g)
    nodes=r['nodes']
    k=index%12
    if k==0:r['root_claim']['formula']['tag']='unsupported'
    elif k==1:nodes[0]['claim']['open_assumptions']=[]
    elif k==2:nodes[1]['params']['target_source']['domain']['y']['upper']='2'
    elif k==3:nodes[1]['claim']['formula']['value']=not nodes[1]['claim']['formula']['value']
    elif k==4:r['proof_status']='CONDITIONAL' if r['proof_status']=='CLOSED' else 'CLOSED'
    elif k==5:nodes[2]['receipt']['result']['truth']=not nodes[2]['receipt']['result']['truth']
    elif k==6:nodes[0]['params']['value']=1
    elif k==7:nodes[1]['rule']='M22_TO_M15'
    elif k==8:nodes[1]['deps']=['N15']
    elif k==9:nodes[1]['params']['m15_source']['quantifier']='FORALL' if nodes[1]['params']['m15_source']['quantifier']=='EXISTS' else 'EXISTS'
    elif k==10:nodes[1]['claim']['formula']['source_sha256']='0'*64
    else:r['scope_guards']['unchecked_assumptions_promoted']=True
    return rehash(r)

def falsification_test(name,k):
    def run(self):
        forged=attack(PASS[name],k)
        outcome=verify(forged)
        self.assertFalse(outcome.accepted,name+' '+str(k)+' '+outcome.detail)
    return run

# 28 × 8 independently reported tampering tests, not merely subTest loops.
for i,name in enumerate(sorted(PASS)):
    for k in range(8):
        j=(k+i)%12
        setattr(TestM25ScientificEdges,f'test_forgery_{i:02d}_{k:02d}',falsification_test(name,j))

class TestM25TargetedProofObligations(unittest.TestCase):
    def test_false_m15_polarity_is_a_signed_fact_not_an_untrue_certificate(self):
        g=PASS['M25_LE_HALF_FORALL'];f=g['nodes'][2]['claim']['formula']
        self.assertIs(f['value'],False)
        self.assertTrue(verify(g).accepted)
    def test_assumed_opposite_not_unconditionally_certified(self):
        g=PASS['M25_LE_ONE_CONDITIONAL'];self.assertEqual(g['proof_status'],'CONDITIONAL')
        self.assertTrue(verify(g).accepted)
    def test_proved_implication_discharges_assumption(self):
        g=PASS['M25_LE_ONE_IMPLIES'];self.assertEqual(g['proof_status'],'CLOSED')
        self.assertEqual(g['root_claim']['formula']['tag'],'implies')
    def test_bad_dependent_edge(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);g['nodes'][-1]['deps']=['H']
        self.assertFalse(verify(rehash(g)).accepted)
    def test_missing_discharge(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);g['nodes'][3]['params']['assumption_id']='NOT_A_HYPOTHESIS'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_reordered_dependencies(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);g['nodes'][4]['deps']=['N15','IMPL']
        self.assertFalse(verify(rehash(g)).accepted)
    def test_forced_closed_conditional(self):
        g=copy.deepcopy(PASS['M25_GE_ZERO_CONDITIONAL']);g['proof_status']='CLOSED'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_assumption_rewritten_in_implication(self):
        g=copy.deepcopy(PASS['M25_LE_ONE_IMPLIES']);g['root_claim']['formula']['antecedent']['value']=False
        self.assertFalse(verify(rehash(g)).accepted)
    def test_orphan_node_rejection(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=copy.deepcopy(g['nodes'][2]);n['id']='SPARE';g['nodes'].append(n)
        self.assertFalse(verify(rehash(g)).accepted)
    def test_m24_native_forged(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M24_NATIVE')
        n['receipt']['root_claim']['value']=False
        self.assertFalse(verify(rehash(g)).accepted)
    def test_m13_fake_witness(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M13_NATIVE')
        n['receipt']['proof']['source_point']=['10']
        self.assertFalse(verify(rehash(g)).accepted)
    def test_m13_false_farkas_multiplier(self):
        g=copy.deepcopy(PASS['M25_LE_NEG_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M13_NATIVE')
        n['receipt']['proof']['nonnegative_multipliers'][0]='0'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_m13_translation_domain_change(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M13_TO_M15')
        n['params']['target_source']['constraints'][0]['bound']='-1'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_float_in_translation(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);g['nodes'][1]['params']['target_source']['atoms'][0]['coeffs'][0][0]=0.1
        self.assertFalse(verify(rehash(g)).accepted)
    def test_integer_pretending_boolean(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);g['nodes'][-1]['claim']['formula']['parts'][0]['value']=1
        self.assertFalse(verify(rehash(g)).accepted)
    def test_swapping_source_quantifier(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);g['nodes'][1]['params']['target_source']['quantifier']='FORALL'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_dummy_dimension_removed(self):
        # M24 is byte-pinned and checks the dummy axis, not only source hashes.
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M24_NATIVE')
        leaf=next(z for z in n['receipt']['nodes'] if z['rule']=='M23_NATIVE')
        leaf['receipt']['source']['base_axes'].pop()
        self.assertFalse(verify(rehash(g)).accepted)
    def test_m13_finite_model_not_accepted(self):
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M13_NATIVE')
        n['receipt']['mode']='FINITE_AUDIT'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_m24_composite_is_not_single_m22_exists(self):
        # Old M24 conjunction is a statement about distinct sources, not one source.
        g=copy.deepcopy(PASS['M25_LE_ONE']);n=next(n for n in g['nodes'] if n['rule']=='M24_NATIVE')
        n['receipt']['root_claim']['kind']='M24_INDEPENDENT_CONJUNCTION'
        self.assertFalse(verify(rehash(g)).accepted)
    def test_canonical_paper_and_graph_use_distinct_roles(self):
        self.assertEqual(PASS['M25_LE_ONE']['graph_sha256'],hashlib.sha256(canonical({k:v for k,v in PASS['M25_LE_ONE'].items() if k!='graph_sha256'})).hexdigest())

if __name__=='__main__':unittest.main()
