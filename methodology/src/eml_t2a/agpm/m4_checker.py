"""AGPM-M4 independent rule checker for finite source-grid / microcell results.

No imports from m4_joint (the proof producer).  Source M1/M3 proof records
are rechecked by the already separate M1 and M3 verifiers.  The extra
M4 grid-versus-micro math is rederived here using exact Fraction bounds.
Acceptance of UNKNOWN carries *no* theorem or witness claim.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as F
from .core import RationalBox, grid_box
from .m1_formula import decode,encode,exact,box_encode,validate_expr,Band,AllOf,Negate
from .m1_checker import verify_certificate, _pi_bounds
from .m3_types import PiMicroCell,CenterPoint,parse_cell
from .m3_checker import verify_m3_certificate

SCHEMA='agpm-m4-joint-certified-grid-micro-v1'
SCOPE='R2_IDENTITY_EXACT_RATIONAL_JOINT_NO_RH'
BRIDGE='SYMBOLIC_H_IMAGE_OF_SAME_SOURCE_JOINT_SET'

@dataclass(frozen=True)
class M4Verification:
    accepted: bool
    verdict: str
    detail: str


def _fields(obj, names):
    return type(obj) is dict and set(obj)==set(names)


def _r(v):
    if type(v) is not str or len(v)>130:
        raise ValueError('noncanonical/oversized rational string')
    f=exact(v)
    if f.numerator.bit_length()>512 or f.denominator.bit_length()>512:
        raise ValueError('rational input exceeds budget')
    return f


def _pair(v):
    if type(v) is not list or len(v)!=2:
        raise ValueError('expected two-source-coordinate list')
    return tuple(_r(x) for x in v)


def _grid(g):
    if not _fields(g,{'base','step','level','key'}):
        raise ValueError('grid shape rejected')
    base,step=_pair(g['base']),_pair(g['step'])
    level,key=g['level'],g['key']
    if type(level) is not int or not 0<=level<=40:
        raise ValueError('grid level outside bounded range')
    if type(key) is not list or len(key)!=2 or any(type(k) is not int or abs(k)>10**9 for k in key):
        raise ValueError('invalid grid indices')
    if any(h<=0 for h in step): raise ValueError('nonpositive grid step')
    return grid_box(tuple(key),base,step,level)


def _hull(box,c):
    # Closed hull extremal distances; endpoints may be absent from source cell.
    dmin2=F(0);dmax2=F(0)
    for (lo,hi),a in zip(box.axes,c):
        low=lo-a if a<lo else (a-hi if a>hi else F(0))
        high=max(abs(a-lo),abs(a-hi))
        dmin2+=low*low;dmax2+=high*high
    return dmin2,dmax2


def _affine_bounds(c0,c1,k,box):
    a,b=box.axes
    vmin=k+(c0*a[0] if c0>=0 else c0*a[1])+(c1*b[0] if c1>=0 else c1*b[1])
    vmax=k+(c0*a[1] if c0>=0 else c0*a[0])+(c1*b[1] if c1>=0 else c1*b[0])
    return vmin,vmax


def _quarter_raw(q,c):
    cx,cy=c
    if q==0: return (1,0,-cx),(0,1,-cy)
    if q==1: return (0,1,-cy),(-1,0,cx)
    if q==2: return (-1,0,cx),(0,-1,cy)
    return (0,-1,cy),(1,0,-cx)


def _sub_scaled(a,ka,b,kb):
    return ka*a[0]-kb*b[0],ka*a[1]-kb*b[1],ka*a[2]-kb*b[2]


def _is_angle_disjoint(cell,box):
    a,b=cell.angular_interval()
    all_excluded=True
    for q in range(4):
        ll=max(a,F(q,4));uu=min(b,F(q+1,4))
        if not ll<uu: continue
        A,B=4*ll-q,4*uu-q
        u,v=_quarter_raw(q,cell.center)
        low_bound=_sub_scaled(v,1-A,u,A)
        upper_bound=_sub_scaled(v,1-B,u,B)
        u_max=_affine_bounds(*u,box)[1]
        v_max=_affine_bounds(*v,box)[1]
        low_max=_affine_bounds(*low_bound,box)[1]
        upper_min=_affine_bounds(*upper_bound,box)[0]
        if not (u_max<=0 or v_max<0 or low_max<0 or upper_min>=0):
            all_excluded=False
            break
    return all_excluded


def _is_angle_contained(cell,box):
    if cell.angular_level==0:
        return True
    a,b=cell.angular_interval()
    for q in range(4):
        ll=max(a,F(q,4));uu=min(b,F(q+1,4))
        if ll>=uu: continue
        A,B=4*ll-q,4*uu-q
        u,v=_quarter_raw(q,cell.center)
        start=_sub_scaled(v,1-A,u,A)
        stop=_sub_scaled(v,1-B,u,B)
        if (_affine_bounds(*u,box)[0]>0 and
            _affine_bounds(*v,box)[0]>=0 and
            _affine_bounds(*start,box)[0]>=0 and
            _affine_bounds(*stop,box)[1]<0):
            return True
    return False


def _empty_rule_allowed(c,box,terms,method):
    if type(c) is CenterPoint:
        return method=='CENTER_NOT_IN_BOX' and not box.contains(c.center)
    if method not in ('RADIAL_BELOW','RADIAL_ABOVE','ANGULAR_EXCLUDED'):
        return False
    if method=='ANGULAR_EXCLUDED':
        return _is_angle_disjoint(c,box)
    pi_lo,pi_hi=_pi_bounds(terms)
    min2,max2=_hull(box,c.center)
    lo,hi=c.radial_coefficients()
    if method=='RADIAL_BELOW':
        return max2<(lo*pi_lo)**2
    return min2>=(hi*pi_hi)**2


def _full_micro(c,box,terms):
    if type(c) is CenterPoint:
        return False
    pi_lo,pi_hi=_pi_bounds(terms)
    inner,outer=c.radial_coefficients()
    min2,max2=_hull(box,c.center)
    # No center is allowed in a PiMicroCell, even if radial inner bound = 0.
    if min2==0 or min2<(inner*pi_hi)**2 or max2>=(outer*pi_lo)**2:
        return False
    return _is_angle_contained(c,box)


def _m1_checked(proof,expr,box,terms,claim):
    if type(proof) is not dict:
        return False
    if proof.get('formula')!=encode(expr) or proof.get('box')!=box_encode(box):
        return False
    if proof.get('pi_terms')!=terms or proof.get('claim')!=claim:
        return False
    v=verify_certificate(proof)
    return v.accepted and v.verdict=='ACCEPTED_'+claim


def _m3_checked(proof,cells,terms,claim,point=None):
    if type(proof) is not dict:
        return False
    if proof.get('cells')!=[x.record() for x in cells] or proof.get('pi_terms')!=terms:
        return False
    if proof.get('claim')!=claim:
        return False
    if claim=='WITNESS_PROVED':
        if proof.get('point')!=point or proof.get('mode')!='JOINT_WITNESS':
            return False
    if claim=='EMPTY_PROVED' and proof.get('mode')!='JOINT_EMPTY':
        return False
    v=verify_m3_certificate(proof)
    return v.accepted and v.verdict=='ACCEPTED_M3_'+claim



def _necessary_band_box(expr,box):
    # Checker derives a fresh necessary coordinate restriction, not importing the producer.
    stack=[expr]
    bands=[]
    while stack:
        current=stack.pop()
        if type(current) is AllOf:
            stack.extend((current.left,current.right))
        elif type(current) is Band:
            bands.append(current)
    if not bands:
        return None
    domain=list(box.axes)
    for b in bands:
        oldlo,oldhi=domain[b.axis]
        newlo=max(oldlo,b.lower);newhi=min(oldhi,b.upper)
        if newlo>=newhi:
            return 'IMPOSSIBLE'
        domain[b.axis]=(newlo,newhi)
    return RationalBox(tuple(domain))

def _check_empty(node,box,expr,cells,terms,budget):
    budget[0]+=1
    if budget[0]>63 or type(node) is not dict:
        return False
    r=node.get('rule')
    if r=='SOURCE_FORMULA_EMPTY' and _fields(node,{'rule','m1'}):
        return _m1_checked(node['m1'],expr,box,terms,'EMPTY_PROVED')
    if r=='M3_GLOBAL_EMPTY' and _fields(node,{'rule','m3'}):
        return _m3_checked(node['m3'],cells,terms,'EMPTY_PROVED')
    if r=='NECESSARY_BANDS_CONTRADICT' and _fields(node,{'rule'}):
        return _necessary_band_box(expr,box)=='IMPOSSIBLE'
    if r=='RESTRICT_BANDS_MICRO_EMPTY' and _fields(node,{'rule','index','method'}):
        i=node['index'];newbox=_necessary_band_box(expr,box)
        return (type(i) is int and 0<=i<len(cells) and
                isinstance(newbox,RationalBox) and
                _empty_rule_allowed(cells[i],newbox,terms,node['method']))
    if r=='CENTER_FORMULA_FALSE' and _fields(node,{'rule','index','m1_not'}):
        i=node['index']
        if type(i) is not int or i<0 or i>=len(cells): return False
        center_cell=cells[i]
        if type(center_cell) is not CenterPoint or not box.contains(center_cell.center): return False
        proof=node['m1_not']
        return (_m1_checked(proof,Negate(expr),box,terms,'WITNESS_PROVED') and
                proof.get('witness')==[str(v) for v in center_cell.center])
    if r=='GRID_MICRO_EMPTY' and _fields(node,{'rule','index','method'}):
        i=node['index']
        return type(i) is int and 0<=i<len(cells) and _empty_rule_allowed(cells[i],box,terms,node['method'])
    if r=='SPLIT_EMPTY' and _fields(node,{'rule','axis','cut','left','right'}):
        a=node['axis']
        if type(a) is not int or a not in (0,1): return False
        cut=_r(node['cut'])
        lo,hi=box.axes[a]
        if not lo<cut<hi: return False
        aa=list(box.axes);bb=list(box.axes)
        aa[a]=(lo,cut);bb[a]=(cut,hi)
        return (_check_empty(node['left'],RationalBox(tuple(aa)),expr,cells,terms,budget)
                and _check_empty(node['right'],RationalBox(tuple(bb)),expr,cells,terms,budget))
    return False


def _target(claim,pt):
    return {'rule':BRIDGE,'target_space':'OPEN_DISC_ONLY',
            'target_region':'SYMBOLIC_H(Q_INTERSECT_FORMULA_INTERSECT_MICROCELLS)',
            'target_claim':claim,
            'symbolic_point':{'kind':'H_OF_SOURCE_WITNESS','source':pt}
                if claim=='WITNESS_PROVED' else None,
            'native_inner_micro_index':'NOT_CERTIFIED',
            'numeric_target_coordinates':None,
            'added_boundary_witness':False,
            'homeomorphism_lemma':'PAPER_PROOF_DEPENDENCY_NOT_LEAN_CHECKED'}


def verify_m4_certificate(cert)->M4Verification:
    try:
        if not _fields(cert,{'schema','scope','source','mode','claim','witness','evidence','transport'}):
            raise ValueError('M4 schema fields changed')
        if cert['schema']!=SCHEMA or cert['scope']!=SCOPE:
            raise ValueError('wrong M4 scope or version')
        s=cert['source']
        if not _fields(s,{'grid','formula','microcells','pi_terms','target_center','target_radius'}):
            raise ValueError('M4 source fields differ')
        box=_grid(s['grid'])
        expr=decode(s['formula'])
        validate_expr(expr,2)
        if encode(expr)!=s['formula']:
            raise ValueError('noncanonical source formula')
        from .m1_formula import InnerPi,OuterPi,AllOf,AnyOf,Negate
        def restrict(e,depth=0):
            if depth>24: raise ValueError('formula too deep')
            if isinstance(e,(InnerPi,OuterPi)) and e.shell>256: raise ValueError('shell budget')
            if isinstance(e,(AllOf,AnyOf)):
                restrict(e.left,depth+1); restrict(e.right,depth+1)
            if isinstance(e,Negate): restrict(e.child,depth+1)
        restrict(expr)
        import json
        if len(json.dumps(s['formula']))>12000: raise ValueError('formula size budget')
        raw=s['microcells']
        if type(raw) is not list or not 1<=len(raw)<=8:
            raise ValueError('invalid microcell list length')
        cells=tuple(parse_cell(item) for item in raw)
        terms=s['pi_terms']
        if type(terms) is not int or not 1<=terms<=32:
            raise ValueError('pi precision outside M4 budget')
        _pair(s['target_center'])
        if _r(s['target_radius'])<=0:
            raise ValueError('target radius must be positive')
        mode=cert['mode'];claim=cert['claim'];pt=cert['witness'];ev=cert['evidence']
        if mode not in ('WITNESS','EMPTY','FULL') or claim not in ('UNKNOWN','WITNESS_PROVED','EMPTY_PROVED','FULL_PROVED'):
            raise ValueError('illegal mode or claim')
        if cert['transport']!=_target(claim,pt):
            raise ValueError('untrusted target claims/inner micro index/boundary witness')
        if claim=='UNKNOWN':
            if ev is not None or pt is not None:
                raise ValueError('UNKNOWN cannot include evidence or source witness')
            return M4Verification(True,'UNRESOLVED_ONLY','no assertion of source or target set membership')
        if mode=='WITNESS' and claim=='WITNESS_PROVED':
            p=_pair(pt)
            if not box.contains(p) or not _fields(ev,{'rule','m1','m3'}) or ev['rule']!='SAME_SOURCE_POINT':
                raise ValueError('joint witness source point/record mismatch')
            if not _m1_checked(ev['m1'],expr,box,terms,'WITNESS_PROVED'):
                raise ValueError('source M1 checker rejected joint witness')
            if ev['m1'].get('witness')!=pt or not _m3_checked(ev['m3'],cells,terms,'WITNESS_PROVED',pt):
                raise ValueError('source M3 witness and M1 witness are not identical')
            return M4Verification(True,'ACCEPTED_M4_WITNESS_PROVED','independent M1/M3 check of the same source point')
        if pt is not None:
            raise ValueError('non-witness proof cannot attach source point')
        if mode=='EMPTY' and claim=='EMPTY_PROVED':
            if not _check_empty(ev,box,expr,cells,terms,[0]):
                raise ValueError('grid/micro formula emptiness tree rejected')
            return M4Verification(True,'ACCEPTED_M4_EMPTY_PROVED','all leaves excluded and finite split cover checked')
        if mode=='FULL' and claim=='FULL_PROVED':
            if not _fields(ev,{'rule','m1','micro_indices'}) or ev['rule']!='SOURCE_AND_ALL_MICRO_FULL':
                raise ValueError('full proof form changed')
            if ev['micro_indices']!=list(range(len(cells))):
                raise ValueError('full micro coverage set incomplete')
            if not _m1_checked(ev['m1'],expr,box,terms,'FULL_PROVED'):
                raise ValueError('source formula not proven full')
            if not all(_full_micro(c,box,terms) for c in cells):
                raise ValueError('one or more microcells do not fully cover the box')
            return M4Verification(True,'ACCEPTED_M4_FULL_PROVED','whole box included in formula and all microcells')
        raise ValueError('mismatched proof mode or unsupported claim')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,ZeroDivisionError,RecursionError,ArithmeticError) as exc:
        return M4Verification(False,'REJECTED',str(exc)[:230])
