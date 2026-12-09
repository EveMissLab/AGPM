"""Untrusted M25 graph construction. Verification is independent and fail-closed."""
from __future__ import annotations
from hashlib import sha256
from agpm_m13 import producer as p13
from agpm_m15 import producer as p15
from agpm_m22 import producer as p22
from agpm_m24 import producer as p24
from agpm_m24.semantics import canonical
from . import independent_checker as ck
from .semantics import (m15_to_m22,m15_to_m13,literal,source_hash15,source_hash22,hash13)

class Unknown(Exception):pass


def _node(nid,rule,deps,receipt,params,formula,ctx=()):
    return {'id':nid,'rule':rule,'deps':deps,'receipt':receipt,'params':params,
            'claim':{'formula':formula,'open_assumptions':sorted(ctx)}}


def make(source,graph_id='M25_DEMO',style='CLOSED',m24_mode=None,m24_witness=None,
         m13_mode=None,m13_proof=None,hypothesis_value=None):
    if style not in ('CLOSED','IMPLICATION','CONDITIONAL'):raise ValueError('STYLE_SCOPE')
    s22=m15_to_m22(source)
    r15=p15.produce(source)
    if not ck.native15(r15):raise Unknown('M15_REJECTED')
    r22=p22.status(s22)
    if r22['status']!='CERTIFIED':raise Unknown('M22_'+r22.get('reason',r22['status']))
    r22=r22['receipt']
    if not ck.native22(r22):raise Unknown('M22_REJECTED')
    signed=r15['result']['truth']
    assumed=signed if hypothesis_value is None else hypothesis_value
    if type(assumed) is not bool:raise ValueError('ASSUMED_POLARITY_TYPE')
    a15=literal('M15',source_hash15(source),source['quantifier'],assumed)
    val15=literal('M15',source_hash15(source),source['quantifier'],signed)
    a22=literal('M22',source_hash22(s22),source['quantifier'],assumed)
    val22=literal('M22',source_hash22(s22),source['quantifier'],signed)
    nodes=[_node('H','ASSUME_M15',[],None,{'source':source,'value':assumed},a15,['H']),
           _node('T','M15_TO_M22',['H'],None,{'m15_source':source,'target_source':s22},a22,['H']),
           _node('N15','M15_NATIVE',[],r15,None,val15,[])]
    if style in ('IMPLICATION','CONDITIONAL'):
        a={'tag':'and','parts':[a22,val15]}
        nodes.append(_node('A','AND_INTRO',['T','N15'],None,None,a,['H']))
        if style=='IMPLICATION':
            closed={'tag':'implies','antecedent':a15,'consequent':a}
            nodes.append(_node('FINAL','IMPLIES_INTRO',['A'],None,{'assumption_id':'H'},closed,[]))
            root='FINAL'
        else:root='A'
    else:
        if assumed!=signed:raise Unknown('CLOSED_GRAPH_ASSUMPTION_NOT_DISCHARGEABLE')
        impl={'tag':'implies','antecedent':a15,'consequent':a22}
        nodes.extend([
         _node('IMPL','IMPLIES_INTRO',['T'],None,{'assumption_id':'H'},impl,[]),
         _node('MP','MODUS_PONENS',['IMPL','N15'],None,None,val22,[]),
         _node('N22','M22_NATIVE',[],r22,None,val22,[]),
         _node('C22','CONCORDANCE',['MP','N22'],None,None,val22,[])
        ])
        last='C22'
        if m24_mode is not None:
            g=p24.status(s22,m24_mode,graph_id='SUB_'+graph_id,witness=m24_witness)
            if g['status']!='CERTIFIED':raise Unknown('M24_'+g.get('reason',g['status']))
            old=g['receipt']
            if not ck.native24(old):raise Unknown('M24_REJECTED')
            nodes.extend([_node('N24','M24_NATIVE',[],old,None,val22,[]),
                          _node('C24','CONCORDANCE',[last,'N24'],None,None,val22,[])])
            last='C24'
        if m13_mode is not None:
            src13=m15_to_m13(source)
            r13=p13.make_receipt(src13,m13_mode,m13_proof)
            if not ck.native13(r13,src13):raise Unknown('M13_REJECTED')
            v13=literal('M13',hash13(src13),'EXISTS',signed)
            nodes.extend([
                _node('N13','M13_NATIVE',[],r13,{'source':src13},v13,[]),
                _node('F13','M13_TO_M15',['N13'],None,{'m15_source':source,'target_source':src13},val15,[]),
                _node('C13','CONCORDANCE',['N15','F13'],None,None,val15,[]),
            ])
            duo={'tag':'and','parts':[val22,val15]}
            nodes.append(_node('FINAL','AND_INTRO',[last,'C13'],None,None,duo,[]))
            last='FINAL'
        root=last
    proof_status='CLOSED' if style!='CONDITIONAL' else 'CONDITIONAL'
    rec={'schema':ck.SCHEMA,'method':ck.METHOD,'parent_commit':ck.PARENT,'graph_id':graph_id,
         'nodes':nodes,'root':root,'root_claim':nodes[-1]['claim'],
         'proof_status':proof_status,'scope_guards':dict(ck.GUARDS)}
    if root!=nodes[-1]['id']:raise ValueError('ROOT_MUST_BE_FINAL_NODE')
    rec['graph_sha256']=sha256(canonical(rec)).hexdigest()
    v=ck.verify(rec)
    if not v.accepted:raise Unknown('INDEPENDENT_CHECKER_REJECTED: '+v.detail)
    return rec


def status(source,**kwargs):
    try:return {'status':'CERTIFIED','graph':make(source,**kwargs)}
    except (Unknown,ValueError,KeyError,TypeError,ArithmeticError,OverflowError,RecursionError,IndexError,ZeroDivisionError) as e:
        return {'status':'UNKNOWN','reason':str(e)}
