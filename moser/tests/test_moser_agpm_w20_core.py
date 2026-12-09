"""Source-independent exact basic geometry tests (producer is untrusted)."""
from __future__ import annotations
import unittest,json,sys
from pathlib import Path
from fractions import Fraction as F
from copy import deepcopy
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from eml_t2a.agpm import moser_w20_core as core
from eml_t2a.agpm import moser_w20_checker as checker

class W20Core(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.w19=json.loads((ROOT/'evidence/AGPM_MOSER_W19_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.w16=json.loads((ROOT/'evidence/AGPM_MOSER_W16_REFERENCE_REPLAY.json').read_text('utf-8'))
        cls.parent=cls.w19['profiles'][0]['certificate']
        cls.sources=json.loads((ROOT/'examples/agpm_moser_w20_action_cases.json').read_text('utf-8'))['cases']
        cls.geodata=core.new_geometry(cls.parent)
        cls.dictionary=core.w3.grid_dictionary(2,F(1,4))
        cls.cert=core.produce(cls.sources[0],cls.parent,cls.w16)

    def test_parent_sha(self):self.assertEqual(core.digest(self.w19),core.P19)
    def test_parent_main_sha(self):self.assertEqual(core.digest(self.parent),core.P19_MAIN)
    def test_w16_sha(self):self.assertEqual(core.digest(self.w16),core.P16)
    def test_complete_dictionary(self):self.assertEqual(len(self.dictionary),1089)
    def test_retained_total(self):self.assertEqual(len(self.w16['profiles'][0]['certificate']['retained_indices']),677)
    def test_reroutes_count(self):self.assertEqual(self.cert['rerouted_path_count'],12)
    def test_inherited_count(self):self.assertEqual(self.cert['inherited_path_count'],665)
    def test_all_reroutes_have_positive_slack(self):
        self.assertTrue(all(F(r['min_support_slack_exact'])>0 for r in self.cert['rerouted_paths']))
    def test_new_area_lt_old_area(self):
        self.assertLess(F(self.cert['new_area_exact']),F(self.cert['old_area_exact']))
    def test_no_optimality_claim(self):
        self.assertIs(self.cert['scope_guards']['unconditional_world_moser_optimum_proved'],False)

# Validate each full-domain facet independently, including its upper-bound proof.
for i in range(8):
    def check_facet(self,i=i):
        normals,betas,old,new,release,op,oa,np,na,bounds,glob=self.geodata
        self.assertEqual(F(self.cert['facet_releases'][i]['released_support_exact']),release[i])
        self.assertEqual(old[i]-new[i],release[i])
        for j in (0,8):self.assertTrue(checker.angle_l1_proved(normals[i],bounds[j][i],j))
    setattr(W20Core,'test_facet_%d'%i,check_facet)

for i in range(12):
    def check_rare(self,i=i):
        normals,betas,old,new,release,op,oa,np,na,bounds,glob=self.geodata
        row=self.cert['rerouted_paths'][i];t=F(row['new_cayley_t_exact'])
        tx,ty=(F(x) for x in row['translation_exact']);m=[]
        for n,b,h in zip(normals,betas,new):
            support=max(core.dot(n,core.transformed(v,t,(tx,ty))) for v in self.dictionary[row['path_index']])
            m.append(h-support-core.rounded_error(n,t,b))
        self.assertTrue(all(v>=0 for v in m))
        self.assertEqual(min(m),F(row['min_support_slack_exact']))
    setattr(W20Core,'test_exact_rare_witness_%d'%i,check_rare)

for j in (0,8,16,24):
    def check_angle(self,j=j):
        normals,betas,old,new,release,op,oa,np,na,bounds,glob=self.geodata
        for n,k in zip(normals,bounds[j]):self.assertTrue(checker.angle_l1_proved(n,k,j))
    setattr(W20Core,'test_full_angle_cell_%d'%j,check_angle)

# Rational isometries preserve lengths and R(-t) is the inverse of R(t).
for k,t in enumerate([F(0),F(1,2),F(-71,100),F(71,100),F(1),F(-1),F(3,2),F(7,10)]):
    def test_rotation(self,t=t):
        p=(F(2,5),F(-7,8))
        after=core.transformed(p,t,(F(0),F(0)))
        c,s=core.exact_cayley(t)
        self.assertEqual(c*c+s*s,1)
        back=(c*after[0]+s*after[1],-s*after[0]+c*after[1])
        self.assertEqual(back,p)
    setattr(W20Core,'test_rotation_'+str(k),test_rotation)

if __name__=='__main__':unittest.main()
