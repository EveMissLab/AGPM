"""Produce deterministic examples; producer output is always independently checked."""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'M16_DELTA_ONLY/src'))
from agpm_m16 import producer as p, independent_checker as c

D=lambda lo=None,hi=None,lc=False,hc=False:{'lower':lo,'upper':hi,'lower_closed':lc,'upper_closed':hc}
base=D()
A=lambda aa,bb,op:{'a':aa,'b':bb,'relation':op}
atom=lambda i:{'atom':i}
all_=lambda *vs:{'all':list(vs)}
any_=lambda *vs:{'any':list(vs)}
not_=lambda v:{'not':v}

cases=[]
def case(n,aa,expr=None,quantifier='EXISTS',x=None,y=None,truth=None):
    z={'schema':p.SCHEMA,'source_id':n,'variables':['x','y'],'domain':{'x':x or base,'y':y or base},'atoms':aa,'formula':expr or (atom(0) if len(aa)==1 else all_(*(atom(i) for i in range(len(aa))))),'quantifier':quantifier}
    cases.append((n,z,truth))

case('PARABOLA_EXISTS',[A(['1'],['0','0','-1'],'=')],truth=True)
case('PARABOLA_FORALL',[A(['1'],['0','0','-1'],'=')],quantifier='FORALL',truth=False)
case('NO_X_ZERO_WITH_XY_ONE',[A(['0','1'],['-1'],'='),A(['0'],['0','1'],'=')],truth=False)
case('XY_ZERO_AXES',[A(['0','1'],['0'],'=')],truth=True)
case('X2_PLUS_1_NEGATIVE',[A(['0'],['1','0','1'],'<=')],truth=False)
case('X2_PLUS_1_POSITIVE',[A(['0'],['1','0','1'],'>')],quantifier='FORALL',truth=True)
case('NONRATIONAL_X_ZERO',[A(['0'],['-2','0','1'],'=')],truth='UNKNOWN')
case('IRRATIONAL_Y_INTERCEPT',[A(['1'],['-2','0','1'],'=')],truth=True)
case('PARABOLA_STRICT_CONTRADICTION',[A(['1'],['0','0','-1'],'>='),A(['-1'],['0','0','1'],'>')],truth=False)
case('PARABOLA_EQUALITY_BAND',[A(['1'],['0','0','-1'],'>='),A(['-1'],['0','0','1'],'>=')],truth=True)
case('PARABOLA_SEPARATED_BANDS',[A(['1'],['-1','0','-1'],'>='),A(['-1'],['0','0','1'],'>=')],truth=False)
case('RATIONAL_CURVE_CROSS',[A(['1'],['0','0','-1'],'>='),A(['-1'],['2','1'],'>=')],truth=True)
case('RATIONAL_CURVE_CROSS_ALL',[A(['1'],['0','0','-1'],'>='),A(['-1'],['2','1'],'>=')],quantifier='FORALL',truth=False)
case('OPEN_X_EXCLUDES_ZERO',[A(['0'],['0','1'],'=')],x=D('0','1',False,False),truth=False)
case('CLOSED_X_INCLUDES_ZERO',[A(['0'],['0','1'],'=')],x=D('0','1',True,False),truth=True)
case('OPEN_Y_EXCLUDES_ZERO',[A(['1'],['0'],'=')],y=D('0','1',False,False),truth=False)
case('CLOSED_Y_INCLUDES_ZERO',[A(['1'],['0'],'=')],y=D('0','1',True,False),truth=True)
case('BILINEAR_POSITIVE_EXISTS',[A(['0','1'],['0'],'>')],truth=True)
case('BILINEAR_POSITIVE_FORALL',[A(['0','1'],['0'],'>')],quantifier='FORALL',truth=False)
case('ALL_OR_NEGATION',[A(['0'],['1','0','1'],'>'),A(['0'],['0','1'],'=')],expr=any_(atom(0),not_(atom(1))),quantifier='FORALL',truth=True)
case('NEGATIVE_SQUARE_EMPTY',[A(['0'],['0','0','1'],'<')],truth=False)
case('HALF_OPEN_X_LEFT',[A(['0'],['-1/2','1'],'=')],x=D('1/2','1',True,False),truth=True)
case('BOUNDED_PARABOLA_BAND',[A(['1'],['0','0','-1'],'>='),A(['-1'],['2','1'],'>=')],x=D('-1','2',True,False),y=D('-4','4',True,False),truth=True)
case('IDENTICAL_RESULTANT',[A(['1'],['0','-1'],'='),A(['2'],['0','-2'],'=')],truth=True)
case('NULLIFIED_X_SECTION',[A(['0','1'],['0','1'],'='),A(['0'],['0','1'],'=')],truth=True)
case('NONNULLIFIED_X_SECTION',[A(['0','1'],['1'],'='),A(['0'],['0','1'],'=')],truth=False)
case('Y_CONFLICT_AT_ZERO',[A(['0','1'],['0'],'>'),A(['1'],['0'],'=')],truth=False)
case('IRRATIONAL_PAIR_CROSS',[A(['1'],['0'],'='),A(['1'],['-2','0','1'],'=')],truth='UNKNOWN')
case('NO_REAL_PAIR_INTERSECTION',[A(['1'],['0'],'='),A(['1'],['-1','0','-1'],'=')],truth=False)
case('QUADRATIC_LINEAR_INTERSECTION',[A(['1'],['0','0','-1'],'='),A(['-1'],['2','1'],'=')],truth=True)
case('TRIPLE_CURVE_INTERSECTION',[A(['1'],['0','-1'],'='),A(['1'],['0','1'],'='),A(['1'],['0'],'=')],truth=True)
case('ZERO_ALWAYS_TRUE',[A(['0'],['0'],'=')],quantifier='FORALL',truth=True)
case('ZERO_ALWAYS_FALSE',[A(['0'],['0'],'!=')],truth=False)
case('X_SQUARE_PLUS_TWO_FORALL',[A(['0'],['2','0','1'],'>=')],quantifier='FORALL',truth=True)
case('Y_HALF_OPEN_UPPER',[A(['1'],['-1'],'=')],y=D('0','1',True,False),truth=False)
case('Y_CLOSED_UPPER',[A(['1'],['-1'],'=')],y=D('0','1',True,True),truth=True)
case('X_SPLIT_HALF_LINE',[A(['0'],['-1','1'],'>='),A(['0'],['0','1'],'<=')],truth=False)
case('X_SPLIT_NARROW',[A(['0'],['-1','1'],'>='),A(['0'],['-2','1'],'<=')],truth=True)
case('RATIONAL_PARABOLIC_OVERLAP',[A(['1'],['0','0','-1'],'>='),A(['-1'],['1','0','1'],'>=')],truth=True)
case('RATIONAL_PARABOLIC_GAP',[A(['1'],['0','0','-1'],'>='),A(['-1'],['-1','0','1'],'>=')],truth=False)
case('BOUNDED_UNIVERSAL_TRUE',[A(['0'],['0','0','1'],'>=')],quantifier='FORALL',x=D('-1','1',True,True),y=D('-2','2',True,True),truth=True)
case('BOUNDED_UNIVERSAL_FALSE',[A(['1'],['0'],'>=')],quantifier='FORALL',x=D('-1','1',True,True),y=D('-2','2',True,True),truth=False)
case('NEGATED_TAUTOLOGY',[A(['0'],['1','0','1'],'<=')],expr=not_(atom(0)),quantifier='FORALL',truth=True)
case('NONZERO_X_AND_X_ZERO',[A(['0'],['0','1'],'!='),A(['0'],['0','1'],'=')],truth=False)

if __name__=='__main__':
    fixture_dir=ROOT/'M16_DELTA_ONLY/fixtures';evid=ROOT/'M16_DELTA_ONLY/evidence';
    fixture_dir.mkdir(parents=True,exist_ok=True)
    receipt_list=[];index=[]
    for name,source,expected in cases:
        (fixture_dir/(name.lower()+'.json')).write_bytes(p.canon(source))
        try:
            rec=p.produce(source)
            v=c.verify(rec)
            if not v.accepted:raise AssertionError((name,v))
            if rec['result']['truth']!=expected:raise AssertionError((name,rec['result'],expected))
            receipt_list.append({'source_id':name,'receipt':rec})
            status=str(expected)
            rows=len(rec['proof']['x_cells']);cells=sum(len(x['cells']) for x in rec['proof']['x_cells'])
        except p.Unknown as e:
            if expected!='UNKNOWN':raise AssertionError((name,'unexpected unknown',str(e)))
            status='UNKNOWN';rows=0;cells=0
        index.append({'source_id':name,'expected':status,'x_cells':rows,'bivariate_cells':cells})
    (evid/'M16_REFERENCE_RECEIPTS.json').write_bytes(p.canon({'schema':'agpm-m16-reference-receipts-v1','records':receipt_list}))
    (evid/'M16_CASE_INDEX.json').write_bytes(p.canon({'schema':'agpm-m16-case-index-v1','records':index}))
    print('M16_REFERENCE_BUILDER: PASS | sources=',len(cases),'accepted_receipts=',len(receipt_list),'unknown=',len(cases)-len(receipt_list),'total_bivariate_cells=',sum(x['bivariate_cells'] for x in index))
