"""Build deterministic, source-independent exact M22 fixtures."""
from __future__ import annotations
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'fixtures/m22_new'

def domain(a=None,b=None,lclose=False,rclose=False):
    return {'lower':str(a) if a is not None else None,'upper':str(b) if b is not None else None,
            'lower_closed':bool(lclose),'upper_closed':bool(rclose)}

def mk(name,polys,rels,quantifier='EXISTS',dx=None,dy=None):
    assert len(polys)==len(rels)
    return {'schema':'agpm-m20-higher-fiber-source-v1','source_id':name,
           'variables':['x','y'],
           'atoms':[{'coeffs':p,'relation':r} for p,r in zip(polys,rels)],
           'domain':{'x':dx if dx is not None else domain(),'y':dy if dy is not None else domain()},
           'formula':{'all':[{'atom':i} for i in range(len(polys))]},'quantifier':quantifier}

def sf(polys,unit='1',powers=None):
    if powers is None:powers=[1]*len(polys)
    return {'unit':unit,'factors':[{'coeffs':p,'power':k} for p,k in zip(polys,powers)]}

Y2_MINUS_X=[['0','-1'],['0'],['1']]
Y_MINUS_1=[['-1'],['1']]
Y_PLUS_1=[['1'],['1']]
Y_MINUS_X=[['0','-1'],['1']]
SHARED_0=[['0','1'],['0','-1'],['-1'],['1']]
SHARED_1=[['0','-1'],['0','-1'],['1'],['1']]
REP_VAR=[['0','0','1'],['0','-2','1'],['1','-2'],['1']]
QUARTIC_P=[['0','-1'],['0'],['0'],['1']]
QUARTIC_Q=[['-2'],['0'],['0'],['0'],['1']]
CUBIC_BASE_P=Y2_MINUS_X
CUBIC_BASE_Q=[['-2'],['0'],['0'],['1']]
CASES={
  'GENERIC_SHARED_Y2_X_EXISTS':(mk('GENERIC_SHARED_Y2_X_EXISTS',[SHARED_0,SHARED_1],['=','=']),
       [sf([Y2_MINUS_X,Y_MINUS_1]),sf([Y2_MINUS_X,Y_PLUS_1])]),
  'GENERIC_SHARED_Y2_X_FORALL':(mk('GENERIC_SHARED_Y2_X_FORALL',[SHARED_0,SHARED_1],['=','='],'FORALL'),
       [sf([Y2_MINUS_X,Y_MINUS_1]),sf([Y2_MINUS_X,Y_PLUS_1])]),
  'GENERIC_REPEATED_VARIABLE_EXISTS':(mk('GENERIC_REPEATED_VARIABLE_EXISTS',[REP_VAR],['=']),
       [sf([Y_MINUS_X,Y_PLUS_1],powers=[2,1])]),
  'GENERIC_REPEATED_VARIABLE_FORALL':(mk('GENERIC_REPEATED_VARIABLE_FORALL',[REP_VAR],['>='],'FORALL'),
       [sf([Y_MINUS_X,Y_PLUS_1],powers=[2,1])]),
  'CUBIC_ALGEBRAIC_BASE_CLOSED':(mk('CUBIC_ALGEBRAIC_BASE_CLOSED',[CUBIC_BASE_P,CUBIC_BASE_Q],['=','='],dx=domain('0','2',False,True),dy=domain('0','2',True,False)),None),
  'CUBIC_ALGEBRAIC_BASE_EMPTY':(mk('CUBIC_ALGEBRAIC_BASE_EMPTY',[CUBIC_BASE_P,CUBIC_BASE_Q],['=','='],dx=domain('0','1',True,True)),None),
  'QUARTIC_ALGEBRAIC_BASE_EXISTS':(mk('QUARTIC_ALGEBRAIC_BASE_EXISTS',[QUARTIC_P,QUARTIC_Q],['=','=']),None),
  'QUARTIC_ALGEBRAIC_BASE_EMPTY':(mk('QUARTIC_ALGEBRAIC_BASE_EMPTY',[QUARTIC_P,QUARTIC_Q],['=','='],dx=domain('-1','1',True,True)),None),
}

def build():
    ROOT.mkdir(exist_ok=True,parents=True)
    for stem,(src,hints) in sorted(CASES.items()):
        obj={'source':src,'factor_hints':hints}
        (ROOT/(stem+'.json')).write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')
if __name__=='__main__':build()
