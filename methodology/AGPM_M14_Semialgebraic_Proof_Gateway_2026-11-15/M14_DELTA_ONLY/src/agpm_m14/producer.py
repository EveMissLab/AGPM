"""Untrusted receipt constructor. Does not determine whether a certificate is valid."""
import hashlib
import json
from . import arith

SCHEMA = 'agpm-m14-semi-proof-receipt-v1'
SOURCE_SCHEMA = 'agpm-m14-semi-source-v1'
GUARDS = {'rh_proved':False,'grh_proved':False,'bsd_proved':False,
          'general_nonlinear_theorem':False,'lean_coq_checked':False,
          'complete_quantifier_elimination':False}
CLAIMS = {
 'GLOBAL_INCLUDED':'ALL_SOURCE_FEASIBLE_POINTS_PROJECT_INTO_TARGET',
 'GLOBAL_DISJOINT':'NO_SOURCE_FEASIBLE_POINT_PROJECTS_INTO_TARGET',
 'SOURCE_WITNESS':'EXPLICIT_RATIONAL_SOURCE_POINT_IN_TARGET',
 'INCLUSION_COUNTEREXAMPLE':'EXPLICIT_RATIONAL_SOURCE_POINT_OUTSIDE_TARGET'
}

def fingerprint(source):
    data=json.dumps(source,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return (json.dumps(obj,sort_keys=True,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')

def make(source,mode,proof):
    if mode not in CLAIMS:raise ValueError('MODE')
    return {'schema':SCHEMA,'source_sha256':fingerprint(source),
            'mode':mode,'claim':CLAIMS[mode],'proof':proof,'scope_guards':dict(GUARDS)}
