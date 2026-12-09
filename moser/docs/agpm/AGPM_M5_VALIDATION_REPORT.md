# AGPM-M5｜離線有限參考驗證紀錄

- **Date:** 2026-11-11 (Asia/Taipei)
- **Version:** M5 v0.1
- **Environment:** this isolated Python execution environment; not Windows Python 3.14
- **Dependencies:** stdlib only (`fractions.Fraction`, `unittest`, `json`, etc.)
- **Target codebase:** existing AGPM M4 verified feature branch, user-owned private repository
- **GitHub remote:** NOT MODIFIED by this M5 package
- **Actions / network:** NOT USED by the offline test scripts
- **RH/GRH:** NOT_IN_SCOPE / NOT_PROVED

## Validation expectations and results

| Check | Expected evidence | Current result |
|---|---|---|
| Existing M0–M4 test suites | 142 passed | PASS |
| M5 unit tests | 44 passed | PASS |
| All M0–M5 test suites | 186 passed | PASS |
| M5 deterministic replay | 20 case records | PASS |
| M5 independent verifier | 20 / 20 checked, including UNKNOWN cases | PASS |
| False/forged/altered proof cases | Verifier rejects mutated claim/source/child/witness/target | PASS |
| Source dimension | 2–6 finite rational axes | PASS, bounded only |
| Mixed geometric/affine split | `UNKNOWN` at 0 depth; exact `EMPTY_PROVED` after bounded split | PASS |
| Proof automation beyond finite bounded tasks | none | NOT_CLAIMED |
| Lean/Coq formal proof | none | NOT_RUN |
| Windows Python 3.14 | user local pending | NOT_RUN |

Notes: fixed-unit test counts include existing M0–M4 code retained as reference source; passing this regression suite does not prove that the independent high-dimensional checker is bug-free. M5 verifier imports the independently implemented M4 checker and thereby inherits its trust assumptions.

## Anti-overclaim protocol

`EMPTY_PROVED`: the checker validated a proof tree whose leaves each exclude all source points, with each split reconstructing an exact half-open partition.

`FULL_PROVED`: each linear predicate and the projected M4 conjunction is universally satisfied across the same source hyperbox; not a proof that the source set has a witness.

`WITNESS_PROVED`: one exact full source tuple satisfies every axis, high-dimensional inequality, formula and microcell check. There is no existence result from projection overlap alone.

`UNKNOWN`: no mathematical conclusion. Search depth/time/heuristic may be insufficient; does not imply a theorem is unprovable.

## M5 evidence files

- `evidence/AGPM_M5_REFERENCE_REPLAY.json`: deterministic M5 input certificates and checker verdicts.
- `tests/test_agpm_m5.py`: 44 unit tests (boundary, strictness, split, source fidelity, sabotage).
- `scripts/run_agpm_m5.py`: finite fixture producer.
- `scripts/verify_agpm_m5_bundle.py`: independent deterministic fixture checker; no M5 prover import.
- `src/eml_t2a/agpm/m5_search.py`: candidate search algorithm.
- `src/eml_t2a/agpm/m5_checker.py`: independently rederived high-dimensional verifier.

## Pending user-local validation

The user-side local agent should verify branch lineage, integration on `feat/agpm-m4-joint-constraint-proofs`, and Windows Python 3.14 full replay via `run_windows_local.bat`. These checks are not fabricated as performed in this environment.
