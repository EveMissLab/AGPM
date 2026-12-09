"""AGPM-M10 candidate producer: 2..4 continuous real fibers, exact affine prefix.

Geometric source predicates depend only on base axes. Quantifier blocks may
permute *within runs of identical E/A symbols*; mixed E/A never commute.
All certificates require an independent checker; metrics are proxies only.
"""
from __future__ import annotations
from fractions import Fraction as F
from dataclasses import dataclass
from itertools import permutations, product
from .m1_formula import validate_expr, encode
from .m3_types import check_cells
from .m5_search import LinearBound, make_m5_certificate
from .m7_continuum import _axes,_pair,_q,_all,_none,_point_satisfies

SCHEMA='agpm-m10-affine-multi-fiber-quantifier-tree-v1'
SCOPE='BOUNDED_RATIONAL_AFFINE_2_TO_4_CONTINUOUS_FIBERS_NO_RH'
CLAIMS={'PROJECT':'EXACT_BOUNDED_PREFIX_PROJECTION_ONLY',
        'ALL_BASE':'ALL_BASE_PREFIX_PROVED',
        'NO_BASE':'ALL_BASE_PREFIX_IMPOSSIBLE_PROVED',
        'SOURCE_POINT':'EXISTS_BASE_PREFIX_PROVED',
        'EXPLICIT_TUPLE':'EXISTS_EXPLICIT_ALL_E_FIBERS_PROVED'}
MAX_ROWS=400
MAX_INPUT=12
MAX_BITS=512
MAX_DEPTH=2
MAX_TREE_NODES=31
MAX_RECEIPT_BYTES=1_400_000

@dataclass(frozen=True)
class M10Affine:
    """Affine constraint over 2..4 base + 2..4 fiber axes (up to 8 total).

    Historical M5 LinearBound intentionally caps total axes at 6, so this
    additive typed input avoids changing any existing M0..M9 module.
    """
    coeffs:tuple[F,...]
    bias:F
    relation:str='le'
    def __post_init__(self):
        if type(self.coeffs) is not tuple or not 4<=len(self.coeffs)<=8 or \
           any(type(v) is not F for v in self.coeffs) or type(self.bias) is not F or \
           self.relation not in ('lt','le'):
            raise ValueError('invalid M10 source affine constraint')
        for v in (*self.coeffs,self.bias):
            if max(v.numerator.bit_length(),v.denominator.bit_length())>256:
                raise ValueError('M10 source rational exceeds 256-bit input scope')
    def record(self):
        return {'coeffs':[str(v) for v in self.coeffs],
                'bias':str(self.bias),'relation':self.relation}



def _bounded(t):
    if type(t) is not F or max(t.numerator.bit_length(),t.denominator.bit_length())>MAX_BITS:
        raise ValueError('M10 rational bit budget exceeded')
    return t


def _record(a,b,rel,origin):
    return {'coeffs':[str(_bounded(v)) for v in a], 'bias':str(_bounded(b)),
            'relation':rel, 'origin':origin}


def _quantifier_blocks(prefix):
    groups=[];j=0
    while j<len(prefix):
        e=j+1
        while e<len(prefix) and prefix[e]==prefix[j]:e+=1
        groups.append(tuple(range(j,e)));j=e
    return groups


def _plans(prefix):
    return tuple(tuple(v for group in blocks for v in group)
                 for blocks in product(*(tuple(permutations(g)) for g in _quantifier_blocks(prefix))))


def _rows_as_tuples(records):
    return [(tuple(F(v) for v in r['coeffs']),F(r['bias']),r['relation']) for r in records]


def _exists_last(rows,interval,axis):
    d=len(rows[0][0])-1 if rows else None
    if d is None:raise ValueError('empty row list needs explicit ambient dimension')
    lo=[((F(0),)*d,interval[0],False,'DOMAIN_'+str(axis)+'_LOW')]
    hi=[((F(0),)*d,interval[1],True,'DOMAIN_'+str(axis)+'_HIGH')]
    out=[]
    for i,(a,b,rel) in enumerate(rows):
        t=a[-1]
        if not t:out.append(_record(a[:-1],b,rel,{'source':f'INPUT_{i}'}))
        else:
            item=(tuple(_bounded(-v/t) for v in a[:-1]),_bounded(-b/t),rel=='lt',f'INPUT_{i}')
            (hi if t>0 else lo).append(item)
    for lower in lo:
        for upper in hi:
            a,b,strict,src=lower;c,d,st2,src2=upper
            out.append(_record(tuple(_bounded(v-w) for v,w in zip(a,c)),
                               _bounded(b-d),'lt' if strict or st2 else 'le',
                               {'lower':src,'upper':src2}))
            if len(out)>MAX_ROWS:raise ValueError('M10 stage row budget exceeded')
    return out, len(lo)*len(hi)


def _forall_last(rows,interval,axis):
    out=[]
    for i,(a,b,rel) in enumerate(rows):
        c=a[-1]
        if c>0:
            b=_bounded(b+c*interval[1]);rel='le';edge='OPEN_HIGH'
        elif c<0:
            b=_bounded(b+c*interval[0]);edge='CLOSED_LOW'
        else:edge='INDEPENDENT'
        out.append(_record(a[:-1],b,rel,{'source':f'INPUT_{i}','edge':edge}))
        if len(out)>MAX_ROWS:raise ValueError('M10 stage row budget exceeded')
    return out,0


def _calc_plan(rows,intervals,prefix,plan,source_dimension):
    # Reindex the full affine source into the selected valid prefix order.
    working=[(tuple(a[:source_dimension])+tuple(a[source_dimension+i] for i in plan),b,rel)
             for a,b,rel in rows]
    stages=[];total=0;peak=0;arith_bits=0;pair_ops=0
    for axis in reversed(plan):
        iv=intervals[axis]
        if prefix[axis]=='E':outputs,pairs=_exists_last(working,iv,axis);rule='FM_EXISTS'
        else:outputs,pairs=_forall_last(working,iv,axis);rule='ENDPOINT_FORALL'
        total+=len(outputs);peak=max(peak,len(outputs));pair_ops+=pairs
        arith_bits+=sum(sum(abs(F(v).numerator).bit_length()+F(v).denominator.bit_length()
                             for v in rec['coeffs']+[rec['bias']]) for rec in outputs)
        stages.append({'axis':axis,'quantifier':prefix[axis],'rule':rule,'rows':outputs})
        working=_rows_as_tuples(outputs)
    metrics={'total_rows':total,'peak_rows':peak,'coefficient_bits':arith_bits,
             'fm_pairs':pair_ops}
    return stages,metrics


def _analyze(rows,intervals,prefix,d):
    report=[];cache={}
    for plan in _plans(prefix):
        try:
            stages,metric=_calc_plan(rows,intervals,prefix,plan,d)
            cache[plan]=stages
            report.append({'order':list(plan),'status':'EXACT', 'cost':metric})
        except ValueError as exc:
            if 'budget' not in str(exc):raise
            report.append({'order':list(plan),'status':'BUDGET_EXCEEDED','cost':None})
    good=[r for r in report if r['status']=='EXACT']
    if not good:return report,None,None
    chosen=min(good,key=lambda r:(r['cost']['total_rows'],r['cost']['peak_rows'],
                                  r['cost']['coefficient_bits'],tuple(r['order'])))
    plan=tuple(chosen['order'])
    return report,list(plan),cache[plan]


def _m5(formula,box,cells,terms,mode,point=None):
    return make_m5_certificate(formula,axes=box,cells=cells,mode=mode,
                               constraints=(),depth=0,pi_terms=terms,witness=point)


def _no_leaf(formula,box,cells,terms,rows):
    for idx,r in enumerate(rows):
        c=LinearBound(tuple(F(x) for x in r['coeffs']),F(r['bias']),r['relation'])
        if _none(c,box):return {'rule':'PROJECTED_ROW_FALSE','index':idx}
    g=_m5(formula,box,cells,terms,'EMPTY')
    if g['claim']=='EMPTY_PROVED':return {'rule':'GEOMETRY_EMPTY','m5':g}
    return None


def _search_no(formula,box,cells,terms,rows,depth,seen):
    seen[0]+=1
    if seen[0]>MAX_TREE_NODES:return None
    leaf=_no_leaf(formula,box,cells,terms,rows)
    if leaf is not None:return leaf
    if depth==0:return None
    order=sorted(range(len(box)),key=lambda i:(-sum(abs(F(r['coeffs'][i]))*(box[i][1]-box[i][0]) for r in rows),i))
    for axis in order:
        a,b=box[axis];cut=(a+b)/2
        left=list(box);right=list(box);left[axis]=(a,cut);right[axis]=(cut,b)
        l=_search_no(formula,tuple(left),cells,terms,rows,depth-1,seen)
        if l is None:continue
        r=_search_no(formula,tuple(right),cells,terms,rows,depth-1,seen)
        if r is not None:return {'rule':'SOURCE_SPLIT_NO','axis':axis,'cut':str(cut),
                                  'left':l,'right':r}
    return None


def _transport(k):
    return {'kind':'SYMBOLIC_H_ON_SOURCE_FIRST_TWO_AXES_ONLY',
            'fiber_count':k,'target_numeric_coordinates':None,
            'native_inner_microcell':'NOT_CERTIFIED','added_boundary_witness':False,
            'rh_claim':False,'lean_checked':False}


def make_m10_certificate(formula,*,base_axes,fiber_intervals,cells,constraints=(),
                         prefix='EEE',mode='PROJECT',depth=1,pi_terms=12,
                         base_point=None,fiber_points=None):
    box=_axes(base_axes,low=2,high=4)
    if type(fiber_intervals) not in (tuple,list) or not 2<=len(fiber_intervals)<=4:
        raise ValueError('M10 requires 2..4 finite bounded real fiber intervals')
    intervals=tuple(_pair(x) for x in fiber_intervals)
    k=len(intervals);d=len(box)
    validate_expr(formula,2);cells=check_cells(cells)
    if not 1<=len(cells)<=8:raise ValueError('requires source microcells')
    if type(prefix) is not str or len(prefix)!=k or any(t not in 'EA' for t in prefix):
        raise ValueError('invalid quantified prefix')
    if type(mode) is not str or mode not in CLAIMS:raise ValueError('invalid proof mode')
    if type(depth) is not int or not 0<=depth<=MAX_DEPTH:raise ValueError('invalid depth')
    if type(pi_terms) is not int or not 1<=pi_terms<=32:raise ValueError('invalid pi budget')
    if type(constraints) not in (list,tuple) or len(constraints)>MAX_INPUT:
        raise ValueError('M10 affine source row limit')
    rows=[]
    for c in constraints:
        if type(c) not in (LinearBound,M10Affine) or len(c.coeffs)!=d+k:
            raise ValueError('affine source arity mismatch')
        rows.append((tuple(_bounded(v) for v in c.coeffs),_bounded(c.bias),c.relation))
    if not rows:rows=[((F(0),)*(d+k),F(0),'le')]
    if (mode in ('SOURCE_POINT','EXPLICIT_TUPLE'))!=(base_point is not None):
        raise ValueError('base point is required only for witness modes')
    if mode=='EXPLICIT_TUPLE':
        if prefix!='E'*k or type(fiber_points) not in (list,tuple) or len(fiber_points)!=k:
            raise ValueError('explicit tuple only for all E prefix')
        fiber_points=tuple(_q(v) for v in fiber_points)
    elif fiber_points is not None:raise ValueError('unexpected fiber witness values')
    if base_point is not None:
        if type(base_point) not in (list,tuple) or len(base_point)!=d:
            raise ValueError('wrong base point arity')
        base_point=tuple(_q(v) for v in base_point)
    report,selected,stages=_analyze(rows,intervals,prefix,d)
    projected=stages[-1]['rows'] if stages else []
    proof=None;witness=None
    if stages is not None:
        if mode=='PROJECT':proof={'rule':'EXACT_QUANTIFIER_TREE_IDENTITY'}
        elif mode=='ALL_BASE':
            if all(_all(LinearBound(tuple(F(x) for x in r['coeffs']),F(r['bias']),r['relation']),box)
                   for r in projected):
                g=_m5(formula,box,cells,pi_terms,'FULL')
                if g['claim']=='FULL_PROVED':proof={'rule':'ALL_SOURCE_TREE_FULL','m5':g}
        elif mode=='NO_BASE':proof=_search_no(formula,box,cells,pi_terms,projected,depth,[0])
        elif mode=='SOURCE_POINT':
            if all(a<=p<b for p,(a,b) in zip(base_point,box)) and all(
               _point_satisfies(LinearBound(tuple(F(x) for x in r['coeffs']),F(r['bias']),r['relation']),base_point)
               for r in projected):
                g=_m5(formula,box,cells,pi_terms,'WITNESS',base_point)
                if g['claim']=='WITNESS_PROVED':
                    witness={'base':[str(v) for v in base_point]}
                    proof={'rule':'SOURCE_POINT_TREE_WITNESS','m5':g}
        elif mode=='EXPLICIT_TUPLE' and all(a<=p<b for p,(a,b) in zip(base_point,box)) \
           and all(a<=p<b for p,(a,b) in zip(fiber_points,intervals)) \
           and all((b+sum((v*x for v,x in zip(a,base_point+fiber_points)),F(0)) < 0
                     if rel=='lt' else
                     b+sum((v*x for v,x in zip(a,base_point+fiber_points)),F(0)) <= 0)
                   for a,b,rel in rows):
            g=_m5(formula,box,cells,pi_terms,'WITNESS',base_point)
            if g['claim']=='WITNESS_PROVED':
                witness={'base':[str(v) for v in base_point],
                         'fibers':[str(v) for v in fiber_points]}
                proof={'rule':'EXPLICIT_ALL_E_TUPLE','m5':g}
    src_rows=[{'coeffs':[str(v) for v in a],'bias':str(b),'relation':rel} for a,b,rel in rows]
    cert={'schema':SCHEMA,'scope':SCOPE,
          'source':{'base_axes':[[str(a),str(b)] for a,b in box],
                    'fiber_intervals':[[str(a),str(b)] for a,b in intervals],
                    'formula':encode(formula),'microcells':[c.record() for c in cells],
                    'constraints':src_rows,'pi_terms':pi_terms,
                    'quantified_axes':'CONTINUOUS_REAL_HALF_OPEN_SOURCE_ORDER'},
          'prefix':prefix,'mode':mode,'search_depth':depth,
          'plans':report,'selected_order':selected,'stages':stages,
          'claim':CLAIMS[mode] if proof is not None else 'UNKNOWN',
          'proof':proof,'witness':witness,'transport':_transport(k),
          'assurance':'BOUNDED_EXACT_PAPER_RULES_NOT_MACHINE_FORMALIZED'}
    import json
    if len(json.dumps(cert,ensure_ascii=False))>MAX_RECEIPT_BYTES:
        raise ValueError('M10 certificate size budget')
    return cert
