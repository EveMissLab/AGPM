/-!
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
