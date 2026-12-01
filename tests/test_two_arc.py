import unittest
import copy
from collections import Counter
from itertools import combinations, product

from research_harness.diagnostics import two_arc_profile, verify_two_arc_profile
from research_harness.graphs import circulant, triangle_count_oracle, validate_graph


def independent_probe(d):
    original = circulant(3 * d, d)
    n = len(original)
    arcs = {(u, v) for u in range(n) for v in range(n) if original[u] & (1 << v)}
    absent = {(u, v) for u in range(n) for v in range(n) if u != v and (u, v) not in arcs}
    base = triangle_count_oracle(original)
    histogram = Counter()
    reversals = 0
    # Enumerate unordered removals/additions as arc sets, independently of row XOR.
    for deleted in combinations(sorted(arcs), 2):
        tails = sorted(u for u, _ in deleted)
        if tails[0] != 0:
            continue
        choices = [sorted((u, v) for u, v in absent if u == t) for t in tails]
        for first, second in product(*choices):
            added = frozenset((first, second))
            if len(added) != 2 or (tails[0] == tails[1] and first >= second):
                continue
            changed_arcs = (arcs - set(deleted)) | added
            if any((v, u) in changed_arcs for u, v in changed_arcs):
                continue
            rows = [sum(1 << v for u, v in changed_arcs if u == t) for t in range(n)]
            validate_graph(rows)
            histogram[triangle_count_oracle(rows) - base] += 1
            reversals += int(any((v, u) in arcs for u, v in added))
    return {str(k): histogram[k] for k in sorted(histogram)}, reversals


class TwoArcTests(unittest.TestCase):
    def test_complete_neighborhood_matches_independent_arc_set_enumerator(self):
        for d in (2, 3):
            actual = two_arc_profile(d)
            expected, reversed_count = independent_probe(d)
            self.assertEqual(actual["triangle_delta_histogram"], expected)
            self.assertEqual(actual["changes_reversing_a_removed_arc"], reversed_count)
            self.assertGreater(reversed_count, 0)

    def test_two_arc_probe_preserves_full_degree_and_orientation(self):
        result = two_arc_profile(4)
        rows = result["best_adjacency_rows"]
        self.assertTrue(validate_graph(rows))
        self.assertTrue(all(row.bit_count() == 4 for row in rows))
        self.assertEqual(result["minimum_delta"], 1)
        self.assertFalse(result["proves_original_conjecture"])

    def test_probe_budget_is_bounded(self):
        for d in (1, 7, True, 2.5):
            with self.assertRaises(ValueError):
                two_arc_profile(d)

    def test_saved_witness_and_scope_are_checked(self):
        record = two_arc_profile(3)
        self.assertTrue(verify_two_arc_profile(record))
        for key, value in (("minimum_delta", 0), ("anchored_changes", 1),
                           ("proves_original_conjecture", True)):
            changed = copy.deepcopy(record)
            changed[key] = value
            with self.assertRaises(ValueError):
                verify_two_arc_profile(changed)


if __name__ == "__main__":
    unittest.main()
