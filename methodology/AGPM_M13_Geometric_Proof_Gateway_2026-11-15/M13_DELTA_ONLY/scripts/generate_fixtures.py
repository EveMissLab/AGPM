"""Produce only finite specimen receipts; not a solver, and never a checker."""
from __future__ import annotations
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m13.producer import make_receipt,canonical

S='agpm-m13-geometry-source-v1'
def row(coeffs,b): return {'coeffs':list(coeffs),'bound':b}
def base(id_, theory, d, constraints, matrices, target, points=None):
    return {'schema':S,'source_id':id_,'theory':theory,'dimension':d,'points':points,
            'constraints':constraints,'projection_chain':[
                {'name':f'stage_{i+1}','matrix':m} for i,m in enumerate(matrices)],
            'target':target,'scope':'ALL_REALS' if theory=='REAL_AFFINE' else 'DECLARED_FINITE_SET'}

FIXTURES=[
  ('global_exclusion',base('REAL_EXCLUSION','REAL_AFFINE',2,
       [row(['-1','0'],'-1')],[[['1','0']]],
       [row(['1'],'0')]),'GLOBAL_DISJOINT',{'nonnegative_multipliers':['1','1']}),
  ('global_inclusion',base('REAL_INCLUSION','REAL_AFFINE',2,
       [row(['-1','0'],'0'),row(['1','0'],'2')],[[['1','0']]],
       [row(['-1'],'0'),row(['1'],'3')]),'GLOBAL_INCLUDED',
       {'row_multipliers':[['1','0'],['0','1']]}),
  ('global_witness',base('REAL_WITNESS','REAL_AFFINE',2,
       [row(['-1','0'],'0'),row(['1','0'],'5')],[[['1','1']]],
       [row(['1'],'3')]),'GLOBAL_WITNESS',{'source_point':['1','0']}),
  ('multistage_exclusion',base('MULTISTAGE_REAL_EXCLUSION','REAL_AFFINE',2,
       [row(['-1','0'],'-1')],[[['1','0']],[['2']]],
       [row(['1'],'0')]),'GLOBAL_DISJOINT',{'nonnegative_multipliers':['2','1']}),
  ('finite_information_loss',base('FINITE_NONINJECTIVE','FINITE_RATIONAL',2,
       [row(['0','1'],'0'),row(['0','-1'],'0')],[[['1','0']]],
       [row(['1'],'0'),row(['-1'],'0')],
       [['0','0'],['0','1']]),'FINITE_AUDIT',None),
  ('finite_injective',base('FINITE_INJECTIVE','FINITE_RATIONAL',2,
       [row(['1','0'],'1'),row(['-1','0'],'0')],[[['1','0'],['0','1']]],
       [row(['1','0'],'1')],
       [['0','0'],['1','0']]),'FINITE_AUDIT',None),
]

def build():
    receipts=[]
    for filename,source,mode,proof in FIXTURES:
        (ROOT/'fixtures'/f'{filename}.json').write_bytes(canonical(source))
        receipts.append({'name':filename,'source':source,'receipt':make_receipt(source,mode,proof)})
    (ROOT/'evidence'/'M13_REFERENCE_RECEIPTS.json').write_bytes(canonical({'schema':'agpm-m13-reference-receipts-v1','cases':receipts}))
    return receipts

if __name__=='__main__':
    r=build();print('M13_FIXTURES: GENERATED | cases='+str(len(r)))
