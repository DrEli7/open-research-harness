import itertools
import unittest

from research_harness.graphs import (all_oriented_graphs, baseline, circulant, search_ch,
    triangle_count, triangle_count_oracle, validate_graph, verify_ch_counterexample)
from research_harness.diagnostics import single_arc_profile


class GraphTests(unittest.TestCase):
    def test_exact_triangle_algorithms_agree_on_all_graphs_through_order_four(self):
        for n in range(1, 5):
            count = 0
            for rows in all_oriented_graphs(n):
                self.assertTrue(validate_graph(rows))
                self.assertEqual(triangle_count(rows), triangle_count_oracle(rows))
                count += 1
            self.assertEqual(count, 3 ** (n * (n - 1) // 2))

    def test_triangle_and_transitive_tournament(self):
        self.assertEqual(triangle_count([2, 4, 1]), 1)
        self.assertEqual(triangle_count([6, 4, 0]), 0)
        self.assertEqual(triangle_count([0]), 0)

    def test_rejects_wrong_graph_model(self):
        for rows in ([], [1], [2, 1], [-1], [2], [False]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                validate_graph(rows)

    def test_exact_sharpness_family_and_boundary(self):
        for d in range(1, 15):
            boundary = verify_ch_counterexample(circulant(3 * d + 1, d))
            self.assertEqual(boundary["directed_triangles"], 0)
            self.assertFalse(boundary["is_counterexample"])
            self.assertEqual(boundary["minimum_outdegree"], d)
            critical = verify_ch_counterexample(circulant(3 * d, d))
            self.assertEqual(critical["directed_triangles"], d)
            self.assertFalse(critical["is_counterexample"])

    def test_relabeling_preserves_triangle_count(self):
        rows = circulant(10, 3)
        permutation = [7, 2, 4, 1, 0, 6, 3, 8, 9, 5]
        changed = [0] * len(rows)
        for u, v in itertools.permutations(range(len(rows)), 2):
            if rows[u] & (1 << v):
                changed[permutation[u]] |= 1 << permutation[v]
        self.assertEqual(triangle_count(rows), triangle_count(changed))

    def test_seeded_search_is_reproducible_and_degree_preserving(self):
        first = search_ch(18, 6, seeds=2, steps=70, seed_offset=10)
        self.assertEqual(first, search_ch(18, 6, seeds=2, steps=70, seed_offset=10))
        self.assertFalse(first["proves_nonexistence"])
        for run in first["runs"]:
            self.assertTrue(validate_graph(run["best_adjacency_rows"]))
            self.assertTrue(all(row.bit_count() == 6 for row in run["best_adjacency_rows"]))
            self.assertEqual(run["best_triangle_count"], triangle_count_oracle(run["best_adjacency_rows"]))

    def test_resource_bounds_are_enforced(self):
        for kwargs in ({"seeds": 0}, {"steps": 0}, {"seeds": 100}, {"steps": 100000}):
            with self.assertRaises(ValueError):
                search_ch(18, 6, **kwargs)
        with self.assertRaises(ValueError):
            baseline(6)

    def test_small_calibration_is_labeled_as_known(self):
        result = baseline(3)
        self.assertEqual([c["graphs_checked"] for c in result["cases"]], [1, 3, 27])
        self.assertFalse(result["is_new_mathematical_result"])

    def test_circulants_are_strict_single_arc_local_minima(self):
        for d in range(2, 6):
            profile = single_arc_profile(circulant(3 * d, d))
            self.assertEqual(profile["legal_single_arc_replacements"], 3 * d * d * (d - 1))
            self.assertEqual(profile["minimum_delta"], 1)
            self.assertTrue(profile["is_strict_local_minimum"])
            expected = {}
            for j in range(1, d):
                expected[str(j)] = expected.get(str(j), 0) + 3 * d
                expected[str(j + 1)] = expected.get(str(j + 1), 0) + 3 * d * (d - 1)
            self.assertEqual(profile["triangle_delta_histogram"], expected)

    def test_complete_triangle_has_no_legal_single_arc_move(self):
        profile = single_arc_profile(circulant(3, 1))
        self.assertEqual(profile["legal_single_arc_replacements"], 0)
        self.assertIsNone(profile["minimum_delta"])
        self.assertFalse(profile["is_strict_local_minimum"])


if __name__ == "__main__":
    unittest.main()
