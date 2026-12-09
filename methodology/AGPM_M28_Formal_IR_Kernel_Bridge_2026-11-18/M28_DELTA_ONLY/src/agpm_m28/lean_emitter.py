"""Untrusted Lean 4 source emitter for M26 typed DAGs.

All M25_NATIVE leaves are EXPLICIT hypotheses. Only the propositional
lifting DAG is proved by the emitted Lean theorem. No external math is inferred.
"""
from __future__ import annotations
import json
from .independent_checker import verify

NAMESPACE='AGPMFormalM28.Certificates'

def quote(s):
    if type(s) is not str:raise ValueError('EXPECTED_ASCII_STRING')
    if any(ord(x)>127 for x in s):raise ValueError('NONASCII_FORMAL_LITERAL')
    return json.dumps(s,ensure_ascii=True)

def literal(f):
    assert f['tag']=='literal'
    return '(Atom (⟨'+', '.join([quote(f['system']),quote(f['source_sha256']),
                  quote(f['quantifier']),('true' if f['value'] else 'false')])+ '⟩ : SourceLiteral))'

def prop(f):
    if f['tag']=='literal':return literal(f)
    if f['tag']=='implies':return '('+prop(f['antecedent'])+' → '+prop(f['consequent'])+')'
    if f['tag']=='and':return '('+' ∧ '.join(prop(p) for p in f['parts'])+')'
    raise ValueError('UNKNOWN_FORMULA')

def chained(ctx,assumptions,formula):
    return ' → '.join(['('+prop(assumptions[k])+')' for k in ctx]+[prop(formula)])

def build(leafs,goal):
    if not leafs:return goal
    return 'And.intro ('+leafs[0]+') ('+build(leafs[1:],goal)+')' if len(leafs)>2 else 'And.intro ('+leafs[0]+') ('+leafs[1]+')'

def projection(expr,idx,total):
    for i in range(idx):expr=f'(And.right {expr})'
    return expr if idx==total-1 else f'(And.left {expr})'

def generate(ir, export):
    if not verify(ir,export).accepted:raise ValueError('FORMAL_IR_NOT_INDEPENDENTLY_VERIFIED')
    nodes=ir['nodes']; n_by_id={n['id']:n for n in nodes}
    assumptions={}
    for n in nodes:
        if n['rule']=='ASSUME_LITERAL':assumptions[n['id']]=n['claim']['formula']
        elif n['rule']=='M25_NATIVE':
            orig=next(z for z in export['nodes'] if z['id']==n['id'])
            local=orig['payload']['root_claim']['open_assumptions']
            found={n['id']+'::'+z['id']:z['claim']['formula'] for z in orig['payload']['nodes'] if z['rule']=='ASSUME_M15' and z['id'] in local}
            if len(found)!=len(local):raise ValueError('UNRESOLVED_NATIVE_ASSUMPTIONS')
            assumptions.update(found)
    all_claims={n['id']:n['claim'] for n in nodes}
    theorem='m28_'+ir['case_id'].lower()
    lines=['-- GENERATED FROM M26 VERIFIED EXPORT; M25_NATIVE leaves are explicit hypotheses.',
           '-- SOURCE SEMANTICS OPAQUE. THIS IS NOT A PROOF OF M25 NUMERICAL FACTS.',
           'import AGPMFormalM28.Basic','',f'namespace {NAMESPACE}','',
           f'theorem {theorem}', '    (Atom : SourceLiteral → Prop)']
    for n in nodes:
        if n['rule']=='M25_NATIVE':
            c=n['claim']
            lines.append('    (native_'+n['id']+' : '+chained(c['open_assumptions'],assumptions,c['formula'])+')')
    claim=ir['root_claim'];lines.append('    : '+chained(claim['open_assumptions'],assumptions,claim['formula'])+' := by')
    for n in nodes:
        nid=n['id']; c=n['claim']; ctx=c['open_assumptions']; ctxloc={k:'h_'+str(i) for i,k in enumerate(ctx)}
        lines.append('  have n_'+nid+' : '+chained(ctx,assumptions,c['formula'])+' := by')
        if ctx: lines.append('    intro '+' '.join(ctxloc[k] for k in ctx))
        def use(dep, extra=None):
            target=all_claims[dep]['open_assumptions']; mapping={**ctxloc,**(extra or {})}
            if any(k not in mapping for k in target):raise ValueError('MISSING_FORMAL_PREMISE')
            if target:return '(n_'+dep+' '+' '.join(mapping[k] for k in target)+')'
            return 'n_'+dep
        rule=n['rule'];deps=n['deps']
        if rule=='M25_NATIVE':
            args=' '.join(ctxloc[k] for k in ctx)
            lines.append('    exact '+('native_'+nid+' '+args if args else 'native_'+nid))
        elif rule=='ASSUME_LITERAL':
            lines.append('    exact '+ctxloc[nid])
        elif rule=='ALIAS':
            lines.append('    exact '+use(deps[0]))
        elif rule=='AND_INTRO':
            elements=[use(d) for d in deps];lines.append('    exact '+build(elements,''))
        elif rule=='AND_ELIM':
            orig=all_claims[deps[0]]['formula'];idx=n['params']['index']
            lines.append('    exact '+projection(use(deps[0]),idx,len(orig['parts'])))
        elif rule=='IMPLIES_INTRO':
            aid=n['params']['assumption_id']
            lines.append('    intro h_discharge')
            lines.append('    exact '+use(deps[0],{aid:'h_discharge'}))
        elif rule=='MODUS_PONENS':
            lines.append('    exact ('+use(deps[0])+') ('+use(deps[1])+')')
        elif rule=='CONCORDANCE':
            lines.append('    exact (And.left (And.intro '+use(deps[0])+' '+use(deps[1])+'))')
        else:raise ValueError('UNSUPPORTED_LEAN_RULE')
    root=ir['m26_root']; rctx=claim['open_assumptions']
    if rctx: lines.append('  intro '+' '.join('hroot_'+str(i) for i in range(len(rctx))))
    lines.append('  exact '+ ('(n_'+root+' '+' '.join('hroot_'+str(i) for i in range(len(rctx)))+')' if rctx else 'n_'+root))
    lines.extend(['',f'#print axioms {theorem}','','end '+NAMESPACE,''])
    return '\n'.join(lines)
