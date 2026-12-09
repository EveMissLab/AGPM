"""M23 source truth, exact range, gluing, tamper and negative controls."""
from __future__ import annotations
import unittest,copy,random,json
from pathlib import Path
from fractions import Fraction as F
from agpm_m23 import poly as p
from agpm_m23 import producer as g
from agpm_m23 import independent_checker as c

ROOT=Path(__file__).resolve().parents[1]
CASES={j['source']['source_id']:j for f in sorted((ROOT/'fixtures').glob('*.json'),key=lambda t:t.name)
       for j in [json.loads(f.read_text('utf-8'))]}
ACCEPTED={name:obj for name,obj in CASES.items() if g.status(obj['source'],obj['mode'],obj['witness'])['status']=='CERTIFIED'}
UNKNOWN={name:obj for name,obj in CASES.items() if name not in ACCEPTED}


def witness_source(s,pt):
    n,_,_,(l,u),bs,zs=p.parse(s)
    z=pt[-1];x=pt[:n]
    return l<=z<u and all(p.relation(p.evalpoly(poly,x),op) for poly,op in bs) and all(
        p.relation(p.evalpoly(a,x)*z+p.evalpoly(b,x),op) for a,b,op in zs)


def independent_pointwise(s,base):
    n,_,_,(zl,zu),bs,zs=p.parse(s)
    if not all(p.relation(p.evalpoly(f,base),op) for f,op in bs):return False
    lows=[(zl,False)];ups=[(zu,True)]
    for a,b,rel in zs:
        aa=p.evalpoly(a,base);bb=p.evalpoly(b,base)
        if aa==0:
            if not p.relation(bb,rel):return False
        elif aa>0:ups.append((-bb/aa,rel=='lt'))
        else:lows.append((-bb/aa,rel=='lt'))
    for lo,ls in lows:
        for up,us in ups:
            if lo>up or (lo==up and (ls or us)):return False
    return True


def evaluate_dnf(branches,n,base):
    for branch in branches:
        if all((lambda v,rel: {'<':v<0,'<=':v<=0,'>':v>0,'>=':v>=0,'==':v==0}[rel])
               (p.evalpoly(p.parsepoly(test['poly'],n,False),base),test['rel'])
               for test in branch['tests']):return True
    return False


class CoreTests(unittest.TestCase):
    def test_inventory(self):
        self.assertEqual(len(CASES),34)
        self.assertEqual(len(ACCEPTED),30)
        self.assertEqual(len(UNKNOWN),4)

    def test_bernstein_constants(self):
        self.assertEqual(p.bernstein(p.const(2,F(3,2)),((F(0),F(1)),(F(-2),F(2)))),(F(3,2),F(3,2)))

    def test_bernstein_linear_exact(self):
        poly={(1,0):F(1),(0,1):F(-2)}
        self.assertEqual(p.bernstein(poly,((F(0),F(1)),(F(2),F(3)))),(F(-6),F(-3)))

    def test_bernstein_quadratic_enclosure(self):
        poly={(2,0):F(1),(0,2):F(1)}
        tile=((F(-1),F(1)),(F(-1),F(1)))
        lower,upper=p.bernstein(poly,tile)
        self.assertLessEqual(lower,F(0));self.assertGreaterEqual(upper,F(2))
        for u in [F(-1),F(-1,2),F(0),F(1,2),F(1)]:
            for v in [F(-1),F(0),F(1)]:
                self.assertLessEqual(lower,p.evalpoly(poly,(u,v)))
                self.assertLessEqual(p.evalpoly(poly,(u,v)),upper)

    def test_bernstein_random_3d(self):
        rnd=random.Random(20261116)
        box=tuple((F(-1),F(2)) for _ in range(3))
        for _ in range(60):
            poly={}
            for e in ((0,0,0),(1,0,0),(0,1,0),(0,0,1),(2,0,0),(0,1,1),(1,1,0)):
                v=rnd.randint(-3,3)
                if v:poly[e]=F(v)
            lo,hi=p.bernstein(poly,box)
            for _ in range(6):
                x=[F(rnd.randrange(-4,9),4) for _ in range(3)]
                y=p.evalpoly(poly,x)
                self.assertLessEqual(lo,y);self.assertLessEqual(y,hi)

    def test_strict_upper_endpoint(self):
        o=copy.deepcopy(CASES['INCLUDE_TANGENT_CLOSED']['source'])
        # z in [0,1), z >=1 and z<=1 is impossible; z=1 is NOT present.
        o['z_interval']=['0','1']
        self.assertFalse(independent_pointwise(o,[F(0),F(0)]))
        self.assertFalse(evaluate_dnf(g.projected(o),2,[F(0),F(0)]))

    def test_rational_grid_direct_falsification(self):
        rnd=random.Random(719)
        for name,obj in CASES.items():
            source=obj['source'];n,axes,_,_,_,_=p.parse(source)
            dnf=g.projected(source)
            for _ in range(45):
                x=tuple(left+(right-left)*F(rnd.randint(0,16),16) for left,right in axes)
                self.assertEqual(independent_pointwise(source,x),evaluate_dnf(dnf,n,x),name)

    def test_input_boolean_rejected(self):
        src=copy.deepcopy(CASES['PROJECT_SIGN_SPLIT_2D']['source'])
        src['grid_axes'][0][1]=True
        self.assertEqual(g.status(src,'PROJECT')['status'],'REJECTED_SOURCE')

    def test_float_rejected(self):
        src=copy.deepcopy(CASES['PROJECT_SIGN_SPLIT_2D']['source'])
        src['z_atoms'][0]['b']=[[0,0,0.5]]
        self.assertEqual(g.status(src,'PROJECT')['status'],'REJECTED_SOURCE')

    def test_duplicate_polynomial_term_rejected(self):
        src=copy.deepcopy(CASES['PROJECT_SIGN_SPLIT_2D']['source'])
        src['z_atoms'][0]['a'].append(src['z_atoms'][0]['a'][0])
        self.assertEqual(g.status(src,'PROJECT')['status'],'REJECTED_SOURCE')

    def test_oversized_dimension_rejected(self):
        src=copy.deepcopy(CASES['PROJECT_SIGN_SPLIT_2D']['source'])
        src['base_axes'] += [['0','1'],['0','1']]
        self.assertEqual(g.status(src,'PROJECT')['status'],'REJECTED_SOURCE')

    def test_grid_gap_rejected(self):
        src=copy.deepcopy(CASES['PROJECT_SIGN_SPLIT_2D']['source'])
        src['grid_axes'][0][0]='-2'
        self.assertEqual(g.status(src,'PROJECT')['status'],'REJECTED_SOURCE')

    def test_invalid_polynomial_order_rejected(self):
        src=copy.deepcopy(CASES['INCLUDE_QUADRATIC_2D']['source'])
        src['z_atoms'][0]['b']=list(reversed(src['z_atoms'][0]['b']))
        self.assertEqual(g.status(src,'PROJECT')['status'],'REJECTED_SOURCE')

    def test_unknown_not_false_proof(self):
        for s in UNKNOWN.values():
            self.assertEqual(g.status(s['source'],s['mode'],s['witness'])['status'],'UNKNOWN')

    def test_false_positive_constant_zero_branch(self):
        z=CASES['DISJOINT_BASE_2D']
        rr=g.make(z['source'],z['mode'])
        self.assertTrue(c.verify(rr).accepted)
        for obj in rr['proof']['patches']:
            self.assertEqual(len(obj['refutations']),3)

    def test_wrong_boolean_type(self):
        rec=g.make(CASES['INCLUDE_CONSTANT_2D']['source'],'GLOBAL_INCLUDED')
        rec['result']['truth']=1
        self.assertFalse(c.verify(rec).accepted)

    def test_exact_value_false_claim(self):
        rec=g.make(CASES['DISJOINT_INCONSISTENT_2D']['source'],'GLOBAL_DISJOINT')
        rec['result']['truth']=True
        self.assertFalse(c.verify(rec).accepted)

    def test_uniform_z_halfopen_rejected(self):
        obj=CASES['UNIFORM_BOUNDARY_INCLUSIVE']
        rr=g.make(obj['source'],obj['mode'],obj['witness'])
        rr['proof']['uniform_z']='3'
        self.assertFalse(c.verify(rr).accepted)

    def test_witness_not_proof_of_universal(self):
        obj=CASES['POINT_NONLINEAR_2D']
        rr=g.make(obj['source'],obj['mode'],obj['witness'])
        self.assertEqual(rr['result']['kind'],'SOURCE_EXISTENCE_WITNESS')
        rr['result']['kind']='GLOBAL_INCLUDED'
        self.assertFalse(c.verify(rr).accepted)

    def test_source_witness_exact_semantics(self):
        obj=CASES['POINT_NONLINEAR_3D']
        rr=g.make(obj['source'],obj['mode'],obj['witness'])
        witness=[p.q(x) for x in rr['proof']['source_point']]
        self.assertTrue(witness_source(obj['source'],witness))

    def test_source_atom_must_be_valid(self):
        o=copy.deepcopy(CASES['PROJECT_SIGN_SPLIT_2D']['source'])
        o['z_atoms'][0]['op']='!='
        self.assertEqual(g.status(o,'PROJECT')['status'],'REJECTED_SOURCE')


def _install_fixture_tests():
    def fn(obj,name):
        def test(self):
            response=g.status(obj['source'],obj['mode'],obj['witness'])
            self.assertEqual(response['status'],'CERTIFIED',name)
            rec=response['receipt']
            self.assertTrue(c.verify(rec).accepted,(name,c.verify(rec).detail))
            self.assertEqual(rec['source_sha256'],p.sha(obj['source']))
        return test
    def tamper(obj,name,which):
        def test(self):
            rec=g.make(obj['source'],obj['mode'],obj['witness'])
            if which=='fingerprint':rec['source_sha256']='f'*64
            elif which=='dnf':rec['proof']['branches'].pop()
            elif which=='guard':rec['scope_guards']['general_cad']=True
            elif which=='mode':rec['mode']='GLOBAL_INCLUDED' if rec['mode']!='GLOBAL_INCLUDED' else 'GLOBAL_DISJOINT'
            elif which=='truth':rec['result']['truth']=3
            elif which=='extra':rec['proof']['injected']=True
            elif which=='patch':
                if rec['proof']['patches']:
                    rec['proof']['patches'][0]['tile'][0][1]='999'
                elif rec['proof']['source_point']:
                    rec['proof']['source_point'][-1]='999'
                else:rec['proof']['uniform_z']='999'
            self.assertFalse(c.verify(rec).accepted,(name,which))
        return test
    for name,obj in ACCEPTED.items():
        setattr(FixtureTests,'test_fixture_'+name,fn(obj,name))
        for which in ('fingerprint','dnf','guard','mode','truth','extra','patch'):
            setattr(FixtureTests,'test_tamper_'+name+'_'+which,tamper(obj,name,which))


class FixtureTests(unittest.TestCase):pass
_install_fixture_tests()

if __name__=='__main__':unittest.main()
