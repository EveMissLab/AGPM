"""Deterministic fixture creation; never part of trusted certificate validation."""
from __future__ import annotations
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]

# id, coefficient tuple in x (ascending), relation, quantifier, M24 mode, witness x, M13 mode, M13 proof, graph style, assumption truth
CASES=[
 ('LE_ONE',['-1','1'],'<=','EXISTS','GLOBAL_INCLUDED',None,'GLOBAL_WITNESS',{'source_point':['1/2']},'CLOSED',None),
 ('GE_ZERO',['0','-1'],'<=','EXISTS','GLOBAL_INCLUDED',None,'GLOBAL_WITNESS',{'source_point':['1/2']},'CLOSED',None),
 ('LE_NEG_ONE',['1','1'],'<=','EXISTS','GLOBAL_DISJOINT',None,'GLOBAL_DISJOINT',{'nonnegative_multipliers':['1','0','1']},'CLOSED',None),
 ('CONST_FALSE',['1'],'<=','EXISTS','GLOBAL_DISJOINT',None,'GLOBAL_DISJOINT',{'nonnegative_multipliers':['0','0','1']},'CLOSED',None),
 ('GE_TWO',['2','-1'],'<=','EXISTS','GLOBAL_DISJOINT',None,'GLOBAL_DISJOINT',{'nonnegative_multipliers':['0','1','1']},'CLOSED',None),
 ('LE_ZERO',['0','1'],'<=','EXISTS','SOURCE_WITNESS','0','GLOBAL_WITNESS',{'source_point':['0']},'CLOSED',None),
 ('GE_ONE',['1','-1'],'<=','EXISTS','SOURCE_WITNESS','1','GLOBAL_WITNESS',{'source_point':['1']},'CLOSED',None),
 ('LT_ONE',['-1','1'],'<','EXISTS','SOURCE_WITNESS','0',None,None,'CLOSED',None),
 ('LT_ZERO',['0','1'],'<','EXISTS','GLOBAL_DISJOINT',None,None,None,'CLOSED',None),
 ('GT_ZERO',['0','-1'],'<','EXISTS','SOURCE_WITNESS','1/2',None,None,'CLOSED',None),
 ('LE_HALF',['-1/2','1'],'<=','EXISTS','SOURCE_WITNESS','0','GLOBAL_WITNESS',{'source_point':['0']},'CLOSED',None),
 ('GE_HALF',['1/2','-1'],'<=','EXISTS','SOURCE_WITNESS','1','GLOBAL_WITNESS',{'source_point':['1']},'CLOSED',None),
 ('QUAD_LE_ONE',['-1','0','1'],'<=','EXISTS','GLOBAL_INCLUDED',None,None,None,'CLOSED',None),
 ('QUAD_LE_ZERO',['0','0','1'],'<=','EXISTS','SOURCE_WITNESS','0',None,None,'CLOSED',None),
 ('QUAD_GE_ONE',['1','0','-1'],'<=','EXISTS','SOURCE_WITNESS','1',None,None,'CLOSED',None),
 ('LE_HALF_FORALL',['-1/2','1'],'<=','FORALL',None,None,None,None,'CLOSED',None),
 ('GE_ZERO_FORALL',['0','-1'],'<=','FORALL',None,None,None,None,'CLOSED',None),
 ('EQ_ZERO_EXISTS',['0','1'],'=','EXISTS',None,None,None,None,'CLOSED',None),
 ('EQ_ZERO_FORALL',['0','1'],'=','FORALL',None,None,None,None,'CLOSED',None),
 ('NE_ZERO_FORALL',['0','1'],'!=','FORALL',None,None,None,None,'CLOSED',None),
 ('CONST_TRUE_FORALL',['-1'],'<=','FORALL',None,None,None,None,'CLOSED',None),
 ('CONST_FALSE_FORALL',['1'],'<=','FORALL',None,None,None,None,'CLOSED',None),
 ('LE_ONE_IMPLIES',['-1','1'],'<=','EXISTS',None,None,None,None,'IMPLICATION',None),
 ('LE_ONE_CONDITIONAL',['-1','1'],'<=','EXISTS',None,None,None,None,'CONDITIONAL',False),
 ('LE_HALF_FORALL_IMPLIES',['-1/2','1'],'<=','FORALL',None,None,None,None,'IMPLICATION',True),
 ('GE_ZERO_CONDITIONAL',['0','-1'],'<=','FORALL',None,None,None,None,'CONDITIONAL',False),
 ('LE_ONE_CONDITIONAL_TRUE',['-1','1'],'<=','EXISTS',None,None,None,None,'CONDITIONAL',True),
 ('QUAD_CONDITIONAL',['-1','0','1'],'<=','EXISTS',None,None,None,None,'CONDITIONAL',False),
]

UNKNOWN=[
 ('DEGREE3',['0','0','0','1'],'<=','EXISTS',{'lower':'0','upper':'1','lower_closed':True,'upper_closed':True}),
 ('OPEN_X',['-1','1'],'<=','EXISTS',{'lower':'0','upper':'1','lower_closed':False,'upper_closed':True}),
 ('UNBOUNDED_X',['-1','1'],'<=','EXISTS',{'lower':None,'upper':'1','lower_closed':False,'upper_closed':True}),
]

def source(key,co,rel,q,domain=None):
    return {'schema':'agpm-m15-univariate-source-v1','source_id':'M25_'+key,'variable':'x',
            'domain':domain or {'lower':'0','upper':'1','lower_closed':True,'upper_closed':True},
            'atoms':[{'coeffs':co,'relation':rel}], 'formula':{'atom':0},'quantifier':q}

def write(path,val):
    path.write_text(json.dumps(val,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8',newline='\n')

def build():
    for key,co,rel,q,m24,x,m13,proof,style,hyp in CASES:
        obj={'case_id':'M25_'+key,'source':source(key,co,rel,q),'style':style,'m24_mode':m24,
             'm24_witness':[x,'0','1/2'] if x is not None else None,
             'm13_mode':m13,'m13_proof':proof,'hypothesis_value':hyp,'expected_status':'CERTIFIED'}
        write(ROOT/'fixtures'/('M25_'+key+'.json'),obj)
    for key,co,rel,q,domain in UNKNOWN:
        write(ROOT/'fixtures'/('M25_'+key+'.json'),{'case_id':'M25_'+key,'source':source(key,co,rel,q,domain),
              'style':'CLOSED','m24_mode':None,'m24_witness':None,'m13_mode':None,'m13_proof':None,
              'hypothesis_value':None,'expected_status':'UNKNOWN'})
    print('M25_FIXTURES: generated',len(CASES),'certified candidates and',len(UNKNOWN),'expected UNKNOWN')

if __name__=='__main__':build()
