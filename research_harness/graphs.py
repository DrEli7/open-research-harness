"""Exact oriented-graph routines; no floating-point arithmetic in certificates."""

from __future__ import annotations

import itertools
import random


def validate_graph(rows):
    n = len(rows)
    if n == 0:
        raise ValueError("An oriented graph must have at least one vertex")
    for u, row in enumerate(rows):
        if type(row) is not int or not 0 <= row < 1 << n or row & (1 << u):
            raise ValueError("Invalid adjacency row or loop")
        for v in range(u):
            if row & (1 << v) and rows[v] & (1 << u):
                raise ValueError("Antiparallel arcs are forbidden")
    return True


def vertices(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length() - 1
        bits ^= bit


def triangle_count(rows):
    """Each directed 3-cycle is counted once, irrespective of its starting point."""
    n = len(rows)
    incoming = [0] * n
    for u, row in enumerate(rows):
        for v in vertices(row):
            incoming[v] |= 1 << u
    return sum((rows[v] & incoming[u]).bit_count()
               for u, row in enumerate(rows) for v in vertices(row)) // 3


def triangle_count_oracle(rows):
    return sum(int(bool(rows[a] & (1 << b) and rows[b] & (1 << c) and rows[c] & (1 << a)))
               + int(bool(rows[a] & (1 << c) and rows[c] & (1 << b) and rows[b] & (1 << a)))
               for a, b, c in itertools.combinations(range(len(rows)), 3))


def circulant(n, d):
    if type(n) is not int or type(d) is not int or d < 1 or n < 2 * d + 1:
        raise ValueError("Require positive d and n >= 2d+1")
    rows = [sum(1 << ((u + step) % n) for step in range(1, d + 1)) for u in range(n)]
    validate_graph(rows)
    return rows


def all_oriented_graphs(n):
    pairs = list(itertools.combinations(range(n), 2))
    for choices in itertools.product(range(3), repeat=len(pairs)):
        rows = [0] * n
        for (u, v), choice in zip(pairs, choices):
            if choice == 1:
                rows[u] |= 1 << v
            elif choice == 2:
                rows[v] |= 1 << u
        yield rows


def verify_ch_counterexample(rows):
    validate_graph(rows)
    n = len(rows)
    minimum = min(r.bit_count() for r in rows)
    triangles = triangle_count_oracle(rows)
    return {"n": n, "minimum_outdegree": minimum, "directed_triangles": triangles,
            "is_counterexample": minimum * 3 >= n and triangles == 0}


def baseline(max_n=5):
    if not 1 <= max_n <= 5:
        raise ValueError("Exhaustive baseline is deliberately bounded by n <= 5")
    cases = []
    for n in range(1, max_n + 1):
        checked = applicable = 0
        for rows in all_oriented_graphs(n):
            checked += 1
            if triangle_count(rows) != triangle_count_oracle(rows):
                raise AssertionError("Triangle algorithms disagree")
            if 3 * min(r.bit_count() for r in rows) >= n:
                applicable += 1
                if triangle_count(rows) == 0:
                    raise AssertionError("Unexpected small CH counterexample")
        cases.append({"n": n, "graphs_checked": checked, "meet_degree_hypothesis": applicable,
                      "counterexamples": 0})
    return {"kind": "known_small_case_calibration", "cases": cases,
            "is_new_mathematical_result": False}


def search_ch(n, d, seeds=8, steps=1500, seed_offset=0):
    """Seeded, degree-preserving local search; absence of a witness proves nothing.

    Starts at a sharpness-type circulant and replaces a single outgoing arc.
    The proposal space preserves exactly d outgoing arcs and excludes digons.
    A reproducible, discrete annealing rule allows temporary score increases.
    """
    if n < 2 * d + 1 or n > 100 or d < 1 or seeds not in range(1, 65) or steps not in range(1, 20001):
        raise ValueError("Search parameters exceed the bounded research budget")
    runs = []
    for seed in range(seed_offset, seed_offset + seeds):
        rng = random.Random(seed)
        rows = circulant(n, d)
        score = triangle_count(rows)
        best, best_rows = score, rows[:]
        proposals = accepted = 0
        for step in range(steps):
            u = rng.randrange(n)
            old = rng.choice(list(vertices(rows[u])))
            new = rng.randrange(n)
            if new == u or rows[u] & (1 << new) or rows[new] & (1 << u):
                continue
            proposals += 1
            rows[u] ^= (1 << old) | (1 << new)
            changed = triangle_count(rows)
            uphill = changed - score
            heat = 8 if step < steps // 2 else 64
            if uphill <= 0 or rng.randrange(heat * (1 + uphill)) == 0:
                accepted += 1
                score = changed
                if score < best:
                    best, best_rows = score, rows[:]
            else:
                rows[u] ^= (1 << old) | (1 << new)
            if best == 0:
                break
        witness = verify_ch_counterexample(best_rows)
        if witness["directed_triangles"] != best or any(r.bit_count() != d for r in best_rows):
            raise AssertionError("Search witness failed independent exact verification")
        runs.append({"seed": seed, "steps_requested": steps, "legal_proposals": proposals,
                     "accepted_moves": accepted, "best_triangle_count": best,
                     "best_adjacency_rows": best_rows, "exact_check": witness})
    return {"n": n, "d": d, "kind": "heuristic_search", "runs": runs,
            "minimum_triangles_found": min(r["best_triangle_count"] for r in runs),
            "counterexample_found": any(r["exact_check"]["is_counterexample"] for r in runs),
            "proves_nonexistence": False}
