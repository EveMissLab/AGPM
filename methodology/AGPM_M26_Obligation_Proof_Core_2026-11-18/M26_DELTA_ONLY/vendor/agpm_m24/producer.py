"""UNTRUSTED M24 graph constructor, all claims must be recomputed by checker."""
from __future__ import annotations
from hashlib import sha256
from agpm_m22.producer import status as status22
from agpm_m23.producer import status as status23
from agpm_m24.semantics import embed,canonical
from . import independent_checker as ck

class Unknown(Exception):pass

def _node(id_,rule,deps,receipt,params,claim):
    return {'id':id_,'rule':rule,'deps':deps,'receipt':receipt,'params':params,'claim':claim}


def make(m22_source,mode,graph_id='M24_BRIDGE_EXAMPLE',grid_x=None,witness=None):
    src23=embed(m22_source,grid_x)
    out22=status22(m22_source)
    if out22['status']!='CERTIFIED':raise Unknown('M22_PARENT_'+out22['status']+':'+out22.get('reason',''))
    out23=status23(src23,mode=mode,witness=witness)
    if out23['status']!='CERTIFIED':raise Unknown('M23_PARENT_'+out23['status']+':'+out23.get('reason',''))
    r22=out22['receipt'];r23=out23['receipt']
    if not ck.native22(r22) or not ck.native23(r23):raise Unknown('UPSTREAM_CHECKER_REJECT')
    c22=ck.native22(r22);c23=ck.native23(r23)
    if c23['kind']=='M23_POINTWISE_EQUIVALENCE':raise Unknown('PROJECT_MODE_CANNOT_SUPPORT_EXISTENTIAL')
    if c23['kind'] not in ('M23_ALL_BASE_EXISTS','M23_NONEMPTY'):raise Unknown('NO_M23_EXISTENTIAL_WITNESS')
    val=c23['value']; truth=c22['value']
    if val is not truth:raise Unknown('NATIVE_M22_AND_M23_DISAGREE')
    nodes=[_node('L22','M22_NATIVE',[],r22,None,c22),
           _node('L23','M23_NATIVE',[],r23,None,c23),
           _node('PULL','M23_TO_M22_EXISTS',['L22','L23'],None,None,c22),
           _node('PUSH','M22_TO_M23_NONEMPTY',['L22','L23'],None,None,
                 {'kind':'M23_NONEMPTY','source_sha256':c23['source_sha256'],'value':truth}),
           _node('JOIN','EXISTENTIAL_CONCORDANCE',['L22','L23','PULL','PUSH'],None,None,
                 {'kind':'M24_CROSS_VERIFIED_EXISTENTIAL','m22_source_sha256':c22['source_sha256'],
                  'm23_source_sha256':c23['source_sha256'],'value':truth,'concordant':True})]
    rec={'schema':ck.SCHEMA,'method':ck.METHOD,'parent_commit':ck.PARENT,'graph_id':graph_id,
         'nodes':nodes,'root':'JOIN','root_claim':nodes[-1]['claim'],'scope_guards':dict(ck.GUARDS)}
    rec['graph_sha256']=sha256(canonical(rec)).hexdigest()
    return rec


def status(m22_source,mode,graph_id='M24_BRIDGE_EXAMPLE',grid_x=None,witness=None):
    try:
        rec=make(m22_source,mode,graph_id,grid_x,witness)
        if not ck.verify(rec).accepted:raise Unknown('INDEPENDENT_REJECTION')
        return {'status':'CERTIFIED','receipt':rec}
    except (ValueError,TypeError,KeyError,OverflowError,ArithmeticError,RecursionError,ZeroDivisionError,Unknown) as exc:
        return {'status':'UNKNOWN','reason':str(exc),'general_cad':False}


def compose_independent(graphs,graph_id='M24_MULTI_SOURCE_CONJUNCTION'):
    """Conjunction of *independent* certified existential propositions only."""
    if type(graphs) is not list or not 2<=len(graphs)<=8:
        raise ValueError('COMPOSITE_GRAPH_COUNT')
    bundles=[];ids=[]
    for i,g in enumerate(graphs):
        if not ck.verify(g).accepted or g['root_claim']['kind']!='M24_CROSS_VERIFIED_EXISTENTIAL':
            raise ValueError('UNTRUSTED_OR_NONEXISTENTIAL_SUBGRAPH')
        bundles.append((g['root_claim']['m22_source_sha256'],i,g))
    bundles.sort(key=lambda item:item[0])
    if len(set(x[0] for x in bundles))!=len(bundles):
        raise ValueError('REPEATED_SOURCE_IN_CONJUNCTION')
    nodes=[];rids=[]
    for j,(_,_,graph) in enumerate(bundles):
        ren={n['id']:f'G{j}_{n["id"]}' for n in graph['nodes']}
        for n in graph['nodes']:
            nodes.append(_node(ren[n['id']],n['rule'],[ren[d] for d in n['deps']],n['receipt'],n['params'],n['claim']))
        rids.append(ren[graph['root']])
    if len(nodes)+1>32:raise ValueError('COMPOSITE_NODE_BUDGET')
    claim={'kind':'M24_INDEPENDENT_CONJUNCTION',
           'sources':[x[0] for x in bundles],
           'all_exist':all(x[2]['root_claim']['value'] is True for x in bundles),
           'all_verified':True}
    nodes.append(_node('FINAL','CONJUNCT_INDEPENDENT',rids,None,None,claim))
    rec={'schema':ck.SCHEMA,'method':ck.METHOD,'parent_commit':ck.PARENT,'graph_id':graph_id,
         'nodes':nodes,'root':'FINAL','root_claim':claim,'scope_guards':dict(ck.GUARDS)}
    rec['graph_sha256']=sha256(canonical(rec)).hexdigest()
    if not ck.verify(rec).accepted:raise Unknown('COMPOSITE_CHECKER_REJECT')
    return rec
