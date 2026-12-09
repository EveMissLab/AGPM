"""Create deterministic, paper-auditable M18 sources and receipts.
This is an untrusted candidate generator; acceptance is performed separately.
"""
from __future__ import annotations
import json,sys
from pathlib import Path
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from agpm_m18.producer import status,canonical
from agpm_m18.independent_checker import verify


def dom(lo=None,hi=None,lc=False,hc=False):
    return {'lower':None if lo is None else str(Q(lo)),'upper':None if hi is None else str(Q(hi)),
            'lower_closed':bool(lc),'upper_closed':bool(hc)}

def atom(b,a=(0,),c=(0,),rel='='):
    def values(z):return [str(Q(k)) for k in z]
    return {'b':values(b),'a':values(a),'c':values(c),'relation':rel}

def case(name,at,formula=None,q='EXISTS',dx=None,dy=None):
    if formula is None:formula={'atom':0}
    return {'schema':'agpm-m18-quadratic-fiber-source-v1','source_id':name,
            'variables':['x','y'],'domain':{'x':dx or dom(),'y':dy or dom()},
            'atoms':at,'formula':formula,'quantifier':q}

def both():return {'all':[{'atom':0},{'atom':1}]}

C=[]
# Distinct valid mathematical examples and exact positive/negative controls.
C += [
 case('CIRCLE_EQUAL',[atom((-1,0,1),(0,),(1,))]),
 case('CIRCLE_FORALL',[atom((-1,0,1),(0,),(1,),'>=')],q='FORALL'),
 case('DISK_EXISTS',[atom((-1,0,1),(0,),(1,),'<')]),
 case('SUM_SQUARES_FORALL',[atom((0,0,1),(0,),(1,),'>=')],q='FORALL'),
 case('SUM_SQUARES_NEGATIVE',[atom((0,0,1),(0,),(1,),'<')]),
 case('ELLIPSE_EQUAL',[atom((-2,0,1),(0,),(2,))]),
 case('PARABOLA_Y2_X',[atom((0,-1),(0,),(1,))]),
 case('NONREAL_QUADRATIC',[atom((1,0,1),(0,),(1,))]),
 case('PURE_Y_IRRATIONAL',[atom((-2,),(0,),(1,))]),
 case('PURE_Y_IRRATIONAL_FORALL',[atom((-2,),(0,),(1,),'>=')],q='FORALL'),
 case('CIRCLE_X_BOUND_CLOSED',[atom((-1,0,1),(0,),(1,))],dx=dom(1,2,True,False)),
 case('CIRCLE_X_BOUND_OPEN',[atom((-1,0,1),(0,),(1,))],dx=dom(1,2,False,False)),
 case('CIRCLE_Y_BOUND_CLOSED',[atom((-1,0,1),(0,),(1,))],dy=dom(1,2,True,False)),
 case('CIRCLE_Y_BOUND_OPEN',[atom((-1,0,1),(0,),(1,))],dy=dom(1,2,False,False)),
 case('CIRCLE_X_OUTSIDE',[atom((-1,0,1),(0,),(1,))],dx=dom(2,3,True,True)),
 case('DEGREE_DROP_TO_LINEAR',[atom((-1,),(1,),(0,1))]),
 case('DEGREE_DROP_TO_ZERO',[atom((0,),(0,-1),(0,1))]),
 case('NULLIFIED_AT_IRRATIONAL_X',[atom((-2,0,1),(0,),( -2,0,1))]),
 case('Y2_X_TWO_SIDES',[atom((0,-1),(0,),(1,))],dy=dom(0,None,True,False)),
 case('Y2_X_Y_STRICT',[atom((0,-1),(0,),(1,))],dy=dom(0,1,False,False)),
 case('Y2_X_NONNEG_Y',[atom((0,-1),(0,),(1,))],dx=dom(0,3,True,False),dy=dom(0,3,True,False)),
 case('Y2_X_FORALL_NONNEG',[atom((0,-1),(0,),(1,),'>=')],q='FORALL'),
 case('DUPLICATE_SIGNED_CURVES',[atom((0,-1),(0,),(1,)),atom((0,1),(0,),(-1,))],both()),
 case('PARABOLAS_DISJOINT',[atom((0,-1),(0,),(1,)),atom((-1,-1),(0,),(1,))],both()),
 case('TANGENT_QUADRATICS',[atom((0,-1),(0,),(1,)),atom((1,-1),(-2,),(1,))],both()),
 case('CIRCLE_AND_Y_ZERO',[atom((-1,0,1),(0,),(1,)),atom((0,),(1,))],both()),
 case('CIRCLE_AND_DIAGONAL',[atom((-1,0,1),(0,),(1,)),atom((0,-1),(1,))],both()),
 case('CIRCLE_PARABOLA_INTERSECTION',[atom((-1,0,1),(0,),(1,)),atom((0,-1),(0,),(1,))],both()),
 case('CIRCLE_PARABOLA_DISJOINT',[atom((-1,0,1),(0,),(1,)),atom((-2,0,1),(0,),(1,))],both()),
 case('X_ONLY_BOUNDARY_AT_IRR',[atom((0,-1),(0,),(1,)),atom((-2,0,1))],both()),
 case('X_ONLY_FALSE_FORALL',[atom((0,-1),(0,),(1,),'>=')],q='FORALL',dx=dom(-1,1,True,True)),
 case('IRRATIONAL_X_ZERO_ATOM',[atom((-2,0,1)),atom((-2,0,1),(0,),(1,))],both()),
 case('INNER_RING',[atom((-1,0,1),(0,),(1,),'>='),atom((-4,0,1),(0,),(1,),'<=')],both()),
 case('POSITIVE_CAP',[atom((-4,0,1),(0,),(1,),'<=')],dy=dom(0,1,True,False)),
 case('NONZERO_PARABOLA',[atom((0,-1),(0,),(1,),'!=')],q='FORALL'),
 case('PARTITION_WITH_OR',[atom((-1,0,1),(0,),(1,)),atom((0,-1),(0,),(1,))],{'any':[{'atom':0},{'atom':1}]}),
 case('PARTITION_WITH_NOT',[atom((-1,0,1),(0,),(1,))],{'not':{'atom':0}},q='FORALL'),
 case('SQUARE_NONNEG_ON_STRIP',[atom((0,0,1),(0,),(1,),'>=')],q='FORALL',dx=dom(-2,2,True,False),dy=dom(-1,1,True,True)),
]
# Under M18's explicit well-oriented policy, reject identically-zero
# generic discriminant and resultant rather than invent a proof.
UNKNOWN=[
 case('UNKNOWN_IDENTICAL_DISCRIMINANT',[atom((0,),(0,),(1,))]),
 case('UNKNOWN_GLOBAL_FACTOR_SHARED',[atom((0,-1),(1,-1),(1,)),atom((0,-2),(2,-1),(1,))],both()),
 case('UNKNOWN_REPEATED_QUADRATIC',[atom((1,),(2,),(1,))]),
]


def write(path,doc):
    path.write_bytes((json.dumps(doc,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode())

def main():
    (ROOT/'fixtures').mkdir(exist_ok=True)
    receipts=[];uns=[];errors=[]
    for source in C+UNKNOWN:
        name=source['source_id'];write(ROOT/'fixtures'/(name+'.json'),source)
        result=status(source)
        if result['status']=='CERTIFIED':
            verdict=verify(result['receipt'])
            if not verdict.accepted:errors.append((name,verdict.detail));continue
            receipts.append({'source_id':name,'receipt':result['receipt']})
        else:
            uns.append({'source_id':name,'status':result['status'],'reason':result['reason']})
    write(ROOT/'evidence/M18_REFERENCE_RECEIPTS.json',{'schema':'agpm-m18-reference-receipts-v1','cases':receipts})
    write(ROOT/'evidence/M18_UNKNOWN_RECEIPTS.json',{'schema':'agpm-m18-fail-closed-unknown-v1','cases':uns})
    print('M18 FIXTURES',len(C)+len(UNKNOWN),'ACCEPT',len(receipts),'UNKNOWN',len(uns),'ERROR',errors)
    print('UNKNOWN',[(s['source_id'],s['reason']) for s in uns])
    print('total roots',sum(len(s['receipt']['proof']['x_root_intervals']) for s in receipts))
    print('total cells',sum(sum(len(z['cells']) for z in s['receipt']['proof']['x_cells']) for s in receipts))

if __name__=='__main__':main()
