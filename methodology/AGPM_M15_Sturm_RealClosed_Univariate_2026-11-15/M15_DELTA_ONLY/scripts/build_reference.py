"""Generate deterministic reference source fixtures and independently checked receipts."""
from pathlib import Path
import sys
import json
root=Path(__file__).resolve().parents[2]
delta=root/'M15_DELTA_ONLY'
sys.path.insert(0,str(delta/'src'))
from agpm_m15.producer import produce,canon
from agpm_m15.independent_checker import verify


def mk(name, polys, rels, mode='EXISTS',low=None,high=None,lc=False,uc=False,ast=None):
    polynomials=[{'coeffs':list(map(str,p)),'relation':rel} for p,rel in zip(polys,rels)]
    return {'schema':'agpm-m15-univariate-source-v1','source_id':name,
      'variable':'x','quantifier':mode,
      'domain':{'lower':low,'upper':high,'lower_closed':lc,'upper_closed':uc},
      'atoms':polynomials,'formula':ast if ast is not None else {'atom':0}}

CASES=[
 (mk('IRRATIONAL_EXISTS', [[-2,0,1]], ['=']), True),
 (mk('IRRATIONAL_FORALL', [[-2,0,1]], ['='],'FORALL'), False),
 (mk('NO_REAL_ROOT', [[1,0,1]], ['=']), False),
 (mk('NO_REAL_ROOT_UNIVERSAL', [[1,0,1]], ['>'],'FORALL'), True),
 (mk('ZERO_CONSTANT', [[0]], ['='],'FORALL'), True),
 (mk('NONZERO_CONSTANT', [[1]], ['=']), False),
 (mk('REPEATED_ROOT', [[1,-2,1]], ['=']), True),
 (mk('REPEATED_QUARTIC', [[1,0,-2,0,1]], ['=']), True),
 (mk('CUBIC_THREE_ROOTS', [[0,-1,0,1]], ['=']), True),
 (mk('HALFOPEN_EXCLUDES_RIGHT', [[-1,1]], ['='],low='0',high='1',lc=True), False),
 (mk('CLOSED_INCLUDES_RIGHT', [[-1,1]], ['='],low='0',high='1',lc=True,uc=True), True),
 (mk('OPEN_EXCLUDES_LEFT', [[0,1]], ['='],low='0',high='1',uc=True), False),
 (mk('CLOSED_INCLUDES_LEFT', [[0,1]], ['='],low='0',high='1',lc=True,uc=True), True),
 (mk('STRICT_END_CROSS', [[-1,0,1]], ['>'],'FORALL',low='1',lc=True), False),
 (mk('NONSTRICT_END_CROSS', [[-1,0,1]], ['>='],'FORALL',low='1',lc=True), True),
 (mk('HALFLINE_NONNEGATIVE', [[0,0,1]], ['>='],'FORALL',low='0',lc=True), True),
 (mk('IRRATIONAL_POSITIVE', [[-2,0,1],[0,1]], ['=','>'],ast={'all':[{'atom':0},{'atom':1}]}), True),
 (mk('IRRATIONAL_NEGATIVE_BLOCK', [[-2,0,1],[0,1]], ['=','>'],high='0',ast={'all':[{'atom':0},{'atom':1}]}), False),
 (mk('COMMON_ROOT_GCD', [[-1,0,1],[-1,1]], ['=','='],ast={'all':[{'atom':0},{'atom':1}]}),True),
 (mk('COMMON_ROOT_DISJOINT', [[-1,0,1],[1,1]], ['=','>'],low='0',ast={'all':[{'atom':0},{'atom':1}]}), True),
 (mk('OR_NEGATION', [[1,0,1],[-4,1]], ['=','>'],ast={'any':[{'atom':0},{'not':{'not':{'atom':1}}}]}),True),
 (mk('STRICT_GAP', [[-2,0,1]], ['<'],'FORALL',low='-1',high='1',lc=True,uc=True), True),
 (mk('EMPTY_SEMIALGEBRAIC', [[0,0,1]], ['<']),False),
 (mk('NONLINEAR_CUBIC_POSITIVE_TAIL', [[0,-1,0,1]], ['>'],low='2',lc=True),True),
 (mk('TWO_SEPARATED_RANGES', [[-4,0,1]], ['>'],'FORALL',low='-1',high='1',lc=True,uc=True),False),
 (mk('NO_UNBOUNDED_ESCAPE', [[0,0,1]], ['<'],low='2',lc=True),False),
 (mk('RATIONAL_ZERO_IN_INTERVAL', [[0,1]], ['='],low='-1/2',high='1/2',lc=False,uc=False),True),
 (mk('QUARTIC_ALWAYS_POSITIVE', [[3,0,2,0,1]], ['>'],'FORALL'),True),
 (mk('QUARTIC_TOUCHING_ZERO', [[0,0,1,0,1]], ['>'],'FORALL'),False),
 (mk('IRRATIONAL_ROOT_INTERVAL', [[-2,0,1]], ['='],low='1',high='3/2',lc=False,uc=False),True),
]

if __name__=='__main__':
    receipts=[];index=[]
    for src,expected in CASES:
        rec=produce(src)
        result=verify(rec)
        if not result.accepted or rec['result']['truth'] is not expected:
            raise RuntimeError(f'INVALID_REFERENCE {src["source_id"]}: {result} actual={rec["result"]["truth"]} expected={expected}')
        path=delta/'fixtures'/f'{src["source_id"].lower()}.json'
        path.write_bytes(canon({'source':src,'expected_truth':expected}))
        receipts.append(rec)
        index.append({'source_id':src['source_id'],'root_count':len(rec['proof']['root_intervals']),
                      'quantifier':src['quantifier'],'truth':expected})
    (delta/'evidence'/'M15_REFERENCE_RECEIPTS.json').write_bytes(canon({'schema':'agpm-m15-reference-suite-v1','receipts':receipts}))
    (delta/'evidence'/'M15_CASE_INDEX.json').write_bytes(canon({'schema':'agpm-m15-case-index-v1','cases':index}))
    print('M15_REFERENCE: PASS | sources=%d | receipts=%d | algebraic_root_cases=%d' % (len(index),len(receipts),sum(z['root_count']>0 for z in index)))
