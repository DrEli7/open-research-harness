import unittest
from fractions import Fraction

from research_harness.qnarayana import (add, bounded_probe, difference, evaluate,
    exact_divide, gaussian, gaussian_value, multiply, narayana)


class SuperNarayanaTests(unittest.TestCase):
    def test_gaussian_recurrence_matches_integer_product_at_multiple_points(self):
        for n in range(9):
            for k in range(n + 1):
                for q in (2, 3, 5):
                    self.assertEqual(evaluate(gaussian(n, k), q), gaussian_value(n, k, q))

    def test_polynomial_division_does_not_hide_a_remainder(self):
        self.assertEqual(exact_divide((1, 2, 1), (1, 1)), (1, 1))
        with self.assertRaises(ArithmeticError):
            exact_divide((1, 0, 1), (1, 1))

    def test_original_formula_and_shifted_parameter_ranges(self):
        self.assertEqual(narayana(3, 0, 1), multiply((1, 1, 1), (1, 1, 1)))
        self.assertEqual(narayana(2, 1, 0), (1, 1))
        for n in range(8):
            for m in range(n + 1):
                for k in range(n - m + 1):
                    row = narayana(n, m, k)
                    q = 3
                    direct = Fraction(gaussian_value(2 * m, m, q) * gaussian_value(n, k, q)
                                      * gaussian_value(n, k + m, q), gaussian_value(n, m, q))
                    self.assertEqual(evaluate(row, q), direct)
        for parameters in ((2, 3, 0), (4, 2, 3), (-1, 0, 0), (True, 0, 0)):
            with self.assertRaises(ValueError):
                narayana(*parameters)

    def test_probe_is_finite_evidence_and_has_expected_case_count(self):
        result = bounded_probe(6)
        self.assertEqual(result["polynomials_checked"], 84)
        self.assertEqual(result["inequalities_checked"], 35)
        self.assertEqual(result["counterexamples_found"], 0)
        self.assertFalse(result["is_proof_of_universal_statement"])

    def test_log_concavity_difference_uses_the_original_unshifted_polynomials(self):
        for n, m, k in ((4, 2, 1), (7, 2, 1), (8, 3, 2)):
            actual = difference(n, m, k)
            q = 2
            expected = evaluate(narayana(n, m, k), q) ** 2
            expected -= evaluate(narayana(n, m, k - 1), q) * evaluate(narayana(n, m, k + 1), q)
            self.assertEqual(evaluate(actual, q), expected)
        with self.assertRaises(ValueError):
            difference(4, 2, 0)


if __name__ == "__main__":
    unittest.main()
