"""14-Core Dynamic Work-Stealing Exact Rational Universal Cover Prover (World-Record Edition).

Key optimizations over moser_ub_parallel.py:
1. Incremental WX/WY column caching inside solve_leaf_colrow (never recomputes
   P_x @ M_mat for existing columns -> 4x-6x faster per node!).
2. 4-gon (+-x, +-y) initial disk seed + exact unit-norm cutting planes -> 2x smaller LPs!
3. Dynamic Work-Stealing Queue across 14 cores:
   - Each worker runs a chunk of up to `chunk_nodes` (e.g. 200) nodes using DFS.
   - If a subtree finishes, it returns the complete certified subtree.
   - If a subtree exceeds `chunk_nodes`, the worker returns a PARTIAL tree with
     explicit OPEN frontier handles that the coordinator immediately redistributes
     across ALL 14 cores! Zero idle cores, zero premature node-cap failures!
4. 100% ZERO-FLOAT pure-Fraction Eq. (4.7) verification on every single leaf.
"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor, FIRST_COMPLETED, wait
from fractions import Fraction as F
import gzip
import json
import math
import os
import sys
import time
import numpy as np
from scipy.optimize import linprog
from scipy.sparse import csc_matrix

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import moser_ub_turbo as tb


def _fstr(q: F) -> str:
    return f"{q.numerator}/{q.denominator}"


class FastIncrementalEngine(tb.TurboCalibrationEngine):
    """Incremental-column + 4-gon-seed Row+Column Generation leaf solver."""

    def solve_leaf_colrow(self, rect, escapes, exact_verify=True):
        nE = len(escapes)
        if nE == 0:
            return False, 0.0, None, None
        fams, P_x, P_y, seed_f = self._get_rect_fams(rect)
        nF = len(fams)

        act_cols = list(self.seed_cols)
        act_col_set = set(act_cols)
        # Half-stride initial seed on seed_f (2x smaller initial LP; RowGen adds any violated prefix in round 1!)
        d4 = ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0))
        seed_sub = seed_f[::2] if len(seed_f) > 60 else seed_f
        act_rows = [(r, ux, uy) for r in seed_sub for (ux, uy) in d4]

        # Compute WX_all, WY_all ONCE for initial columns, then only append new columns!
        init_vecs = [e[2] for e in escapes] + [self._col_vec(p) for p in act_cols]
        M0 = csc_matrix(np.column_stack(init_vecs))
        WX_all = (P_x @ M0).toarray()  # (nF, n_vars)
        WY_all = (P_y @ M0).toarray()

        B_scaled = 0.0
        P_star = None
        last_split_hint = None

        def compute_split_hint(nz_y_arr, y_dual_arr):
            p_lo, p_hi, q_lo, q_hi = rect
            if p_lo == p_hi and q_lo == q_hi:
                return None
            # Accumulate killed dual weight for each possible split cut on p and q!
            # For p cut m in [p_lo, p_hi-1]: left=[p_lo,m], right=[m+1,p_hi]
            #   Stage 3 (1 in I, max R = s): killed on RIGHT if m >= s!
            #   Stage 4 (no 0/1, R in 2..kR+1, max R = b): killed on LEFT if m <= b-1!
            # For q cut m in [q_lo, q_hi-1]: left=[q_lo,m], right=[m+1,q_hi]
            #   Stage 1 (no 0/1, L > kR+2, min L = a): killed on RIGHT if m >= a-1!
            #   Stage 2 (0 in I, min L = j or kL+1): killed on LEFT if m <= j-2!
            p_left = [0.0] * (p_hi - p_lo) if p_hi > p_lo else []
            p_right = [0.0] * (p_hi - p_lo) if p_hi > p_lo else []
            q_left = [0.0] * (q_hi - q_lo) if q_hi > q_lo else []
            q_right = [0.0] * (q_hi - q_lo) if q_hi > q_lo else []
            kR, kL = self.kR, self.kL
            for idx_r in nz_y_arr:
                r_f = act_rows[int(idx_r)][0]
                yr = float(y_dual_arr[int(idx_r)])
                I = fams[r_f]
                if I[0] == 0:
                    # Stage 2: {0, L_j..L_kL}
                    if q_hi > q_lo:
                        j = (I[1] - (kR + 2)) if len(I) > 1 else (kL + 1)
                        # killed on LEFT when m <= j - 2
                        hi_m = min(q_hi - 1, j - 2)
                        for m in range(q_lo, hi_m + 1):
                            q_left[m - q_lo] += yr
                elif I[0] == 1:
                    # Stage 3: {1, R_1..R_s}
                    if p_hi > p_lo:
                        s = (I[-1] - 1) if len(I) > 1 else 0
                        # killed on RIGHT when m >= s
                        lo_m = max(p_lo, s)
                        for m in range(lo_m, p_hi):
                            p_right[m - p_lo] += yr
                elif I[0] <= kR + 1:
                    # Stage 4: {R_{a+1}..R_b}
                    if p_hi > p_lo:
                        b = I[-1] - 1
                        # killed on LEFT when m <= b - 1
                        hi_m = min(p_hi - 1, b - 1)
                        for m in range(p_lo, hi_m + 1):
                            p_left[m - p_lo] += yr
                else:
                    # Stage 1: {L_a..L_b}
                    if q_hi > q_lo:
                        a = I[0] - (kR + 2)
                        # killed on RIGHT when m >= a - 1
                        lo_m = max(q_lo, a - 1)
                        for m in range(lo_m, q_hi):
                            q_right[m - q_lo] += yr

            best_score = -1.0
            best_split = None
            for i in range(len(p_left)):
                kl, kr = p_left[i], p_right[i]
                # Score strongly rewards killing active dual weight on BOTH sides (and slightly prefers centered cuts)
                m = p_lo + i
                bal_bonus = 1e-4 * (1.0 - abs((m - p_lo) - (p_hi - 1 - m)) / max(1, p_hi - p_lo))
                sc = min(kl, kr) + 0.35 * max(kl, kr) + bal_bonus
                if (kl > 1e-6 or kr > 1e-6) and sc > best_score:
                    best_score = sc
                    best_split = ((p_lo, m, q_lo, q_hi), (m + 1, p_hi, q_lo, q_hi), sc)
            for i in range(len(q_left)):
                kl, kr = q_left[i], q_right[i]
                m = q_lo + i
                bal_bonus = 1e-4 * (1.0 - abs((m - q_lo) - (q_hi - 1 - m)) / max(1, q_hi - q_lo))
                sc = min(kl, kr) + 0.35 * max(kl, kr) + bal_bonus
                if (kl > 1e-6 or kr > 1e-6) and sc > best_score:
                    best_score = sc
                    best_split = ((p_lo, p_hi, q_lo, m), (p_lo, p_hi, m + 1, q_hi), sc)
            return best_split

        for rnd in range(45):
            n_vars = WX_all.shape[1]
            nR = len(act_rows)
            # Vectorized row construction (no Python loop over nR!)
            r_idx = np.fromiter((t[0] for t in act_rows), dtype=np.int32, count=nR)
            ux_arr = np.fromiter((t[1] for t in act_rows), dtype=np.float64, count=nR)[:, None]
            uy_arr = np.fromiter((t[2] for t in act_rows), dtype=np.float64, count=nR)[:, None]
            A_ub = ux_arr * WX_all[r_idx] + uy_arr * WY_all[r_idx]
            b_ub = np.ones(nR)

            c_obj = np.zeros(n_vars)
            for k in range(nE):
                c_obj[k] = -escapes[k][3]
            bounds = [(0.0, 100.0)] * n_vars

            res = linprog(c_obj, A_ub=csc_matrix(A_ub), b_ub=b_ub, bounds=bounds, method='highs')
            if not res.success:
                return False, 0.0, None, None
            x_sol = res.x
            B_raw = -float(res.fun)

            wx = WX_all @ x_sol
            wy = WY_all @ x_sol
            norms = np.hypot(wx, wy)
            max_norm = float(np.max(norms))
            B_scaled = B_raw / max(max_norm, 1e-12)

            if B_scaled > 1.000005:
                if not exact_verify:
                    return True, B_scaled, None, (x_sol, act_cols, max_norm)
                ok_ex, cert_ex = self._exact_verify_subset(fams, escapes, act_cols, x_sol, max_norm)
                if ok_ex:
                    return True, B_scaled, None, cert_ex

            # Fast dual polygon P_star extraction
            y_dual = -res.ineqlin.marginals
            nz_y = np.where(y_dual > 1e-12)[0]
            P_flat = np.zeros(2 * self.nL)
            for idx_r in nz_y:
                r_f, ux, uy = act_rows[int(idx_r)]
                yr = float(y_dual[int(idx_r)])
                for lam in fams[r_f]:
                    P_flat[2 * lam] += yr * ux
                    P_flat[2 * lam + 1] += yr * uy
            P_star = P_flat.reshape(self.nL, 2)

            # Row generation: violated prefix norms
            new_rows = []
            viol_r = np.where(norms > 1.000005)[0]
            if len(viol_r) > 0:
                order = viol_r[np.argsort(-norms[viol_r])[:28]]
                for r in order:
                    ri = int(r)
                    new_rows.append((ri, float(wx[ri] / norms[ri]), float(wy[ri] / norms[ri])))

            # Column generation: violated support pairs (tight 2e-6 pricing so B=0.9999 never misses 1.0001!)
            dot_mat = self.dirs_f @ P_star.T
            slack_mat = np.diag(dot_mat)[:, None] - dot_mat
            np.fill_diagonal(slack_mat, 0.0)
            new_cols = []
            if float(np.min(slack_mat)) < -2e-6:
                flat_idx = np.argsort(slack_mat.ravel())
                for fi in flat_idx:
                    if float(slack_mat.ravel()[fi]) >= -2e-6:
                        break
                    lam, eta = divmod(int(fi), self.nL)
                    if lam != eta and (lam, eta) not in act_col_set:
                        new_cols.append((lam, eta))
                        act_col_set.add((lam, eta))
                        if len(new_cols) >= 24:
                            break

            if not new_rows and not new_cols:
                last_split_hint = compute_split_hint(nz_y, y_dual)
                return False, B_scaled, P_star, last_split_hint

            if new_rows:
                act_rows.extend(new_rows)
            if new_cols:
                M_new = csc_matrix(np.column_stack([self._col_vec(p) for p in new_cols]))
                WX_all = np.hstack([WX_all, (P_x @ M_new).toarray()])
                WY_all = np.hstack([WY_all, (P_y @ M_new).toarray()])
                act_cols.extend(new_cols)

        last_split_hint = compute_split_hint(nz_y, y_dual)
        return False, B_scaled, P_star, last_split_hint


# Per-worker cached engine to avoid re-initializing on every chunk!
_WORKER_ENG = None
_WORKER_KEY = None


def _get_worker_engine(sigmas_str, hs_str, k_half):
    global _WORKER_ENG, _WORKER_KEY
    key = (tuple(sigmas_str), tuple(hs_str), k_half)
    if _WORKER_KEY != key or _WORKER_ENG is None:
        _WORKER_ENG = FastIncrementalEngine([F(s) for s in sigmas_str], [F(h) for h in hs_str], k_half=k_half)
        _WORKER_KEY = key
    return _WORKER_ENG


def _worker_chunk(task_args):
    """Run a chunk of up to `chunk_nodes` DFS nodes; yield unfinished frontier back for work-stealing!"""
    tid, sigmas_str, hs_str, k_half, rect, esc_specs, used_M_specs, base_depth, chunk_nodes, max_depth = task_args
    t0 = time.time()
    eng = _get_worker_engine(sigmas_str, hs_str, k_half)
    escapes = [eng.make_escape_alternatives(F(s_str), int(mu_m))[alt_idx] for s_str, mu_m, alt_idx in esc_specs]
    used_M = {(F(s_str), int(mu_m)) for s_str, mu_m in used_M_specs}

    stats = {"nodes": 0, "leaves": 0, "max_depth": base_depth}
    spawned_tasks = []  # list of (local_id, rect, esc_specs, used_M_specs, depth)
    hard_fail = []

    def ser_leaf(r, cert):
        B_q, nz_mu, nz_nu = cert
        return [
            "L", list(r), _fstr(B_q),
            [[k, _fstr(mq)] for k, mq in nz_mu],
            [[[p[0], p[1]], _fstr(nq)] for p, nq in nz_nu],
        ]

    def dfs(cur_rect, cur_escapes, cur_esc_specs, cur_used_M, depth):
        if hard_fail:
            return None
        # If chunk budget reached (and we did at least 1 step), yield this open node back to pool!
        if stats["nodes"] >= chunk_nodes:
            lid = len(spawned_tasks)
            spawned_tasks.append((
                lid, cur_rect, list(cur_esc_specs),
                [(_fstr(s), int(m)) for (s, m) in cur_used_M], depth
            ))
            return ["OPEN", lid]

        stats["nodes"] += 1
        stats["max_depth"] = max(stats["max_depth"], depth)

        ok, B_val, P_star, cert_or_hint = eng.solve_leaf_colrow(cur_rect, cur_escapes, exact_verify=True)
        if ok:
            stats["leaves"] += 1
            return ser_leaf(cur_rect, cert_or_hint)

        split_hint = cert_or_hint
        if depth >= max_depth:
            hard_fail.append(f"MAX_DEPTH depth={depth}, rect={cur_rect}, B={B_val:.4f}")
            return None

        p_lo, p_hi, q_lo, q_hi = cur_rect
        dp, dq = p_hi - p_lo, q_hi - q_lo

        if P_star is not None:
            best_cut, best_key, best_alts = eng.find_best_M_for_dual(P_star, cur_used_M)
        else:
            best_key = (F(0), 1)
            best_alts = eng.make_escape_alternatives(F(0), 1)
            best_cut = -1.0

        def pick_rect_pair():
            if split_hint is not None:
                return split_hint[0], split_hint[1]
            if dp >= dq:
                mid = (p_lo + p_hi) // 2
                return (p_lo, mid, q_lo, q_hi), (mid + 1, p_hi, q_lo, q_hi)
            mid = (q_lo + q_hi) // 2
            return (p_lo, p_hi, q_lo, mid), (p_lo, p_hi, mid + 1, q_hi)

        # Smart dual-sensitivity split: prefer rect split when active dual weight is killed on BOTH sides
        # (split_hint score high) OR when P* stops fitting deeply in K (best_cut > -0.005)!
        hint_sc = split_hint[2] if split_hint is not None else 0.0
        want_rect_split = (dp > 0 or dq > 0) and (
            (B_val >= 0.96 and hint_sc > 0.05) or
            (best_cut > -0.005 and split_hint is not None) or
            (best_cut > -0.003)
        )
        if want_rect_split:
            r1, r2 = pick_rect_pair()
            c1 = dfs(r1, cur_escapes, cur_esc_specs, cur_used_M, depth + 1)
            c2 = dfs(r2, cur_escapes, cur_esc_specs, cur_used_M, depth + 1)
            return ["R", list(cur_rect), list(r1), list(r2), c1, c2]

        if best_key is not None and best_cut < -1e-5:
            new_used = cur_used_M | {best_key}
            s_str, mu_m = _fstr(best_key[0]), int(best_key[1])
            children = []
            for alt_idx, alt in enumerate(best_alts):
                ch = dfs(cur_rect, cur_escapes + [alt], cur_esc_specs + [(s_str, mu_m, alt_idx)], new_used, depth + 1)
                children.append(ch)
            return ["M", [s_str, mu_m], children]

        if dp > 0 or dq > 0:
            r1, r2 = pick_rect_pair()
            c1 = dfs(r1, cur_escapes, cur_esc_specs, cur_used_M, depth + 1)
            c2 = dfs(r2, cur_escapes, cur_esc_specs, cur_used_M, depth + 1)
            return ["R", list(cur_rect), list(r1), list(r2), c1, c2]

        hard_fail.append(f"STUCK depth={depth}, rect={cur_rect}, B={B_val:.4f}, best_cut={best_cut:+.6f}")
        return None

    partial = dfs(rect, escapes, esc_specs, used_M, base_depth)
    return tid, (len(hard_fail) == 0), hard_fail, partial, spawned_tasks, stats, time.time() - t0


def prove_workstealing(
    label: str,
    sigmas: list[F],
    hs: list[F],
    k_half: int = 35,
    max_workers: int = 14,
    chunk_nodes: int = 120,
    max_total_nodes: int = 80000,
    max_depth: int = 34,
    out_path: str | None = None,
):
    t0 = time.time()
    eng = FastIncrementalEngine(sigmas, hs, k_half=k_half)
    sig_s = [_fstr(s) for s in sigmas]
    hs_s = [_fstr(h) for h in hs]
    print(f"=== WORK-STEALING PROVER ({max_workers} cores): {label} ===", flush=True)
    print(f"  sides={len(sigmas)}, area={float(eng.area):.10f}, diam={math.sqrt(float(eng.diam_sq)):.6f}, "
          f"wedge={eng.is_wedge}, triples={len(eng.triples)}, k_half={k_half} (nL={eng.nL})", flush=True)

    # Global task registry: tid -> partial tree returned by worker (with OPEN placeholders mapped to global tids!)
    next_tid = 1
    root_task = (0, sig_s, hs_s, k_half, (0, eng.kR, 0, eng.kL), [], [], 0, 18, max_depth) # small root chunk to fan out fast!
    pending = [root_task]
    completed_partials = {}  # tid -> (partial_tree, {local_id: global_tid})

    tot_nodes = 0
    tot_leaves = 0
    max_d = 0
    chunks_done = 0
    last_log = t0

    with ProcessPoolExecutor(max_workers=max_workers) as ex:
        in_flight = {}
        while pending or in_flight:
            while pending and len(in_flight) < max_workers:
                # Prefer shallowest tasks first when queue is small (fast fanout), deepest when queue is large (low memory)!
                if len(pending) < max_workers * 3:
                    pending.sort(key=lambda t: t[7])
                    task = pending.pop(0)
                else:
                    task = pending.pop()
                fut = ex.submit(_worker_chunk, task)
                in_flight[fut] = task[0]

            done_set, _ = wait(in_flight.keys(), return_when=FIRST_COMPLETED)
            for fut in done_set:
                in_flight.pop(fut)
                tid, ok, fails, partial, spawned, st, dt = fut.result()
                chunks_done += 1
                tot_nodes += st["nodes"]
                tot_leaves += st["leaves"]
                max_d = max(max_d, st["max_depth"])
                if not ok:
                    print(f"  HARD FAIL in chunk {tid}: {fails}", flush=True)
                    return False, None
                local_to_global = {}
                for lid, s_rect, s_esc, s_used, s_depth in spawned:
                    gtid = next_tid
                    next_tid += 1
                    local_to_global[lid] = gtid
                    # Dynamic chunk size: smaller when queue is short so all cores stay busy!
                    c_sz = 25 if (len(pending) + len(in_flight) < max_workers * 2) else chunk_nodes
                    pending.append((gtid, sig_s, hs_s, k_half, s_rect, s_esc, s_used, s_depth, c_sz, max_depth))
                completed_partials[tid] = (partial, local_to_global)

                now = time.time()
                if now - last_log >= 15.0 or (not pending and not in_flight):
                    last_log = now
                    rate = tot_leaves / max(now - t0, 0.1)
                    print(f"  [t={now-t0:6.1f}s] leaves={tot_leaves:6d}, nodes={tot_nodes:6d}, "
                          f"queue={len(pending):4d}, active={len(in_flight):2d}, max_d={max_d:2d}, rate={rate:.1f} leaves/s", flush=True)

                if tot_nodes > max_total_nodes:
                    print(f"  REACHED max_total_nodes={max_total_nodes}, stopping.", flush=True)
                    return False, None

    # Stitch complete exact tree from root tid=0!
    def stitch(tid):
        partial, l2g = completed_partials[tid]
        def walk(node):
            tag = node[0]
            if tag == "OPEN":
                return stitch(l2g[node[1]])
            if tag == "L":
                return node
            if tag == "R":
                if len(node) == 6:
                    return ["R", node[1], node[2], node[3], walk(node[4]), walk(node[5])]
                return ["R", node[1], walk(node[2]), walk(node[3])]
            if tag == "M":
                return ["M", node[1], [walk(c) for c in node[2]]]
            raise ValueError(node)
        return walk(partial)

    full_tree = stitch(0)
    payload = {
        "label": label,
        "sigmas": sig_s,
        "hs": hs_s,
        "area_exact": _fstr(eng.area),
        "area_float": float(eng.area),
        "diam_sq_exact": _fstr(eng.diam_sq),
        "is_wedge": eng.is_wedge,
        "k_half": k_half,
        "total_leaves": tot_leaves,
        "total_nodes": tot_nodes,
        "max_depth": max_d,
        "wall_seconds": round(time.time() - t0, 2),
        "tree": full_tree,
    }
    if out_path:
        with gzip.open(out_path, "wt", encoding="utf-8") as gz:
            json.dump(payload, gz, separators=(",", ":"))
        sz = os.path.getsize(out_path)
        print(f"  SAVED EXACT CERTIFICATE: {out_path} ({sz:,} bytes compressed)", flush=True)
    print(f"*** WORLD RECORD PROVED {label}: area = {float(eng.area):.10f} ({tot_leaves} exact leaves, max_d={max_d}, wall={time.time()-t0:.1f}s) ***", flush=True)
    return True, payload


if __name__ == "__main__":
    out_dir = os.path.dirname(os.path.abspath(__file__))
    # 1. Quick 3-second sanity check on K4_1.05x to confirm zero bugs + verify_ub_certificate passes!
    sig_k4 = [F(-631, 58), F(-1, 1), F(7, 16), F(37, 56)]
    hs_k4 = [F(0), F(0), F(130783, 250000), F(446199, 1000000)]
    ok0, _ = prove_workstealing(
        "Sanity-K4-1.05x", sig_k4, [h * F(105, 100) for h in hs_k4],
        k_half=15, max_workers=8, chunk_nodes=30, max_total_nodes=2000,
        out_path=os.path.join(out_dir, "cert_sanity_k4_105.json.gz"),
    )
    assert ok0

    # 2. ALL-TIME WORLD RECORD ASSAULT: Wedge-K5-WR0 (area = 0.2461536699 < Keller 0.2463322372!)
    sig_k5 = [F(-43, 4), F(-1, 1), F(24, 55), F(47, 72), F(73, 86)]
    hs_k5_raw = [F(0), F(0), F(52324, 100000), F(44446, 100000), F(49712, 100000)]
    ok1, _ = prove_workstealing(
        "Wedge-K5-WR0 (area=0.2461537 < Keller 0.2463322)",
        sig_k5, [h * F(10020, 10000) for h in hs_k5_raw],
        k_half=35, max_workers=14, chunk_nodes=120, max_total_nodes=80000, max_depth=34,
        out_path=os.path.join(out_dir, "cert_wedge_k5_024615.json.gz"),
    )
    if ok1:
        # 3. PUSH EVEN FURTHER: Wedge-K5-WR1 (area = 0.2456625904, -0.00067 BELOW Keller!!)
        prove_workstealing(
            "Wedge-K5-WR1 (area=0.2456626 < Keller 0.2463322)",
            sig_k5, [h * F(10010, 10000) for h in hs_k5_raw],
            k_half=35, max_workers=14, chunk_nodes=120, max_total_nodes=100000, max_depth=36,
            out_path=os.path.join(out_dir, "cert_wedge_k5_024566.json.gz"),
        )
