"""W15 UNTRUSTED producer: three-sample joint source-liftability dual bound.

Does not establish sufficiency of liftability. Uses a fixed rational quadratic
multiplier as a provably necessary condition, not a heuristic exclusion.
"""
from __future__ import annotations
from fractions import Fraction as Q
from . import moser_w10_core as w10,moser_w13_core as w13,moser_w14_core as w14

SCHEMA='agpm-moser-w15-joint-sample-dual-v1'
SCOPE='W14_PINNED_THREE_SAMPLE_JOINT_QUADRATIC_NECESSITY_SE2_FINITE_NET'
BRIDGE='EXACT_RATIONAL_WEIGHTED_TWO_STEP_MINIMUM_PLUS_CUBIC_BERNSTEIN'
PARENT_REPLAY_SHA='227683b464a98f2d64a6c18a5d1e12d10e7b79230fa6828296af24e9946c004f'
PARENT_MAIN_SHA='eaac3378818fb7ac18b552d4c217ab2cdef743f4a8cb84c48d35ab09a5a6354e'
PARENT_COMMIT='b1393d1de8872f016adeb2f25008b0d2aee58928'
A=Q(1,4)
B=Q(1)
THRESHOLD=Q(5,16)
PARENT_STEP=2048
TARGET_STEP=2190
DEN=65536
NOTE=('W15 uses the SAME middle sample for both adjacent Lipschitz steps. '
      'For any true 1-Lipschitz source, (1/4)|z1|^2+|z2-z1|^2<=5/16. '
      'An exact lower bound over CLOSED independent quantization squares '
      'greater than 5/16 proves the rounded triple unliftable. '
      'Only 48 new paths are removed beyond W14 364, leaving 677. '
      'The retained 677 are not proven liftable; they receive full exact '
      'SE2 finite-dictionary placement certificates under the W3 analytic bridge. '
      'All angle choices are W14-parent pinned, step 2190 is a selected '
      '8-facet valid shape, not a globally optimal or competitive Moser bound. '
      'No native CAD/Lean check, no all-angle or shape completeness.')


def coordinate_min(p1,p2):
    """Exact convex 1D minimum over two closed rounding intervals.

    For x in I around p1, choose y=projection onto J around p2.
    Stationary points of the three quadratic pieces plus endpoints suffice.
    """
    xlo,xhi=p1-Q(1,8),p1+Q(1,8)
    ylo,yhi=p2-Q(1,8),p2+Q(1,8)
    candidates={xlo,xhi}
    for t in (Q(0),ylo,yhi,B*ylo/(A+B),B*yhi/(A+B)):
        candidates.add(max(xlo,min(xhi,t)))
    return min(A*x*x+B*max(Q(0),ylo-x,x-yhi)**2 for x in candidates)


def dual_min(path):
    return sum((coordinate_min(path[1][j],path[2][j]) for j in (0,1)),Q(0))


def partition(paths,parent):
    original_kept=parent['retained_indices']
    if len(original_kept)!=725 or parent['liftability_excluded_count']!=364:
        raise ValueError('W14 parent partition differs')
    additional=[];remaining=[]
    for idx in original_kept:
        lower=dual_min(paths[idx])
        if lower>THRESHOLD:
            additional.append({'path_index':idx,'dual_minimum_exact':str(lower),
                               'dual_threshold_exact':str(THRESHOLD)})
        else:remaining.append(idx)
    if len(additional)!=48 or len(remaining)!=677:
        raise AssertionError('W15 joint necessary screen changed')
    return additional,remaining


def solve(parent,budget):
    if budget not in (40,677) or type(budget) is not int:
        raise ValueError('W15 supports full 677 or prefix 40')
    paths=w10.dictionary()
    additional,remaining=partition(paths,parent)
    poly,area=w10.polygon(TARGET_STEP)
    _,old_area=w10.polygon(PARENT_STEP)
    rhs=tuple(h-Q(TARGET_STEP,DEN) for h in w10.SUPPORTS)
    cells=w13.cells()
    assert len(cells)==65 and area<old_area
    original={row['path_index']:row for row in parent['placements']}
    records=[];counts=[0]*65;multi=0;nonconstant=0
    for rank,idx in enumerate(remaining[:budget]):
        original_row=original[idx]
        preferred=original_row['angle_cell_index']
        segments=4 if rank<16 else 2
        knots=w14.motion_for(paths[idx],cells[preferred],segments,rhs)
        if knots is None:
            raise RuntimeError('W15 preferred W14 angle lost certified placement at '+str(idx))
        records.append({'path_index':idx,'angle_cell_index':preferred,'segments':segments,
                        'translation_knots':[[str(v) for v in pair] for pair in knots]})
        counts[preferred]+=1
        multi+=int(segments==4)
        nonconstant+=int(len(set(knots))>1)
    return {'original_paths':paths,'new_exclusions':additional,'retained_indices':remaining,
            'placements':records,'polygon':poly,'area':area,'old_area':old_area,
            'facet_rhs':rhs,'angle_counts':counts,'multi':multi,'dynamic':nonconstant}
