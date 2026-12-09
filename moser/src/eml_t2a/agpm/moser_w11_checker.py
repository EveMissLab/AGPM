"""W11 independent exact rational whole-interval quadratic sign checker.

Does not import W11 producer/core.  Reconstructs the W9 parent polygon via
W10's independently reviewed checker, then audits all finite paths and every
selected REAL Cayley interval with exact polynomial endpoint/vertex tests.
"""
from __future__ import annotations
from dataclasses import dataclass
from fractions import Fraction as R
from math import isqrt
import re
from . import moser_w10_checker as w10

SCHEMA='agpm-moser-w11-exact-cayley-quadratic-v1'
SCOPE='W10_PINNED_SE2_FINITE_NET_ADDED_RATIONAL_CAYLEY_INTERVALS'
BRIDGE='POSITIVE_CAYLEY_DENOMINATOR_EXACT_QUADRATIC_WHOLE_INTERVAL'
PARENT_SHA='133130ae77d3a17adf0aed80e7e61395737c59923ee2122eb63ce1d8ccd39358'
NOTE=('All 1089 W3 rational paths; 32 inherited SE2 Cayley subcells and 29 '
      'additional SE2 rational centers in [-2,2], each with a positive closed '
      'parameter interval. For each path there is one fixed rational translation '
      'and one whole interval valid for a 1/2 Euclidean error tube. Polynomial '
      'nonpositivity is certified by a standalone exact quadratic rule; optional '
      'M15 cross-check is separate, not part of the trusted W11 parent. '
      'Next-step failure is for the prescribed rational outer-envelope '
      'feasibility procedure only, not actual motion infeasibility. No general '
      'SE2 impossibility, Moser optimum, competitive bound or Lean claim.')
OLD_AREA=R('16483540735186143435863/4206787842920027258880')

@dataclass(frozen=True)
class Verification:
    accepted:bool
    verdict:str
    detail:str


def require(ok,msg):
    if not ok:raise ValueError(msg)


def fields(o,keys):
    require(type(o) is dict and set(o)==set(keys),'invalid W11 exact field set')


def fraction(raw):
    require(type(raw) is str and 1<=len(raw)<=180,'not a bounded rational string')
    z=R(raw)
    require(str(z)==raw and z.numerator.bit_length()<=512 and z.denominator.bit_length()<=512,
            'noncanonical rational or oversized integer')
    return z


def geometry():
    normals,base_rhs,_=w10.source_geometry()
    pre=tuple(q-R(57,65536) for q in base_rhs)
    _,area0=w10.polygon(normals,pre)
    require(area0==OLD_AREA,'W10 pinned baseline not rederived')
    return normals,base_rhs


def angle_list():
    base=w10.angle_subcells()
    extension=tuple((R(k,8),R(1,16384),1) for k in range(-16,17)
                    if R(k,8) not in (R(0),R(1),-R(3,4),R(3,4)))
    require(len(base)==32 and len(extension)==29,'expected 61 Cayley cells')
    return base+extension


def poly_peak(coeffs,l,r):
    """Exact maximum of a degree <=2 rational polynomial on [l,r]."""
    k0,k1,k2=coeffs
    require(l<r,'nonpositive Cayley interval width')
    # Horner evaluation independently of the producer's quadratic_range.
    vals=[(k2*l+k1)*l+k0,(k2*r+k1)*r+k0]
    if k2<0:
        v=-k1/(2*k2)
        if l<v<r:vals.append((k2*v+k1)*v+k0)
    return max(vals)


def interval_cos_projection_upper(a,b,left,right):
    """Monotone-derivative or Cauchy-Schwarz rational upper enclosure.

    Checking derivative sign over the whole interval is stronger than only
    sampling its endpoints. The unknown derivative case uses a global norm.
    """
    dlo=poly_peak((-b,2*a,b),left,right)
    dhi=poly_peak((b,-2*a,-b),left,right)
    f=lambda u:(a*(1-u*u)+2*b*u)/(1+u*u)
    if dlo<=0:return f(right)  # -derivative <=0 throughout => increasing
    if dhi<=0:return f(left)   # derivative <=0 throughout => decreasing
    rad=a*a+b*b
    scaled=1<<32
    v=(rad.numerator*scaled*scaled)//rad.denominator
    root=isqrt(v)
    ceil=root if R(root*root,scaled*scaled)==rad else root+1
    return R(ceil,scaled)


def certified_quadratic(path,cell,translation,normals,rhs,eps):
    center,radius,hand=cell
    require(hand==1 and radius>0,'W11 is SE2-only')
    left,right=center-radius,center+radius
    for x,y in path:
        for (nx,ny),limit in zip(normals,rhs):
            a=nx*x+ny*y
            b=ny*x-nx*y
            shift=nx*translation[0]+ny*translation[1]+eps*(abs(nx)+abs(ny))-limit
            if poly_peak((a+shift,2*b,shift-a),left,right)>0:
                return False
    return True


def upper_tables(paths,cells,normals):
    """Recalculate all candidate interval envelopes independently.

    Producer's projection tables are NOT supplied as accepted facts.
    """
    vertices=tuple(sorted({p for path in paths for p in path}))
    index={p:i for i,p in enumerate(vertices)}
    ref=[]
    for t,rad,hand in cells:
        require(hand==1,'reflection not permitted')
        left,right=t-rad,t+rad
        ref.append(tuple(tuple(interval_cos_projection_upper(nx*x+ny*y,ny*x-nx*y,left,right)
                                   for nx,ny in normals) for x,y in vertices))
    eps=tuple(R(1,2)*(abs(nx)+abs(ny)) for nx,ny in normals)
    codes=tuple(tuple(index[p] for p in path) for path in paths)
    return tuple(ref),codes,eps


def proj(table,codes,eps):
    return tuple(max(table[i][j] for i in codes)+eps[j] for j in range(8))


def check_source(src):
    fields(src,{'id','parent_w10_replay_sha256','angle_grid_denominator',
                'added_angle_radius_exact','uniform_erosion_denominator',
                'uniform_erosion_steps','max_paths','probe_next_erosion',
                'search_policy'})
    require(type(src['id']) is str and re.fullmatch('[a-z0-9][a-z0-9_-]{0,47}',src['id']) is not None,
            'invalid source id')
    require(src['parent_w10_replay_sha256']==PARENT_SHA and
            type(src['angle_grid_denominator']) is int and src['angle_grid_denominator']==8 and
            src['added_angle_radius_exact']=='1/16384' and
            type(src['uniform_erosion_denominator']) is int and src['uniform_erosion_denominator']==65536 and
            type(src['uniform_erosion_steps']) is int and src['uniform_erosion_steps']==87 and
            type(src['max_paths']) is int and 1<=src['max_paths']<=1089 and
            type(src['probe_next_erosion']) is bool and src['probe_next_erosion']==(src['max_paths']==1089) and
            src['search_policy']=='FIRST_CERTIFIED_ENVELOPE_THEN_EXACT_QUADRATIC_REPLAY',
            'unapproved W11 source/budget')
    return src['max_paths']


def inspect(cert):
    fields(cert,{'schema','scope','bridge','source','source_sha256',
         'parent_w10_replay_sha256','inherited_cayley_count','new_cayley_count',
         'angle_cells','facet_normals_exact','new_support_rhs_exact',
         'baseline_area_exact','new_area_exact','area_reduction_exact',
         'dictionary_total_paths','examined_paths','dictionary_exhausted',
         'placements','new_angle_usage','angle_usage_counts',
         'global_envelope_min_slack_exact','next_erosion_envelope_probe',
         'whole_interval_exact_quadratic_checked','orientation_group','outcome',
         'm15_native_checker_invoked','lean_machine_checked',
         'complete_angle_search_proved','global_moser_optimum_proved',
         'competitive_new_moser_bound_proved','note'})
    require((cert['schema'],cert['scope'],cert['bridge'])==(SCHEMA,SCOPE,BRIDGE),
            'W11 identity changed')
    # Fast-fail forged theorem flags before costly full-dictionary replay.
    require(cert['orientation_group']=='SE2' and
            cert['whole_interval_exact_quadratic_checked'] is True and
            all(cert[k] is False for k in ('m15_native_checker_invoked',
                 'lean_machine_checked','complete_angle_search_proved',
                 'global_moser_optimum_proved','competitive_new_moser_bound_proved'))
            and cert['note']==NOTE,
            'W11 theorem flags or source note overclaim')
    source=cert['source'];budget=check_source(source)
    require(cert['source_sha256']==w10.sha(source) and
            cert['parent_w10_replay_sha256']==PARENT_SHA,
            'source hash or W10 ancestry changed')
    normals,h9=geometry()
    rhs=tuple(v-R(87,65536) for v in h9)
    poly,area=w10.polygon(normals,rhs)
    require(area<OLD_AREA,'W11 area not strictly decreased')
    cells=angle_list()
    require(cert['inherited_cayley_count']==32 and cert['new_cayley_count']==29
        and cert['angle_cells']==[[str(t),str(r),hand] for t,r,hand in cells]
        and cert['facet_normals_exact']==[[str(x),str(y)] for x,y in normals]
        and cert['new_support_rhs_exact']==[str(z) for z in rhs]
        and cert['baseline_area_exact']==str(OLD_AREA)
        and cert['new_area_exact']==str(area)
        and cert['area_reduction_exact']==str(OLD_AREA-area),
        'polygon, angle table or area was forged')
    require(cert['dictionary_total_paths']==1089 and cert['examined_paths']==budget
            and cert['dictionary_exhausted'] is (budget==1089),
            'false path exhaustion')
    rows=cert['placements']
    require(type(rows) is list and len(rows)==budget,'missing finite path placement')
    paths=w10.grid_paths()
    basis,keys,eps=upper_tables(paths,cells,normals)
    usage=[0]*61
    global_min=None
    new_use=0
    for i,row in enumerate(rows):
        fields(row,{'path_index','angle_cell_index','translation','envelope_min_slack_exact'})
        require(type(row['path_index']) is int and row['path_index']==i,'missing/out-of-order path')
        j=row['angle_cell_index']
        require(type(j) is int and 0<=j<61,'invalid Cayley cell')
        found=None
        for k,table in enumerate(basis):
            up=proj(table,keys[i],eps)
            translation=w10.feasible_translation(normals,up,rhs)
            if translation is not None:
                found=(k,translation,up)
                break
        require(found is not None and j==found[0],
                'not the first qualified exact-envelope cell')
        require(type(row['translation']) is list and len(row['translation'])==2,
                'invalid rational translation tuple')
        tr=tuple(fraction(z) for z in row['translation'])
        require(tr==found[1],'noncanonical/forged rational translation')
        residual=tuple(h-u-w10.dot(n,tr) for h,u,n in zip(rhs,found[2],normals))
        require(all(x>=0 for x in residual),'invalid support envelope')
        s=min(residual)
        require(row['envelope_min_slack_exact']==str(s),'forged slack')
        require(certified_quadratic(paths[i],cells[j],tr,normals,rhs,R(1,2)),
                'failed exact ALL-Cayley quadratic proof')
        usage[j]+=1
        new_use+=int(j>=32)
        global_min=s if global_min is None else min(global_min,s)
    require(cert['angle_usage_counts']==usage and cert['new_angle_usage']==new_use
            and cert['global_envelope_min_slack_exact']==str(global_min),
            'aggregate angle/slack ledger forged')
    first_gap=None
    if budget==1089:
        next_rhs=tuple(z-R(88,65536) for z in h9)
        for i in range(1089):
            if all(w10.feasible_translation(normals,proj(table,keys[i],eps),next_rhs) is None
                   for table in basis):
                first_gap=i
                break
        require(first_gap is not None and cert['next_erosion_envelope_probe']=={
              'next_inward_steps':88,'first_envelope_catalog_gap_path_index':first_gap,
              'inspected_angle_cells':61,
              'meaning':'ONLY_RATIONAL_OUTER_ENVELOPE_CATALOG_GAP_NOT_GEOMETRIC_IMPOSSIBILITY'},
              'false next-envelope-gap witness')
        outcome='CERTIFIED_W11_EXTENDED_SE2_QUADRATIC_FINITE_NET'
    else:
        require(cert['next_erosion_envelope_probe'] is None,'partial receipt claimed whole-dictionary gap')
        outcome='CERTIFIED_W11_QUADRATIC_BUDGETED_PREFIX'
    require(cert['outcome']==outcome and cert['orientation_group']=='SE2'
            and cert['whole_interval_exact_quadratic_checked'] is True
            and all(cert[k] is False for k in ('m15_native_checker_invoked',
                     'lean_machine_checked','complete_angle_search_proved',
                     'global_moser_optimum_proved','competitive_new_moser_bound_proved'))
            and cert['note']==NOTE,
            'W11 overclaim or noncanonical state')
    return outcome,budget,area,first_gap


def verify(cert):
    try:
        status,n,area,gap=inspect(cert)
        return Verification(True,status,f'checked {n} finite paths; exact ALL-u quadratics; area={area}; envelope_gap={gap}')
    except (ValueError,TypeError,KeyError,IndexError,OverflowError,RecursionError,ZeroDivisionError,AssertionError) as e:
        return Verification(False,'REJECTED',f'{type(e).__name__}: {str(e)[:185]}')
