"""Untrusted M18 witness producer. Results never trusted without checker."""
from __future__ import annotations
import json,hashlib
from . import engine
from .algebra import Incomplete

def canonical(o):return (json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')

def produce(source):
    proof,result=engine.build(source)
    return {'schema':engine.RECEIPT_SCHEMA,'source':source,
        'source_sha256':hashlib.sha256(canonical(source)).hexdigest(),
        'method':engine.METHOD,'proof':proof,'result':result,
        'scope_guards':dict(engine.GUARDS)}

def status(source):
    # Type/schema failure is rejection, not a mathematical UNKNOWN.
    try:engine.read_source(source)
    except (ValueError,TypeError,KeyError) as exc:
        return {'status':'REJECTED_SOURCE','reason':str(exc),'rh_proved':False,'general_cad':False}
    try:return {'status':'CERTIFIED','receipt':produce(source)}
    except (Incomplete,ValueError,ArithmeticError,ZeroDivisionError,OverflowError) as exc:
        return {'status':'UNKNOWN','reason':str(exc),'rh_proved':False,'general_cad':False}
