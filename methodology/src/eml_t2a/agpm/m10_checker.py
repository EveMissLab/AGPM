"""AGPM-M10 independent multi-fiber affine tree certificate checker.

Never imports m10_tree: re-parses source and rebuilds every admissible plan,
all exact rational elimination steps and synthetic cost metrics. Historical
M5 geometry is checked by its separate checker through the M7 adapter.
"""
from __future__ import annotations
import json
from dataclasses import dataclass
from fractions import Fraction as Q
from itertools import permutations,product
from .m1_formula import decode,encode,validate_expr
from .m3_types import parse_cell
from .m7_checker import _q,_whole,_nothing,_at_point,_check_m5

SCHEMA='agpm-m10-affine-multi-fiber-quantifier-tree-v1'
SCOPE='BOUNDED_RATIONAL_AFFINE_2_TO_4_CONTINUOUS_FIBERS_NO_RH'
CLAIMS={'PROJECT':'EXACT_BOUNDED_PREFIX_PROJECTION_ONLY',
        'ALL_BASE':'ALL_BASE_PREFIX_PROVED',
        'NO_BASE':'ALL_BASE_PREFIX_IMPOSSIBLE_PROVED',
        'SOURCE_POINT':'EXISTS_BASE_PREFIX_PROVED',
        'EXPLICIT_TUPLE':'EXISTS_EXPLICIT_ALL_E_FIBERS_PROVED'}

@dataclass(frozen=True)
class M10Verification:
    accepted:bool
    verdict:str
    detail:str


def _is_dict(value,keys):
    return type(value) is dict and set(value.keys())==set(keys)


def _interval(inp):
    if type(inp) is not list or len(inp)!=2:raise ValueError('interval format invalid')
    a,b=(_q(z) for z in inp)
    if not a<b or list(map(str,(a,b)))!=inp:raise ValueError('noncanonical half-open interval')
    return a,b


def _input(source):
    required=('base_axes','fiber_intervals','formula','microcells','constraints','pi_terms','quantified_axes')
    if not _is_dict(source,required):raise ValueError('source shape invalid')
    if source['quantified_axes']!='CONTINUOUS_REAL_HALF_OPEN_SOURCE_ORDER':
        raise ValueError('unlicensed fiber type')
    boxes=source['base_axes']
    if type(boxes) is not list or not 2<=len(boxes)<=4:raise ValueError('base dimension')
    box=tuple(_interval(b) for b in boxes)
    fib=source['fiber_intervals']
    if type(fib) is not list or not 2<=len(fib)<=4:raise ValueError('fiber count invalid')
    intervals=tuple(_interval(v) for v in fib)
    formula=decode(source['formula']);validate_expr(formula,2)
    if encode(formula)!=source['formula']:raise ValueError('noncanonical formula')
    cells=source['microcells']
    if type(cells) is not list or not 1<=len(cells)<=8 or \
       [parse_cell(c).record() for c in cells]!=cells:
        raise ValueError('microcell source invalid')
    raw=source['constraints'];parsed=[]
    if type(raw) is not list or not 1<=len(raw)<=12:raise ValueError('source row count invalid')
    for item in raw:
        if not _is_dict(item,('coeffs','bias','relation')) or \
           type(item['coeffs']) is not list or len(item['coeffs'])!=len(box)+len(intervals):
            raise ValueError('source affine record incorrect')
        a=tuple(_q(x) for x in item['coeffs']);b=_q(item['bias']);rel=item['relation']
        if [str(v) for v in a]!=item['coeffs'] or str(b)!=item['bias'] or \
           type(rel) is not str or rel not in ('lt','le'):
            raise ValueError('source rational not canonical')
        parsed.append((a,b,rel))
    terms=source['pi_terms']
    if type(terms) is not int or not 1<=terms<=32:raise ValueError('pi precision not valid')
    return box,intervals,parsed


def _all_orders(prefix):
    runs=[];index=0
    while index<len(prefix):
        nxt=index+1
        while nxt<len(prefix) and prefix[index]==prefix[nxt]:nxt+=1
        runs.append(tuple(range(index,nxt)));index=nxt
    return tuple(tuple(p for run in pair for p in run)
                 for pair in product(*(tuple(permutations(run)) for run in runs)))


def _protected(v):
    if max(v.numerator.bit_length(),v.denominator.bit_length())>512:
        raise ValueError('M10 row rational bit budget exceeded')
    return v


def _out(a,b,rel,origin):
    return {'coeffs':[str(_protected(t)) for t in a],
            'bias':str(_protected(b)),'relation':rel,'origin':origin}


def _one_exists(current,interval,axis):
    # This implementation reconstructs lower/upper comparisons separately.
    d=len(current[0][0])-1
    lower=[([Q(0)]*d,interval[0],False,'DOMAIN_'+str(axis)+'_LOW')]
    upper=[([Q(0)]*d,interval[1],True,'DOMAIN_'+str(axis)+'_HIGH')]
    unchanged=[]
    for i,(a,b,rel) in enumerate(current):
        last=a[-1]
        if last==0:
            unchanged.append(_out(a[:-1],b,rel,{'source':'INPUT_'+str(i)}))
        else:
            item=([_protected(-v/last) for v in a[:-1]],
                  _protected(-b/last),rel=='lt','INPUT_'+str(i))
            if last<0:lower.append(item)
            else:upper.append(item)
    output=unchanged[:]
    for lweights,lconst,lstrict,lfrom in lower:
        for uweights,uconst,ustrict,ufrom in upper:
            output.append(_out([_protected(l-r) for l,r in zip(lweights,uweights)],
                               _protected(lconst-uconst),'lt' if lstrict or ustrict else 'le',
                               {'lower':lfrom,'upper':ufrom}))
            if len(output)>400:raise ValueError('row budget exceeded')
    return output,len(lower)*len(upper)


def _one_forall(current,interval,axis):
    output=[]
    for i,(coeff,bias,rel) in enumerate(current):
        last=coeff[-1]
        if last<0:
            new_bias=_protected(bias+last*interval[0]);new_rel=rel;edge='CLOSED_LOW'
        elif last>0:
            new_bias=_protected(bias+last*interval[1]);new_rel='le';edge='OPEN_HIGH'
        else:
            new_bias=bias;new_rel=rel;edge='INDEPENDENT'
        output.append(_out(coeff[:-1],new_bias,new_rel,
                           {'source':'INPUT_'+str(i),'edge':edge}))
        if len(output)>400:raise ValueError('row budget exceeded')
    return output,0


def _step_stats(recs):
    return sum(sum(abs(Q(q).numerator).bit_length()+Q(q).denominator.bit_length()
                   for q in rec['coeffs']+[rec['bias']]) for rec in recs)


def _run_one(rows,intervals,prefix,plan,d):
    current=[(tuple(a[:d])+tuple(a[d+i] for i in plan),b,rel) for a,b,rel in rows]
    stages=[];summed=peak=bit_sum=pair_sum=0
    for i in plan[::-1]:
        if prefix[i]=='E':output,npairs=_one_exists(current,intervals[i],i);rule='FM_EXISTS'
        else:output,npairs=_one_forall(current,intervals[i],i);rule='ENDPOINT_FORALL'
        stages.append({'axis':i,'quantifier':prefix[i],'rule':rule,'rows':output})
        summed+=len(output);peak=max(peak,len(output));bit_sum+=_step_stats(output)
        pair_sum+=npairs
        current=[(tuple(Q(z) for z in x['coeffs']),Q(x['bias']),x['relation']) for x in output]
    metrics={'total_rows':summed,'peak_rows':peak,'coefficient_bits':bit_sum,'fm_pairs':pair_sum}
    return stages,metrics


def _all_summaries(rows,intervals,prefix,d):
    summaries=[];traces={}
    for permutation in _all_orders(prefix):
        try:
            computed,metrics=_run_one(rows,intervals,prefix,permutation,d)
            traces[permutation]=computed
            summaries.append({'order':list(permutation),'status':'EXACT','cost':metrics})
        except ValueError as exc:
            if 'budget' not in str(exc):raise
            summaries.append({'order':list(permutation),'status':'BUDGET_EXCEEDED','cost':None})
    passing=[s for s in summaries if s['status']=='EXACT']
    if not passing:return summaries,None,None
    winning=min(passing,key=lambda s:(s['cost']['total_rows'],s['cost']['peak_rows'],
                                      s['cost']['coefficient_bits'],tuple(s['order'])))
    order=tuple(winning['order'])
    return summaries,list(order),traces[order]


def _expected_transport(k):
    return {'kind':'SYMBOLIC_H_ON_SOURCE_FIRST_TWO_AXES_ONLY',
            'fiber_count':k,'target_numeric_coordinates':None,
            'native_inner_microcell':'NOT_CERTIFIED','added_boundary_witness':False,
            'rh_claim':False,'lean_checked':False}


def _no_tree(node,source,box,projected,max_depth,count):
    count[0]+=1
    if count[0]>31 or type(node) is not dict:return False
    if _is_dict(node,('rule','index')) and node['rule']=='PROJECTED_ROW_FALSE':
        index=node['index']
        if type(index) is not int or not 0<=index<len(projected):return False
        r=projected[index];coeff=tuple(Q(v) for v in r['coeffs'])
        return _nothing(coeff,Q(r['bias']),r['relation'],box)
    if _is_dict(node,('rule','m5')) and node['rule']=='GEOMETRY_EMPTY':
        return _check_m5(node['m5'],source,box,'EMPTY_PROVED')
    if _is_dict(node,('rule','axis','cut','left','right')) and node['rule']=='SOURCE_SPLIT_NO':
        if max_depth==0:return False
        axis=node['axis']
        if type(axis) is not int or not 0<=axis<len(box):return False
        cut=_q(node['cut']);a,b=box[axis]
        if not a<cut<b:return False
        lbox=list(box);rbox=list(box);lbox[axis]=(a,cut);rbox[axis]=(cut,b)
        return (_no_tree(node['left'],source,tuple(lbox),projected,max_depth-1,count)
                and _no_tree(node['right'],source,tuple(rbox),projected,max_depth-1,count))
    return False


def verify_m10_certificate(doc)->M10Verification:
    try:
        if not _is_dict(doc,('schema','scope','source','prefix','mode','search_depth','plans',
                             'selected_order','stages','claim','proof','witness','transport','assurance')):
            raise ValueError('M10 record fields invalid')
        if doc['schema']!=SCHEMA or doc['scope']!=SCOPE or \
           doc['assurance']!='BOUNDED_EXACT_PAPER_RULES_NOT_MACHINE_FORMALIZED':
            raise ValueError('M10 unsupported version')
        if len(json.dumps(doc,ensure_ascii=False))>1_400_000:
            raise ValueError('M10 record budget exceeded')
        box,intervals,rows=_input(doc['source'])
        prefix=doc['prefix'];mode=doc['mode'];depth=doc['search_depth'];k=len(intervals)
        if type(prefix) is not str or len(prefix)!=k or any(x not in 'EA' for x in prefix):
            raise ValueError('M10 prefix invalid')
        if type(mode) is not str or mode not in CLAIMS or \
           type(depth) is not int or not 0<=depth<=2:
            raise ValueError('M10 mode/depth invalid')
        if doc['transport']!=_expected_transport(k):
            raise ValueError('M10 target coordinates and geometry not certified')
        summaries,selected,stages=_all_summaries(rows,intervals,prefix,len(box))
        if doc['plans']!=summaries or doc['selected_order']!=selected or doc['stages']!=stages:
            raise ValueError('M10 selected plan, costs or stages fail independent replay')
        claim=doc['claim'];p=doc['proof'];w=doc['witness']
        if claim=='UNKNOWN':
            if p is not None or w is not None:
                raise ValueError('UNKNOWN cannot carry proof/witness')
            return M10Verification(True,'UNRESOLVED_ONLY','in-scope reduction; region not certified')
        if claim!=CLAIMS[mode] or stages is None:
            raise ValueError('M10 unlicensed proof claim or missing derivation')
        projected=stages[-1]['rows'];valid=False
        if mode=='PROJECT':
            valid=w is None and _is_dict(p,('rule',)) and p['rule']=='EXACT_QUANTIFIER_TREE_IDENTITY'
        elif mode=='ALL_BASE':
            valid=(w is None and _is_dict(p,('rule','m5'))
                   and p['rule']=='ALL_SOURCE_TREE_FULL'
                   and _check_m5(p['m5'],doc['source'],box,'FULL_PROVED')
                   and all(_whole(tuple(Q(x) for x in row['coeffs']),Q(row['bias']),row['relation'],box)
                           for row in projected))
        elif mode=='NO_BASE':
            valid=w is None and _no_tree(p,doc['source'],box,projected,depth,[0])
        elif mode=='SOURCE_POINT':
            if _is_dict(w,('base',)) and _is_dict(p,('rule','m5')) and \
               p['rule']=='SOURCE_POINT_TREE_WITNESS' and type(w['base']) is list and \
               len(w['base'])==len(box):
                v=tuple(_q(a) for a in w['base'])
                valid=(all(a<=x<b for x,(a,b) in zip(v,box))
                       and _check_m5(p['m5'],doc['source'],box,'WITNESS_PROVED',v)
                       and all(_at_point(tuple(Q(c) for c in row['coeffs']),Q(row['bias']),
                                         row['relation'],v) for row in projected))
        elif mode=='EXPLICIT_TUPLE' and prefix=='E'*k:
            if _is_dict(w,('base','fibers')) and _is_dict(p,('rule','m5')) and \
               p['rule']=='EXPLICIT_ALL_E_TUPLE' and type(w['base']) is list and \
               type(w['fibers']) is list and len(w['base'])==len(box) and \
               len(w['fibers'])==k:
                v=tuple(_q(a) for a in w['base']);f=tuple(_q(a) for a in w['fibers'])
                valid=(all(a<=x<b for x,(a,b) in zip(v,box))
                       and all(a<=x<b for x,(a,b) in zip(f,intervals))
                       and _check_m5(p['m5'],doc['source'],box,'WITNESS_PROVED',v)
                       and all(_at_point(a,b,rel,v+f) for a,b,rel in rows))
        if not valid:raise ValueError('M10 invalid bounded source geometry or quantifier proof')
        return M10Verification(True,'ACCEPTED_M10_'+claim,
                               'source geometry, exact quantifier tree and legal order checked')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,
            RecursionError,AssertionError,AttributeError) as exc:
        return M10Verification(False,'REJECTED',str(exc))
