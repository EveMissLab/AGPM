from __future__ import annotations
import unittest,copy,json
from pathlib import Path
from agpm_m20.producer import status,produce
from agpm_m20.independent_checker import verify
ROOT=Path(__file__).resolve().parents[1]
CASES=sorted((ROOT/'fixtures').glob('*.json'),key=lambda p:p.name)

class BasicTypes(unittest.TestCase):
    def test_float_invalid(self):
        src=json.loads((ROOT/'fixtures/CUBIC_Y3_EQ_2.json').read_text('utf-8'))
        src['atoms'][0]['coeffs'][0][0]=-2.0
        self.assertEqual(status(src)['status'],'REJECTED_SOURCE')
    def test_invalid_degree(self):
        src=json.loads((ROOT/'fixtures/CUBIC_Y3_EQ_2.json').read_text('utf-8'))
        src['atoms'][0]['coeffs'] += [['0'],['1']]
        self.assertEqual(status(src)['status'],'REJECTED_SOURCE')
    def test_invalid_formula(self):
        src=json.loads((ROOT/'fixtures/CUBIC_Y3_EQ_2.json').read_text('utf-8'))
        src['formula']={'atom':False}
        self.assertEqual(status(src)['status'],'REJECTED_SOURCE')
    def test_boolean_interval(self):
        src=json.loads((ROOT/'fixtures/CUBIC_Y3_EQ_2.json').read_text('utf-8'))
        src['domain']['y']['lower_closed']=1
        self.assertEqual(status(src)['status'],'REJECTED_SOURCE')
    def test_invalid_quantifier(self):
        src=json.loads((ROOT/'fixtures/CUBIC_Y3_EQ_2.json').read_text('utf-8'))
        src['quantifier']='AE'
        self.assertEqual(status(src)['status'],'REJECTED_SOURCE')
    def test_producer_import_separation(self):
        from agpm_m20 import independent_checker
        self.assertNotIn('from . import producer',Path(independent_checker.__file__).read_text())

class Adversarial(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        f=ROOT/'fixtures/QUARTIC_AND_CUBIC_RATIONAL_CROSS.json'
        cls.base=produce(json.loads(f.read_text('utf-8')))
        assert verify(cls.base).accepted
    def test_source_changed(self):
        r=copy.deepcopy(self.base);r['source']['source_id']+='X';self.assertFalse(verify(r).accepted)
    def test_bad_projection(self):
        r=copy.deepcopy(self.base);r['proof']['projection_factors'].pop();self.assertFalse(verify(r).accepted)
    def test_bad_subresultant(self):
        r=copy.deepcopy(self.base);r['proof']['subresultant_ledger'][0]['coefficients'][0][0][0]='7';self.assertFalse(verify(r).accepted)
    def test_bad_basis(self):
        r=copy.deepcopy(self.base);r['proof']['critical_x_roots'].pop();self.assertFalse(verify(r).accepted)
    def test_bad_scope(self):
        r=copy.deepcopy(self.base);r['scope_guards']['general_cad']=True;self.assertFalse(verify(r).accepted)
    def test_false_truth(self):
        r=copy.deepcopy(self.base);r['result']['truth']=not r['result']['truth'];self.assertFalse(verify(r).accepted)
    def test_truth_int_type(self):
        r=copy.deepcopy(self.base);r['result']['truth']=1;self.assertFalse(verify(r).accepted)
    def test_bad_profile(self):
        r=copy.deepcopy(self.base);r['proof']['x_cells'][0]['fiber_rank_profile'][0]['gcd_degree']=3;self.assertFalse(verify(r).accepted)
    def test_missing_y_root(self):
        r=copy.deepcopy(self.base);r['proof']['x_cells'][0]['fiber_root_intervals'].pop();self.assertFalse(verify(r).accepted)
    def test_fake_y_sign(self):
        r=copy.deepcopy(self.base);r['proof']['x_cells'][0]['cells'][0]['atom_signs'][0]=2;self.assertFalse(verify(r).accepted)
    def test_y_sample_tampered(self):
        r=copy.deepcopy(self.base);r['proof']['x_cells'][0]['cells'][0]['y_sample']='999';self.assertFalse(verify(r).accepted)
    def test_x_sample_tampered(self):
        r=copy.deepcopy(self.base);r['proof']['x_cells'][0]['x_sample']='999';self.assertFalse(verify(r).accepted)
    def test_fake_y_domain(self):
        r=copy.deepcopy(self.base);c=r['proof']['x_cells'][0]['cells'][0];c['in_domain']=not c['in_domain'];self.assertFalse(verify(r).accepted)
    def test_omitted_cell(self):
        r=copy.deepcopy(self.base);r['proof']['x_cells'][0]['cells'].pop();self.assertFalse(verify(r).accepted)
    def test_wrong_root_count_type(self):
        r=copy.deepcopy(self.base)
        for row in r['proof']['x_cells']:
            if row['fiber_root_intervals']:
                row['fiber_root_intervals'][0]['count']=True;break
        self.assertFalse(verify(r).accepted)
    def test_wrong_quantifier(self):
        r=copy.deepcopy(self.base);r['result']['quantifier']='FORALL';self.assertFalse(verify(r).accepted)
    def test_wrong_decisive_cell(self):
        r=copy.deepcopy(self.base);r['result']['decisive_cell']=None;self.assertFalse(verify(r).accepted)
    def test_unexpected_extra_field(self):
        r=copy.deepcopy(self.base);r['invented_proof']=True;self.assertFalse(verify(r).accepted)

for path in CASES:
    def make_test(p):
        def test(self):
            src=json.loads(p.read_text('utf-8'))
            res=status(src)
            if p.stem in ('CUBIC_FORALL_FALSE','CUBIC_REPEATED_GENERIC_UNKNOWN','QUARTIC_IRRATIONAL_X_UNKNOWN','QUARTIC_SHARED_GENERIC_UNKNOWN'):
                self.assertEqual(res['status'],'UNKNOWN')
                self.assertNotIn('receipt',res)
            else:
                self.assertEqual(res['status'],'CERTIFIED',res)
                self.assertTrue(verify(res['receipt']).accepted,p.name)
        return test
    setattr(BasicTypes,'test_fixture_'+path.stem,make_test(path))

if __name__=='__main__':unittest.main()

class GeneratedStress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from fractions import Fraction as Q
        cls.examples=[]
        for i in range(40):
            deg=3 if i%2==0 else 4
            shift=(i%9)-4
            if shift==0:shift=1
            xcoef=-1 if i%3==0 else 0 if i%3==1 else 1
            co=[[str(shift),str(xcoef)]]+[['0']]*(deg-1)+[['1']]
            rel=['=','<','>','<=','>='][i%5]
            q='FORALL' if i%3==0 else 'EXISTS'
            src={'schema':'agpm-m20-higher-fiber-source-v1','source_id':'GENERATED_'+str(i),'variables':['x','y'],
                 'atoms':[{'coeffs':co,'relation':rel}],'formula':{'atom':0},'quantifier':q,
                 'domain':{'x':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
                           'y':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False}}}
            cls.examples.append(src)
        cls.receipts=[produce(s) for s in cls.examples]

def make_stress_case(index,which):
    def test(self):
        rec=GeneratedStress.receipts[index]
        if which=='accept':self.assertTrue(verify(rec).accepted)
        elif which=='reject':
            fake=copy.deepcopy(rec);fake['result']['truth']=not rec['result']['truth']
            self.assertFalse(verify(fake).accepted)
        elif which=='strata':
            proof=rec['proof'];from fractions import Fraction as Q
            r=[Q(v) for v in proof['critical_x_roots']]
            self.assertEqual(r,sorted(r))
            self.assertEqual(len(proof['x_cells']),2*len(r)+1)
        else:raise ValueError('test configuration')
    return test
for _i in range(40):
    for _kind in ('accept','reject','strata'):
        setattr(GeneratedStress,'test_generated_%02d_%s'%(_i,_kind),make_stress_case(_i,_kind))
