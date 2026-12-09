"""Write deterministic new M21 research fixtures (not a proof)."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
S='agpm-m20-higher-fiber-source-v1'

def atom(coeffs,rel='='):
    return {'coeffs':[[str(z) for z in v] for v in coeffs], 'relation':rel}

def domain(l=None,u=None,lc=False,uc=False):
    return {'lower':None if l is None else str(l),'upper':None if u is None else str(u),'lower_closed':lc,'upper_closed':uc}

def form(n,typ='all'):
    return {'atom':0} if n==1 else {typ:[{'atom':i} for i in range(n)]}

def write(name,atoms,quant='EXISTS',x=None,y=None,formula=None):
    obj={'schema':S,'source_id':name,'variables':['x','y'],'atoms':atoms,
    'formula':formula or form(len(atoms)),'quantifier':quant,
    'domain':{'x':x if x is not None else domain(),'y':y if y is not None else domain()}}
    (root/'fixtures'/'m21_new'/f'{name}.json').write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8',newline='\n')

quad=atom([['-2','0','1']]); quartic=atom([['2','0','-1'],['0'],['0'],['0'],['1']]); cubic=atom([['2','0','-1'],['0'],['0'],['1']]);
y0=atom([['0'],['1']]); yin=atom([['-1'],['1']]); ysq2=atom([['-2'],['0'],['1']]);yminusx=atom([['0','-1'],['1']]);
write('IRR_QUARTIC_NATURAL', [quartic])
write('IRR_QUARTIC_WITH_YZERO', [quartic,y0])
write('IRR_QUARTIC_CLOSED_Y_ZERO',[quartic],x=domain('0','2',True,True),y=domain('0','0',True,True))
write('IRR_QUARTIC_OPEN_Y_ZERO',[quartic],x=domain('0','2',True,True),y=domain('0','1',False,True))
write('IRR_QUARTIC_NO_ROOT_ON_X_WINDOW',[quartic],x=domain('0','1',True,True))
write('IRR_QUARTIC_ALL_NONNEG_INSIDE',[atom([['2','0','-1'],['0'],['0'],['0'],['1']],'>=')],quant='FORALL',x=domain('0','1',True,True))
write('IRR_QUARTIC_ALL_NONNEG_GLOBALLY',[atom([['2','0','-1'],['0'],['0'],['0'],['1']],'>=')],quant='FORALL')
write('IRR_QUARTIC_NOT_EQ_FORALL',[atom([['2','0','-1'],['0'],['0'],['0'],['1']],'!=')],quant='FORALL')
write('IRR_CUBIC_DEGREE_DROP',[cubic],x=domain('0','2',True,True))
write('IRR_X_AND_CUBIC_ROOT',[quad,atom([['-2'],['0'],['0'],['1']])])
write('IRR_X_AND_QUARTIC_POSITIVE',[quad,atom([['-1'],['0'],['0'],['0'],['1']],'>')])
write('IRR_X_AND_QUARTIC_NEGATIVE',[quad,atom([['1'],['0'],['0'],['0'],['1']],'<')])
write('IRR_X_AND_QUARTIC_ROOT_BOUND',[quad,atom([['-1'],['0'],['0'],['0'],['1']])],y=domain('0','1',True,False))
write('IRR_X_AND_QUARTIC_ROOT_CLOSED',[quad,atom([['-1'],['0'],['0'],['0'],['1']])],y=domain('0','1',True,True))
write('IRR_SHARED_YX_Y2',[quad,ysq2,yminusx])
write('IRR_SHARED_YX_Y2_FORALL',[quad,ysq2,yminusx],quant='FORALL')
write('IRR_X_SQUARE_HALF',[atom([['-1/2','0','1']]),atom([['0'],['-1'],['0'],['1']])])
write('IRR_X_GOLDEN_RATIO',[atom([['-1','-1','1']]),atom([['-3'],['0'],['0'],['0'],['1']])])
write('IRR_X_ROOT_3',[atom([['-3','0','1']]),atom([['-2'],['0'],['1']])])
write('IRR_X_SECTION_NULLIFICATION',[quad,atom([['2','0','-1'],['0'],['0'],['0'],['1']])],y=domain('0','0',True,True))
write('IRR_X_NOT_DOMAIN',[quad,atom([['-1'],['0'],['0'],['0'],['1']])],x=domain('0','1',True,True))
write('IRR_OR_BOOLEAN',[quartic,atom([['0'],['1']],'>')],formula={'any':[{'atom':0},{'atom':1}]})
write('IRR_NOT_BOOLEAN',[quartic],formula={'not':{'atom':0}},quant='FORALL',x=domain('0','1',True,True))
write('IRR_X_BOUNDARY_FALSE',[quad,ysq2],x=domain('0','1',True,True),quant='EXISTS')
write('UNSUPPORTED_CUBIC_X_CRITICAL',[atom([['0','-1'],['0'],['1']]),atom([['-2'],['0'],['0'],['1']])])
print('M21_FIXTURES: GENERATED',len(list((root/'fixtures'/'m21_new').glob('*.json'))))
