"""W12 untrusted receipt producer; all claims require moser_w12_checker."""
from __future__ import annotations
from fractions import Fraction as F
from . import moser_w12_core as c
from . import moser_w11_core as w11,moser_w10_core as w10


def source_scope(src):
    keys={'id','parent_w11_replay_sha256','parent_w11_commit',
          'base_inward_step','target_inward_step','inward_denominator',
          'new_cayley_centers','new_cayley_radius','max_paths','search_policy'}
    if type(src) is not dict or set(src)!=keys:raise ValueError('W12 source fields')
    if (src['parent_w11_replay_sha256']!=c.PARENT_SHA or src['parent_w11_commit']!=c.PARENT_COMMIT
        or type(src['id']) is not str or src['id'] not in ('complete_affine_translation','budget_40_affine_translation')
        or type(src['base_inward_step']) is not int or src['base_inward_step']!=87
        or type(src['target_inward_step']) is not int or src['target_inward_step']!=132
        or type(src['inward_denominator']) is not int or src['inward_denominator']!=65536
        or src['new_cayley_centers']!=['-385/512','385/512']
        or src['new_cayley_radius']!='1/65536'
        or type(src['max_paths']) is not int or src['max_paths'] not in (40,1089)
        or (src['id']=='complete_affine_translation')!=(src['max_paths']==1089)
        or src['search_policy']!='FIRST_CERTIFIED_ENDPOINT_LP_AND_CUBIC_BERNSTEIN'):
        raise ValueError('W12 source policy mismatch')
    return src['max_paths']


def issue(src):
    budget=source_scope(src)
    out=c.solve(budget)
    area,base=out['area'],out['old_area']
    return {'schema':c.SCHEMA,'scope':c.SCOPE,'bridge':c.BRIDGE,
            'source':src,'source_sha256':w11.digest(src),
            'parent_w11_replay_sha256':c.PARENT_SHA,
            'angle_cells':[[str(t),str(r),hand] for t,r,hand in c.cells()],
            'old_area_exact':str(base),'new_area_exact':str(area),
            'area_reduction_exact':str(base-area),
            'new_polygon':[[str(x),str(y)] for x,y in out['polygon']],
            'facet_normals':[[str(x),str(y)] for x,y in w10.NORMALS],
            'new_support_rhs':[str(h-F(c.STEP,c.DEN)) for h in w10.SUPPORTS],
            'finite_dictionary_total':c.MAX_PATHS,'examined_paths':budget,
            'dictionary_exhausted':budget==c.MAX_PATHS,
            'placements':out['placements'],'used_angle_counts':out['usage'],
            'new_angle_placements':sum(out['usage'][61:]),
            'nonconstant_affine_placements':out['nonconstant'],
            'certified_bernstein_subdivision_depth':c.MAX_DEPTH,
            'orientation_group':'SE2',
            'outcome':('CERTIFIED_W12_AFFINE_CAYLEY_FINITE_NET' if budget==1089
                        else 'CERTIFIED_W12_BUDGETED_PREFIX'),
            'complete_angle_search_proved':False,
            'native_m15_checker_invoked':False,
            'lean_machine_checked':False,
            'global_moser_optimum_proved':False,
            'competitive_new_moser_bound_proved':False,
            'note':c.NOTE}
