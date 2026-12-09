"""Typed graph proofs and rehashed adversarial falsification tests.

All mutation tests rehash the outer graph unless the attack is explicitly on
its SHA seal. This exercises inference rules, not merely a checksum gate.
"""
from __future__ import annotations
import copy,hashlib,json,sys,unittest
from pathlib import Path
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'vendor')]
from agpm_m24 import producer as prod, independent_checker as checker
from agpm_m24.semantics import canonical,embed,check_embedding,typed_equal
from agpm_m20 import source as src22,algebra as a20
from agpm_m23 import poly as p23
EVIDENCE=json.loads((ROOT/'evidence/M24_REFERENCE_GRAPHS.json').read_text('utf-8'))
FIXTURES=[json.loads(p.read_text('utf-8')) for p in sorted((ROOT/'fixtures').glob('M24_*.json'))]
assert len(EVIDENCE['cases'])==len(FIXTURES)==20


def seal(g):
    z=dict(g);z.pop('graph_sha256',None)
    g['graph_sha256']=hashlib.sha256(canonical(z)).hexdigest()
    return g


def corrupt(base,fn,reseal=True):
    g=copy.deepcopy(base);fn(g)
    return seal(g) if reseal else g


class TestProofSemantics(unittest.TestCase):
    def test_dag_is_nontrivial(self):
        g=EVIDENCE['cases'][0]['graph']
        self.assertEqual(len(g['nodes']),5)
        self.assertEqual([x['rule'] for x in g['nodes']],
         ['M22_NATIVE','M23_NATIVE','M23_TO_M22_EXISTS','M22_TO_M23_NONEMPTY','EXISTENTIAL_CONCORDANCE'])

    def test_parent_commit_exact(self):
        self.assertEqual(checker.PARENT,'8154257dc567b3ca9f8195c2afa4c8a699ec0416')

    def test_composite_conjunction(self):
        r=EVIDENCE['composite'];v=checker.verify(r)
        self.assertTrue(v.accepted,v.detail)
        self.assertEqual(r['root_claim']['kind'],'M24_INDEPENDENT_CONJUNCTION')

    def test_no_hidden_unification_of_older_modules(self):
        self.assertFalse(checker.GUARDS['m13_m21_unified'])
        self.assertFalse(checker.GUARDS['complete_multivariate_qe'])

    def test_unsupported_unbounded_x(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['domain']['x']['upper']=None
        c['m22_source']['domain']['x']['upper_closed']=False
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_open_x(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['domain']['x']['lower_closed']=False
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_closed_upper_y(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['domain']['y']['upper_closed']=True
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_open_lower_y(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['domain']['y']['lower_closed']=False
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_unbounded_y(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['domain']['y']['lower']=None
        c['m22_source']['domain']['y']['lower_closed']=False
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_m22_forall(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['quantifier']='FORALL'
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_disequality(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['atoms'][0]['relation']='!='
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_equality(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['atoms'][0]['relation']='='
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_quadratic_y(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['atoms'][0]['coeffs'].append(['1'])
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_unsupported_disjunction(self):
        c=copy.deepcopy(FIXTURES[0]);c['m22_source']['formula']={'any':c['m22_source']['formula']['all']}
        self.assertEqual(prod.status(c['m22_source'],c['mode'])['status'],'UNKNOWN')

    def test_project_is_not_global_theorem(self):
        c=FIXTURES[0]
        self.assertEqual(prod.status(c['m22_source'],'PROJECT')['status'],'UNKNOWN')

    def test_no_boolean_int_equivalence(self):
        g=corrupt(EVIDENCE['cases'][0]['graph'],lambda z:z['nodes'][2]['claim'].__setitem__('value',1))
        self.assertFalse(checker.verify(g).accepted)

    def test_m23_base_dummy_dependency_rejected(self):
        g=EVIDENCE['cases'][0]['graph'];r=copy.deepcopy(g['nodes'][1]['receipt'])
        r['source']['z_atoms'][0]['b']=[[0,1,'1']]
        self.assertRaises(ValueError,check_embedding,g['nodes'][0]['receipt']['source'],r['source'])

    def test_nonempty_dummy_axis_has_exact_endpoints(self):
        g=EVIDENCE['cases'][0]['graph'];z=copy.deepcopy(g['nodes'][1]['receipt']['source'])
        z['base_axes'][1]=['0','2']
        self.assertRaises(ValueError,check_embedding,g['nodes'][0]['receipt']['source'],z)

    def test_wrong_embedding_grid(self):
        g=EVIDENCE['cases'][0]['graph'];z=copy.deepcopy(g['nodes'][1]['receipt']['source'])
        z['grid_axes'][0][0]='-1/2'
        self.assertRaises(ValueError,check_embedding,g['nodes'][0]['receipt']['source'],z)

    def test_fraction_type_mismatch(self):
        self.assertFalse(typed_equal(0,False))

    def test_conjunction_is_semantically_nonidentity(self):
        r=EVIDENCE['composite'];self.assertTrue(r['root_claim']['all_verified'])
        self.assertIs(r['root_claim']['all_exist'],False)  # One verified source is unsatisfiable


# Parameterized tests are generated with stable names and distinct actual
# signed receipts, not a single test that repeats inert input.
for i,entry in enumerate(EVIDENCE['cases']):
    g=entry['graph'];fx=FIXTURES[i]
    assert fx['name']==entry['case']

    def add(name,fn):
        setattr(TestProofSemantics,f'test_{name}_{i:02}',fn)

    def replay(self,g=g):
        v=checker.verify(g);self.assertTrue(v.accepted,v.detail)
    add('native_two_domain_verification',replay)

    def proof_rehash(self,g=g):
        z=copy.deepcopy(g);self.assertEqual(seal(z)['graph_sha256'],g['graph_sha256'])
    add('canonical_graph_seal',proof_rehash)

    def exact_translation(self,g=g):
        src=g['nodes'][0]['receipt']['source'];dest=g['nodes'][1]['receipt']['source']
        self.assertTrue(check_embedding(src,dest));self.assertTrue(typed_equal(embed(src,dest['grid_axes'][0]),dest))
    add('source_semantic_translation',exact_translation)

    def wrong_deps(self,g=g):
        z=corrupt(g,lambda q:q['nodes'][2].__setitem__('deps',['L23','L22']))
        self.assertFalse(checker.verify(z).accepted)
    add('forged_cross_domain_edge',wrong_deps)

    def forged_root(self,g=g):
        z=corrupt(g,lambda q:q['root_claim'].__setitem__('value',not q['root_claim']['value']))
        self.assertFalse(checker.verify(z).accepted)
    add('forged_root_truth',forged_root)

    def forged_pullback(self,g=g):
        z=corrupt(g,lambda q:q['nodes'][2]['claim'].__setitem__('value',not q['nodes'][2]['claim']['value']))
        self.assertFalse(checker.verify(z).accepted)
    add('forged_pullback_even_after_rehash',forged_pullback)

    def forged_pushforward(self,g=g):
        z=corrupt(g,lambda q:q['nodes'][3]['claim'].__setitem__('value',not q['nodes'][3]['claim']['value']))
        self.assertFalse(checker.verify(z).accepted)
    add('forged_pushforward_even_after_rehash',forged_pushforward)

    def wrong_rule(self,g=g):
        z=corrupt(g,lambda q:q['nodes'][2].__setitem__('rule','HASH_ONLY_APPROVED'))
        self.assertFalse(checker.verify(z).accepted)
    add('unregistered_rule_denied',wrong_rule)

    def scope_promotion(self,g=g):
        z=corrupt(g,lambda q:q['scope_guards'].__setitem__('general_cad',True))
        self.assertFalse(checker.verify(z).accepted)
    add('scope_promotion_denied',scope_promotion)

    def moved_root(self,g=g):
        z=corrupt(g,lambda q:q.__setitem__('root','PUSH'))
        self.assertFalse(checker.verify(z).accepted)
    add('nonclosed_root_denied',moved_root)

    def ghost_node(self,g=g):
        def edit(q):
            node=copy.deepcopy(q['nodes'][0]);node['id']='GHOST'
            q['nodes'].append(node)
        self.assertFalse(checker.verify(corrupt(g,edit)).accepted)
    add('orphan_node_denied',ghost_node)

    def altered_native_formula(self,g=g):
        def edit(q):
            q['nodes'][0]['receipt']['source']['atoms'][0]['relation']='>'
        self.assertFalse(checker.verify(corrupt(g,edit)).accepted)
    add('altered_native_source_denied',altered_native_formula)

    def corrupted_seal(self,g=g):
        z=copy.deepcopy(g);z['graph_sha256']='0'*64
        self.assertFalse(checker.verify(z).accepted)
    add('corrupt_sha_denied',corrupted_seal)

    def duplicate_node(self,g=g):
        z=corrupt(g,lambda q:q['nodes'][3].__setitem__('id','PULL'))
        self.assertFalse(checker.verify(z).accepted)
    add('duplicate_node_denied',duplicate_node)

    def direct_pair_pointwise_check(self,g=g):
        # Finite testing is ONLY a falsification aid, never a correctness proof.
        s=g['nodes'][0]['receipt']['source'];t=g['nodes'][1]['receipt']['source']
        ps,dx,dy=src22.parse(s)
        a,n,grids,(zl,zu),bs,zs=p23.parse(t)
        l,u=dx[0],dx[1];c,d=dy[0],dy[1]
        for x in [l,(l+u)/2,u]:
            for y in [c,(2*c+d)/3,(c+d)/2,(c+2*d)/3]:
                truth22=src22.signs_truth(s,[a20.sg(a20.at(a20.evaluate_y(v,y),x)) for v in ps])
                truth23=all(p23.relation(p23.evalpoly(A,(x,Q(1,2)))*y+p23.evalpoly(B,(x,Q(1,2))),op) for A,B,op in zs)
                self.assertEqual(truth22,truth23)
    add('sampled_pointwise_crosscheck_not_proof',direct_pair_pointwise_check)

if __name__=='__main__':unittest.main()
