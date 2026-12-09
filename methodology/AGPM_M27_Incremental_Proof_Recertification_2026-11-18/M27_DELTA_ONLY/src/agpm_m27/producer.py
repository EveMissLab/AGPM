"""Untrusted M27 version-diff producer; checker NEVER imports this module.

Producer may use the checker as an oracle to build candidate ledgers. Its output
is not trusted and must be checked by a different import path and process.
"""
from __future__ import annotations
from . import independent_checker as ic

def make(before,after):
    ic.trusted_epoch()
    ic._old_graph_proof(before)
    ic._validate_new_envelope(after,before)
    diff,ledger,result=ic._audit_new_nodes(before,after)
    doc={'schema':ic.SCHEMA,'method':ic.METHOD,'parent_commit':ic.PARENT,
         'trust_epoch':ic.TRUST_EPOCH,'before':before,'after':after,
         'diff':diff,'reuse_ledger':ledger,'result':result,'scope_guards':dict(ic.GUARDS)}
    doc['receipt_sha256']=ic.sha(doc)
    return doc

def status(before,after):
    try:return {'status':'CERTIFIED','receipt':make(before,after)}
    except (ValueError,TypeError,KeyError,ArithmeticError,IndexError,AssertionError,
            RecursionError,OverflowError,ZeroDivisionError,AttributeError,OSError) as err:
        return {'status':'UNKNOWN','reason':str(err)}
