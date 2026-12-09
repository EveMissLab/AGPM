"""Data-driven exact / adversarial tests. All methods are independently counted."""
from __future__ import annotations
from pathlib import Path
import unittest,sys,json,copy,hashlib
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE/'src'))
from agpm_m18.producer import produce,status
from agpm_m18.independent_checker import verify
from agpm_m18 import algebra as a,engine as e,_m16_checker_ref as m
from agpm_m18.producer_free_json import canonical

REF=json.loads((BASE/'evidence/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))['cases']
UNK=json.loads((BASE/'evidence/M18_UNKNOWN_RECEIPTS.json').read_text('utf8'))['cases']
BRIDGE=json.loads((BASE/'references/M17_BRIDGE_SNAPSHOT.json').read_text('utf8'))['items']

class M18Tests(unittest.TestCase):pass

def add_method(name,fn):
    if hasattr(M18Tests,name):raise AssertionError('duplicate test function')
    setattr(M18Tests,name,fn)

for row in REF:
    srcid=row['source_id'];receipt=row['receipt']
    def exact_check(self,receipt=receipt,srcid=srcid):
        self.assertTrue(verify(receipt).accepted,srcid)
        self.assertEqual(canonical(produce(receipt['source'])),canonical(receipt))
    add_method('test_001_source_'+srcid,exact_check)
    def false_opposite(self,receipt=receipt):
        forged=copy.deepcopy(receipt)
        forged['result']['truth']=not forged['result']['truth']
        self.assertFalse(verify(forged).accepted)
    add_method('test_002_opposite_'+srcid,false_opposite)
    def forged_sign(self,receipt=receipt):
        forged=copy.deepcopy(receipt)
        old=forged['proof']['x_cells'][0]['cells'][0]['equation_signs'][0]
        forged['proof']['x_cells'][0]['cells'][0]['equation_signs'][0]=(1 if old!=1 else -1)
        self.assertFalse(verify(forged).accepted)
    add_method('test_003_sign_'+srcid,forged_sign)

for row in UNK:
    sid=row['source_id']
    def unknown(self,sid=sid,row=row):
        source=json.loads((BASE/'fixtures'/(sid+'.json')).read_text('utf8'))
        result=status(source)
        self.assertEqual(result['status'],'UNKNOWN')
        self.assertEqual(result['reason'],row['reason'])
        self.assertFalse(result['rh_proved'])
    add_method('test_004_unknown_'+sid,unknown)

for row in BRIDGE:
    name=row['case_id']
    def parity(self,row=row):
        source=json.loads(json.dumps(row['source']))
        source['schema']='agpm-m18-quadratic-fiber-source-v1'
        source['atoms']=[{'c':['0'],**x} for x in source['atoms']]
        got=status(source)
        self.assertEqual(got['status'],row['m18_status'])
        if got['status']=='CERTIFIED':
            self.assertTrue(verify(got['receipt']).accepted)
            self.assertEqual(got['receipt']['result']['truth'],row['old_truth'])
        else:self.assertEqual(got['reason'],row['m18_reason'])
    add_method('test_005_m17_'+name,parity)

# Stand-alone arithmetic, projection and security rejection tests.
def t_bound(self):
    self.assertEqual(m.degree(a.sqfree({0:-2,2:1})),2)
    self.assertEqual(a.root_count({0:-2,2:1},m.rat('-2'),m.rat('2')),2)
add_method('test_006_sturm_two_irrational_roots',t_bound)

def t_resultant(self):
    q=({0:-1},{},{0:1}) # y^2-1
    l=({0:-1},{0:1},{}) # y-1
    self.assertFalse(a.resultant(q,l)) # resultant identically zero
add_method('test_007_shared_factor_resultant_zero',t_resultant)

def t_bool_false_type(self):
    f=copy.deepcopy(REF[0]['receipt']);f['result']['truth']=int(f['result']['truth'])
    self.assertFalse(verify(f).accepted)
add_method('test_008_bool_int_substitution',t_bool_false_type)

def t_bool_scope(self):
    f=copy.deepcopy(REF[0]['receipt']);f['scope_guards']['general_cad']=0
    self.assertFalse(verify(f).accepted)
add_method('test_009_scope_zero_not_false',t_bool_scope)

def t_bad_source(self):
    f=copy.deepcopy(REF[0]['receipt']);f['source']['atoms'][0]['c']=['1.0']
    self.assertFalse(verify(f).accepted)
    self.assertEqual(status(f['source'])['status'],'REJECTED_SOURCE')
add_method('test_010_float_encoding_rejected',t_bad_source)

def t_bad_json(self):
    f=copy.deepcopy(REF[0]['receipt']);f['new_unsupported_claim']=True
    self.assertFalse(verify(f).accepted)
add_method('test_011_extra_receipt_field_rejected',t_bad_json)

def t_missing_x(self):
    target=next(x for x in REF if x['source_id']=='CIRCLE_EQUAL')['receipt']
    f=copy.deepcopy(target);f['proof']['x_root_intervals'].pop()
    self.assertFalse(verify(f).accepted)
add_method('test_012_missing_projection_root_rejected',t_missing_x)

def t_forged_root(self):
    target=next(x for x in REF if x['source_id']=='ELLIPSE_EQUAL')['receipt']
    f=copy.deepcopy(target);f['proof']['x_root_intervals'][0]['count']=True
    self.assertFalse(verify(f).accepted)
add_method('test_013_fake_root_count_bool',t_forged_root)

def t_ghost_root(self):
    target=next(x for x in REF if x['source_id']=='CIRCLE_EQUAL')['receipt']
    f=copy.deepcopy(target);f['proof']['x_cells'][0]['y_roots'].append({'left':'0','right':'1','members':[[0,0]]})
    self.assertFalse(verify(f).accepted)
add_method('test_014_ghost_vertical_root_rejected',t_ghost_root)

def t_bad_section(self):
    target=next(x for x in REF if x['source_id']=='CIRCLE_EQUAL')['receipt']
    f=copy.deepcopy(target);f['proof']['x_cells'][1]['kind']='open_x'
    self.assertFalse(verify(f).accepted)
add_method('test_015_fake_algebraic_section_rejected',t_bad_section)

def t_bad_domain(self):
    target=next(x for x in REF if x['source_id']=='CIRCLE_Y_BOUND_OPEN')['receipt']
    f=copy.deepcopy(target);f['proof']['x_cells'][0]['cells'][0]['in_domain']=not f['proof']['x_cells'][0]['cells'][0]['in_domain']
    self.assertFalse(verify(f).accepted)
add_method('test_016_forged_half_open_boundary_rejected',t_bad_domain)

def t_source_rehash(self):
    target=next(x for x in REF if x['source_id']=='SUM_SQUARES_NEGATIVE')['receipt']
    f=copy.deepcopy(target);f['source']['quantifier']='FORALL';f['source_sha256']=hashlib.sha256(canonical(f['source'])).hexdigest()
    self.assertFalse(verify(f).accepted)
add_method('test_017_rehash_does_not_make_proof',t_source_rehash)

def t_missing_y_group(self):
    target=next(x for x in REF if x['source_id']=='PURE_Y_IRRATIONAL')['receipt']
    f=copy.deepcopy(target);f['proof']['x_cells'][0]['y_roots'].pop()
    self.assertFalse(verify(f).accepted)
add_method('test_018_missing_y_root_rejected',t_missing_y_group)

def t_quadratic_nonzero_resultant(self):
    p=({0:-1},{},{0:1});q=({0:-2},{},{0:1})
    self.assertTrue(a.resultant(p,q))
    self.assertEqual(m.degree(a.resultant(p,q)),0)
add_method('test_019_nonzero_resultant_for_disjoint_curves',t_quadratic_nonzero_resultant)

if __name__=='__main__':unittest.main()
