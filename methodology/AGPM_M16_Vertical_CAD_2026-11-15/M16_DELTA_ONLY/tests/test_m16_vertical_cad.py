import copy,sys,unittest,json,random
from pathlib import Path
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'M16_DELTA_ONLY/src'))
from agpm_m16 import producer as p,independent_checker as c

INDEX=json.loads((ROOT/'M16_DELTA_ONLY/evidence/M16_CASE_INDEX.json').read_text('utf-8'))['records']
RECORDS=json.loads((ROOT/'M16_DELTA_ONLY/evidence/M16_REFERENCE_RECEIPTS.json').read_text('utf-8'))['records']
RECORD={z['source_id']:z['receipt'] for z in RECORDS}

def dom(lo=None,hi=None,lc=False,uc=False):return {'lower':lo,'upper':hi,'lower_closed':lc,'upper_closed':uc}
def mk(name,atoms,quantifier='EXISTS',formula=None,x=None,y=None):
    return {'schema':p.SCHEMA,'source_id':name,'variables':['x','y'],
            'domain':{'x':x or dom(),'y':y or dom()},'atoms':atoms,
            'formula':formula or {'atom':0},'quantifier':quantifier}
def a(s,t,r):return {'a':s,'b':t,'relation':r}

class Cases(unittest.TestCase):
    def test_count(self):
        self.assertEqual(len(INDEX),44)
        self.assertEqual(len(RECORDS),42)
    def test_references(self):
        for item in INDEX:
            with self.subTest(item=item['source_id']):
                source=json.loads((ROOT/'M16_DELTA_ONLY/fixtures'/(item['source_id'].lower()+'.json')).read_text('utf-8'))
                if item['expected']=='UNKNOWN':
                    with self.assertRaises(p.Unknown):p.produce(source)
                else:
                    fresh=p.produce(source)
                    self.assertEqual(fresh,RECORD[item['source_id']])
                    self.assertTrue(c.verify(fresh).accepted)
                    self.assertEqual(str(fresh['result']['truth']),item['expected'])
                    self.assertEqual(len(fresh['proof']['x_cells']),item['x_cells'])
    def test_producer_checker_different_functions(self):
        self.assertNotIn('from . import producer',Path(c.__file__).read_text())
        self.assertNotIn('from agpm_m16 import producer',Path(c.__file__).read_text())
    def test_accepted_no_unqualified_claims(self):
        for v in RECORD.values():
            self.assertTrue(all(type(x) is bool and not x for x in v['scope_guards'].values()))
    def test_irrational_projection_fails_closed(self):
        for name in ('NONRATIONAL_X_ZERO','IRRATIONAL_PAIR_CROSS'):
            x=json.loads((ROOT/'M16_DELTA_ONLY/fixtures'/(name.lower()+'.json')).read_text())
            with self.assertRaisesRegex(p.Unknown,'NONRATIONAL_CRITICAL_X_ROOT'):p.produce(x)
    def test_root_count_exhaustion_correct(self):
        for n in ['RATIONAL_CURVE_CROSS','QUADRATIC_LINEAR_INTERSECTION','CLOSED_X_INCLUDES_ZERO','NULLIFIED_X_SECTION']:
            receipt=RECORD[n];self.assertTrue(c.verify(receipt).accepted)
            P=c.from_dense_unbounded(receipt['proof']['global_squarefree'])
            self.assertEqual(len(receipt['proof']['x_critical_roots']),
                 c.sturm_at(c.chain(P),-c.bound(P))-c.sturm_at(c.chain(P),c.bound(P)))

class Attack(unittest.TestCase):
    def no(self,receipt):
        self.assertFalse(c.verify(receipt).accepted)
    def mutilate(self,name,change):
        x=copy.deepcopy(RECORD[name]);change(x);self.no(x)
    def test_attack_source_sha(self):self.mutilate('PARABOLA_EXISTS',lambda v:v.update(source_sha256='0'*64))
    def test_attack_guards(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['scope_guards'].update(full_two_variable_cad=True))
    def test_attack_bool_as_integer(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['scope_guards'].update(rh_proved=0))
    def test_attack_extra_field(self):self.mutilate('PARABOLA_EXISTS',lambda v:v.update(lean_proof=True))
    def test_attack_wrong_method(self):self.mutilate('PARABOLA_EXISTS',lambda v:v.update(method='FAKE_CAD'))
    def test_attack_squarefree(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof'].update(global_squarefree=['1']))
    def test_attack_drop_projection(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['projection_factors'].clear())
    def test_attack_root_omit(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_critical_roots'].pop())
    def test_attack_spurious_root(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_critical_roots'].append('11'))
    def test_attack_duplicate_root(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_critical_roots'].append(v['proof']['x_critical_roots'][-1]))
    def test_attack_ordered_root(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_critical_roots'].reverse())
    def test_attack_root_bound(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof'].update(root_bound='999'))
    def test_attack_x_sample(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_cells'][0].update(x_sample='1'))
    def test_attack_x_type(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_cells'][0].update(kind='section_x'))
    def test_attack_missing_x_cell(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_cells'].pop())
    def test_attack_y_root(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['y_roots'][0].update(y_at_sample='0'))
    def test_attack_y_vanish_ids(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['y_roots'][0].update(vanishing_equation_ids=[99]))
    def test_attack_missing_y_cell(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['cells'].pop())
    def test_attack_fake_sign(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['cells'][0].update(atom_signs=[0]))
    def test_attack_bool_truth(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['cells'][0].update(formula_truth=True))
    def test_attack_false_zero_type(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['cells'][0].update(in_domain=0))
    def test_attack_sign_false_for_zero(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['cells'][1].update(atom_signs=[False]))
    def test_attack_root_id_boolean(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['proof']['x_cells'][0]['y_roots'][0].update(vanishing_equation_ids=[False]))
    def test_attack_decisive_boolean(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['result'].update(decisive_cell=[False,1]))
    def test_attack_in_domain(self):self.mutilate('CLOSED_X_INCLUDES_ZERO',lambda v:v['proof']['x_cells'][0]['cells'][0].update(in_domain=True))
    def test_attack_claim(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['result'].update(truth=False))
    def test_attack_bool_result(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['result'].update(truth=1))
    def test_attack_witness(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['result'].update(decisive_cell=[10,5]))
    def test_attack_endpoint(self):self.mutilate('OPEN_X_EXCLUDES_ZERO',lambda v:v['source']['domain']['x'].update(lower_closed=True))
    def test_attack_domain_closed_int(self):self.mutilate('OPEN_X_EXCLUDES_ZERO',lambda v:v['source']['domain']['x'].update(lower_closed=1))
    def test_attack_atom_poly(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['source']['atoms'][0].update(b=['0','0','1']))
    def test_attack_atom_bool(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['source']['atoms'][0].update(a=[True]))
    def test_attack_add_fake_source(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['source'].update(new_authority=True))
    def test_attack_irrational_faked(self):
        fake=copy.deepcopy(RECORD['PARABOLA_EXISTS'])
        fake['source']=json.loads((ROOT/'M16_DELTA_ONLY/fixtures/nonrational_x_zero.json').read_text())
        fake['source_sha256']=__import__('hashlib').sha256(p.canon(fake['source'])).hexdigest()
        self.no(fake)
    def test_attack_y_boundary_false(self):self.mutilate('OPEN_Y_EXCLUDES_ZERO',lambda v:v['proof']['x_cells'][0]['cells'][1].update(in_domain=True))
    def test_attack_split_midpoint(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['proof']['x_cells'][2]['cells'][0].update(y_sample='0'))
    def test_attack_noncanonical_source_fraction(self):self.mutilate('OPEN_X_EXCLUDES_ZERO',lambda v:v['source']['domain']['x'].update(lower='0/1'))
    def test_attack_formula_switch(self):self.mutilate('RATIONAL_CURVE_CROSS',lambda v:v['source'].update(formula={'atom':0}))
    def test_attack_result_quantifier(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['result'].update(quantifier='FORALL'))
    def test_attack_result_string_boolean(self):self.mutilate('PARABOLA_EXISTS',lambda v:v['result'].update(truth='true'))
    def test_attack_whole_x_column(self):self.mutilate('XY_ZERO_AXES',lambda v:v['proof']['x_cells'][1]['cells'].clear())

class InputType(unittest.TestCase):
    def fail(self,change):
        src=copy.deepcopy(RECORD['PARABOLA_EXISTS']['source']);change(src)
        with self.assertRaises((ValueError,TypeError,p.Unknown)):p.produce(src)
    def test_extra_domain(self):self.fail(lambda v:v['domain'].update(z=dom()))
    def test_reverse_bounds(self):self.fail(lambda v:v['domain']['x'].update(lower='3',upper='2'))
    def test_nan(self):self.fail(lambda v:v['atoms'][0].update(a=['NaN']))
    def test_float(self):self.fail(lambda v:v['atoms'][0].update(a=[0.1]))
    def test_redundant_zero(self):self.fail(lambda v:v['atoms'][0].update(b=['1','0']))
    def test_evil_flag(self):self.fail(lambda v:v['domain']['x'].update(lower_closed=1))
    def test_invalid_formula(self):self.fail(lambda v:v.update(formula={'maybe':0}))
    def test_bad_atom_index(self):self.fail(lambda v:v.update(formula={'atom':22}))
    def test_bool_atom_index(self):self.fail(lambda v:v.update(formula={'atom':False}))
    def test_unsupported_quadratic_y(self):self.fail(lambda v:v['atoms'][0].update(c=['1']))
    def test_general_qe_unavailable(self):self.fail(lambda v:v.update(quantifier='EXISTS_FORALL'))
    def test_dimension_three(self):self.fail(lambda v:v.update(variables=['x','y','z']))
    def test_no_closed_infinity(self):self.fail(lambda v:v['domain']['x'].update(lower_closed=True))
    def test_unsafe_fraction_size(self):self.fail(lambda v:v['atoms'][0].update(a=[str(2**100)]))
    def test_reject_empty_atoms(self):self.fail(lambda v:v.update(atoms=[]))

class Samples(unittest.TestCase):
    """Finite sampling is only used as an adversarial falsification oracle.

    These tests NEVER replace Sturm root exhaustion with finite sampling.
    """
    def test_rational_grid_no_false_proofs(self):
        points=[Q(k,2) for k in range(-6,7)]
        for item in INDEX:
            if item['expected']=='UNKNOWN':continue
            v=RECORD[item['source_id']]; source=v['source']; eq,dx,dy=p.parse(source)
            witnesses=[];counterexamples=[]
            for x in points:
                for y in points:
                    if not (p.on_domain(x,dx) and p.on_domain(y,dy)):continue
                    ss=[p.sign(p.polyval(aa,x)*y+p.polyval(bb,x)) for aa,bb in eq]
                    t=p.bool_formula(source['formula'],ss,source['atoms'])
                    if t:witnesses.append((x,y))
                    else:counterexamples.append((x,y))
            if source['quantifier']=='EXISTS' and v['result']['truth'] is False:
                self.assertEqual(witnesses,[],item['source_id'])
            if source['quantifier']=='FORALL' and v['result']['truth'] is True:
                self.assertEqual(counterexamples,[],item['source_id'])
    def test_random_small_full_model(self):
        rng=random.Random(3162026)
        for k in range(80):
            az=[str(rng.randrange(-2,3))]
            if az==['0']:
                # x-only quadratic: choose rational roots or no real roots
                bb=rng.choice([['1','0','1'],['0','1'],['-1','0','1'],['0','0','1']])
            else:
                bb=[str(rng.randrange(-2,3)),str(rng.randrange(-2,3))]
                if bb[-1]=='0':bb.pop()
            src=mk('RANDOM_'+str(k),[a(az,bb,rng.choice(['=','!=','>=','<']))],
                   quantifier=rng.choice(['EXISTS','FORALL']))
            try:rec=p.produce(src)
            except p.Unknown:continue
            self.assertTrue(c.verify(rec).accepted,(k,rec['result']))


class M15CrossDomain(unittest.TestCase):
    def setUp(self):
        self.bridge=json.loads((ROOT/'M16_DELTA_ONLY/evidence/M16_M15_BRIDGE_RECEIPTS.json').read_text('utf-8'))
    def test_nine_reductions_have_same_source(self):
        from agpm_m16 import m15_adapter
        self.assertEqual(len(self.bridge['records']),9)
        for item in self.bridge['records']:
            self.assertEqual(m15_adapter.translate(item['m16_receipt']['source']),item['m15_receipt']['source'])
            self.assertEqual(item['m16_receipt']['result']['truth'],item['m15_receipt']['result']['truth'])
    def test_bad_y_dependent_translation_rejected(self):
        from agpm_m16 import m15_adapter
        with self.assertRaises(ValueError):m15_adapter.translate(RECORD['PARABOLA_EXISTS']['source'])
    def test_m15_independent_checker_when_available(self):
        try:
            from agpm_m15 import independent_checker as old
        except ImportError:
            self.skipTest('Original M15 code requires an ancestor-pinned repo worktree')
        from agpm_m16 import m15_bridge_checker as b
        self.assertEqual(b.check(self.bridge,old),9)
    def test_independent_bridge_refuses_wrong_source(self):
        from agpm_m16 import m15_bridge_checker as b
        class Faux:
            @staticmethod
            def verify(obj):
                return type('Answer',(),{'accepted':True})()
        v=copy.deepcopy(self.bridge)
        v['records'][0]['m15_receipt']['source']['atoms'][0]['coeffs']=['0']
        with self.assertRaisesRegex(ValueError,'TRANSLATION_CHANGED'):b.check(v,Faux)
    def test_independent_bridge_refuses_wrong_truth(self):
        from agpm_m16 import m15_bridge_checker as b
        class Faux:
            @staticmethod
            def verify(obj):
                return type('Answer',(),{'accepted':True})()
        v=copy.deepcopy(self.bridge)
        v['records'][0]['m15_receipt']['result']['truth']=True
        with self.assertRaisesRegex(ValueError,'DISAGREE'):b.check(v,Faux)

if __name__=='__main__':unittest.main()
