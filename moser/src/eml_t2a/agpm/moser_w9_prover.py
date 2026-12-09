"""W9 untrusted producer. A W9 certificate is valid only after W9 independent check."""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w0_core as w0,moser_w9_core as w9
from . import moser_w8_checker as w8c
from . import moser_w3_prover as w3p,moser_w5_core as w5
from .m1_prover import make_certificate
from .core import RationalBox


def issue(source,parent):
    w9.parse_source(source)
    if w0.digest(parent)!=w9.PARENT_MAIN_SHA or not w8c.verify(parent).accepted:
        raise ValueError('W8 parent not independently accepted')
    if parent['outcome']!='CERTIFIED_RATIONAL_NORMAL_TILT_GRID_STOP':
        raise ValueError('wrong W8 parent status')
    p=w9.placements(source,parent)
    poly=p['new_polygon'];eps=p['eps']
    formula=w3p.margin_formula(poly,eps)
    allpoints=p['points'];lookup={xy:i for i,xy in enumerate(allpoints)}
    witnesses=[]
    for x,y in allpoints:
        point=(x,y)
        box=RationalBox(((x-F(1,4),x+F(1,4)),(y-F(1,4),y+F(1,4))))
        cert=make_certificate(formula,box,witness=point)
        if cert['claim']!='WITNESS_PROVED':raise ValueError('AGPM M1 midpoint witness failed')
        witnesses.append({'point':[str(x),str(y)],'m1_witness':cert})
    rows=[]
    for i,cell,t,slack,pts in p['placements']:
        rows.append({'path_index':i,'angle_cell_index':cell,
                     'translation':[str(t[0]),str(t[1])],
                     'midpoint_vertex_indices':[lookup[xy] for xy in pts],
                     'min_interval_facet_slack_exact':str(slack)})
    is_full=source['max_catalog_candidates']==w9.CATALOG_LENGTH
    outcome=('CERTIFIED_JOINT_FINITE_CATALOG_AREA_WINNER' if is_full
             else 'CERTIFIED_JOINT_BUDGETED_CATALOG_IMPROVEMENT')
    return {
        'schema':w9.SCHEMA,'scope':w9.SCOPE,'bridge':w9.BRIDGE,
        'source':source,'source_sha256':w0.digest(source),
        'parent_w8_main_certificate_sha256':w0.digest(parent),'parent_w8_main_certificate':parent,
        'baseline_normals_exact':[[str(a),str(b)] for a,b in p['old_normals']],
        'new_normals_exact':[[str(a),str(b)] for a,b in p['new_normals']],
        'new_support_rhs_exact':list(map(str,p['rhs'])),
        'candidate_catalog':p['catalog_rows'],
        'selected_catalog_index':p['chosen_index'],
        'selected_signed_normal_tilt_steps':list(p['steps']),
        'old_container_polygon':[[str(x),str(y)] for x,y in p['old_polygon']],
        'new_container_polygon':[[str(x),str(y)] for x,y in poly],
        'base_area_exact':str(p['old_area']),'new_area_exact':str(p['new_area']),
        'area_reduction_exact':str(p['old_area']-p['new_area']),
        'area_reduction_fraction':str((p['old_area']-p['new_area'])/p['old_area']),
        'dictionary_total_paths':len(rows),'dictionary_exhausted':len(rows)==1089,
        'tube_epsilon_exact':str(eps),
        'placements':rows,'min_certified_interval_slack_exact':str(p['min_slack']),
        'm1_midpoint_witnesses':witnesses,
        'agpm_m1_midpoint_witness_count':len(witnesses),
        'outcome':outcome,'catalog_exhausted':is_full,
        'all_selected_cayley_intervals_certified':True,
        'all_pathwise_translations_exact_rational':True,
        'se2_cover_certified_subject_to_w3_bridge':True,
        'certified_catalog_geometry_minimum_only':is_full,
        'global_moser_optimum_proved':False,
        'competitive_new_moser_bound_proved':False,
        'all_rotation_angles_exhausted':False,
        'continuous_local_optimum_proved':False,
        'lean_machine_checked':False,
        'note':w9.NOTE,
    }
