"""Exhaustive diagnostics of a specified search neighborhood."""

from collections import Counter
from itertools import combinations

from .graphs import circulant, triangle_count, triangle_count_oracle, validate_graph, vertices


def single_arc_profile(rows):
    validate_graph(rows)
    original = triangle_count_oracle(rows)
    histogram = Counter()
    for u in range(len(rows)):
        for old in vertices(rows[u]):
            for new in range(len(rows)):
                if new == u or rows[u] & (1 << new) or rows[new] & (1 << u):
                    continue
                changed = rows[:]
                changed[u] ^= (1 << old) | (1 << new)
                validate_graph(changed)
                histogram[triangle_count_oracle(changed) - original] += 1
    return {"n": len(rows), "adjacency_rows": rows, "original_triangles": original,
            "legal_single_arc_replacements": sum(histogram.values()),
            "triangle_delta_histogram": {str(k): histogram[k] for k in sorted(histogram)},
            "minimum_delta": min(histogram) if histogram else None,
            "is_strict_local_minimum": bool(histogram) and min(histogram) > 0,
            "scope": "only the declared single-arc replacement neighborhood"}


def two_arc_profile(d):
    """Complete two-removed/two-added neighborhood of C(3d,d), anchored at tail 0.

    Translation symmetry puts one changed tail at 0. New arcs may reverse a
    simultaneously removed arc: checking legality only before both edits would
    miss exactly these coordinated reversals. Changed tails can also coincide.
    Counts are anchored graph changes, not isomorphism classes of graphs.
    """
    if type(d) is not int or not 2 <= d <= 6:
        raise ValueError("The exact probe is bounded to 2 <= d <= 6")
    rows = circulant(3 * d, d)
    n = len(rows)
    original = triangle_count_oracle(rows)
    histogram = Counter()
    same_tail = reversals = distinct_tail = oracle_checks = 0
    best = None
    best_rows = None
    old_neighbors = [list(vertices(row)) for row in rows]
    missing = [[v for v in range(n) if v != u and not rows[u] & (1 << v)]
               for u in range(n)]

    def record(changed):
        nonlocal best, best_rows, oracle_checks
        value = triangle_count(changed) - original
        if best is None or value < best or sum(histogram.values()) % 997 == 0:
            validate_graph(changed)
            if triangle_count_oracle(changed) - original != value:
                raise AssertionError("Independent triangle counters disagree")
            oracle_checks += 1
        histogram[value] += 1
        if best is None or value < best:
            best, best_rows = value, changed[:]

    for a, c in combinations(old_neighbors[0], 2):
        for b, e in combinations(missing[0], 2):
            if rows[b] & 1 or rows[e] & 1:
                continue
            changed = rows[:]
            changed[0] ^= (1 << a) | (1 << c) | (1 << b) | (1 << e)
            record(changed)
            same_tail += 1
    for v in range(1, n):
        for a in old_neighbors[0]:
            for b in missing[0]:
                for c in old_neighbors[v]:
                    for e in missing[v]:
                        changed = rows[:]
                        changed[0] ^= (1 << a) | (1 << b)
                        changed[v] ^= (1 << c) | (1 << e)
                        if changed[b] & 1 or changed[e] & (1 << v):
                            continue
                        record(changed)
                        distinct_tail += 1
                        reversals += int(bool(rows[b] & 1 or rows[e] & (1 << v)))
    return {"d": d, "n": n, "original_triangles": original,
            "scope": "complete two-arc replacements, one changed tail anchored at 0 by translation",
            "anchored_changes": sum(histogram.values()), "same_tail_changes": same_tail,
            "distinct_tail_changes": distinct_tail, "changes_reversing_a_removed_arc": reversals,
            "triangle_delta_histogram": {str(k): histogram[k] for k in sorted(histogram)},
            "minimum_delta": best, "best_adjacency_rows": best_rows,
            "independent_oracle_cross_checks": oracle_checks,
            "is_new_mathematical_result": False, "proves_original_conjecture": False}


def verify_two_arc_profile(profile):
    """Check the saved best witness and declared finite scope without rerunning search."""
    d = profile["d"]
    original = circulant(3 * d, d)
    rows = profile["best_adjacency_rows"]
    validate_graph(rows)
    if len(rows) != 3 * d or profile["n"] != 3 * d or any(r.bit_count() != d for r in rows):
        raise ValueError("Two-arc witness violates its exact graph or degree model")
    removed = sum((old & ~new).bit_count() for old, new in zip(original, rows))
    added = sum((new & ~old).bit_count() for old, new in zip(original, rows))
    if removed != 2 or added != 2 or original[0] == rows[0]:
        raise ValueError("Witness is not an anchored two-arc replacement")
    actual_delta = triangle_count_oracle(rows) - triangle_count_oracle(original)
    histogram = {int(key): value for key, value in profile["triangle_delta_histogram"].items()}
    if (not histogram or any(type(v) is not int or v <= 0 for v in histogram.values())
            or min(histogram) != profile["minimum_delta"] or actual_delta != profile["minimum_delta"]
            or sum(histogram.values()) != profile["anchored_changes"]
            or profile["same_tail_changes"] + profile["distinct_tail_changes"] != profile["anchored_changes"]):
        raise ValueError("Two-arc saved counts or exact witness disagree")
    if profile.get("proves_original_conjecture") is not False or profile.get("is_new_mathematical_result") is not False:
        raise ValueError("A local diagnostic cannot claim the original conjecture")
    return True
