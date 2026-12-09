"""Untrusted W5 producer, exact fractions and self-contained proof receipts."""
from __future__ import annotations
from fractions import Fraction as F
from .core import RationalBox
from .m1_prover import make_certificate
from . import moser_w0_core as w0
from . import moser_w3_core as w3
from . import moser_w3_prover as w3p
from . import moser_w5_core as w5


def issue(source):
    poly,n,q,budget,policy,cells=w5.read_source(source)
    all_paths=w3.grid_dictionary(n,q)
    processed=min(budget,len(all_paths))
    epsilon=F(1,2*n)+q
    placements=[];missing=[];unique_points=set()
    for i,path in enumerate(all_paths[:processed]):
        choice=w5.choose(path,cells,poly,epsilon)
        if choice is None:
            missing.append(i)
        else:
            j,(tx,ty,moved,upper)=choice
            placements.append((i,j,tx,ty,moved,upper))
            unique_points.update(moved)
    ordered_points=tuple(sorted(unique_points))
    indices={p:i for i,p in enumerate(ordered_points)}
    source_formula=w3p.margin_formula(poly,epsilon)
    witnesses=[]
    for x,y in ordered_points:
        host=RationalBox(((x-F(1,4),x+F(1,4)),(y-F(1,4),y+F(1,4))))
        cert=make_certificate(source_formula,host,witness=(x,y))
        if cert['claim']!='WITNESS_PROVED':raise RuntimeError('W5 AGPM-M1 midpoint witness failed')
        witnesses.append({'point':[str(x),str(y)],'m1_witness':cert})
    catalog=[]
    for t,h,e in cells:
        (c0,c1),(s0,s1)=w5.trig_interval(t,h)
        catalog.append({'t_lower':str(t-h),'t_upper':str(t+h),
                        'cos_lower':str(c0),'cos_upper':str(c1),
                        'sin_lower':str(s0),'sin_upper':str(s1),'handedness':e})
    records=[{'path_index':i,'angle_cell_index':j,'translation':[str(tx),str(ty)],
              'midpoint_vertex_indices':[indices[v] for v in moved],
              'worst_case_halfplane_upper':str(upper)}
             for i,j,tx,ty,moved,upper in placements]
    exhaustive=processed==len(all_paths)
    cover=exhaustive and not missing
    reflected=any(cells[item[1]][2]==-1 for item in placements)
    outcome=('NOT_EXHAUSTED' if not exhaustive else
             'FINITE_ANGLE_CATALOG_INSUFFICIENT' if missing else
             'EXHAUSTIVE_INTERVAL_MOTION_COVER_CERTIFIED')
    return {
      'schema':w5.SCHEMA,'scope':w5.SCOPE,'bridge':w5.BRIDGE,
      'source':source,'source_sha256':w0.digest(source),
      'dictionary':{'total_paths':len(all_paths),'processed_paths':processed,
                    'all_paths_sha256':w0.digest(w3.path_records(all_paths)),
                    'prefix_sha256':w0.digest(w3.path_records(all_paths[:processed])),
                    'epsilon':str(epsilon),'exhausted':exhaustive,
                    'rounded_paths_not_assumed_unit_length':True},
      'container_area_exact':str(w0.polygon_area(poly)),
      'trig_enclosures':catalog,
      'placements':records,'unplaced_path_indices':missing,
      'm1_midpoint_witnesses':witnesses,
      'agpm_m1_midpoint_witness_count':len(witnesses),
      'outcome':outcome,
      'all_selected_rotation_intervals_verified':True,
      'covers_normalized_curve_class_subject_to_bridge':cover,
      'reflection_used':reflected,
      'se2_cover_certified_subject_to_bridge':cover and not reflected,
      'e2_cover_certified_subject_to_bridge':cover,
      'optimal_moser_proved':False,'competitive_new_moser_bound_proved':False,
      'finite_catalog_failure_is_counterexample':False,
      'lean_machine_checked':False,'note':w5.NOTE,
    }
