"""AGPM-Moser W9: exact joint support / rational-normal / per-path translation search.

PRODUCER SIDE ONLY. The independent W9 checker does not import this module.

The interval upper bound is a rational sufficient certificate for every
parameter in the W8-selected Cayley interval.  Failure to find a rational
translation is NOT evidence that a geometric placement is impossible.
"""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0, moser_w3_core as w3, moser_w5_core as w5
from . import moser_w8_checker as w8c

SCHEMA='agpm-moser-w9-joint-facet-translation-v1'
SCOPE='W8_PINNED_SE2_FINITE_NET_JOINT_NORMAL_SUPPORT_AND_PATHWISE_TRANSLATIONS'
BRIDGE='EXACT_RATIONAL_CAYLEY_PROJECTION_PLUS_INDEPENDENT_PATHWISE_TRANSLATIONS'
PARENT_REPLAY_SHA='f33e005959a02aa6129de8e0ba49fa689c14a5f10e44bbdb818ce0d5b7c87827'
PARENT_MAIN_SHA='f36c97b978988f729b51cf84008fda365df7dee6d6797da6d93920bbd0d47645'
DEN=65536
STEP=35
TILT_DEN=32768
CATALOG_LENGTH=17
NOTE=('W8-pinned 1089-path finite dictionary, original per-path SE2 Cayley cells, '
      'one rational translation per path and exact support erosion. Finite '
      '17-geometry catalog only; all 1089 continuous-cell placements are '
      'certified. Candidate search results do not prove any global Moser '
      'minimum, best angle choice, or the absence of unmodeled placements. '
      'W3 analytic mesh bridge and Python M1 rule kernel are not Lean-checked.')


def parse_source(s):
    keys={'id','parent_w8_replay_sha256','parent_w8_main_certificate_sha256',
          'support_inward_denominator','support_inward_steps',
          'normal_tilt_denominator','max_catalog_candidates','search_policy'}
    if type(s) is not dict or set(s)!=keys:raise ValueError('noncanonical W9 source')
    if type(s['id']) is not str or w0._NAME.fullmatch(s['id']) is None:raise ValueError('invalid id')
    if (s['parent_w8_replay_sha256'],s['parent_w8_main_certificate_sha256'])!=(PARENT_REPLAY_SHA,PARENT_MAIN_SHA):
        raise ValueError('unrecognized W8 parent')
    if type(s['support_inward_denominator']) is not int or s['support_inward_denominator']!=DEN:
        raise ValueError('support denominator changed')
    if type(s['support_inward_steps']) is not int or s['support_inward_steps']!=STEP:
        raise ValueError('support search baseline changed')
    if type(s['normal_tilt_denominator']) is not int or s['normal_tilt_denominator']!=TILT_DEN:
        raise ValueError('normal denominator changed')
    if type(s['max_catalog_candidates']) is not int or not 1<=s['max_catalog_candidates']<=CATALOG_LENGTH:
        raise ValueError('catalog budget outside bounds')
    if s['search_policy']!='BOUNDED_JOINT_NORMAL_RHS_WITH_EXACT_PATHWISE_TRANSLATION':
        raise ValueError('unsupported joint search policy')
    return s['max_catalog_candidates']


def catalog(base):
    if len(base)!=8 or any(type(k) is not int for k in base):raise ValueError('eight W8 normal steps required')
    res=[(0,tuple(base))]
    for i in range(8):
        for sign in (-1,1):
            cand=list(base);cand[i]+=sign
            res.append((1+2*i+(0 if sign<0 else 1),tuple(cand)))
    return tuple(res)


def reference(parent):
    w8=parent
    source=w8['optimized_w5_certificate']['source']
    poly,n,q,budget,policy,cells=w5.read_source(source)
    if (n,q,len(w3.grid_dictionary(n,q)),policy)!=(2,F(1,4),1089,'SE2_ONLY'):
        raise ValueError('W8 finite source unexpectedly changed')
    if budget<1089 or len(w8['optimized_w5_certificate']['placements'])!=1089:
        raise ValueError('W8 finite dictionary not complete')
    parent_poly=tuple((w0.rational(x),w0.rational(y)) for x,y in w8['new_container_polygon'])
    if poly!=parent_poly:raise ValueError('W8 polygon mismatch')
    counts=tuple(w8['chosen_signed_tilt_steps'])
    normals=w8c.tilted_normals(counts,TILT_DEN)
    supports=tuple(w8c.dot(normals[i],parent_poly[i]) for i in range(8))
    return counts,normals,supports,poly,w0.polygon_area(poly),cells


def shape(support,counts):
    """Reconstruct all facets from exact rational halfplanes; no floats."""
    pts,area=w8c.polygon(support,counts,TILT_DEN)
    return pts,area


def candidate_rows(source,parent):
    limit=parse_source(source)
    counts,base_n,base_h,poly0,area0,cells=reference(parent)
    rhs=tuple(x-F(STEP,DEN) for x in base_h)
    rows=[]
    for index,steps in catalog(counts)[:limit]:
        try:
            pts,area=shape(rhs,steps)
        except (ValueError,ZeroDivisionError):
            rows.append({'catalog_index':index,'normal_steps':list(steps),
                         'polygon_valid':False,'area_exact':None})
            continue
        rows.append({'catalog_index':index,'normal_steps':list(steps),
                     'polygon_valid':True,'area_exact':str(area)})
    viable=[(F(row['area_exact']),row['catalog_index'],tuple(row['normal_steps']))
            for row in rows if row['polygon_valid'] and 0<F(row['area_exact'])<area0]
    if not viable:raise ValueError('no smaller convex catalog polygon')
    _,chosen_index,chosen_steps=min(viable)
    return (counts,base_n,base_h,poly0,area0,cells,rhs,rows,chosen_index,chosen_steps)


def project_upper(path,cell,normals,eps):
    t,h,hand=cell
    cI,sI=w5.trig_interval(t,h)
    answers=[]
    for ax,ay in normals:
        u=max(w5.add(w5.scale(cI,ax*x+ay*hand*y),
                     w5.scale(sI,ay*x-ax*hand*y))[1] for x,y in path)
        answers.append(u+eps*(abs(ax)+abs(ay)))
    return tuple(answers)


def pick_translation(normals,rhs):
    """Search every exact pairwise halfplane-line intersection.

    The fixed eight normal directions positively span R^2, so a nonempty
    feasible intersection is bounded and has a vertex. Return centroid of
    distinct feasible vertices, a concrete exact rational witness.
    """
    vertices=set()
    for i,(ax,ay) in enumerate(normals):
        a=rhs[i]
        for j in range(i+1,len(normals)):
            bx,by=normals[j];b=rhs[j]
            determinant=ax*by-ay*bx
            if determinant==0:continue
            xy=((a*by-ay*b)/determinant,(ax*b-a*bx)/determinant)
            if all(nx*xy[0]+ny*xy[1]<=v for (nx,ny),v in zip(normals,rhs)):
                vertices.add(xy)
    if not vertices:return None
    return tuple(sum((xy[k] for xy in sorted(vertices)),F(0))/len(vertices) for k in range(2))


def placements(source,parent):
    counts,n0,h0,p0,area0,cells,h,rows,index,steps=candidate_rows(source,parent)
    poly,area=shape(h,steps)
    normals=w8c.tilted_normals(steps,TILT_DEN)
    full=w3.grid_dictionary(2,F(1,4))
    selected=parent['optimized_w5_certificate']['placements']
    eps=F(1,2)
    outputs=[];midpoints=set();minimum=None
    for i,path in enumerate(full):
        row=selected[i]
        if type(row['path_index']) is not int or row['path_index']!=i:
            raise ValueError('W8 placement order changed')
        cell_idx=row['angle_cell_index'];cell=cells[cell_idx]
        if cell[2]!=1:raise ValueError('W9 only permits SE2')
        up=project_upper(path,cell,normals,eps)
        rhs=tuple(hi-ui for hi,ui in zip(h,up))
        t=pick_translation(normals,rhs)
        if t is None:raise ValueError(f'candidate not certified for path {i}')
        residual=min(v-nx*t[0]-ny*t[1] for (nx,ny),v in zip(normals,rhs))
        if residual<0:raise ValueError('negative certified margin')
        minimum=residual if minimum is None else min(minimum,residual)
        cosine,sine=w5.midpoint_rotation(cell[0]); hand=cell[2]
        coords=tuple((cosine*x-hand*sine*y+t[0],sine*x+hand*cosine*y+t[1]) for x,y in path)
        midpoints.update(coords)
        outputs.append((i,cell_idx,t,residual,coords))
    return {'catalog_rows':rows,'chosen_index':index,'steps':steps,'rhs':h,
            'old_normals':n0,'new_normals':normals,'old_polygon':p0,
            'new_polygon':poly,'old_area':area0,'new_area':area,
            'eps':eps,'placements':outputs,'points':tuple(sorted(midpoints)),
            'min_slack':minimum}
