"""AGPM-M5 finite adaptive proof-search producer for R^d, d=2..6.

The first two real source coordinates are represented by the existing M4
joint grid/formula/π-microcell language. Extra rational axes carry exact,
conjunctive affine constraints that may depend on ALL source coordinates.
Proof-search choices are untrusted; m5_checker rechecks every proof leaf and
full split cover without importing this module or trusting a heuristic.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from .m1_formula import Expr,encode,validate_expr
from .m3_types import Cell,check_cells
from .m4_joint import make_m4_certificate

SCHEMA='agpm-m5-adaptive-hyperbox-joint-v1'
SCOPE='RATIONAL_R2_MICROCELL_X_EXTRA_AXES_AFFINE_NO_RH'
MAX_DIM=6
MAX_DEPTH=3
MAX_CONSTRAINTS=24
MAX_BRANCH_STEPS=160


def _q(x):
    if type(x) is not F or x.numerator.bit_length()>256 or x.denominator.bit_length()>256:
        raise ValueError('M5 coordinates require bounded exact Fraction; no floats')
    return x


@dataclass(frozen=True)
class LinearBound:
    """Affine sum(coeffs_i*x_i)+bias relation 0; relation lt/le."""
    coeffs: tuple[F,...]
    bias: F
    relation: str
    def __post_init__(self):
        if type(self.coeffs) is not tuple or not self.coeffs or len(self.coeffs)>MAX_DIM:
            raise ValueError('linear coefficients must be a bounded tuple')
        for c in self.coeffs: _q(c)
        _q(self.bias)
        if self.relation not in ('lt','le') or type(self.relation) is not str:
            raise ValueError('linear relation must be lt or le')
    def record(self):
        return {'coeffs':[str(t) for t in self.coeffs], 'bias':str(self.bias),
                'relation':self.relation}


def _validate(axes,formula,cells,constraints,pi_terms,depth):
    if type(axes) not in (list,tuple) or not 2<=len(axes)<=MAX_DIM:
        raise ValueError('M5 requires 2..6 source axes')
    out=[]
    for a in axes:
        if type(a) not in (list,tuple) or len(a)!=2: raise ValueError('expected half-open axis')
        lo,hi=(_q(a[0]),_q(a[1]))
        if lo>=hi: raise ValueError('empty source axis')
        out.append((lo,hi))
    validate_expr(formula,2)
    # Existing M4 checker controls formula size and microcells.
    cells=check_cells(cells)
    if len(cells)>8: raise ValueError('M4 limits to eight microcells')
    if type(constraints) not in (tuple,list) or len(constraints)>MAX_CONSTRAINTS:
        raise ValueError('invalid high-dimensional constraints')
    for c in constraints:
        if type(c) is not LinearBound or len(c.coeffs)!=len(axes):
            raise ValueError('wrong dimension linear constraint')
    if type(pi_terms) is not int or not 1<=pi_terms<=32:
        raise ValueError('invalid certified pi terms')
    if type(depth) is not int or not 0<=depth<=MAX_DEPTH:
        raise ValueError('M5 bounded search depth is 0..3')
    return tuple(out),tuple(cells),tuple(constraints)


def _range(c,axes):
    lower=c.bias;upper=c.bias
    for v,(lo,hi) in zip(c.coeffs,axes):
        lower+=v*(lo if v>=0 else hi)
        upper+=v*(hi if v>=0 else lo)
    return lower,upper


def _empty_linear(c,axes):
    lo,_=_range(c,axes)
    return lo>=0 if c.relation=='lt' else lo>0


def _full_linear(c,axes):
    _,hi=_range(c,axes)
    return hi<=0 if c.relation=='le' else hi<0


def _valid_point(c,p):
    total=c.bias+sum((a*x for a,x in zip(c.coeffs,p)),F(0))
    return total<0 if c.relation=='lt' else total<=0


def _m4(formula,cells,axes,pi_terms,mode,point=None):
    base=(axes[0][0],axes[1][0]);step=(axes[0][1]-base[0],axes[1][1]-base[1])
    kwargs={'base':base,'step':step,'level':0,'key':(0,0),
            'cells':cells,'mode':mode,'pi_terms':pi_terms,'depth':0,
            'target_center':(F(0),F(0)),'target_radius':F(1)}
    if point is not None: kwargs['witness']=tuple(point[:2])
    return make_m4_certificate(formula,**kwargs)


def _candidate_axes(axes,constraints):
    """Untrusted search ordering; never a proof rule."""
    score=[F(0) for _ in axes]
    score[0]+=(axes[0][1]-axes[0][0])/4
    score[1]+=(axes[1][1]-axes[1][0])/4
    for c in constraints:
        low,high=_range(c,axes)
        if not _empty_linear(c,axes) and not _full_linear(c,axes):
            for i,(a,(lo,hi)) in enumerate(zip(c.coeffs,axes)):
                score[i]+=abs(a)*(hi-lo)
    return sorted(range(len(axes)),key=lambda i:(-score[i],i))


def _split(axes,axis):
    lo,hi=axes[axis]
    mid=(lo+hi)/2
    left=list(axes);right=list(axes)
    left[axis]=(lo,mid);right[axis]=(mid,hi)
    return mid,tuple(left),tuple(right)


def _search_empty(axes,formula,cells,constraints,pi_terms,depth,spent):
    spent[0]+=1
    if spent[0]>MAX_BRANCH_STEPS: return None
    for i,c in enumerate(constraints):
        if _empty_linear(c,axes):
            return {'rule':'LINEAR_EMPTY','index':i}
    m4=_m4(formula,cells,axes,pi_terms,'EMPTY')
    if m4['claim']=='EMPTY_PROVED':
        return {'rule':'M4_PROJECTED_EMPTY','m4':m4}
    if depth<=0: return None
    for axis in _candidate_axes(axes,constraints):
        cut,la,ra=_split(axes,axis)
        l=_search_empty(la,formula,cells,constraints,pi_terms,depth-1,spent)
        if l is None: continue
        r=_search_empty(ra,formula,cells,constraints,pi_terms,depth-1,spent)
        if r is not None:
            return {'rule':'SPLIT_EMPTY','axis':axis,'cut':str(cut),
                    'left':l,'right':r}
    return None


def _transport(claim,point):
    return {'rule':'SYMBOLIC_H_TIMES_ID',
            'map':'H_ON_FIRST_TWO_AXES_ID_ON_REST',
            'target_domain':'OPEN_DISC_X_REST',
            'target_region':'SYMBOLIC_IMAGE_OF_SOURCE_JOINT_SET',
            'source_claim':claim,'target_claim':claim,
            'symbolic_witness':{'kind':'H_TIMES_ID_SOURCE_POINT','source':point}
                    if claim=='WITNESS_PROVED' else None,
            'numeric_target_coordinates':None,'native_inner_micro_index':'NOT_CERTIFIED',
            'added_boundary_witness':False,
            'homeomorphism_lemma':'AGPM_04_AND_09_PAPER_PROOF_NOT_LEAN_CHECKED'}


def make_m5_certificate(formula:Expr, *, axes, cells, constraints=(),
                        mode='EMPTY',depth=2,pi_terms=12,witness=None):
    axes,cells,constraints=_validate(axes,formula,cells,constraints,pi_terms,depth)
    if type(mode) is not str or mode not in ('EMPTY','FULL','WITNESS'):
        raise ValueError('unsupported M5 mode')
    if witness is not None:
        if type(witness) not in (tuple,list) or len(witness)!=len(axes):
            raise ValueError('witness dimension differs from source')
        witness=tuple(_q(x) for x in witness)
    if mode=='WITNESS' and witness is None:
        raise ValueError('witness mode requires a point')
    if mode!='WITNESS' and witness is not None:
        raise ValueError('witness only valid in WITNESS mode')
    node=None;claim='UNKNOWN';good_point=None
    if mode=='EMPTY':
        node=_search_empty(axes,formula,cells,constraints,pi_terms,depth,[0])
        if node is not None: claim='EMPTY_PROVED'
    elif mode=='FULL':
        if all(_full_linear(c,axes) for c in constraints):
            m4=_m4(formula,cells,axes,pi_terms,'FULL')
            if m4['claim']=='FULL_PROVED':
                node={'rule':'ALL_LINEAR_AND_M4_FULL','m4':m4}
                claim='FULL_PROVED'
    elif all(lo<=x<hi for (lo,hi),x in zip(axes,witness)) and all(
                _valid_point(c,witness) for c in constraints):
        m4=_m4(formula,cells,axes,pi_terms,'WITNESS',witness)
        if m4['claim']=='WITNESS_PROVED':
            node={'rule':'SOURCE_WITNESS_AND_M4','m4':m4}
            claim='WITNESS_PROVED';good_point=[str(x) for x in witness]
    source={'axes':[[str(lo),str(hi)] for lo,hi in axes],
            'formula':encode(formula),'microcells':[c.record() for c in cells],
            'constraints':[c.record() for c in constraints],
            'pi_terms':pi_terms}
    return {'schema':SCHEMA,'scope':SCOPE,'source':source,
            'mode':mode,'search_depth':depth,'claim':claim,
            'witness':good_point,'proof':node,
            'transport':_transport(claim,good_point)}
