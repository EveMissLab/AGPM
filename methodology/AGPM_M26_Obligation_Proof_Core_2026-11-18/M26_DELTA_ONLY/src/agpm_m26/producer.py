"""UNTRUSTED M26 proof DAG assembly; checker never imports this module.

The builder uses transparent, local sequent rules. It does not confer any
mathematical validity on a node; the independent checker recomputes all data.
"""
from __future__ import annotations
from hashlib import sha256
import re
from agpm_m24.semantics import canonical
from .independent_checker import SCHEMA,METHOD,PARENT,GUARDS,EXPORT_SCHEMA


def hashobj(v):return sha256(canonical(v)).hexdigest()


class Builder:
    def __init__(self,graph_id):
        if not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,63}',graph_id):raise ValueError('GRAPH_ID')
        self.name=graph_id;self.nodes=[];self.sequents={};self.hyp={}

    def _add(self,nid,rule,deps,payload,params,f,ctx):
        if nid in self.sequents:raise ValueError('REPEATED_ID')
        for x in deps:
            if x not in self.sequents:raise ValueError('FORWARD_DEP')
        cl={'formula':f,'open_assumptions':sorted(ctx)}
        self.nodes.append({'id':nid,'rule':rule,'deps':deps,'payload':payload,'params':params,'claim':cl})
        self.sequents[nid]=cl
        return nid

    def native(self,nid,doc):
        f=doc['root_claim']['formula'];local=doc['root_claim']['open_assumptions'];scope={}
        for r in doc['nodes']:
            if r['rule']=='ASSUME_M15' and r['id'] in local:scope[nid+'::'+r['id']]=r['claim']['formula']
        if len(scope)!=len(local):raise ValueError('MISSING_M25_LOCAL_ASSUMPTION')
        self.hyp.update(scope)
        return self._add(nid,'M25_NATIVE',[],doc,None,f,set(scope))

    def assume(self,nid,atom):
        self.hyp[nid]=atom
        return self._add(nid,'ASSUME_LITERAL',[],atom,None,atom,{nid})

    def alias(self,nid,dep):
        c=self.sequents[dep]
        return self._add(nid,'ALIAS',[dep],None,None,c['formula'],c['open_assumptions'])

    def conj(self,nid,deps):
        c=[self.sequents[x] for x in deps]
        f={'tag':'and','parts':[q['formula'] for q in c]}
        return self._add(nid,'AND_INTRO',deps,None,None,f,set().union(*(set(z['open_assumptions']) for z in c)))

    def select(self,nid,dep,i):
        c=self.sequents[dep]
        return self._add(nid,'AND_ELIM',[dep],None,{'index':i},c['formula']['parts'][i],c['open_assumptions'])

    def implies(self,nid,dep,hyp):
        c=self.sequents[dep]
        if hyp not in c['open_assumptions'] or hyp not in self.hyp:raise ValueError('NOT_OPEN')
        f={'tag':'implies','antecedent':self.hyp[hyp],'consequent':c['formula']}
        return self._add(nid,'IMPLIES_INTRO',[dep],None,{'assumption_id':hyp},f,set(c['open_assumptions'])-{hyp})

    def mp(self,nid,impl,fact):
        a,b=self.sequents[impl],self.sequents[fact]
        if a['formula']['tag']!='implies' or a['formula']['antecedent']!=b['formula']:
            raise ValueError('MP_WRONG_PREMISE')
        return self._add(nid,'MODUS_PONENS',[impl,fact],None,None,a['formula']['consequent'],
                         set(a['open_assumptions'])|set(b['open_assumptions']))

    def concord(self,nid,left,right):
        a,b=self.sequents[left],self.sequents[right]
        if a['formula']!=b['formula']:raise ValueError('CONCORDANCE_WRONG')
        return self._add(nid,'CONCORDANCE',[left,right],None,None,a['formula'],
                         set(a['open_assumptions'])|set(b['open_assumptions']))

    def finish(self,root):
        if root not in self.sequents:raise ValueError('MISSING_ROOT')
        result=self.sequents[root];status='CONDITIONAL' if result['open_assumptions'] else 'CLOSED'
        ledger=[{'id':k,'formula':self.hyp[k]} for k in result['open_assumptions']]
        base={'schema':SCHEMA,'method':METHOD,'parent_commit':PARENT,'graph_id':self.name,
              'nodes':self.nodes,'root':root,'scope_guards':dict(GUARDS)}
        graph_sha=hashobj(base)
        needed={root};pending=[root];by_id={n['id']:n for n in self.nodes}
        while pending:
            for d in by_id[pending.pop()]['deps']:
                if d not in needed:needed.add(d);pending.append(d)
        core=[n for n in self.nodes if n['id'] in needed]
        export={'schema':EXPORT_SCHEMA,'method':METHOD,'parent_commit':PARENT,
                'parent_graph_sha256':graph_sha,'nodes':core,'root':root,
                'root_claim':result,'proof_status':status,'assumption_ledger':ledger,
                'minimality':'EXACT_FIXED_DEPENDENCY_ANCESTOR_CLOSURE','scope_guards':dict(GUARDS)}
        export['export_sha256']=hashobj(export)
        return {**base,'root_claim':result,'proof_status':status,'assumption_ledger':ledger,
                'export':export,'graph_sha256':graph_sha}


def status(build_fn,graph_id):
    from .independent_checker import verify
    try:
        b=Builder(graph_id);build_fn(b);root=b.nodes[-1]['id'];rec=b.finish(root)
        v=verify(rec)
        if not v.accepted:raise ValueError(v.detail)
        return {'status':'CERTIFIED','receipt':rec}
    except (ValueError,TypeError,KeyError,IndexError,RecursionError,ArithmeticError) as e:
        return {'status':'UNKNOWN','reason':str(e)}
