"""Deterministic offline replay. Does not access GitHub, network, or remote CI."""
import json
from pathlib import Path
from fractions import Fraction as F
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"src"))
from eml_t2a.agpm.core import RationalBox
from eml_t2a.agpm.m1_formula import Band,Affine,OuterPi,InnerPi,AllOf,AnyOf,Negate
from eml_t2a.agpm.m1_prover import make_certificate
from eml_t2a.agpm.m1_checker import verify_certificate

Z=(F(0),F(0))
def box(*axes):return RationalBox(tuple(tuple(F(x) for x in pair) for pair in axes))

CASES=[
    ("band_full",Band(0,F(0),F(1)),box((0,1),(0,1)),{}),
    ("band_empty",Band(0,F(1),F(2)),box((0,1),(0,1)),{}),
    ("false_overlap_same_cell",AllOf(Band(0,F(0),F(1,2)),Band(0,F(1,2),F(1))),box((0,1),(0,1)),{}),
    ("tautology_unresolved_annulus",AnyOf(OuterPi(Z,1),Negate(OuterPi(Z,1))),box((0,1),(0,1)),{}),
    ("split_full_partition",AnyOf(Band(0,F(0),F(1,2)),Band(0,F(1,2),F(1))),box((0,1),(0,1)),{"split_depth":1}),
    ("pi_outer_full",OuterPi(Z,1),box((4,5),(0,1)),{}),
    ("pi_outer_empty",OuterPi(Z,1),box((0,1),(0,1)),{}),
    ("pi_inner_full",InnerPi(Z,F(1),0),box((0,F(1,4)),(0,F(1,4))),{}),
    ("pi_inner_empty",InnerPi(Z,F(1),1),box((0,F(1,4)),(0,F(1,4))),{}),
    ("witness_compound",AllOf(OuterPi(Z,1),Band(0,F(4),F(8))),box((4,8),(0,4)),{"witness":(F(4),F(1))}),
    ("unknown_mixed_cell",Band(0,F(0),F(1,2)),box((0,1),(0,1)),{}),
    ("linear_empty",Affine((F(1),F(0)),F(-1),"le"),box((2,3),(0,1)),{}),
]

def run(output=None):
    cases={}
    for key,formula,cell,kwargs in CASES:
        cert=make_certificate(formula,cell,**kwargs)
        check=verify_certificate(cert)
        if not check.accepted:
            raise RuntimeError(f"independent checker rejected {key}: {check}")
        cases[key]={"certificate":cert,"check":{"accepted":check.accepted,"verdict":check.verdict,"detail":check.detail}}
    result={"project":"EveMissLab Theory-to-Algorithm / AGPM-M1", "version":"2026-11-11-m1",
            "scope":"IDENTITY_RATIONAL_WITNESS_OVER_REAL_BOX",
            "no_rh_or_grh_claim":True,"mechanical_formal_proof":False,
            "offline_only":True,"count":len(cases),"cases":cases}
    dest=Path(output) if output else root/"evidence/AGPM_M1_REFERENCE_REPLAY.json"
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    print(f"WROTE {dest} | accepted={len(cases)}/{len(cases)} | UNKNOWN is unresolved only")
    return result

if __name__=="__main__":
    run(sys.argv[1] if len(sys.argv)>1 else None)
