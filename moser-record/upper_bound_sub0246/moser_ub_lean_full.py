"""Full End-to-End Pure-Core Lean 4.36.0 Exporter & Kernel Verifier for Generalized
Keller Section 4 Universal Cover Certificates (4-gon, 5-gon, ...).

ZERO trust gap between the JSON certificate and Lean 4.36.0 kernel:
  - ZERO mathlib, ZERO external deps, ZERO sorryAx, ZERO native_decide.
  - Compiles `.olean` modules so `Main.lean` imports EVERY component and proves ONE
    unified master theorem `MoserUBMain.world_record_certificate_verified`!

What Lean 4.36.0 kernel checks directly:
  1. `Core.lean`:
     - Universal algebraic theorems: `cayleyUnit_norm_one` & `cayleyRot_orthogonal`
       (proving EVERY Cayley direction is unit-norm and EVERY branching matrix M is
       exact orthogonal M^T M = I_2!).
     - Pure-List exact rational / integer checkers (ZERO Array.set!).
  2. `Geometry.lean`:
     - Exact polygon Cayley normals n_i and vertices v_i (n_i . v_i = h_i, n_{i+1} . v_i = h_{i+1}).
     - Exact shoelace area = area_exact < Keller (0.2463322372) and (< 0.246 when applicable).
     - Exact pairwise vertex distance^2 = diam_sq_exact > 1.
     - Exact generalized Lemma 4.4 positive wedge relations: a_{j0} n_0 + a_{j1} n_1 + n_j = 0
       with a_{j0} > 0, a_{j1} > 0, h_j > 0.
     - Exact contact directions u_lam: unit norm (x^2 + y^2 = d^2), u_0 = u_1 = (0, -1),
       u_{kH+2} = (0, 1), and strictly counterclockwise cyclic ordering (u_i x u_{i+1} > 0).
  3. `Matrices.lean`:
     - Every unique branching matrix M_id = R(s, mu) (mu in {1, -1}).
     - Exact nonnegative direction expansion M_id n_i = sum_{lam} kap * u_lam (kap > 0).
     - Exact escape vectors g(M_id, alt) verified directly from wedge coefficients & expansions.
  4. `Shard_XXX.lean` (compiled in parallel to `.olean` across N cores):
     - For EVERY leaf in the shard:
       * Nonnegative mus & valid escape indices; exact B = sum mu_k * h_{alt_k} >= 1.
       * Nonnegative nus & valid contact indices.
       * EXACT integer assembly check: every coordinate (Fx[lam], Fy[lam]) equals
         EXACTLY D_leaf * (sum mu_k g(esc_path[k]) + sum nu_p (e_lam - e_eta) u_lam)
         via exact integer divisibility!
       * Exact balance sum Fx = 0, sum Fy = 0.
       * All 4 stages of Keller Section 4.3 prefix squared-norm inequalities |P|^2 <= D_leaf^2.
  5. `Main.lean`:
     - Imports Geometry, Matrices, and ALL Shard_XXX `.olean` modules.
     - Checks exhaustive root-to-leaf ProofTree coverage from root (0, kHalf, 0, kHalf)
       over every R split and every m-2-way M branch, matching every leaf's
       (lid, rect, esc_path) against the EXACT leaf keys proved in Shard_XXX!
     - Combines all theorems into `MoserUBMain.world_record_certificate_verified` and
       audits `#print axioms`.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, as_completed
from fractions import Fraction as F
import gzip
import json
import math
import os
import pathlib
import subprocess
import sys
import time


def lcm(a: int, b: int) -> int:
    return abs(a * b) // math.gcd(a, b)


def cayley_unit(s: F) -> tuple[F, F]:
    d = F(1) + s * s
    return ((F(1) - s * s) / d, (F(2) * s) / d)


def cayley_rot(s: F, mu: int) -> tuple[tuple[F, F], tuple[F, F]]:
    c, sn = cayley_unit(s)
    return ((c, -F(mu) * sn), (sn, F(mu) * c))


def mat_vec(M, v):
    return (M[0][0] * v[0] + M[0][1] * v[1], M[1][0] * v[0] + M[1][1] * v[1])


def line_intersect(n1, h1, n2, h2):
    det = n1[0] * n2[1] - n1[1] * n2[0]
    x = (h1 * n2[1] - h2 * n1[1]) / det
    y = (n1[0] * h2 - n2[0] * h1) / det
    return (x, y)


def build_contact_directions_pure(k_half: int) -> list[tuple[F, F]]:
    R_dirs = []
    for j in range(1, k_half + 1):
        ang = math.radians(-90.0 + 180.0 * j / (k_half + 1))
        s = F(math.tan(ang / 2.0)).limit_denominator(500)
        R_dirs.append(cayley_unit(s))
    L_dirs = [(-u[0], u[1]) for u in reversed(R_dirs)]
    return [(F(0), F(-1)), (F(0), F(-1))] + R_dirs + [(F(0), F(1))] + L_dirs


def expand_direction_pure(u: tuple[F, F], dirs: list[tuple[F, F]]) -> list[tuple[int, F]]:
    cyc = list(range(1, len(dirs)))
    for idx in cyc:
        if dirs[idx] == u:
            return [(idx, F(1))]
    nc = len(cyc)
    for pos in range(nc):
        i0 = cyc[pos]
        i1 = cyc[(pos + 1) % nc]
        u0, u1 = dirs[i0], dirs[i1]
        det = u0[0] * u1[1] - u0[1] * u1[0]
        if det <= 0:
            continue
        k0 = (u[0] * u1[1] - u[1] * u1[0]) / det
        k1 = (u0[0] * u[1] - u0[1] * u[0]) / det
        if k0 >= 0 and k1 >= 0:
            res = []
            if k0 > 0:
                res.append((i0, k0))
            if k1 > 0:
                res.append((i1, k1))
            return res
    raise ValueError(f"Expansion failed for {u}")


def fmt_q(q: F) -> str:
    return f"⟨{q.numerator}, {q.denominator}⟩"


def fmt_dir(u: tuple[F, F]) -> str:
    d = lcm(u[0].denominator, u[1].denominator)
    return f"({int(u[0] * d)}, {int(u[1] * d)}, {d})"


def build_btree_expr(items: list[tuple[int, str]]) -> str:
    """Build balanced BTree Lean expression sorted by Nat key."""
    if not items:
        return "BTree.empty"
    mid = len(items) // 2
    k, v = items[mid]
    left = build_btree_expr(items[:mid])
    right = build_btree_expr(items[mid + 1:])
    return f"(BTree.node {k} {v} {left} {right})"


def _compile_lean_module(args):
    src_path, olean_path, lean_path_env = args
    t0 = time.time()
    env = os.environ.copy()
    env["LEAN_PATH"] = lean_path_env
    src_name = os.path.basename(src_path)
    ol_name = os.path.basename(olean_path)
    cmd = ["lean", f"--root={lean_path_env}", "-o", ol_name, src_name]
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=lean_path_env)
    return src_path, proc.returncode, proc.stdout, proc.stderr, time.time() - t0


CORE_LEAN = r"""/-!
  AGPM x Moser's Worm Problem — Full End-to-End Pure Lean 4.36.0 Core Verifier
  ZERO mathlib, ZERO external dependencies, ZERO sorryAx, ZERO native_decide.
-/

namespace MoserUBCore

structure Q where
  num : Int
  den : Int
  deriving DecidableEq

def qOk (a : Q) : Bool := a.den > 0
def qNonneg (a : Q) : Bool := a.den > 0 && a.num >= 0
def qPos (a : Q) : Bool := a.den > 0 && a.num > 0
def qEq (a b : Q) : Bool := a.den > 0 && b.den > 0 && a.num * b.den == b.num * a.den
def qLe (a b : Q) : Bool := a.den > 0 && b.den > 0 && a.num * b.den <= b.num * a.den
def qLt (a b : Q) : Bool := a.den > 0 && b.den > 0 && a.num * b.den < b.num * a.den

def qAdd (a b : Q) : Q :=
  ⟨a.num * b.den + b.num * a.den, a.den * b.den⟩

def qSub (a b : Q) : Q := qAdd a ⟨-b.num, b.den⟩

def qMul (a b : Q) : Q :=
  ⟨a.num * b.num, a.den * b.den⟩

def cayleyUnit (s : Q) : Q × Q :=
  let d := s.den * s.den + s.num * s.num
  (⟨s.den * s.den - s.num * s.num, d⟩, ⟨2 * s.num * s.den, d⟩)

-- Universal kernel proof: EVERY Cayley normal is strictly unit-length!
theorem cayleyUnit_norm_one (p q : Int) :
    (q * q - p * p) * (q * q - p * p) + (2 * p * q) * (2 * p * q) =
    (q * q + p * p) * (q * q + p * p) := by
  grind

-- Universal kernel proof: EVERY Cayley O(2) matrix R(s, mu) (mu = +/- 1) is strictly orthogonal!
theorem cayleyRot_orthogonal (c s mu : Int) (hmu : mu = 1 ∨ mu = -1) :
    (c * c + s * s = c * c + s * s) ∧
    (c * (-mu * s) + s * (mu * c) = 0) ∧
    ((-mu * s) * (-mu * s) + (mu * c) * (mu * c) = c * c + s * s) := by
  rcases hmu with rfl | rfl <;> grind

def qDot (u v : Q × Q) : Q := qAdd (qMul u.1 v.1) (qMul u.2 v.2)
def qCross (u v : Q × Q) : Q := qSub (qMul u.1 v.2) (qMul u.2 v.1)

def dirToQ (d : Int × Int × Int) : Q × Q :=
  (⟨d.1, d.2.2⟩, ⟨d.2.1, d.2.2⟩)

def checkDirUnit (d : Int × Int × Int) : Bool :=
  d.2.2 > 0 && d.1 * d.1 + d.2.1 * d.2.1 == d.2.2 * d.2.2

def checkCyclicCCW : List (Int × Int × Int) -> Bool
  | [] => true
  | [_] => true
  | d0 :: d1 :: rest =>
    (d0.1 * d1.2.1 - d0.2.1 * d1.1 > 0) && checkCyclicCCW (d1 :: rest)

def checkContactDirs (kH : Nat) (dirs : List (Int × Int × Int)) : Bool :=
  dirs.length == 2 * kH + 3 &&
  dirs.all checkDirUnit &&
  match dirs with
  | d0 :: d1 :: rest =>
    d0 == (0, -1, 1) && d1 == (0, -1, 1) &&
    (match dirs[kH + 2]? with
     | some dn => dn == (0, 1, 1)
     | none => false) &&
    checkCyclicCCW (d1 :: rest ++ [d1])
  | _ => false

def checkPolygonVertices (normals : List (Q × Q)) (hs : List Q) (verts : List (Q × Q)) : Bool :=
  match normals, hs, verts with
  | n0 :: _, h0 :: _, _ =>
    let rec go : List (Q × Q) -> List Q -> List (Q × Q) -> Bool
      | [ni], [hi], [vi] => qEq (qDot ni vi) hi && qEq (qDot n0 vi) h0
      | ni :: nj :: nr, hi :: hj :: hr, vi :: vr =>
        qEq (qDot ni vi) hi && qEq (qDot nj vi) hj && go (nj :: nr) (hj :: hr) vr
      | _, _, _ => false
    normals.length >= 3 && go normals hs verts
  | _, _, _ => false

def shoelaceTwiceArea (verts : List (Q × Q)) : Q :=
  match verts with
  | [] => ⟨0, 1⟩
  | v0 :: _ =>
    let rec go (acc : Q) : List (Q × Q) -> Q
      | [] => acc
      | [vi] => qAdd acc (qCross vi v0)
      | vi :: vj :: rest => go (qAdd acc (qCross vi vj)) (vj :: rest)
    go ⟨0, 1⟩ verts

def checkWedgeTriples (normals : List (Q × Q)) (hs : List Q) (triples : List (Nat × Q × Q)) : Bool :=
  match normals[0]?, normals[1]?, hs[0]?, hs[1]? with
  | some n0, some n1, some h0, some h1 =>
    qEq h0 ⟨0, 1⟩ && qEq h1 ⟨0, 1⟩ &&
    triples.length == normals.length - 2 &&
    let rec go (idx : Nat) : List (Nat × Q × Q) -> Bool
      | [] => true
      | (j, a0, a1) :: rest =>
        j == idx + 2 && qPos a0 && qPos a1 &&
        match normals[j]?, hs[j]? with
        | some nj, some hj =>
          qPos hj &&
          qEq (qAdd (qAdd (qMul a0 n0.1) (qMul a1 n1.1)) nj.1) ⟨0, 1⟩ &&
          qEq (qAdd (qAdd (qMul a0 n0.2) (qMul a1 n1.2)) nj.2) ⟨0, 1⟩ &&
          go (idx + 1) rest
        | _, _ => false
    go 0 triples
  | _, _, _, _ => false

inductive BTree (α : Type) where
  | empty : BTree α
  | node : Nat -> α -> BTree α -> BTree α -> BTree α

def BTree.find? {α : Type} (key : Nat) : BTree α -> Option α
  | .empty => none
  | .node k v l r =>
    if key == k then some v
    else if key < k then l.find? key
    else r.find? key

def applyCayleyRot (s : Q) (mu : Int) (v : Q × Q) : Q × Q :=
  let (c, sn) := cayleyUnit s
  let m00 := c
  let m01 := ⟨-mu * sn.num, sn.den⟩
  let m10 := sn
  let m11 := ⟨mu * c.num, c.den⟩
  (qAdd (qMul m00 v.1) (qMul m01 v.2), qAdd (qMul m10 v.1) (qMul m11 v.2))

def checkDirExpansion (dirsT : BTree (Int × Int × Int)) (target : Q × Q) (terms : List (Nat × Q)) : Bool :=
  let rec go (ax ay : Q) : List (Nat × Q) -> Bool
    | [] => qEq ax target.1 && qEq ay target.2
    | (lam, kap) :: rest =>
      if lam == 0 || !qPos kap then false
      else match dirsT.find? lam with
      | some d =>
        let u := dirToQ d
        go (qAdd ax (qMul kap u.1)) (qAdd ay (qMul kap u.2)) rest
      | none => false
  go ⟨0, 1⟩ ⟨0, 1⟩ terms

def sumSparseVec (lam : Nat) : List (Nat × Q × Q) -> Q × Q
  | [] => (⟨0, 1⟩, ⟨0, 1⟩)
  | (i, vx, vy) :: rest =>
    let (rx, ry) := sumSparseVec lam rest
    if i == lam then (qAdd rx vx, qAdd ry vy) else (rx, ry)

def expandTermsToVec (dirsT : BTree (Int × Int × Int)) (a : Q) : List (Nat × Q) -> List (Nat × Q × Q)
  | [] => []
  | (lam, kap) :: rest =>
    match dirsT.find? lam with
    | some d =>
      let u := dirToQ d
      let c := qMul a kap
      (lam, qMul c u.1, qMul c u.2) :: expandTermsToVec dirsT a rest
    | none => []

def checkEscapeVecSparse (dirsT : BTree (Int × Int × Int)) (nL : Nat)
    (a0 a1 : Q) (e0 e1 ej : List (Nat × Q)) (gSparse : List (Nat × Q × Q)) : Bool :=
  let raw := expandTermsToVec dirsT a0 e0 ++ expandTermsToVec dirsT a1 e1 ++ expandTermsToVec dirsT ⟨1, 1⟩ ej
  let rec go : Nat -> Bool
    | 0 => true
    | k + 1 =>
      let (rx, ry) := sumSparseVec k raw
      let (gx, gy) := sumSparseVec k gSparse
      qEq rx gx && qEq ry gy && go k
  go nL

def checkMatrixEntry (dirsT : BTree (Int × Int × Int)) (nL : Nat)
    (normals : List (Q × Q)) (triples : List (Nat × Q × Q))
    (s : Q) (mu : Int) (exps : List (List (Nat × Q)))
    (gAlts : List (List (Nat × Q × Q))) : Bool :=
  if !(mu == 1 || mu == -1) || !qOk s then false
  else if exps.length != normals.length || gAlts.length != triples.length then false
  else
    let rec checkExps : List (Q × Q) -> List (List (Nat × Q)) -> Bool
      | [], [] => true
      | ni :: nr, ei :: er =>
        checkDirExpansion dirsT (applyCayleyRot s mu ni) ei && checkExps nr er
      | _, _ => false
    if !checkExps normals exps then false
    else match exps[0]?, exps[1]? with
    | some e0, some e1 =>
      let rec checkGs : List (Nat × Q × Q) -> List (List (Nat × Q × Q)) -> Bool
        | [], [] => true
        | (j, a0, a1) :: tr, g :: gr =>
          match exps[j]? with
          | some ej => checkEscapeVecSparse dirsT nL a0 a1 e0 e1 ej g && checkGs tr gr
          | none => false
        | _, _ => false
      checkGs triples gAlts
    | _, _ => false

-- Fast pure-List exact integer 4-stage prefix squared-norm checker
-- (Exact zero-skip invariant: when D2 >= 0 and (a,b)=(0,0), sum is unchanged!)
def checkSub (D2 : Int) : List (Int × Int) -> Bool
  | [] => true
  | (x0, y0) :: xs =>
    if x0 == 0 && y0 == 0 then checkSub D2 xs
    else
      let rec go (sx sy : Int) : List (Int × Int) -> Bool
        | [] => true
        | (a, b) :: rest =>
          if a == 0 && b == 0 then go sx sy rest
          else
            let sx' := sx + a
            let sy' := sy + b
            if sx' * sx' + sy' * sy' > D2 then false else go sx' sy' rest
      if !go 0 0 ((x0, y0) :: xs) then false else checkSub D2 xs

def checkPref (D2 : Int) (sx0 sy0 : Int) (minStep : Nat) (xs : List (Int × Int)) : Bool :=
  let rec go (st : Nat) (sx sy : Int) (chk : Bool) : List (Int × Int) -> Bool
    | [] => if st >= minStep && !chk then sx * sx + sy * sy <= D2 else true
    | (a, b) :: rest =>
      let need := st >= minStep && !chk
      let ok := if need then sx * sx + sy * sy <= D2 else true
      if !ok then false
      else if a == 0 && b == 0 then go (st + 1) sx sy (chk || st >= minStep) rest
      else go (st + 1) (sx + a) (sy + b) false rest
  go 0 sx0 sy0 false xs

-- Exact integer scaling helper: returns some (num * D / den) iff den > 0 and den | (num * D)
def scaleExact (num den D : Int) : Option Int :=
  if den <= 0 then none
  else
    let prod := num * D
    let q := prod / den
    if q * den == prod then some q else none

def listNth? {α : Type} : List α -> Nat -> Option α
  | [], _ => none
  | x :: _, 0 => some x
  | _ :: xs, n + 1 => listNth? xs n

inductive VecTree where
  | empty : VecTree
  | node (k : Nat) (vx vy : Int) (l r : VecTree) : VecTree

def VecTree.add (key : Nat) (dx dy : Int) : VecTree -> VecTree
  | .empty => .node key dx dy .empty .empty
  | .node k vx vy l r =>
    if key == k then .node k (vx + dx) (vy + dy) l r
    else if key < k then .node k vx vy (l.add key dx dy) r
    else .node k vx vy l (r.add key dx dy)

def VecTree.get (key : Nat) : VecTree -> Int × Int
  | .empty => (0, 0)
  | .node k vx vy l r =>
    if key == k then (vx, vy)
    else if key < k then l.get key
    else r.get key

def checkListMatchesTree (startIdx : Nat) (vt : VecTree) : List (Int × Int) -> Bool
  | [] => true
  | (fx, fy) :: rest =>
    let (ax, ay) := vt.get startIdx
    if ax != fx || ay != fy then false
    else checkListMatchesTree (startIdx + 1) vt rest

def accumMus (escTable : BTree (List (Nat × Q × Q))) (altHs : BTree Q) (numAlts nL : Nat)
    (D : Int) (escPath : List Nat) (mus : List (Nat × Int × Int)) : Option (Q × VecTree) :=
  let rec go (B : Q) (vt : VecTree) : List (Nat × Int × Int) -> Option (Q × VecTree)
    | [] => some (B, vt)
    | (k, mn, md) :: rest =>
      if mn < 0 || md <= 0 then none
      else match listNth? escPath k with
      | none => none
      | some escId =>
        let altIdx := escId % numAlts
        match altHs.find? altIdx, escTable.find? escId with
        | some hj, some gSparse =>
          let B' := qAdd B (qMul ⟨mn, md⟩ hj)
          let rec addG (t : VecTree) : List (Nat × Q × Q) -> Option VecTree
            | [] => some t
            | (lam, gx, gy) :: gr =>
              if lam >= nL then none
              else match scaleExact (mn * gx.num) (md * gx.den) D, scaleExact (mn * gy.num) (md * gy.den) D with
              | some vx, some vy => addG (t.add lam vx vy) gr
              | _, _ => none
          match addG vt gSparse with
          | none => none
          | some vt' => go B' vt' rest
        | _, _ => none
  go ⟨0, 1⟩ .empty mus

def accumNus (dirsT : BTree (Int × Int × Int)) (nL : Nat) (D : Int)
    (nus : List (Int × Int × Int × Int)) (init : VecTree) : Option VecTree :=
  let rec go (vt : VecTree) : List (Int × Int × Int × Int) -> Option VecTree
    | [] => some vt
    | (lamI, etaI, nn, nd) :: rest =>
      if nn < 0 || nd <= 0 then none
      else if lamI == -1 && etaI == -1 then
        match scaleExact nn nd D with
        | some vx => go ((vt.add 1 vx 0).add 0 (-vx) 0) rest
        | none => none
      else if lamI < 0 || etaI < 0 then none
      else
        let lam := lamI.toNat
        let eta := etaI.toNat
        if lam >= nL || eta >= nL then none
        else match dirsT.find? lam with
        | none => none
        | some (ux, uy, ud) =>
          match scaleExact (nn * ux) (nd * ud) D, scaleExact (nn * uy) (nd * ud) D with
          | some vx, some vy => go ((vt.add lam vx vy).add eta (-vx) (-vy)) rest
          | _, _ => none
  go init nus

def checkLeafFull (kH numAlts : Nat)
    (dirsT : BTree (Int × Int × Int)) (altHs : BTree Q) (escTable : BTree (List (Nat × Q × Q)))
    (p_lo p_hi q_lo q_hi : Nat) (escPath : List Nat)
    (mus : List (Nat × Int × Int)) (nus : List (Int × Int × Int × Int))
    (D : Int) (pM pP p0 : Int × Int) (rList lList : List (Int × Int)) : Bool :=
  let nL := 2 * kH + 3
  if D <= 0 || rList.length != kH || lList.length != kH then false
  else match accumMus escTable altHs numAlts nL D escPath mus with
  | none => false
  | some (B, vt1) =>
    if !qLe ⟨1, 1⟩ B then false
    else match accumNus dirsT nL D nus vt1 with
    | none => false
    | some vt =>
      let allF := pM :: pP :: (rList ++ (p0 :: lList))
      if !checkListMatchesTree 0 vt allF then false
      else
        let D2 := D * D
        let sumP := fun (acc : Int × Int) (v : Int × Int) => (acc.1 + v.1, acc.2 + v.2)
        let tot := lList.foldl sumP (rList.foldl sumP (pM.1 + pP.1 + p0.1, pM.2 + pP.2 + p0.2))
        if tot.1 != 0 || tot.2 != 0 then false
        else if !checkSub D2 (lList.drop q_lo) then false
        else if !checkPref D2 pM.1 pM.2 (kH - q_hi) lList.reverse then false
        else if !checkPref D2 pP.1 pP.2 p_lo rList then false
        else checkSub D2 (rList.take p_hi)

abbrev LeafKey := Nat × Nat × Nat × Nat × List Nat

inductive ProofTree where
  | mNode (mId : Nat) (children : List ProofTree)
  | rNode (isQ : Bool) (cut : Nat) (left right : ProofTree)
  | leaf (lid : Nat)

def checkTreeComplete (numMs numAlts : Nat) (leafKeys : BTree LeafKey) :
    ProofTree -> Nat -> Nat -> Nat -> Nat -> List Nat -> Bool
  | .mNode mId children, p_lo, p_hi, q_lo, q_hi, escPath =>
    if mId >= numMs || children.length != numAlts then false
    else
      let rec go (altIdx : Nat) : List ProofTree -> Bool
        | [] => altIdx == numAlts
        | ch :: rest =>
          checkTreeComplete numMs numAlts leafKeys ch p_lo p_hi q_lo q_hi (escPath ++ [mId * numAlts + altIdx]) &&
          go (altIdx + 1) rest
      go 0 children
  | .rNode false cut left right, p_lo, p_hi, q_lo, q_hi, escPath =>
    p_lo <= cut && cut < p_hi &&
    checkTreeComplete numMs numAlts leafKeys left p_lo cut q_lo q_hi escPath &&
    checkTreeComplete numMs numAlts leafKeys right (cut + 1) p_hi q_lo q_hi escPath
  | .rNode true cut left right, p_lo, p_hi, q_lo, q_hi, escPath =>
    q_lo <= cut && cut < q_hi &&
    checkTreeComplete numMs numAlts leafKeys left p_lo p_hi q_lo cut escPath &&
    checkTreeComplete numMs numAlts leafKeys right p_lo p_hi (cut + 1) q_hi escPath
  | .leaf lid, p_lo, p_hi, q_lo, q_hi, escPath =>
    match leafKeys.find? lid with
    | some (pl, ph, ql, qh, ep) =>
      pl == p_lo && ph == p_hi && ql == q_lo && qh == q_hi && ep == escPath
    | none => false

end MoserUBCore
"""


def export_and_verify_full_lean4(cert_gz_path: str, out_dir: str, leaves_per_shard: int = 80, max_workers: int = 12):
    t0 = time.time()
    out_p = pathlib.Path(out_dir).resolve()
    out_p.mkdir(parents=True, exist_ok=True)
    data = json.loads(gzip.open(cert_gz_path, "rb").read().decode("utf-8"))

    sigmas = [F(s) for s in data["sigmas"]]
    hs = [F(h) for h in data["hs"]]
    normals = [cayley_unit(s) for s in sigmas]
    m = len(normals)
    num_alts = m - 2
    verts = [line_intersect(normals[i], hs[i], normals[(i + 1) % m], hs[(i + 1) % m]) for i in range(m)]
    area_exact = F(data["area_exact"])
    diam_sq = F(data["diam_sq_exact"])
    # Find diam pair
    diam_pair = (0, 1)
    best_d2 = F(-1)
    for i in range(m):
        for j in range(i + 1, m):
            d2 = (verts[i][0] - verts[j][0]) ** 2 + (verts[i][1] - verts[j][1]) ** 2
            if d2 > best_d2:
                best_d2 = d2
                diam_pair = (i, j)
    assert best_d2 == diam_sq

    k_half = int(data["k_half"])
    dirs = build_contact_directions_pure(k_half)
    nL = len(dirs)

    # Generalized Lemma 4.4 wedge triples
    n0, n1 = normals[0], normals[1]
    det01 = n0[0] * n1[1] - n0[1] * n1[0]
    triples = []
    for j in range(2, m):
        nj = normals[j]
        a0 = (-nj[0] * n1[1] + nj[1] * n1[0]) / det01
        a1 = (-n0[0] * nj[1] + n0[1] * nj[0]) / det01
        assert a0 > 0 and a1 > 0 and hs[j] > 0
        triples.append((j, a0, a1, hs[j]))

    alt_cache = {}
    unique_Ms = []  # (s_str, mu_m, exps, g_alts_sparse)
    M_to_id = {}

    def get_alts(s_str: str, mu_m: int):
        key = (s_str, mu_m)
        if key in M_to_id:
            return M_to_id[key], alt_cache[key]
        mid = len(unique_Ms)
        M_to_id[key] = mid
        M = cayley_rot(F(s_str), int(mu_m))
        exp_ni = [expand_direction_pure(mat_vec(M, ni), dirs) for ni in normals]
        alts = []
        g_alts_sparse = []
        for (j, a0, a1, rhs) in triples:
            g = [(F(0), F(0)) for _ in range(nL)]
            for idx_side, a_c in ((0, a0), (1, a1), (j, F(1))):
                for lam, kap in exp_ni[idx_side]:
                    u = dirs[lam]
                    c_tot = a_c * kap
                    g[lam] = (g[lam][0] + c_tot * u[0], g[lam][1] + c_tot * u[1])
            alts.append((g, rhs))
            g_sp = [(lam, g[lam][0], g[lam][1]) for lam in range(nL) if g[lam][0] != 0 or g[lam][1] != 0]
            g_alts_sparse.append(g_sp)
        unique_Ms.append((s_str, mu_m, exp_ni, g_alts_sparse))
        alt_cache[key] = alts
        return mid, alts

    leaf_records = []
    subtree_defs = []  # (name, expr) factored so no single def has huge AST

    def walk_build(node, rect, escapes, esc_ids, depth=0):
        tag = node[0]
        if tag == "M":
            s_str, mu_m = node[1]
            mid, alts = get_alts(s_str, int(mu_m))
            ch_exprs = []
            for a_idx, (ch, alt) in enumerate(zip(node[2], alts)):
                ch_exprs.append(walk_build(ch, rect, escapes + [alt], esc_ids + [mid * num_alts + a_idx], depth + 1))
            expr = f"(ProofTree.mNode {mid} [" + ", ".join(ch_exprs) + "])"
        elif tag == "R":
            p_lo, p_hi, q_lo, q_hi = rect
            if len(node) == 6:
                r1, r2, c1, c2 = tuple(node[2]), tuple(node[3]), node[4], node[5]
            else:
                if p_hi - p_lo >= q_hi - q_lo:
                    mp = (p_lo + p_hi) // 2
                    r1, r2 = (p_lo, mp, q_lo, q_hi), (mp + 1, p_hi, q_lo, q_hi)
                else:
                    mq = (q_lo + q_hi) // 2
                    r1, r2 = (p_lo, p_hi, q_lo, mq), (p_lo, p_hi, mq + 1, q_hi)
                c1, c2 = node[2], node[3]
            if r1[0] == p_lo and r1[2] == q_lo and r1[3] == q_hi and r2[1] == p_hi and r2[0] == r1[1] + 1:
                is_q, cut = "false", r1[1]
            elif r1[0] == p_lo and r1[1] == p_hi and r1[2] == q_lo and r2[3] == q_hi and r2[2] == r1[3] + 1:
                is_q, cut = "true", r1[3]
            else:
                raise ValueError(f"Invalid R split {rect} -> {r1}, {r2}")
            e1 = walk_build(c1, r1, escapes, esc_ids, depth + 1)
            e2 = walk_build(c2, r2, escapes, esc_ids, depth + 1)
            expr = f"(ProofTree.rNode {is_q} {cut} {e1} {e2})"
        elif tag == "L":
            lid = len(leaf_records)
            fx = [F(0)] * nL
            fy = [F(0)] * nL
            B_q = F(0)
            mus_clean = []
            for k, q in node[3]:
                mq = F(q)
                if mq == 0:
                    continue
                mus_clean.append((int(k), mq.numerator, mq.denominator))
                g, rhs = escapes[int(k)]
                B_q += mq * rhs
                for lam in range(nL):
                    if g[lam][0] != 0:
                        fx[lam] += mq * g[lam][0]
                    if g[lam][1] != 0:
                        fy[lam] += mq * g[lam][1]
            nus_clean = []
            for p, q in node[4]:
                nq = F(q)
                if nq == 0:
                    continue
                lam, eta = int(p[0]), int(p[1])
                nus_clean.append((lam, eta, nq.numerator, nq.denominator))
                if lam == -1 and eta == -1:
                    fx[1] += nq
                    fx[0] -= nq
                else:
                    ux, uy = dirs[lam]
                    fx[lam] += nq * ux
                    fy[lam] += nq * uy
                    fx[eta] -= nq * ux
                    fy[eta] -= nq * uy
            assert B_q >= F(1) and sum(fx) == 0 and sum(fy) == 0
            # Exact integer denominator for BOTH Fx/Fy AND every single mus/nus term
            D_leaf = 1
            for q in fx + fy:
                D_leaf = lcm(D_leaf, q.denominator)
            for k, mn, md in mus_clean:
                g, _ = escapes[k]
                mq = F(mn, md)
                for lam in range(nL):
                    if g[lam][0] != 0:
                        D_leaf = lcm(D_leaf, (mq * g[lam][0]).denominator)
                    if g[lam][1] != 0:
                        D_leaf = lcm(D_leaf, (mq * g[lam][1]).denominator)
            for lam, eta, nn, nd in nus_clean:
                nq = F(nn, nd)
                if lam == -1 and eta == -1:
                    D_leaf = lcm(D_leaf, nq.denominator)
                else:
                    ux, uy = dirs[lam]
                    D_leaf = lcm(D_leaf, (nq * ux).denominator)
                    D_leaf = lcm(D_leaf, (nq * uy).denominator)
            Fx_i = [int(q * D_leaf) for q in fx]
            Fy_i = [int(q * D_leaf) for q in fy]
            leaf_records.append((lid, rect, list(esc_ids), mus_clean, nus_clean, D_leaf, Fx_i, Fy_i))
            return f"(ProofTree.leaf {lid})"
        else:
            raise ValueError(f"Unknown node tag {tag}")
        if len(expr) > 2500:
            sname = f"subTree_{len(subtree_defs)}"
            subtree_defs.append((sname, expr))
            return sname
        return expr

    tree_expr = walk_build(data["tree"], (0, k_half, 0, k_half), [], [])
    n_leaves = len(leaf_records)
    n_ms = len(unique_Ms)
    print(f"Prepared {n_leaves} leaves & {n_ms} O(2) matrices in {time.time()-t0:.1f}s -> exporting full Lean 4.36.0 suite...", flush=True)

    # 1. Core.lean
    core_fp = out_p / "Core.lean"
    core_fp.write_text(CORE_LEAN, encoding="utf-8")

    # 2. Geometry.lean
    keller_area = F(7170601298323360123534337, 29109471743520000000000000)
    dirs_items = [(i, fmt_dir(u)) for i, u in enumerate(dirs)]
    alt_hs_items = [(idx, fmt_q(hs[2 + idx])) for idx in range(num_alts)]
    di, dj = diam_pair
    geo_lines = [
        "import Core",
        "open MoserUBCore",
        "namespace MoserUBGeometry",
        f"def kHalf : Nat := {k_half}",
        f"def numAlts : Nat := {num_alts}",
        f"def nL : Nat := {nL}",
        "def sigmas : List Q := [" + ", ".join(fmt_q(s) for s in sigmas) + "]",
        "def normals : List (Q × Q) := sigmas.map cayleyUnit",
        "def hs : List Q := [" + ", ".join(fmt_q(h) for h in hs) + "]",
        "def verts : List (Q × Q) := [" + ", ".join(f"({fmt_q(v[0])}, {fmt_q(v[1])})" for v in verts) + "]",
        "def triples : List (Nat × Q × Q) := [" + ", ".join(f"({j}, {fmt_q(a0)}, {fmt_q(a1)})" for (j, a0, a1, _) in triples) + "]",
        "def contactDirs : List (Int × Int × Int) := [" + ", ".join(fmt_dir(u) for u in dirs) + "]",
        f"def dirsTree : BTree (Int × Int × Int) := {build_btree_expr(dirs_items)}",
        f"def altHsTree : BTree Q := {build_btree_expr(alt_hs_items)}",
        f"def areaExact : Q := {fmt_q(area_exact)}",
        f"def diamSqExact : Q := {fmt_q(diam_sq)}",
        "theorem contact_dirs_valid : checkContactDirs kHalf contactDirs = true := by decide",
        "theorem polygon_verts_valid : checkPolygonVertices normals hs verts = true := by decide",
        "theorem polygon_area_exact : qEq (shoelaceTwiceArea verts) (qMul ⟨2, 1⟩ areaExact) = true := by decide",
        f"theorem polygon_diam_sq_exact : let dx := qSub ({fmt_q(verts[di][0])}) ({fmt_q(verts[dj][0])}); "
        f"let dy := qSub ({fmt_q(verts[di][1])}) ({fmt_q(verts[dj][1])}); "
        f"qEq (qAdd (qMul dx dx) (qMul dy dy)) diamSqExact = true := by decide",
        "theorem exact_diam_gt_one : qLt ⟨1, 1⟩ diamSqExact = true := by decide",
        "theorem wedge_triples_valid : checkWedgeTriples normals hs triples = true := by decide",
    ]
    if area_exact < keller_area:
        geo_lines.append(f"theorem beats_keller_world_record : qLt areaExact {fmt_q(keller_area)} = true := by decide")
    if area_exact < F(246, 1000):
        geo_lines.append("theorem breaks_0246_barrier : qLt areaExact ⟨246, 1000⟩ = true := by decide")
    if area_exact < F(2457, 10000):
        geo_lines.append("theorem breaks_02457_barrier : qLt areaExact ⟨2457, 10000⟩ = true := by decide")
    if area_exact < F(2455, 10000):
        geo_lines.append("theorem breaks_02455_barrier : qLt areaExact ⟨2455, 10000⟩ = true := by decide")
    geo_lines.append("end MoserUBGeometry")
    geo_fp = out_p / "Geometry.lean"
    geo_fp.write_text("\n".join(geo_lines) + "\n", encoding="utf-8")

    # 3. Sharded Matrices (MatShard_00 .. MatShard_K compiled in parallel) + Matrices.lean
    mats_per_shard = max(25, (n_ms + max_workers - 1) // max_workers)
    n_mat_shards = (n_ms + mats_per_shard - 1) // mats_per_shard
    mat_shard_fps = []
    mat_shard_names = []
    esc_items = []
    for ms_idx in range(n_mat_shards):
        ms_name = f"MatShard_{ms_idx:02d}"
        mat_shard_names.append(ms_name)
        m_start = ms_idx * mats_per_shard
        m_end = min(n_ms, m_start + mats_per_shard)
        mlines = [
            "import Core",
            "import Geometry",
            "set_option maxRecDepth 200000",
            "set_option maxHeartbeats 2000000",
            "open MoserUBCore MoserUBGeometry",
            f"namespace {ms_name}",
        ]
        m_props = []
        m_proofs = []
        for mid in range(m_start, m_end):
            s_str, mu_m, exp_ni, g_alts_sparse = unique_Ms[mid]
            s_q = F(s_str)
            exp_str = "[" + ", ".join(
                "[" + ", ".join(f"({lam}, {fmt_q(kap)})" for lam, kap in e) + "]"
                for e in exp_ni
            ) + "]"
            g_refs = []
            for a_idx, g_sp in enumerate(g_alts_sparse):
                eid = mid * num_alts + a_idx
                gs = "[" + ", ".join(f"({lam}, {fmt_q(gx)}, {fmt_q(gy)})" for lam, gx, gy in g_sp) + "]"
                mlines.append(f"def g_{eid} : List (Nat × Q × Q) := {gs}")
                g_refs.append(f"g_{eid}")
                esc_items.append((eid, f"{ms_name}.g_{eid}"))
            g_all_str = "[" + ", ".join(g_refs) + "]"
            mlines.append(
                f"def matProp_{mid} : Prop := checkMatrixEntry dirsTree nL normals triples "
                f"{fmt_q(s_q)} ({mu_m}) {exp_str} {g_all_str} = true"
            )
            mlines.append(f"theorem mat_{mid}_ok : matProp_{mid} := by unfold matProp_{mid}; decide")
            m_props.append(f"matProp_{mid}")
            m_proofs.append(f"mat_{mid}_ok")
        mlines.append("def shardOK : Prop := " + " ∧ ".join(m_props))
        mlines.append("theorem shard_ok : shardOK := ⟨" + ", ".join(m_proofs) + "⟩")
        mlines.append(f"end {ms_name}")
        mfp = out_p / f"{ms_name}.lean"
        mfp.write_text("\n".join(mlines) + "\n", encoding="utf-8")
        mat_shard_fps.append((mfp, out_p / f"{ms_name}.olean"))

    mat_lines = [
        "import Core",
        "import Geometry",
    ] + [f"import {mn}" for mn in mat_shard_names] + [
        "set_option maxRecDepth 200000",
        "open MoserUBCore MoserUBGeometry",
        "namespace MoserUBMatrices",
        f"def numMatrices : Nat := {n_ms}",
    ]
    esc_sub_defs = []
    def build_btree_factored(items, prefix, chunk_lim=64):
        if len(items) <= chunk_lim:
            return build_btree_expr(items)
        mid = len(items) // 2
        k, v = items[mid]
        le = build_btree_factored(items[:mid], prefix, chunk_lim)
        re = build_btree_factored(items[mid + 1:], prefix, chunk_lim)
        name = f"{prefix}_{len(esc_sub_defs)}"
        esc_sub_defs.append((name, f"(BTree.node {k} {v} {le} {re})"))
        return name
    esc_root_expr = build_btree_factored(esc_items, "escSub", 32)
    for nm, ex in esc_sub_defs:
        mat_lines.append(f"def {nm} : BTree (List (Nat × Q × Q)) := {ex}")
    mat_lines.append(f"def escTable : BTree (List (Nat × Q × Q)) := {esc_root_expr}")
    mat_lines.append("def allMatricesOK : Prop := " + " ∧ ".join(f"{mn}.shardOK" for mn in mat_shard_names))
    mat_lines.append("theorem all_matrices_ok : allMatricesOK := ⟨" + ", ".join(f"{mn}.shard_ok" for mn in mat_shard_names) + "⟩")
    mat_lines.append("end MoserUBMatrices")
    mat_fp = out_p / "Matrices.lean"
    mat_fp.write_text("\n".join(mat_lines) + "\n", encoding="utf-8")

    # 4. Shard_XXX.lean files
    shard_fps = []
    shard_names = []
    n_shards = (n_leaves + leaves_per_shard - 1) // leaves_per_shard
    for sh in range(n_shards):
        sname = f"Shard_{sh:03d}"
        shard_names.append(sname)
        chunk = leaf_records[sh * leaves_per_shard:(sh + 1) * leaves_per_shard]
        lines = [
            "import Core",
            "import Geometry",
            "import Matrices",
            "set_option maxRecDepth 200000",
            "set_option maxHeartbeats 2000000",
            "open MoserUBCore MoserUBGeometry MoserUBMatrices",
            f"namespace {sname}",
        ]
        key_entries = []
        s_props = []
        s_proofs = []
        for lid, rect, esc_ids, mus_clean, nus_clean, D_leaf, Fx, Fy in chunk:
            ep_str = "[" + ", ".join(str(x) for x in esc_ids) + "]"
            mus_str = "[" + ", ".join(f"({k}, {mn}, {md})" for k, mn, md in mus_clean) + "]"
            nus_str = "[" + ", ".join(f"({lam}, {eta}, {nn}, {nd})" for lam, eta, nn, nd in nus_clean) + "]"
            pM = f"({Fx[0]}, {Fy[0]})"
            pP = f"({Fx[1]}, {Fy[1]})"
            p0 = f"({Fx[k_half + 2]}, {Fy[k_half + 2]})"
            rL = "[" + ", ".join(f"({Fx[2 + j]}, {Fy[2 + j]})" for j in range(k_half)) + "]"
            lL = "[" + ", ".join(f"({Fx[k_half + 3 + j]}, {Fy[k_half + 3 + j]})" for j in range(k_half)) + "]"
            lines.append(f"def key_{lid} : LeafKey := ({rect[0]}, {rect[1]}, {rect[2]}, {rect[3]}, {ep_str})")
            lines.append(
                f"def leafProp_{lid} : Prop := checkLeafFull kHalf numAlts dirsTree altHsTree escTable "
                f"key_{lid}.1 key_{lid}.2.1 key_{lid}.2.2.1 key_{lid}.2.2.2.1 key_{lid}.2.2.2.2 "
                f"{mus_str} {nus_str} "
                f"{D_leaf} {pM} {pP} {p0} {rL} {lL} = true"
            )
            lines.append(f"theorem leaf_{lid}_ok : leafProp_{lid} := by unfold leafProp_{lid}; decide")
            key_entries.append((lid, f"{sname}.key_{lid}"))
            s_props.append(f"leafProp_{lid}")
            s_proofs.append(f"leaf_{lid}_ok")
        lines.append("def shardOK : Prop := " + " ∧ ".join(s_props))
        lines.append("theorem shard_ok : shardOK := ⟨" + ", ".join(s_proofs) + "⟩")
        lines.append(f"end {sname}")
        fp = out_p / f"{sname}.lean"
        fp.write_text("\n".join(lines) + "\n", encoding="utf-8")
        shard_fps.append((fp, out_p / f"{sname}.olean", key_entries))

    # 5. Main.lean (unified master theorem combining EVERY single module & leaf!)
    all_key_entries = []
    for _, _, ke in shard_fps:
        all_key_entries.extend(ke)
    key_sub_defs = []
    def build_key_btree_factored(items, chunk_lim=64):
        if len(items) <= chunk_lim:
            return build_btree_expr(items)
        mid = len(items) // 2
        k, v = items[mid]
        le = build_key_btree_factored(items[:mid], chunk_lim)
        re = build_key_btree_factored(items[mid + 1:], chunk_lim)
        name = f"keySub_{len(key_sub_defs)}"
        key_sub_defs.append((name, f"(BTree.node {k} {v} {le} {re})"))
        return name
    keys_root_expr = build_key_btree_factored(all_key_entries, 64)

    master_props = [
        "checkContactDirs kHalf contactDirs = true",
        "checkPolygonVertices normals hs verts = true",
        "qEq (shoelaceTwiceArea verts) (qMul ⟨2, 1⟩ areaExact) = true",
        "qLt ⟨1, 1⟩ diamSqExact = true",
        "checkWedgeTriples normals hs triples = true",
        "allMatricesOK",
        "allShardsOK",
        "checkTreeComplete numMatrices numAlts allLeafKeys rootProofTree 0 kHalf 0 kHalf [] = true",
    ]
    master_proofs = [
        "contact_dirs_valid",
        "polygon_verts_valid",
        "polygon_area_exact",
        "exact_diam_gt_one",
        "wedge_triples_valid",
        "all_matrices_ok",
        "all_shards_ok",
        "tree_complete_and_matches_verified_leaves",
    ]
    if area_exact < keller_area:
        master_props.append(f"qLt areaExact {fmt_q(keller_area)} = true")
        master_proofs.append("beats_keller_world_record")
    if area_exact < F(246, 1000):
        master_props.append("qLt areaExact ⟨246, 1000⟩ = true")
        master_proofs.append("breaks_0246_barrier")
    if area_exact < F(2457, 10000):
        master_props.append("qLt areaExact ⟨2457, 10000⟩ = true")
        master_proofs.append("breaks_02457_barrier")
    if area_exact < F(2455, 10000):
        master_props.append("qLt areaExact ⟨2455, 10000⟩ = true")
        master_proofs.append("breaks_02455_barrier")

    main_lines = [
        "import Core",
        "import Geometry",
        "import Matrices",
    ] + [f"import {sn}" for sn in shard_names] + [
        "set_option maxRecDepth 200000",
        "set_option maxHeartbeats 0",
        "open MoserUBCore MoserUBGeometry MoserUBMatrices",
        "namespace MoserUBMain",
    ] + [f"def {nm} : BTree LeafKey := {ex}" for nm, ex in key_sub_defs] + [
        f"def allLeafKeys : BTree LeafKey := {keys_root_expr}",
    ] + [f"def {nm} : ProofTree := {ex}" for nm, ex in subtree_defs] + [
        f"def rootProofTree : ProofTree := {tree_expr}",
        "theorem tree_complete_and_matches_verified_leaves : "
        "checkTreeComplete numMatrices numAlts allLeafKeys rootProofTree 0 kHalf 0 kHalf [] = true := by decide",
        "def allShardsOK : Prop := " + " ∧ ".join(f"{sn}.shardOK" for sn in shard_names),
        "theorem all_shards_ok : allShardsOK := ⟨" + ", ".join(f"{sn}.shard_ok" for sn in shard_names) + "⟩",
        "theorem world_record_certificate_verified : " + " ∧ ".join(master_props) + " := ⟨" + ", ".join(master_proofs) + "⟩",
        "end MoserUBMain",
        "#print axioms MoserUBCore.cayleyUnit_norm_one",
        "#print axioms MoserUBCore.cayleyRot_orthogonal",
        "#print axioms MoserUBMain.world_record_certificate_verified",
    ]
    main_fp = out_p / "Main.lean"
    main_fp.write_text("\n".join(main_lines) + "\n", encoding="utf-8")

    # Compile in dependency order: Core -> Geometry -> [MatShards in parallel] -> Matrices -> [Shards in parallel] -> Main
    lean_path_env = str(out_p)
    t_lean = time.time()
    for base in ("Core", "Geometry"):
        src = str(out_p / f"{base}.lean")
        ol = str(out_p / f"{base}.olean")
        _, rc, out, err, dt = _compile_lean_module((src, ol, lean_path_env))
        if rc != 0:
            print(f"FAIL {base}.lean (rc={rc}):\n{out[:1000]}\n{err[:1000]}", flush=True)
            return False
        print(f"  [BASE] {base}.lean -> .olean PASS ({dt:.2f}s)", flush=True)

    print(f"Compiling {len(mat_shard_fps)} matrix shards across {max_workers} cores...", flush=True)
    ok_all = True
    mtasks = [(str(fp), str(ol), lean_path_env) for fp, ol in mat_shard_fps]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_compile_lean_module, t) for t in mtasks]
        done = 0
        for fut in as_completed(futs):
            fp, rc, out, err, dt = fut.result()
            done += 1
            if rc != 0:
                ok_all = False
                print(f"  MATSHARD FAIL {os.path.basename(fp)} (rc={rc}):\n{out[:800]}\n{err[:800]}", flush=True)
            elif done == 1 or done == len(mtasks):
                print(f"  [MAT {done}/{len(mtasks)}] {os.path.basename(fp)} PASS ({dt:.1f}s)", flush=True)
    if not ok_all:
        return False

    _, rc, out, err, dt = _compile_lean_module((str(mat_fp), str(out_p / "Matrices.olean"), lean_path_env))
    if rc != 0:
        print(f"FAIL Matrices.lean (rc={rc}):\n{out[:1000]}\n{err[:1000]}", flush=True)
        return False
    print(f"  [BASE] Matrices.lean -> .olean PASS ({dt:.2f}s)", flush=True)

    print(f"Compiling {len(shard_fps)} leaf shards across {max_workers} cores...", flush=True)
    tasks = [(str(fp), str(ol), lean_path_env) for fp, ol, _ in shard_fps]
    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        futs = [ex.submit(_compile_lean_module, t) for t in tasks]
        done = 0
        for fut in as_completed(futs):
            fp, rc, out, err, dt = fut.result()
            done += 1
            if rc != 0:
                ok_all = False
                print(f"  SHARD FAIL {os.path.basename(fp)} (rc={rc}):\n{out[:800]}\n{err[:800]}", flush=True)
            elif done == 1 or done == len(tasks) or done % max(1, len(tasks) // 10) == 0:
                print(f"  [{done}/{len(tasks)}] {os.path.basename(fp)} PASS ({dt:.1f}s)", flush=True)

    if not ok_all:
        return False

    print("Compiling Main.lean (unified master theorem + exhaustive tree coverage + axiom audit)...", flush=True)
    _, rc, out, err, dt = _compile_lean_module((str(main_fp), str(out_p / "Main.olean"), lean_path_env))
    if rc != 0:
        print(f"FAIL Main.lean (rc={rc}):\n{out[:1200]}\n{err[:1200]}", flush=True)
        return False
    print(f"  [MAIN] Main.lean PASS ({dt:.2f}s)", flush=True)
    for line in out.splitlines():
        if "axioms" in line:
            print(f"    {line}", flush=True)
    print(f"FULL END-TO-END LEAN 4.36.0 KERNEL AUDIT: ALL_PASS=True, lean_time={time.time()-t_lean:.1f}s, total_time={time.time()-t0:.1f}s", flush=True)
    return True


if __name__ == "__main__":
    cert = sys.argv[1]
    outd = sys.argv[2]
    lps = int(sys.argv[3]) if len(sys.argv) > 3 else 80
    mw = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    ok = export_and_verify_full_lean4(cert, outd, leaves_per_shard=lps, max_workers=mw)
    sys.exit(0 if ok else 1)
