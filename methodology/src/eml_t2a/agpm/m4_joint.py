"""AGPM-M4 candidate producer: joint M1 formula + M3 π microcells in a grid.

All operations are over the same R² source coordinate, with rational inputs.
No generated verdict is a proof unless m4_checker accepts the certificate.
The open-disk H map is named/symbolic only; no numeric target point is created.
"""
from __future__ import annotations

from fractions import Fraction as F
from .core import RationalBox, grid_box, certified_pi, _closure_squared_radial_bounds
from .m1_formula import Expr, encode, validate_expr, Band, AllOf, Negate
from .m1_prover import make_certificate, split_box
from .m2_bridge import _grid_record, _budget_expr
from .m3_types import PiMicroCell, CenterPoint, Cell, rational_pair, check_cells
from .m3_micro import make_m3_certificate

SCHEMA='agpm-m4-joint-certified-grid-micro-v1'
SCOPE='R2_IDENTITY_EXACT_RATIONAL_JOINT_NO_RH'
TRANSPORT_RULE='SYMBOLIC_H_IMAGE_OF_SAME_SOURCE_JOINT_SET'
MAX_DEPTH=4
MAX_CELLS=8


def _frac_ok(x):
    if type(x) is not F or x.numerator.bit_length()>512 or x.denominator.bit_length()>512:
        raise ValueError('M4 expects bounded exact Fraction input')
    return x


def _pair(point):
    if type(point) not in (tuple,list) or len(point)!=2:
        raise ValueError('exact coordinate pair required')
    return tuple(_frac_ok(v) for v in point)


def _lin(xcoef,ycoef,bias):
    return (xcoef,ycoef,bias)


def _sub(u,v):
    return (u[0]-v[0],u[1]-v[1],u[2]-v[2])


def _mul(k,p):
    return (k*p[0],k*p[1],k*p[2])


def _range(a,box):
    lo=a[2];hi=a[2]
    for k,(u,v) in zip(a[:2],box.axes):
        lo+=k*(u if k>=0 else v)
        hi+=k*(v if k>=0 else u)
    return lo,hi


def _quadrant_coordinates(q,center):
    cx,cy=center
    dx=_lin(F(1),F(0),-cx)
    dy=_lin(F(0),F(1),-cy)
    if q==0: return dx,dy
    if q==1: return dy,_mul(F(-1),dx)
    if q==2: return _mul(F(-1),dx),_mul(F(-1),dy)
    return _mul(F(-1),dy),dx


def _sector_pieces(cell):
    a,b=cell.angular_interval()
    for q in range(4):
        lo=max(a,F(q,4));hi=min(b,F(q+1,4))
        if lo<hi:
            # normalized local projective direction p=v/(u+v) in [0,1).
            yield q,4*lo-q,4*hi-q


def _angular_box_excluded(cell,box):
    # All quadrant slices must be individually excluded.
    for q,a,b in _sector_pieces(cell):
        u,v=_quadrant_coordinates(q,cell.center)
        amin=_sub(_mul(1-a,v),_mul(a,u))
        bmax=_sub(_mul(1-b,v),_mul(b,u))
        # Necessary conditions: u>0, v>=0, amin>=0, bmax<0.
        if not (_range(u,box)[1]<=0 or _range(v,box)[1]<0
                or _range(amin,box)[1]<0 or _range(bmax,box)[0]>=0):
            return False
    return True


def _angular_box_full(cell,box):
    if cell.angular_level==0:
        return True  # noncenter requirement is checked by radial full condition.
    # Conservative sufficient condition: all points occupy one included quarter slice.
    for q,a,b in _sector_pieces(cell):
        u,v=_quadrant_coordinates(q,cell.center)
        lhs=_sub(_mul(1-a,v),_mul(a,u))
        rhs=_sub(_mul(1-b,v),_mul(b,u))
        if (_range(u,box)[0]>0 and _range(v,box)[0]>=0
                and _range(lhs,box)[0]>=0 and _range(rhs,box)[1]<0):
            return True
    return False


def _micro_box_empty_rule(cell:Cell,box:RationalBox,pi_terms:int):
    if type(cell) is CenterPoint:
        return 'CENTER_NOT_IN_BOX' if not box.contains(cell.center) else None
    pi=certified_pi(pi_terms)
    dmin2,dmax2=_closure_squared_radial_bounds(box,cell.center)
    inner,outer=cell.radial_coefficients()
    if dmax2<(inner*pi.lower)**2:
        return 'RADIAL_BELOW'
    if dmin2>=(outer*pi.upper)**2:
        return 'RADIAL_ABOVE'
    if _angular_box_excluded(cell,box):
        return 'ANGULAR_EXCLUDED'
    return None


def _micro_box_full(cell:Cell,box:RationalBox,pi_terms:int):
    if type(cell) is CenterPoint:
        return False
    pi=certified_pi(pi_terms)
    dmin2,dmax2=_closure_squared_radial_bounds(box,cell.center)
    lo,hi=cell.radial_coefficients()
    # Even a shell-0 microcell excludes center.  Avoid accidental FULL near c.
    if dmin2==0:
        return False
    if dmin2<(lo*pi.upper)**2 or dmax2>=(hi*pi.lower)**2:
        return False
    return _angular_box_full(cell,box)



def _narrow_by_necessary_bands(expr,box):
    """Intersect box with Band leaves in *conjunction-only* positions."""
    constraints=[]
    def walk(e):
        if type(e) is Band:
            constraints.append(e)
        elif type(e) is AllOf:
            walk(e.left); walk(e.right)
    walk(expr)
    if not constraints: return None
    axes=list(box.axes)
    for band in constraints:
        lo,hi=axes[band.axis]
        lo=max(lo,band.lower);hi=min(hi,band.upper)
        if not lo<hi: return 'IMPOSSIBLE'
        axes[band.axis]=(lo,hi)
    return RationalBox(tuple(axes))

def _source_m1(expr,box,pi_terms):
    return make_certificate(expr,box,pi_terms=pi_terms,split_depth=0)


def _find_empty(expr,cells,box,pi_terms,depth,axis,weights):
    base=_source_m1(expr,box,pi_terms)
    if base['claim']=='EMPTY_PROVED':
        return {'rule':'SOURCE_FORMULA_EMPTY','m1':base}
    restricted=_narrow_by_necessary_bands(expr,box)
    if restricted=='IMPOSSIBLE':
        return {'rule':'NECESSARY_BANDS_CONTRADICT'}
    if restricted is not None:
        for i,c in enumerate(cells):
            reason=_micro_box_empty_rule(c,restricted,pi_terms)
            if reason is not None:
                return {'rule':'RESTRICT_BANDS_MICRO_EMPTY','index':i,'method':reason}
    for i,c in enumerate(cells):
        why=_micro_box_empty_rule(c,box,pi_terms)
        if why is not None:
            return {'rule':'GRID_MICRO_EMPTY','index':i,'method':why}
    for i,c in enumerate(cells):
        if type(c) is CenterPoint and box.contains(c.center):
            neg=make_certificate(Negate(expr),box,pi_terms=pi_terms,witness=c.center)
            if neg['claim']=='WITNESS_PROVED':
                return {'rule':'CENTER_FORMULA_FALSE','index':i,'m1_not':neg}
    global_micro=make_m3_certificate('JOINT_EMPTY',cells,pi_terms=pi_terms,weights=weights)
    if global_micro['claim']=='EMPTY_PROVED':
        return {'rule':'M3_GLOBAL_EMPTY','m3':global_micro}
    if depth<=0:
        return None
    cut=sum(box.axes[axis],F(0))/2
    left,right=split_box(box,axis,cut)
    l=_find_empty(expr,cells,left,pi_terms,depth-1,(axis+1)%2,weights)
    if l is None: return None
    r=_find_empty(expr,cells,right,pi_terms,depth-1,(axis+1)%2,weights)
    if r is None: return None
    return {'rule':'SPLIT_EMPTY','axis':axis,'cut':str(cut),'left':l,'right':r}


def _transport(claim,witness):
    return {'rule':TRANSPORT_RULE,
            'target_space':'OPEN_DISC_ONLY',
            'target_region':'SYMBOLIC_H(Q_INTERSECT_FORMULA_INTERSECT_MICROCELLS)',
            'target_claim':claim,
            'symbolic_point':{'kind':'H_OF_SOURCE_WITNESS','source':witness}
                if claim=='WITNESS_PROVED' else None,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'numeric_target_coordinates':None,
            'added_boundary_witness':False,
            'homeomorphism_lemma':'PAPER_PROOF_DEPENDENCY_NOT_LEAN_CHECKED'}


def make_m4_certificate(expr:Expr,*,base,step,level,key,cells,
                        mode:str,pi_terms:int=12,depth:int=2,
                        witness=None,weights=None,
                        target_center=(F(0),F(0)),target_radius=F(1)):
    grid=_grid_record(base,step,level,key)
    box=grid_box(tuple(key),tuple(base),tuple(step),level)
    validate_expr(expr,2)
    _budget_expr(expr)
    if type(pi_terms) is not int or not 1<=pi_terms<=32:
        raise ValueError('M4 Machin terms must be in 1..32')
    if type(depth) is not int or not 0<=depth<=MAX_DEPTH:
        raise ValueError('M4 proof depth must be in 0..4')
    if type(cells) not in (tuple,list) or not 1<=len(cells)<=MAX_CELLS:
        raise ValueError('M4 microcell count must be 1..8')
    cells=check_cells(tuple(cells))
    target_center=_pair(target_center)
    _frac_ok(target_radius)
    if target_radius<=0:
        raise ValueError('target radius must be positive')
    if type(mode) is not str or mode not in ('EMPTY','FULL','WITNESS'):
        raise ValueError('unsupported proof mode')
    if weights is not None:
        if mode!='EMPTY' or type(weights) not in (tuple,list) or len(weights)!=len(cells):
            raise ValueError('weights only allowed for empty proof')
        weights=tuple(_frac_ok(x) for x in weights)
        if any(w<0 for w in weights) or sum(weights,F(0))!=1:
            raise ValueError('not convex weights')
    if witness is not None:
        witness=_pair(witness)
        if mode!='WITNESS': raise ValueError('witness only for WITNESS mode')
    if mode=='WITNESS' and witness is None:
        raise ValueError('WITNESS mode requires a rational point')
    evidence=None
    claim='UNKNOWN'
    if mode=='EMPTY':
        evidence=_find_empty(expr,cells,box,pi_terms,depth,0,weights)
        if evidence is not None: claim='EMPTY_PROVED'
    elif mode=='FULL':
        m1=_source_m1(expr,box,pi_terms)
        if m1['claim']=='FULL_PROVED' and all(_micro_box_full(c,box,pi_terms) for c in cells):
            evidence={'rule':'SOURCE_AND_ALL_MICRO_FULL','m1':m1,
                      'micro_indices':list(range(len(cells)))}
            claim='FULL_PROVED'
    else:
        m1=make_certificate(expr,box,pi_terms=pi_terms,witness=witness)
        m3=make_m3_certificate('JOINT_WITNESS',cells,pi_terms=pi_terms,point=witness)
        if m1['claim']=='WITNESS_PROVED' and m3['claim']=='WITNESS_PROVED':
            evidence={'rule':'SAME_SOURCE_POINT','m1':m1,'m3':m3}
            claim='WITNESS_PROVED'
    wit=[str(x) for x in witness] if claim=='WITNESS_PROVED' else None
    return {'schema':SCHEMA,'scope':SCOPE,'source':{
                'grid':grid,'formula':encode(expr),'microcells':[c.record() for c in cells],
                'pi_terms':pi_terms,'target_center':[str(x) for x in target_center],
                'target_radius':str(target_radius)},
            'mode':mode,'claim':claim,'witness':wit,
            'evidence':evidence,'transport':_transport(claim,wit)}
