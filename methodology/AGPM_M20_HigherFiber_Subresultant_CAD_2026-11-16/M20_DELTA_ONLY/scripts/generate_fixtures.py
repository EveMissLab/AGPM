"""Emit reproducible compact examples; never claim that sample points prove CAD."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
FIX=ROOT/'fixtures'

def make(name, polys, rels=None, formula=None, quant='EXISTS',x=None,y=None):
    def dom(v):
        if v is None:v=(None,None,False,False)
        l,u,lc,uc=v
        return {'lower':l,'upper':u,'lower_closed':lc,'upper_closed':uc}
    atom=[{'coeffs':[list(map(str,p)) for p in poly], 'relation': rels[i] if rels else '='} for i,poly in enumerate(polys)]
    if formula is None:formula={'all':[{'atom':i} for i in range(len(atom))]}
    src={'schema':'agpm-m20-higher-fiber-source-v1','source_id':name,'variables':['x','y'],
         'atoms':atom,'domain':{'x':dom(x),'y':dom(y)},'formula':formula,'quantifier':quant}
    (FIX/(name+'.json')).write_bytes((json.dumps(src,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode('utf-8'))

# P = list in y: coeff in x (ascending), preserving exact type.
make('CUBIC_Y3_EQ_2',[[[-2],[0],[0],[1]]])
make('CUBIC_Y3_MINUS_X',[[['0','-1'],[0],[0],[1]]])
make('CUBIC_FORALL_POSITIVE_Y_NONNEG',[[[1],[0],[0],[1]]],rels=['>='],quant='FORALL',y=('0',None,True,False))
make('CUBIC_FORALL_FALSE',[[[0],[0],[0],[1]]],rels=['>='],quant='FORALL')
make('CUBIC_X_CONSTRAINED_IMPOSSIBLE',[[['0','-1'],[0],[0],[1]], [[-1],[1]]],x=('-1','0',True,True))
make('CUBIC_INTERSECT_Y_ONE',[[['0','-1'],[0],[0],[1]], [[-1],[1]]])
make('CUBIC_INTERSECT_Y_MINUS_ONE',[[['0','-1'],[0],[0],[1]], [[1],[1]]])
make('QUARTIC_Y4_MINUS_X',[[['0','-1'],[0],[0],[0],[1]]])
make('QUARTIC_ALGEBRAIC_Y',[[[-2],[0],[0],[0],[1]]])
make('QUARTIC_NO_REAL_ROOT',[[[1],[0],[0],[0],[1]]])
make('QUARTIC_FORALL_POSITIVE',[[[1,0,1],[0],[0],[0],[1]]],rels=['>'],quant='FORALL')
make('QUARTIC_FORALL_NOT_LE_ONE',[[[-1],[0],[0],[0],[1]]],rels=['<='],quant='FORALL')
make('QUARTIC_CRITICAL_DOMAIN_EDGE',[[[-1],[0],[0],[0],[1]]],y=('0','1',True,False))
make('QUARTIC_DEGREE_DROP_AT_ZERO',[[[0],[1],[0],[0],[0,1]]])
make('QUARTIC_AND_CUBIC_RATIONAL_CROSS',[[['0','-1'],[0],[0],[0],[1]],[[0],[-1],[0],[1]]])
make('X_ONLY_NULLIFICATION_WITH_CUBIC',[[[0,1]], [[-1],[0],[0],[1]]])
make('QUARTIC_STRICT_OR',[[[1],[0],[0],[0],[1]],[[0],[1]]],rels=['<','>'],formula={'any':[{'atom':0},{'atom':1}]},quant='EXISTS')
make('CUBIC_NOT_EQ_ALL',[[[-2],[0],[0],[1]]],formula={'not':{'atom':0}},quant='FORALL')
make('CUBIC_REPEATED_GENERIC_UNKNOWN',[[[0],[0],[-2],[0],[1]]])
make('QUARTIC_IRRATIONAL_X_UNKNOWN',[[[2,0,-1],[0],[0],[0],[1]]])
make('QUARTIC_SHARED_GENERIC_UNKNOWN',[[['0','-1'],[0],[0],[1]],[[0,'1'],['0','-1'],[0],[0],[1]]])
print('fixtures:',len(list(FIX.glob('*.json'))))
