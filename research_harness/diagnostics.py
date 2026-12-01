"""Exhaustive diagnostics of a specified search neighborhood."""

from collections import Counter

from .graphs import triangle_count_oracle, validate_graph, vertices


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
