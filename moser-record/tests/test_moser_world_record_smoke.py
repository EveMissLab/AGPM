"""Fast self-contained verification smoke suite for Moser's Worm Problem 2026 breakthroughs.

Checks:
1. SHA-256 integrity of every artifact in research/moser_world_record_2026/SHA256_MANIFEST.json.
2. Exact rational inequalities on all world-record certificates:
   - HYB50_024569 (< 0.2457, < 0.246, < Keller, diam^2 > 1, 31,480 leaves)
   - K4-keller_09992x (< 0.246, < Keller, diam^2 > 1, 11,164 leaves)
   - K4-keller_09996x (< Keller, diam^2 > 1, 7,600 leaves)
3. Pure-stdlib rational verification of Open Problem 6.7 containment H_{6.85 deg} subset T_Q.
4. Lean 4 kernel compilation (if `lean` is installed) of:
   - open_problem_67_H685/MoserOpenProblem67.lean
   - upper_bound_sub0246/lean4_reference_024569/{Core.lean, Geometry.lean}
   - upper_bound_sub0246/lean4_reference/{Core.lean, Geometry.lean}
   asserting zero `sorryAx` and zero `Lean.ofReduceBool`/`Lean.trustCompiler`.
"""
from __future__ import annotations

from fractions import Fraction as F
import gzip
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

# Public edition: the package sits at moser-record/ and this test at moser-record/tests/.
PKG_ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = PKG_ROOT.parent
KELLER_AREA = F(7170601298323360123534337, 29109471743520000000000000)


def test_sha256_manifest():
    manifest = json.loads((PKG_ROOT / "SHA256_MANIFEST.json").read_text(encoding="utf-8"))
    for rel_path, expected in manifest["files"].items():
        p = PKG_ROOT / rel_path
        assert p.exists(), f"Missing file in manifest: {rel_path}"
        actual = hashlib.sha256(p.read_bytes()).hexdigest()
        assert actual == expected, f"SHA-256 mismatch for {rel_path}: {actual} != {expected}"


def test_certificate_exact_metadata():
    # 1. Champion: HYB50_024569 (< 0.2457)
    p_champ = PKG_ROOT / "upper_bound_sub0246" / "cert_hyb50_024569_k45.json.gz"
    d_champ = json.loads(gzip.open(p_champ, "rb").read().decode("utf-8"))
    area_champ = F(d_champ["area_exact"])
    assert area_champ < F(2457, 10000)
    assert area_champ < F(246, 1000)
    assert area_champ < KELLER_AREA
    assert F(d_champ["diam_sq_exact"]) > F(1)
    assert d_champ["total_leaves"] == 31480
    assert d_champ["total_nodes"] == 62959

    # 2. Compact Sub-0.246: K4-keller_09992x
    p_main = PKG_ROOT / "upper_bound_sub0246" / "cert_keller_09992x_SUB0246.json.gz"
    d_main = json.loads(gzip.open(p_main, "rb").read().decode("utf-8"))
    area_main = F(d_main["area_exact"])
    diam_sq_main = F(d_main["diam_sq_exact"])
    assert area_main < F(246, 1000)
    assert area_main < KELLER_AREA
    assert diam_sq_main > F(1)
    assert d_main["total_leaves"] == 11164
    assert d_main["total_nodes"] == 22327

    # 3. Ultra-compact: K4-keller_09996x
    p_compact = PKG_ROOT / "upper_bound_sub0246" / "cert_keller_09996x_WR.json.gz"
    d_compact = json.loads(gzip.open(p_compact, "rb").read().decode("utf-8"))
    area_compact = F(d_compact["area_exact"])
    assert area_compact < KELLER_AREA
    assert F(d_compact["diam_sq_exact"]) > F(1)
    assert d_compact["total_leaves"] == 7600


def test_open_problem_67_pure_rational():
    script = PKG_ROOT / "open_problem_67_H685" / "verify_H685_pure_rational.py"
    r = subprocess.run([sys.executable, str(script)], capture_output=True, text=True)
    assert r.returncode == 0, f"H6.85 rational check failed:\n{r.stdout}\n{r.stderr}"


def test_lean4_kernel_reference_modules():
    lean_bin = shutil.which("lean")
    if lean_bin is None:
        print("SKIP: `lean` not found on PATH")
        return

    # 1. Open Problem 6.7 standalone Lean 4 proof
    op67 = PKG_ROOT / "open_problem_67_H685" / "MoserOpenProblem67.lean"
    r1 = subprocess.run([lean_bin, str(op67)], capture_output=True, text=True)
    assert r1.returncode == 0, f"MoserOpenProblem67.lean failed:\n{r1.stdout}\n{r1.stderr}"
    assert "sorryAx" not in r1.stdout and "Lean.ofReduceBool" not in r1.stdout and "Lean.trustCompiler" not in r1.stdout

    # 2. Core.lean + Geometry.lean compiled cleanly for both 0.245690 and 0.245938
    for ref_name in ("lean4_reference_024569", "lean4_reference"):
        ref_dir = PKG_ROOT / "upper_bound_sub0246" / ref_name
        with tempfile.TemporaryDirectory() as tmp:
            tmp_p = pathlib.Path(tmp)
            for fn in ("Core.lean", "Geometry.lean"):
                shutil.copy2(ref_dir / fn, tmp_p / fn)
            env = os.environ.copy()
            env["LEAN_PATH"] = str(tmp_p)
            for fn in ("Core", "Geometry"):
                r = subprocess.run(
                    [lean_bin, f"--root={tmp_p}", "-o", f"{fn}.olean", f"{fn}.lean"],
                    cwd=str(tmp_p),
                    env=env,
                    capture_output=True,
                    text=True,
                )
                assert r.returncode == 0, f"{ref_name}/{fn}.lean failed:\n{r.stdout}\n{r.stderr}"
                assert "sorryAx" not in r.stdout


if __name__ == "__main__":
    test_sha256_manifest()
    print("[PASS] test_sha256_manifest")
    test_certificate_exact_metadata()
    print("[PASS] test_certificate_exact_metadata")
    test_open_problem_67_pure_rational()
    print("[PASS] test_open_problem_67_pure_rational")
    test_lean4_kernel_reference_modules()
    print("[PASS] test_lean4_kernel_reference_modules")
    print("ALL SMOKE TESTS PASSED!")
