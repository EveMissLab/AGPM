"""AGPM runnable demonstrations.

Run from the repository root:

    python demos/run_demos.py              # all demos
    python demos/run_demos.py m15_sqrt2    # one demo (names: see --list)
    python demos/run_demos.py --list
    python demos/run_demos.py --json demos/demo_output.json

Pure standard library, Python 3.10+.  Each demo imports the repository's own
producer and its own independent checker from the milestone's ``src`` folder,
prints the statement, the key exact output and the checker verdict, and runs a
negative control (a tampered certificate or a false statement) that must be
rejected or left unproved.  The exit code is 0 only if every demo behaves as
expected.
"""
from __future__ import annotations

import argparse
import contextlib
import copy
import json
import platform
import sys
import time
from fractions import Fraction as F
from pathlib import Path

sys.dont_write_bytecode = True   # leave the clone clean (no __pycache__ folders)

REPO = Path(__file__).resolve().parents[1]
DEMOS_DIR = REPO / 'demos'
INPUTS = DEMOS_DIR / 'inputs'

M15_DIR = REPO / 'methodology' / 'AGPM_M15_Sturm_RealClosed_Univariate_2026-11-15' / 'M15_DELTA_ONLY'
M13_DIR = REPO / 'methodology' / 'AGPM_M13_Geometric_Proof_Gateway_2026-11-15' / 'M13_DELTA_ONLY'
METHODOLOGY_SRC = REPO / 'methodology' / 'src'
MOSER_DIR = REPO / 'moser'
MOSER_SRC = MOSER_DIR / 'src'


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

@contextlib.contextmanager
def milestone_src(src: Path):
    """Put one milestone's ``src`` first on sys.path, and forget its modules afterwards.

    ``methodology/src`` and ``moser/src`` both ship a package called ``eml_t2a``,
    so modules are dropped from sys.modules when a demo ends.
    """
    if not src.is_dir():
        raise FileNotFoundError(f'missing milestone source folder: {src}')
    before = set(sys.modules)
    sys.path.insert(0, str(src))
    try:
        yield
    finally:
        try:
            sys.path.remove(str(src))
        except ValueError:
            pass
        for name in set(sys.modules) - before:
            del sys.modules[name]


def load_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'))


def rel(path: Path) -> str:
    return path.resolve().relative_to(REPO).as_posix()


def qs(x: F) -> str:
    return str(x)


def decimal(q: F, digits: int, rounding: str) -> str:
    """Exact decimal rendering of a rational, rounded 'down' or 'up' (outward)."""
    scale = 10 ** digits
    n = q * scale
    k = n.numerator // n.denominator
    if rounding == 'up' and k * n.denominator != n.numerator:
        k += 1
    sign = '-' if k < 0 else ''
    k = abs(k)
    return f'{sign}{k // scale}.{str(k % scale).zfill(digits)}'


def pt(p) -> str:
    return '(' + ', '.join(str(F(v)) for v in p) + ')'


def lin(coeffs, names, const=F(0)) -> str:
    """Pretty exact affine expression, e.g. 'x1 - y - 1'."""
    parts = []
    for c, n in zip(coeffs, names):
        c = F(c)
        if c == 0:
            continue
        mag = abs(c)
        term = n if mag == 1 else f'{mag}*{n}'
        parts.append(('-' if c < 0 else '+', term))
    const = F(const)
    if const != 0 or not parts:
        parts.append(('-' if const < 0 else '+', str(abs(const))))
    out = ''
    for i, (s, t) in enumerate(parts):
        out += (('-' if s == '-' else '') + t) if i == 0 else f' {s} {t}'
    return out


def control(description: str, expected: str, observed: str, ok: bool, detail: str = '') -> dict:
    return {'description': description, 'expected': expected, 'observed': observed,
            'detail': detail, 'behaved_as_expected': bool(ok)}


# ---------------------------------------------------------------------------
# M15: exact univariate Sturm decision
# ---------------------------------------------------------------------------

def demo_m15_sqrt2() -> dict:
    src_true = INPUTS / 'm15_sqrt2_in_0_2.json'
    src_false = INPUTS / 'm15_sqrt2_in_0_1_false.json'
    with milestone_src(M15_DIR / 'src'):
        from agpm_m15.producer import produce
        from agpm_m15.independent_checker import verify

        receipt = produce(load_json(src_true))
        check = verify(receipt)
        res = receipt['result']
        cell = receipt['proof']['cells'][res['decisive_cell_index']]
        iv = receipt['proof']['root_intervals'][cell['root_index']]
        lo, hi = F(iv['left']), F(iv['right'])
        # sqrt(2) in [lo, hi]  <=>  lo^2 <= 2 <= hi^2 (lo, hi > 0): shown for the reader
        brackets = lo > 0 and lo * lo <= 2 <= hi * hi
        ok_main = check.accepted and res['truth'] is True and brackets

        # control 1: false statement (domain [0,1])
        r_false = produce(load_json(src_false))
        c_false = verify(r_false)
        ok_c1 = c_false.accepted and r_false['result']['truth'] is False

        # control 2: tampered receipt (move the decisive root interval to [3/2, 2])
        forged = copy.deepcopy(receipt)
        forged['proof']['root_intervals'][cell['root_index']] = {
            'left': '3/2', 'right': '2', 'root_count': 1}
        c_forged = verify(forged)
        ok_c2 = not c_forged.accepted

    return {
        'name': 'm15_sqrt2',
        'title': 'M15 exact Sturm decision: x^2 - 2 = 0 has a root in [0, 2]',
        'milestone': 'M15',
        'statement': 'There is a real x with 0 <= x <= 2 and x^2 - 2 = 0.',
        'formula': '∃x∈[0,2]: x²−2=0',
        'inputs': [rel(src_true), rel(src_false)],
        'key_values': {
            'truth': str(res['truth']).lower(),
            'decisive_root_interval': f'[{iv["left"]}, {iv["right"]}]',
            'decisive_root_interval_decimal': f'[{decimal(lo, 6, "down")}, {decimal(hi, 6, "up")}]',
            'interval_brackets_sqrt2': f'({lo})^2 = {lo*lo} <= 2 <= {hi*hi} = ({hi})^2',
            'roots_isolated': (f"{len(receipt['proof']['root_intervals'])} (all real roots of the square-free "
                               f"product of x^2 - 2 and the domain endpoints, x(x - 2)(x^2 - 2))"),
            'sign_cells_checked': str(len(receipt['proof']['cells'])),
        },
        'verdict': check.status + ' ' + check.detail,
        'checker_accepted': check.accepted,
        'negative_controls': [
            control('False statement: same equation on [0, 1] (sqrt(2) > 1).',
                    'producer answers truth=false and the checker accepts that answer',
                    f'truth={str(r_false["result"]["truth"]).lower()}, checker {c_false.status}',
                    ok_c1),
            control('Tampered receipt: decisive root interval replaced by [3/2, 2].',
                    'checker rejects', c_forged.status, ok_c2, c_forged.detail),
        ],
        'scope': ('One variable, polynomials with rational coefficients, one quantifier over an '
                  'interval. Not multivariate quantifier elimination; not a formal (Lean/Coq) proof.'),
        'ok': ok_main and ok_c1 and ok_c2,
    }


# ---------------------------------------------------------------------------
# M13: Farkas certificates for rational polyhedra
# ---------------------------------------------------------------------------

def _m13_combination(source, multipliers):
    """Weighted sum of source rows and pulled-back target rows (display only)."""
    d = source['dimension']
    P = None
    for stage in source['projection_chain']:
        M = [[F(v) for v in row] for row in stage['matrix']]
        P = M if P is None else [[sum((M[i][k] * P[k][j] for k in range(len(P))), F(0))
                                  for j in range(d)] for i in range(len(M))]
    rows = [([F(c) for c in r['coeffs']], F(r['bound'])) for r in source['constraints']]
    for r in source['target']:
        c = [F(v) for v in r['coeffs']]
        rows.append(([sum((c[t] * P[t][j] for t in range(len(c))), F(0)) for j in range(d)],
                     F(r['bound'])))
    ws = [F(w) for w in multipliers]
    coeffs = [sum((w * r[0][j] for w, r in zip(ws, rows)), F(0)) for j in range(d)]
    bound = sum((w * r[1] for w, r in zip(ws, rows)), F(0))
    return rows, coeffs, bound


def _row_text(coeffs, bound, names=('x1', 'x2')):
    return f'{lin(coeffs, names)} <= {bound}'


def demo_m13_farkas() -> dict:
    fx = M13_DIR / 'fixtures'
    cases = [('global_exclusion', ['1', '1']), ('multistage_exclusion', ['2', '1'])]
    with milestone_src(M13_DIR / 'src'):
        from agpm_m13.producer import make_receipt
        from agpm_m13.independent_checker import check

        out = {}
        ok_main = True
        for name, mult in cases:
            source = load_json(fx / f'{name}.json')
            receipt = make_receipt(source, 'GLOBAL_DISJOINT', {'nonnegative_multipliers': mult})
            decision = check(source, receipt)
            rows, coeffs, bound = _m13_combination(source, mult)
            ok_main = ok_main and decision.accepted and all(c == 0 for c in coeffs) and bound < 0
            out[name] = (source, receipt, decision, rows, coeffs, bound, mult)

        # negative control: wrong multipliers on the multistage case
        source, receipt = out['multistage_exclusion'][0], out['multistage_exclusion'][1]
        forged = copy.deepcopy(receipt)
        forged['proof']['nonnegative_multipliers'] = ['1', '1']
        c_forged = check(source, forged)
        ok_c1 = not c_forged.accepted
        # second control: a claim of disjointness for a source that DOES meet its target
        wsrc = load_json(fx / 'global_witness.json')
        c_false = check(wsrc, make_receipt(wsrc, 'GLOBAL_DISJOINT', {'nonnegative_multipliers': ['1', '1', '1']}))
        ok_c2 = not c_false.accepted

    g = out['global_exclusion']
    m = out['multistage_exclusion']
    kv = {
        'global_exclusion.rows': ' ; '.join(_row_text(c, b) for c, b in g[3]),
        'global_exclusion.multipliers': ', '.join(g[6]),
        'global_exclusion.combination': _row_text(g[4], g[5]) + '   (impossible)',
        'multistage_exclusion.rows': ' ; '.join(_row_text(c, b) for c, b in m[3]),
        'multistage_exclusion.multipliers': ', '.join(m[6]),
        'multistage_exclusion.combination': _row_text(m[4], m[5]) + '   (impossible)',
    }
    return {
        'name': 'm13_farkas',
        'title': 'M13 Farkas certificate: a polyhedron never maps into a target set',
        'milestone': 'M13',
        'statement': ('No point (x1, x2) of the half-plane x1 >= 1 is sent by the linear map '
                      '(x1, x2) -> x1 into the target y <= 0 (and the same for the two-stage map '
                      '(x1, x2) -> x1 -> 2*x1). Certificate: non-negative multipliers that combine '
                      'the inequalities into 0 <= negative number.'),
        'formula': '¬∃x∈ℝ²: x1 ≥ 1 ∧ P(x) ≤ 0',
        'inputs': [rel(fx / 'global_exclusion.json'), rel(fx / 'multistage_exclusion.json'),
                   rel(fx / 'global_witness.json')],
        'key_values': kv,
        'verdict': f'{g[2].status} / {m[2].status} ({g[2].reason})',
        'checker_accepted': g[2].accepted and m[2].accepted,
        'negative_controls': [
            control('Tampered certificate: multistage multipliers changed from (2, 1) to (1, 1).',
                    'checker rejects', c_forged.status, ok_c1, c_forged.reason),
            control('False statement: a disjointness certificate (multipliers 1, 1, 1) for '
                    'global_witness.json, whose source does reach the target (witness point (1, 0)).',
                    'checker rejects', c_false.status, ok_c2, c_false.reason),
        ],
        'scope': ('Rational linear inequalities and rational linear maps only. The multipliers are '
                  'supplied with the fixture; the producer does not search for them. Not a general '
                  'geometry theorem prover.'),
        'ok': ok_main and ok_c1 and ok_c2,
    }


# ---------------------------------------------------------------------------
# M0 / M1: certified pi enclosure and EMPTY/FULL/UNKNOWN classification
# ---------------------------------------------------------------------------

def demo_m0_pi_annulus() -> dict:
    cfg_path = INPUTS / 'm1_pi_annulus.json'
    cfg = load_json(cfg_path)
    terms = cfg['pi_terms']
    with milestone_src(METHODOLOGY_SRC):
        from eml_t2a.agpm.core import RationalBox, certified_pi
        from eml_t2a.agpm.m1_formula import OuterPi
        from eml_t2a.agpm.m1_prover import make_certificate
        from eml_t2a.agpm.m1_checker import verify_certificate, _pi_bounds

        pi = certified_pi(terms)                  # M0 producer
        lo_c, hi_c = _pi_bounds(terms)            # M1 checker's independent arithmetic
        pi_ok = (pi.lower, pi.upper) == (lo_c, hi_c) and pi.lower < pi.upper
        # sanity for the reader: the enclosure contains 3.14159265358979323846 (pi to 20 places)
        ref_lo, ref_hi = F(314159265358979323846, 10 ** 20), F(314159265358979323847, 10 ** 20)
        pi_ok = pi_ok and pi.lower < ref_hi and ref_lo < pi.upper

        center = tuple(F(v) for v in cfg['annulus']['center'])
        atom = OuterPi(center, cfg['annulus']['shell'])
        rows = []
        ok_main = pi_ok
        certs = {}
        for b in cfg['boxes']:
            box = RationalBox(tuple(tuple(F(v) for v in ax) for ax in b['axes']))
            cert = make_certificate(atom, box, pi_terms=terms)
            v = verify_certificate(cert)
            certs[b['id']] = cert
            good = v.accepted and cert['claim'] == b['expected_claim']
            ok_main = ok_main and good
            rows.append((b, cert['claim'], v))

        nc = cfg['negative_control']
        forged = copy.deepcopy(certs['box_inside_annulus'])
        forged['box'] = nc['tampered_axes']
        v_forged = verify_certificate(forged)
        ok_c1 = not v_forged.accepted

    kv = {
        'pi_lower_decimal': decimal(pi.lower, 20, 'down'),
        'pi_upper_decimal': decimal(pi.upper, 20, 'up'),
        'pi_enclosure_width': f'< 10^-{len(str(int(1 / (pi.upper - pi.lower)))) - 1}',
        'pi_lower_exact_size': f'{len(str(pi.lower.numerator))}-digit numerator / {len(str(pi.lower.denominator))}-digit denominator',
        'producer_and_checker_pi_bounds_identical': str(pi_ok).lower(),
    }
    for b, claim, v in rows:
        axes = ' x '.join(f'[{a[0]},{a[1]})' for a in b['axes'])
        kv[f'box {axes}'] = f'{claim}  (checker: {v.verdict})'
    return {
        'name': 'm0_pi_annulus',
        'title': 'M0/M1 certified pi enclosure and box-vs-annulus classification',
        'milestone': 'M0, M1',
        'statement': ('pi lies in an exact rational interval obtained from Machin\'s formula '
                      f'(pi = 16 atan(1/5) - 4 atan(1/239), {terms} series terms). Using it, '
                      'boxes are classified against the annulus pi <= |p| < 2 pi: '
                      '[4,5)x[0,1) lies entirely inside (FULL), [0,1)x[0,1) lies entirely in the '
                      'hole (EMPTY), and [3,4)x[0,1) straddles the circle |p| = pi, so the answer '
                      'is UNKNOWN.'),
        'formula': 'π ∈ [L, U];  box ⊆ {p : π ≤ |p| < 2π}  /  box ∩ {…} = ∅  /  UNKNOWN',
        'inputs': [rel(cfg_path)],
        'key_values': kv,
        'verdict': '; '.join(f'{b["id"]}: {v.verdict}' for b, _, v in rows),
        'checker_accepted': all(v.accepted for _, _, v in rows),
        'negative_controls': [
            control(nc['description'], 'checker rejects', v_forged.verdict, ok_c1, v_forged.detail),
        ],
        'scope': ('Restricted formula language (coordinate bands, rational affine inequalities, '
                  'pi-annuli, AND/OR/NOT) over rational boxes. Outside it, or when the box is not '
                  'decided by the rules, the answer is UNKNOWN, which is not a proof of anything.'),
        'ok': ok_main and ok_c1,
    }


# ---------------------------------------------------------------------------
# M8: exact one-fiber Fourier-Motzkin elimination
# ---------------------------------------------------------------------------

def _m8_constraint_text(c) -> str:
    rel_ = '<' if c['relation'] == 'lt' else '<='
    return f'{lin(c["coeffs"], ("x1", "x2", "y"), c["bias"])} {rel_} 0'


def demo_m8_fourier_motzkin() -> dict:
    cfg_path = INPUTS / 'm8_fourier_motzkin.json'
    cfg = load_json(cfg_path)
    com = cfg['common']
    with milestone_src(METHODOLOGY_SRC):
        from eml_t2a.agpm.m1_formula import Band
        from eml_t2a.agpm.m3_types import PiMicroCell
        from eml_t2a.agpm.m5_search import LinearBound
        from eml_t2a.agpm.m8_elimination import make_m8_certificate
        from eml_t2a.agpm.m8_checker import verify_m8_certificate

        band = com['side_condition']['band']
        formula = Band(band['axis'], F(band['lower']), F(band['upper']))
        mc = com['side_condition']['pi_microcell']
        cells = (PiMicroCell(tuple(F(v) for v in mc['center']), mc['shell'], mc['radial_level'],
                             mc['radial_index'], mc['angular_level'], mc['angular_index']),)
        base = tuple(tuple(F(v) for v in ax) for ax in com['base_axes'])

        def build(case, constraints=None):
            cons = constraints if constraints is not None else case['constraints']
            lbs = tuple(LinearBound(tuple(F(v) for v in c['coeffs']), F(c['bias']), c['relation'])
                        for c in cons)
            return make_m8_certificate(formula, base_axes=base,
                                       fiber_interval=tuple(F(v) for v in case['fiber_interval']),
                                       cells=cells, constraints=lbs, mode=case['mode'],
                                       depth=case['depth'], pi_terms=com['pi_terms'])

        results = {}
        ok_main = True
        for case in cfg['cases']:
            cert = build(case)
            v = verify_m8_certificate(cert)
            ok_main = ok_main and v.accepted and v.verdict == case['expected_verdict']
            results[case['id']] = (case, cert, v)

        nc = cfg['negative_control']
        case, good_cert, _ = results[nc['case']]
        cons = copy.deepcopy(case['constraints'])
        cons[nc['constraint_index']]['relation'] = nc['new_relation']
        honest = build(case, cons)                 # producer cannot prove it: UNKNOWN
        v_honest = verify_m8_certificate(honest)
        forged = copy.deepcopy(honest)
        forged['claim'] = good_cert['claim']
        forged['proof'] = copy.deepcopy(good_cert['proof'])
        v_forged = verify_m8_certificate(forged)
        ok_c1 = honest['claim'] == 'UNKNOWN' and v_honest.verdict == 'UNRESOLVED_ONLY' and not v_forged.accepted

    a_case, a_cert, a_v = results['all_some_x_dependent_interval']
    n_case, n_cert, n_v = results['no_pair_needs_split']

    def proj_text(cert):
        return ' ; '.join(
            f'[{i}] {lin(r["coeffs"], ("x1", "x2"), r["bias"])} {"<" if r["relation"] == "lt" else "<="} 0'
            for i, r in enumerate(cert['projection']))

    split = n_cert['proof']
    kv = {
        'ALL_SOME.constraints': ' ; '.join(_m8_constraint_text(c) for c in a_case['constraints']),
        'ALL_SOME.exact_projection_P(x)': proj_text(a_cert),
        'ALL_SOME.verdict': a_v.verdict,
        'NO_PAIR.constraints': ' ; '.join(_m8_constraint_text(c) for c in n_case['constraints']),
        'NO_PAIR.exact_projection_P(x)': proj_text(n_cert),
        'NO_PAIR.proof': (f'split x{split["axis"] + 1} at {split["cut"]}: left {split["left"]["rule"]}'
                          f'(row {split["left"].get("row_index")}), right {split["right"]["rule"]}'
                          f'(row {split["right"].get("row_index")})') if split.get('rule') == 'FM_SPLIT_NO_PAIR' else split.get('rule'),
        'NO_PAIR.verdict': n_v.verdict,
    }
    return {
        'name': 'm8_fourier_motzkin',
        'title': 'M8 exact Fourier-Motzkin elimination of one real variable',
        'milestone': 'M8',
        'statement': ('Base box B = [1,2) x [1,2); every x in B also satisfies the side condition '
                      'G(x): 0 <= x1 < 4 and x in the quarter-disc sector of radius pi '
                      '(angle in [0, pi/2)). (1) ALL_SOME: for every x in B there is a real y in '
                      '[0,2) with x1 - 1 <= y < x1 - 1/2. (2) NO_PAIR: there is no x in B and no '
                      'real y in [0,2) with y >= x1 - 1, y >= 2 - x1 and y < 1/2.'),
        'formula': '∀x∈B ∃y∈[0,2): x1−1 ≤ y < x1−½   and   ¬∃x∈B ∃y∈[0,2): y ≥ x1−1 ∧ y ≥ 2−x1 ∧ y < ½',
        'inputs': [rel(cfg_path)],
        'key_values': kv,
        'verdict': f'{a_v.verdict} / {n_v.verdict}',
        'checker_accepted': a_v.accepted and n_v.accepted,
        'negative_controls': [
            control(nc['description'],
                    'producer returns UNKNOWN; transplanted proof is rejected by the checker',
                    f'producer {honest["claim"]} (checker {v_honest.verdict}); transplanted proof: {v_forged.verdict}',
                    ok_c1, v_forged.detail),
        ],
        'scope': ('One continuous real variable y over a half-open rational interval, rational '
                  'affine constraints, a rational half-open base box (2 to 5 dimensions). No '
                  'nonlinear elimination, no unbounded fibers, no general quantifier elimination; '
                  'UNKNOWN when the bounded proof search does not close.'),
        'ok': ok_main and ok_c1,
    }


# ---------------------------------------------------------------------------
# Moser W14 + W15 + W16: exact classification of 1,089 grid paths
# ---------------------------------------------------------------------------

def demo_w16_paths() -> dict:
    src_path = MOSER_DIR / 'examples' / 'agpm_moser_w16_closed_fibers.json'
    src = load_json(src_path)
    case = next(c for c in src['cases'] if c['id'] == 'complete_closed_sample_fibers')
    with milestone_src(MOSER_SRC):
        from eml_t2a.agpm.moser_w16_prover import issue
        from eml_t2a.agpm.moser_w16_checker import (verify, original_dictionary,
                                                    excluded_by_pair, excluded_by_dual)

        cert = issue(case)                          # producer: full classification
        v = verify(cert)                            # checker: recomputes all 1,089 paths
        detail = json.loads(v.detail) if v.accepted else {}
        ok_main = (v.accepted and detail.get('total') == 1089 and detail.get('pairwise_excluded') == 364
                   and detail.get('dual_excluded') == 48 and detail.get('closed_liftable') == 677
                   and detail.get('complete') is True)

        paths = original_dictionary()
        i_pair = cert['w14_pairwise_excluded_indices'][0]
        i_dual = cert['w15_dual_excluded_indices'][0]
        w = cert['witnesses'][0]
        i_wit = w['path_index']
        ok_main = ok_main and excluded_by_pair(paths[i_pair]) and excluded_by_dual(paths[i_dual])

        # reasons, for the reader (same formulas as the checker)
        from eml_t2a.agpm.moser_w16_checker import one_axis_quadratic_min
        p = paths[i_pair]
        pair_reason = ''
        for i, j in ((0, 1), (0, 2), (1, 2)):
            allowance = F(1, 8) if i == 0 else F(1, 4)
            sx = max(F(0), abs(p[i][0] - p[j][0]) - allowance)
            sy = max(F(0), abs(p[i][1] - p[j][1]) - allowance)
            if sx * sx + sy * sy > F((j - i) ** 2, 4):
                pair_reason = (f'samples z({F(i, 2)}) and z({F(j, 2)}) would be at squared distance '
                               f'>= {sx * sx + sy * sy}, but arc length {F(j - i, 2)} allows at most {F((j - i) ** 2, 4)}')
                break
        q = paths[i_dual]
        dual_min = sum((one_axis_quadratic_min(q[1][k], q[2][k]) for k in (0, 1)), F(0))
        dual_reason = (f'minimum over both rounding squares of |z(1/2)|^2/4 + |z(1)-z(1/2)|^2 is {dual_min} '
                       f'> 5/16, but real samples give at most 1/16 + 1/4 = 5/16')

        # negative control: move one witness sample just outside its closed rounding square
        forged = copy.deepcopy(cert)
        g2 = paths[i_wit][2]
        bad = (g2[0] + F(1, 8) + F(1, 128), g2[1])
        forged['witnesses'][0]['sample_at_one'] = [qs(bad[0]), qs(bad[1])]
        v_forged = verify(forged)
        ok_c1 = not v_forged.accepted

    kv = {
        'total_paths': '1089',
        'impossible_by_pairwise_distance_W14': str(len(cert['w14_pairwise_excluded_indices'])),
        'impossible_by_exact_quadratic_minimum_W15': str(len(cert['w15_dual_excluded_indices'])),
        'realizable_with_explicit_witness_W16': str(len(cert['witnesses'])),
        'witnesses_using_a_square_boundary_tie': str(cert['closed_square_boundary_witness_count']),
        f'example impossible (pairwise) path #{i_pair}': ' -> '.join(pt(p) for p in paths[i_pair]) + f'  [{pair_reason}]',
        f'example impossible (quadratic) path #{i_dual}': ' -> '.join(pt(p) for p in paths[i_dual]) + f'  [{dual_reason}]',
        f'example realizable path #{i_wit}': ' -> '.join(pt(p) for p in paths[i_wit]),
        f'witness samples for #{i_wit}': (f'z(1/2) = {pt(w["sample_at_half"])}, z(1) = {pt(w["sample_at_one"])}, '
                                          f'|z(1/2)|^2 = {w["first_squared_distance"]}, '
                                          f'|z(1)-z(1/2)|^2 = {w["second_squared_distance"]} (both <= 1/4)'),
    }
    return {
        'name': 'w16_paths',
        'title': 'Moser W14+W15+W16: exact classification of 1,089 grid paths',
        'milestone': 'Moser W14, W15, W16',
        'statement': ('In a deliberately coarse demonstration model: a curve of length 1 starts at '
                      '(0,0) and is sampled at arc length 1/2 and 1; each sample is rounded to the '
                      'grid (1/4)Z^2 (closed rounding squares of half-width 1/8, so boundary ties may '
                      'round either way). Of the 1,089 grid paths in the W3 dictionary, 412 cannot '
                      'arise (364 by a pairwise-distance argument, 48 by an exact quadratic minimum) '
                      'and 677 can, each with explicit rational samples on the 1/128 grid. This is '
                      'not progress on the Moser constant.'),
        'formula': '1089 = 364 + 48 (impossible) + 677 (explicit witnesses)',
        'inputs': [rel(src_path)],
        'key_values': kv,
        'verdict': f'{v.verdict} {v.detail}',
        'checker_accepted': v.accepted,
        'negative_controls': [
            control(f'Tampered certificate: witness sample z(1) for path #{i_wit} moved to {pt(bad)}, '
                    '1/128 outside its closed rounding square.',
                    'checker rejects', v_forged.verdict, ok_c1, v_forged.detail),
        ],
        'scope': ('A deliberately coarse demonstration model (grid step 1/4, two samples). It is '
                  'not progress on the Moser worm constant and makes no area claim. 160 of the 677 '
                  'witnesses use a point on a rounding-square boundary, so the classification is '
                  'complete only under set-valued (closed) rounding, not for every deterministic '
                  'tie-break rule.'),
        'ok': ok_main and ok_c1,
    }


# ---------------------------------------------------------------------------
# Moser FBE-R02: exact Farkas-Cayley exclusion of one unit worm from one polygon
# ---------------------------------------------------------------------------

def _unit_polyline_checker_side(lengths, turns):
    """Rebuild a polyline from exact lengths and Cayley turn parameters (demo-side, exact)."""
    if sum(lengths, F(0)) != 1 or any(l <= 0 for l in lengths):
        raise ValueError('not a unit-length polyline')
    dirs = [(F(1), F(0))]
    for t in turns:
        d = 1 + t * t
        c, s = (1 - t * t) / d, 2 * t / d
        u = dirs[-1]
        dirs.append((u[0] * c - u[1] * s, u[0] * s + u[1] * c))
    verts = [(F(0), F(0))]
    for l, u in zip(lengths, dirs):
        verts.append((verts[-1][0] + l * u[0], verts[-1][1] + l * u[1]))
    for i, l in enumerate(lengths):
        dx, dy = verts[i + 1][0] - verts[i][0], verts[i + 1][1] - verts[i][1]
        if dx * dx + dy * dy != l * l:
            raise ValueError('segment length mismatch')
    return verts


def demo_fbe_exclusion() -> dict:
    with milestone_src(MOSER_SRC):
        from eml_t2a.agpm import moser_fbe_r02_core as core
        from eml_t2a.agpm.moser_fbe_r02_checker import verify_all_o2_farkas_unsat

        suite = core.build_exact_17_curve_suite()
        worm = next(c for c in suite if c['curve_id'] == 'CrossAudit4_9_20')
        polygon = core._reconstruct_fbe_r01_hull()
        ucert = core.build_exact_all_o2_farkas_unsat_certificate(
            'FBE_R01_K_fbe_ddc0995', polygon, worm, core.CROSS_AUDIT_VS_FBE_R01_LEAVES,
            required_eps_lower_bound=F(1, 3000))

        lengths = (F(9, 20), F(1, 6), F(1, 24), F(41, 120))
        turns = (F(1), F(1, 4), F(1, 8))
        verts = _unit_polyline_checker_side(lengths, turns)
        same_worm = [tuple(v) for v in worm['vertices']] == verts
        ok_flag, msg = verify_all_o2_farkas_unsat(ucert, {'CrossAudit4_9_20': verts})
        charts = sorted({(lf['mirror'], lf['chart']) for lf in ucert['leaves']})
        ok_main = ok_flag and same_worm and len(charts) == 4

        # negative control: present the same certificate for the polygon enlarged x2
        forged = copy.deepcopy(ucert)
        big = [(2 * F(x), 2 * F(y)) for x, y in ((F(a), F(b)) for a, b in ucert['target_hull_vertices'])]
        forged['target_hull_vertices'] = [[f'{x.numerator}/{x.denominator}', f'{y.numerator}/{y.denominator}'] for x, y in big]
        area = sum((big[i][0] * big[(i + 1) % len(big)][1] - big[i][1] * big[(i + 1) % len(big)][0]
                    for i in range(len(big))), F(0)) / 2
        forged['target_hull_area_exact'] = f'{area.numerator}/{area.denominator}'
        ok_forged, msg_forged = verify_all_o2_farkas_unsat(forged, {'CrossAudit4_9_20': verts})
        # and show the enlarged polygon really does hold the worm (one explicit placement)
        shift = (F(-1, 4), F(-1, 8))
        placed = [(x + shift[0], y + shift[1]) for x, y in verts]
        n = len(big)
        fits_big = all(
            (big[(i + 1) % n][0] - big[i][0]) * (p[1] - big[i][1])
            - (big[(i + 1) % n][1] - big[i][1]) * (p[0] - big[i][0]) >= 0
            for p in placed for i in range(n))
        ok_c1 = (not ok_forged) and fits_big

    poly_txt = ', '.join(f'({F(x)}, {F(y)})' for x, y in ucert['target_hull_vertices'])
    eps = F(ucert['global_l1_robust_eps_exact'])
    kv = {
        'worm': 'polyline with segment lengths 9/20, 1/6, 1/24, 41/120 (total exactly 1); '
                'turns given by Cayley parameters 1, 1/4, 1/8 (90, ~28.07, ~14.25 degrees)',
        'worm_vertices': ' -> '.join(pt(v) for v in verts),
        'polygon_vertex_count': str(ucert['target_hull_vertex_count']),
        'polygon_vertices': poly_txt,
        'polygon_area_exact': f'{ucert["target_hull_area_exact"]} (~{decimal(F(ucert["target_hull_area_exact"]), 6, "down")})',
        'leaves': f'{ucert["leaf_count"]} dyadic angle intervals over 4 charts (rotation half x reflection), max depth {ucert["max_dyadic_depth"]}',
        'robustness_margin_eps (FBE-R02 L1 thickness)': f'{decimal(eps, 6, "down")}... > 1/3000',
        'sample_leaf': (f'angle chart (mirror={ucert["leaves"][0]["mirror"]}, half={ucert["leaves"][0]["chart"]}), '
                        f't in [{F(ucert["leaves"][0]["interval"][0])}, {F(ucert["leaves"][0]["interval"][1])}], '
                        f'facets {ucert["leaves"][0]["facets"]}, worm vertices {ucert["leaves"][0]["curve_vertices"]}, '
                        f'min of certificate quadratic = {decimal(F(ucert["leaves"][0]["exact_min_on_interval"]), 6, "down")}... > 0'),
    }
    return {
        'name': 'fbe_exclusion',
        'title': 'Moser FBE-R02: one unit worm does not fit in one given polygon',
        'milestone': 'Moser FBE-R02',
        'statement': ('This specific unit-length 4-segment polyline (the "worm" CrossAudit4_9_20) '
                      'fits inside this given 9-vertex convex polygon under no rotation, no '
                      'reflection and no translation. For every angle interval the certificate '
                      'names three polygon edges and three worm vertices whose positive Farkas '
                      'combination cancels the translation and leaves a quadratic in the Cayley '
                      'angle parameter that is strictly positive on the whole interval.'),
        'formula': '∀ρ∈O(2) ∀τ∈ℝ²: ρ·W + τ ⊄ K',
        'inputs': ['moser/src/eml_t2a/agpm/moser_fbe_r02_core.py (worm, leaf table, polygon from FBE-R01 placements)'],
        'key_values': kv,
        'verdict': f'ACCEPTED: {msg}' if ok_flag else f'REJECTED: {msg}',
        'checker_accepted': ok_flag,
        'negative_controls': [
            control('Tampered certificate: the same leaves presented for the polygon enlarged x2 '
                    '(which does hold the worm: translate it by (-1/4, -1/8)).',
                    'checker rejects; the explicit placement fits the enlarged polygon',
                    f'{"ACCEPTED" if ok_forged else "REJECTED"}; worm fits enlarged polygon: {str(fits_big).lower()}',
                    ok_c1, msg_forged),
        ],
        'scope': ('One curve and one polygon. The polygon is presented as a given polygon; nothing '
                  'is claimed about universal covers, the Moser constant, or optimality. Its '
                  'vertices come from the FBE-R01 curve placements (their convex hull); here it is '
                  'simply a given polygon. FBE-R00 is not used (its checker failed the audit).'),
        'ok': ok_main and ok_c1,
    }


# ---------------------------------------------------------------------------
# driver
# ---------------------------------------------------------------------------

DEMOS = [
    ('m15_sqrt2', demo_m15_sqrt2),
    ('m13_farkas', demo_m13_farkas),
    ('m0_pi_annulus', demo_m0_pi_annulus),
    ('m8_fourier_motzkin', demo_m8_fourier_motzkin),
    ('w16_paths', demo_w16_paths),
    ('fbe_exclusion', demo_fbe_exclusion),
]


def print_result(i, n, r, seconds):
    print('=' * 78)
    print(f'[{i}/{n}] {r["name"]}: {r["title"]}')
    print('-' * 78)
    print(f'Statement : {r["statement"]}')
    print('Key output:')
    for k, v in r['key_values'].items():
        print(f'  - {k}: {v}')
    print(f'Checker   : {r["verdict"]}')
    for c in r['negative_controls']:
        print(f'Negative control: {c["description"]}')
        print(f'  expected: {c["expected"]}')
        print(f'  observed: {c["observed"]}' + (f'  [{c["detail"]}]' if c['detail'] else ''))
    print(f'Scope     : {r["scope"]}')
    print(f'Result    : {"PASS" if r["ok"] else "FAIL"} ({seconds:.2f} s)')


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description='Run the AGPM demonstrations.')
    ap.add_argument('names', nargs='*', help='demo names (default: all)')
    ap.add_argument('--list', action='store_true', help='list demo names and exit')
    ap.add_argument('--json', metavar='PATH', help='also write machine-readable results to PATH')
    args = ap.parse_args(argv)
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except (AttributeError, ValueError):
        pass
    if args.list:
        for name, _ in DEMOS:
            print(name)
        return 0
    known = dict(DEMOS)
    unknown = [n for n in args.names if n not in known]
    if unknown:
        print('unknown demo(s): ' + ', '.join(unknown) + ' (use --list)', file=sys.stderr)
        return 2
    selected = [(n, f) for n, f in DEMOS if not args.names or n in args.names]

    results = []
    t_all = time.perf_counter()
    for i, (name, fn) in enumerate(selected, 1):
        t0 = time.perf_counter()
        try:
            r = fn()
        except Exception as exc:  # a crash is a failed demo, never a silent pass
            r = {'name': name, 'title': '(crashed)', 'statement': '', 'key_values': {},
                 'verdict': f'ERROR {type(exc).__name__}: {exc}', 'checker_accepted': False,
                 'negative_controls': [], 'scope': '', 'ok': False}
        dt = time.perf_counter() - t0
        print_result(i, len(selected), r, dt)
        r['seconds'] = round(dt, 2)
        results.append(r)
    total = time.perf_counter() - t_all
    passed = sum(r['ok'] for r in results)
    print('=' * 78)
    print(f'SUMMARY: {passed}/{len(results)} demos behaved as expected in {total:.1f} s')
    for r in results:
        print(f'  {"PASS" if r["ok"] else "FAIL"}  {r["name"]}')

    if args.json:
        doc = {
            'schema': 'agpm-demos-output-v1',
            'generated_by': 'python demos/run_demos.py --json ' + args.json,
            'python': platform.python_version(),
            'all_ok': passed == len(results),
            'total_seconds': round(total, 1),
            'demos': [{
                'name': r['name'],
                'title': r['title'],
                'milestone': r.get('milestone', ''),
                'statement': r['statement'],
                'formula': r.get('formula', ''),
                'scope': r['scope'],
                'inputs': r.get('inputs', []),
                'key_values': r['key_values'],
                'verdict': r['verdict'],
                'checker_accepted': r['checker_accepted'],
                'negative_controls': r['negative_controls'],
                'negative_control_verdict': ' | '.join(c['observed'] for c in r['negative_controls']),
                'ok': r['ok'],
                'seconds': r['seconds'],
                'command': f'python demos/run_demos.py {r["name"]}',
            } for r in results],
        }
        out = Path(args.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(f'wrote {out}')
    return 0 if passed == len(results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
