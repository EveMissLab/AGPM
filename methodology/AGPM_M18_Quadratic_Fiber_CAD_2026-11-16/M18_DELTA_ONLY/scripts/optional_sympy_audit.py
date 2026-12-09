"""Research cross-check only, not a required dependency or trusted checker."""
from __future__ import annotations
import json,sys
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parents[1]
import sympy as S
x=S.symbols('x')

def run():
    doc=json.loads((ROOT/'evidence/M18_REFERENCE_RECEIPTS.json').read_text('utf8'))
    rows=[]
    for item in doc['cases']:
        rec=item['receipt']; p=rec['proof']['critical_squarefree']
        expression=sum(S.Rational(F(v).numerator,F(v).denominator)*x**k for k,v in enumerate(p))
        independently=int(S.Poly(expression,x).count_roots(-S.oo,S.oo)) if len(p)>1 else 0
        expected=len(rec['proof']['x_root_intervals'])
        if independently!=expected:raise ValueError('SYMPY_REAL_ROOT_COUNT_MISMATCH '+item['source_id'])
        rows.append({'source_id':item['source_id'],'sympy_real_roots':independently,'m18_real_roots':expected})
    report={'schema':'agpm-m18-optional-sympy-audit-v1','sympy_version':S.__version__,'sources':len(rows),
       'total_real_roots':sum(z['sympy_real_roots'] for z in rows),'status':'ALL_ROOT_COUNTS_MATCH',
       'not_a_formal_proof':True,'rows':rows}
    (ROOT/'evidence/M18_OPTIONAL_SYMPY_AUDIT.json').write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf8')
    print('M18_SYMPY_AUDIT: PASS | cases='+str(len(rows))+' | total roots='+str(report['total_real_roots'])+' | research_falsification_only')

if __name__=='__main__':run()
