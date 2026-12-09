"""Create deterministic AGPM-M2 source + symbolic H-bridge receipts; offline only."""
from __future__ import annotations

import json
from pathlib import Path
import sys
from fractions import Fraction as F

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))

from eml_t2a.agpm.m1_formula import Band, Affine, AllOf, AnyOf, Negate
from eml_t2a.agpm.m2_bridge import make_bridge_certificate
from eml_t2a.agpm.m2_checker import verify_bridge_certificate

Z = (F(0), F(0))


def item(name, f, *, base=Z, step=(F(1), F(1)), key=(0, 0), level=0,
         center=Z, shell=0, radius=F(10), witness=None, split_depth=0):
    return (name, f, {"base":base, "step":step, "key":key,
                      "level":level, "center":center, "shell":shell,
                      "radius":radius, "witness":witness, "split_depth":split_depth})


def cases():
    return [
        item('outer_full', Band(0,F(4),F(5)),key=(4,0),shell=1),
        item('outer_empty', Band(0,F(0),F(1)),key=(0,0),shell=1),
        item('center_shell_0', Band(0,F(0),F(1)),key=(0,0),shell=0),
        item('same_cell_false_overlap', AllOf(Band(0,F(0),F(1,2)), Band(0,F(1,2),F(1))),shell=0),
        item('witness_joint', Band(0,F(4),F(8)),step=(F(4),F(4)),key=(1,0),shell=1,witness=(F(4),F(1))),
        item('unknown_coarse_pi_boundary', Band(0,F(3),F(4)),key=(3,0),shell=1),
        item('split_full', AnyOf(Band(0,F(0),F(1,2)),Band(0,F(1,2),F(1))),shell=0,split_depth=1),
        item('level1_full', Band(0,F(4),F(5)),level=1,key=(8,0),shell=1),
        item('negative_index_shell0', Band(0,F(-1),F(0)),key=(-1,-1),shell=0),
        item('shifted_center_full', Band(0,F(10),F(11)),key=(10,0),center=(F(6),F(0)),shell=1),
        item('affine_empty',Affine((F(1),F(0)),F(-1),'le'),key=(4,0),shell=1),
        item('affine_full',Affine((F(1),F(0)),F(-6),'lt'),key=(4,0),shell=1),
        item('complement_full', AnyOf(Band(0,F(0),F(1)),Negate(Band(0,F(0),F(1)))),shell=0),
        item('radial_any_target_radius',Band(0,F(4),F(5)),key=(4,0),shell=1,radius=F(1,100)),
        item('candidate_unresolved_other_shell', Band(0,F(2),F(4)),key=(2,0),shell=1),
    ]


def run(output: str | None = None):
    records = {}
    for name, expr, args in cases():
        cert = make_bridge_certificate(expr, **args)
        result = verify_bridge_certificate(cert)
        if not result.accepted:
            raise RuntimeError('producer failed independent checker for '+name+': '+result.detail)
        records[name] = {'certificate':cert, 'checker_verdict':result.verdict}
    result = {
        'project':'AGPM / EveMissLab',
        'version':'2026-11-11-m2-symbolic-h',
        'source_scope':'2D_RATIONAL_GRID_M1_CONDITIONAL_REGION',
        'target_scope':'BOUNDED_OPEN_DISC_SYMBOLIC_H_IMAGE',
        'no_rh_or_grh_claim': True,
        'full_formal_lean_proof': False,
        'pi_transcendental_coordinate_evaluation': False,
        'offline_only': True,
        'count':len(records), 'cases':records,
    }
    dst=Path(output) if output else ROOT/'evidence'/'AGPM_M2_REFERENCE_REPLAY.json'
    dst.parent.mkdir(parents=True,exist_ok=True)
    dst.write_text(json.dumps(result,sort_keys=True,indent=2,ensure_ascii=False)+'\n', encoding='utf-8')
    print('WROTE', dst, '|', len(records),'accepted bridge receipts including UNKNOWN')
    return result


if __name__=='__main__':
    run(sys.argv[1] if len(sys.argv)>1 else None)
