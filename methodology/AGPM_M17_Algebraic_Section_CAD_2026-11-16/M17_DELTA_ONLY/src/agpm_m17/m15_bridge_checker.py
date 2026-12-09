"""Independent M15 crosscheck of M17's projection polynomial; no M17 producer."""
from __future__ import annotations
from . import independent_checker as m17
from . import _m15_checker_ref as m15
from . import _m16_checker_ref as b

def verify_bridge(m17_receipt, bridge):
    try:
        if not m17.verify(m17_receipt).accepted:raise ValueError('M17_SOURCE_NOT_ACCEPTED')
        b.strict(bridge,('schema','m17_source_sha256','m17_global_squarefree','m17_critical_root_count','m15_receipt','claimed_proved_global_cad'))
        if bridge['schema']!='agpm-m17-to-m15-projection-root-bridge-v1' or bridge['claimed_proved_global_cad'] is not False:
            raise ValueError('M15_BRIDGE_SCOPE_PROMOTION')
        if bridge['m17_source_sha256']!=m17_receipt['source_sha256'] or not b.typed_equal(bridge['m17_global_squarefree'],m17_receipt['proof']['global_squarefree']):
            raise ValueError('M17_PROJECTION_REFERENCE_CHANGED')
        n=len(m17_receipt['proof']['x_root_intervals'])
        if type(bridge['m17_critical_root_count']) is not int or bridge['m17_critical_root_count']!=n:raise ValueError('ROOT_COUNT_TAMPER')
        p=bridge['m15_receipt'];s=p['source']
        b.strict(s,('schema','source_id','variable','domain','atoms','formula','quantifier'))
        expect={'schema':'agpm-m15-univariate-source-v1','source_id':'M17_'+m17_receipt['source']['source_id'][:58],
          'variable':'x','domain':{'lower':None,'upper':None,'lower_closed':False,'upper_closed':False},
          'atoms':[{'coeffs':m17_receipt['proof']['global_squarefree'],'relation':'='}],
          'formula':{'atom':0},'quantifier':'EXISTS'}
        if not b.typed_equal(s,expect):raise ValueError('M15_SOURCE_NOT_EQUIVALENT')
        check=m15.verify(p)
        if not check.accepted:raise ValueError('M15_CHECKER_REJECTED_'+check.detail)
        if len(p['proof']['root_intervals'])!=n or p['result']['truth']!=(n>0):raise ValueError('INCONSISTENT_INDEPENDENT_ROOT_COUNT')
        return True,'M15_PROJECTION_ROOT_COUNT_CROSSCHECKED'
    except (ValueError,KeyError,TypeError,IndexError,ArithmeticError,ZeroDivisionError,RecursionError,AttributeError) as err:
        return False,str(err)
