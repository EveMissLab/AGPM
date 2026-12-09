"""Optional extra reference root-count audit; SymPy NOT part of trusted M17 checker."""
from __future__ import annotations
from pathlib import Path
import json
from fractions import Fraction as Q
ROOT=Path(__file__).resolve().parents[1]
try:import sympy as sp
except ImportError:raise SystemExit('OPTIONAL_SYMPY_NOT_INSTALLED')
x=sp.Symbol('x')
source=json.loads((ROOT/'evidence/M17_REFERENCE_RECEIPTS.json').read_text('utf-8'))
records=[]
for row in source['cases']:
    receipt=row['receipt']; co=receipt['proof']['global_squarefree']
    p=sum((sp.Rational(Q(t).numerator,Q(t).denominator)*x**i for i,t in enumerate(co)),sp.Integer(0))
    exact_n=int(sp.Poly(p,x).count_roots(-sp.oo,sp.oo)) if sp.degree(p,x)>0 else 0
    recorded=len(receipt['proof']['x_root_intervals'])
    if recorded!=exact_n:raise SystemExit('SYMPY_CROSSCHECK_MISMATCH '+row['case_id'])
    records.append({'case_id':row['case_id'],'distinct_real_roots':exact_n})
report={'schema':'agpm-m17-optional-sympy-audit-v1','engine':f'SymPy {sp.__version__}',
        'proof_status':'INDEPENDENT_REFERENCE_FALSIFICATION_ONLY_NOT_A_FORMAL_PROOF',
        'case_count':len(records),'distinct_real_root_count':sum(e['distinct_real_roots'] for e in records),
        'results':records}
(ROOT/'evidence/M17_OPTIONAL_SYMPY_AUDIT.json').write_text(json.dumps(report,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n','utf-8')
print(f'M17_SYMPY_OPTIONAL: PASS | cases={len(records)} | root_counts_total={report["distinct_real_root_count"]} | no_trust_promotion=true')
