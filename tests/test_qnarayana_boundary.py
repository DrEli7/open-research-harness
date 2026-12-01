import copy
import unittest

from research_harness.qnarayana import difference, multiply
from research_harness.qnarayana_boundary import (boundary_factorization, identity_record,
    phi6_times_interval, qint, verify_identity_evidence)


class BoundaryIdentityTests(unittest.TestCase):
    def test_positive_forms_match_original_gaussian_quotients_in_both_parities(self):
        for m in (2, 3):
            for r in range(2, 15):
                result = boundary_factorization(m, r)
                self.assertEqual(result, difference(m + r, m, 1))
                self.assertGreaterEqual(min(result), 0)

    def test_signed_cyclotomic_factor_is_absorbed_by_interval(self):
        for length in range(2, 31):
            self.assertEqual(phi6_times_interval(length), multiply((1, -1, 1), qint(length)))
            self.assertGreaterEqual(min(phi6_times_interval(length)), 0)

    def test_evidence_rejects_tampering_and_overstated_scope(self):
        result = {"kind": "exact_boundary_identity_checks", "proves_original_conjecture": False,
                  "novelty_certified": False, "identities_checked": 2,
                  "cases": [identity_record(2, 4), identity_record(3, 5)]}
        self.assertTrue(verify_identity_evidence(result))
        changed = copy.deepcopy(result)
        changed["cases"][0]["right"][0] += 1
        with self.assertRaises(ValueError):
            verify_identity_evidence(changed)
        changed = copy.deepcopy(result)
        changed["proves_original_conjecture"] = True
        with self.assertRaises(ValueError):
            verify_identity_evidence(changed)

    def test_checker_does_not_claim_other_parameters(self):
        for m, r in ((4, 4), (2, 1), (3, 38), (True, 2)):
            with self.assertRaises(ValueError):
                boundary_factorization(m, r)


if __name__ == "__main__":
    unittest.main()
