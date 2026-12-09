"""Separate executable entry point for *standalone* M26 theorem core exports.

The export checker has no access to the full graph receipt at verification time.
The graph's fingerprint only binds provenance; it is NOT a mathematical premise.
"""
from __future__ import annotations
from .independent_checker import audit_export,Verdict

def verify_export(doc):
    try:
        v=audit_export(doc)
        return Verdict(True,f'EXPORT_PASS | {v["proof_status"]} | nodes={v["count"]} | assumptions={len(v["assumption_ledger"])}',v['proof_status'])
    except (ValueError,TypeError,KeyError,IndexError,ArithmeticError,AssertionError,RecursionError,AttributeError) as e:
        return Verdict(False,'EXPORT_REJECT | '+str(e))
