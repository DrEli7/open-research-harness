import copy
import json
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from research_harness.core import (EvidenceError, check_manifest, digest, eligible,
    manifest, read_json, recent, release_gate, safe_path, utc_now, write_json)
from research_harness.publish import audit_releases, public_files, release


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.config = {"open_status_max_age_days": 30, "release_search_max_age_days": 7,
                       "minimum_significance": 4, "max_stalled_rounds": 3}
        write_json(self.root / "pipeline.json", self.config)
        # Structural fixture only. It is never a mathematical result or public paper.
        self.p = {"id": "fixture", "title": "Structural test fixture", "domain": "test",
                  "state": "review", "statement": {"text": "Fixture", "quantifiers": "Fixture",
                  "source_url": "https://example.org/original", "locator": "test only"},
                  "sources": [{"title": "fixture", "url": "https://example.org/original", "primary": True,
                  "checked_at": utc_now(), "locator": "fixture", "finding": "fixture"}],
                  "searches": [{"query": "fixture", "checked_at": utc_now(), "finding": "fixture",
                                "source_urls": ["https://example.org/original"]}],
                  "scores": {"significance": 4, "tractability": 3, "verifiability": 5},
                  "open_status": {"assessment": "supported_open", "checked_at": utc_now()},
                  "next_action": "test"}
        write_json(self.root / "registry/fixture.json", self.p)

    def fixture_review(self):
        paths = ["research/fixture/statement.md", "research/fixture/proof.md",
                 "research/fixture/manuscript.tex", "research/fixture/manuscript.pdf",
                 "research/fixture/references.bib", "research/fixture/check.txt"]
        for relative in paths:
            path = safe_path(self.root, relative)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"%PDF-1.7\nstructural fixture only" if path.suffix == ".pdf" else b"structural fixture only\n")
        verification = "research/fixture/verification.json"
        write_json(self.root / verification, {"status": "passed", "method": "checked_mathematical_proof",
                   "scope": "structural test only", "limitations": "does not check mathematical truth",
                   "checks": [{"exit_code": 0, "log": "research/fixture/check.txt"}]})
        paths.append(verification)
        hashes = manifest(self.root, paths)
        novelty_path = "research/fixture/novelty.json"
        write_json(self.root / novelty_path, {"candidate_hash_without_search": digest(hashes),
                   "queries": ["fixture"], "primary_sources": ["https://example.org/original"]})
        hashes = manifest(self.root, [*paths, novelty_path])
        review = {"artifacts": hashes, "candidate_hash": digest(hashes), "reviewer": "current-chat-gpt",
                  "independent_review": False, "reviewed_at": utc_now(),
                  "novelty": {"assessment": "supported_new", "searched_at": utc_now(),
                              "search_record": novelty_path, "closest_prior_work": "fixture",
                              "difference": "fixture"},
                  "contribution": {"kind": "substantive_partial_result", "precise_claim": "fixture",
                                   "relationship_to_original": "fixture", "full_original_scope": False},
                  "checks": {key: {"verdict": "pass", "basis": "A structural test fixture checks evidence binding only, not a real theorem."}
                             for key in ("correctness", "semantic_alignment", "significance", "adversarial_check", "attribution")},
                  "verification_record": verification, "pdf_visual_review": "passed"}
        write_json(self.root / "research/fixture/review.json", review)
        return review

    def test_paths_cannot_escape_workspace(self):
        for relative in ("../private", "a/../../private", str(self.root / "absolute"), "a\\b", ""):
            with self.subTest(relative=relative), self.assertRaises(EvidenceError):
                safe_path(self.root, relative)

    def test_hash_review_detects_tampering(self):
        path = self.root / "README.md"
        path.write_text("reviewed", encoding="utf-8")
        hashes = manifest(self.root, ["README.md"])
        self.assertEqual(check_manifest(self.root, hashes), digest(hashes))
        path.write_text("changed", encoding="utf-8")
        with self.assertRaises(EvidenceError):
            check_manifest(self.root, hashes)

    def test_empty_and_duplicate_evidence_are_rejected(self):
        (self.root / "README.md").touch()
        for files in ([], ["README.md"], ["README.md", "README.md"]):
            with self.assertRaises(EvidenceError):
                manifest(self.root, files)

    def test_stale_naive_and_future_dates_are_not_fresh(self):
        now = datetime.now(timezone.utc)
        self.assertTrue(recent(now.isoformat(), 7))
        self.assertFalse(recent((now - timedelta(days=8)).isoformat(), 7))
        self.assertFalse(recent((now + timedelta(days=1)).isoformat(), 7))
        self.assertFalse(recent("2026-12-01", 7))

    def test_unresolved_status_does_not_override_significance_or_staleness(self):
        self.assertTrue(eligible(self.p, self.config))
        for field, value in (("state", "rejected"), ("state", "parked"), ("stalled_rounds", 3)):
            changed = copy.deepcopy(self.p)
            changed[field] = value
            self.assertFalse(eligible(changed, self.config))
        changed = copy.deepcopy(self.p)
        changed["scores"]["significance"] = 2
        self.assertFalse(eligible(changed, self.config))

    def test_structural_gate_requires_every_review_dimension(self):
        review = self.fixture_review()
        self.assertEqual(release_gate(self.root, "fixture")["status"], "passed")
        for key in review["checks"]:
            changed = copy.deepcopy(review)
            changed["checks"][key]["verdict"] = "fail"
            write_json(self.root / "research/fixture/review.json", changed)
            with self.assertRaises(EvidenceError):
                release_gate(self.root, "fixture")

    def test_known_baseline_and_incomplete_solution_cannot_be_released(self):
        review = self.fixture_review()
        for kind in ("baseline", "conjecture", "complete_solution", "counterexample"):
            changed = copy.deepcopy(review)
            changed["contribution"]["kind"] = kind
            write_json(self.root / "research/fixture/review.json", changed)
            with self.assertRaises(EvidenceError):
                release_gate(self.root, "fixture")

    def test_numerical_evidence_is_not_a_proof_method(self):
        review = self.fixture_review()
        path = self.root / review["verification_record"]
        data = read_json(path)
        data["method"] = "heuristic_search"
        write_json(path, data)
        # Rebind all structural hashes to exercise the semantic method guard.
        review["artifacts"][review["verification_record"]] = manifest(self.root, [review["verification_record"]])[review["verification_record"]]
        novelty_path = review["novelty"]["search_record"]
        novelty = read_json(self.root / novelty_path)
        novelty["candidate_hash_without_search"] = digest({k: v for k, v in review["artifacts"].items() if k != novelty_path})
        write_json(self.root / novelty_path, novelty)
        review["artifacts"][novelty_path] = manifest(self.root, [novelty_path])[novelty_path]
        review["candidate_hash"] = digest(review["artifacts"])
        write_json(self.root / "research/fixture/review.json", review)
        with self.assertRaisesRegex(EvidenceError, "not proof"):
            release_gate(self.root, "fixture")

    def test_review_and_search_must_be_fresh(self):
        review = self.fixture_review()
        old = (datetime.now(timezone.utc) - timedelta(days=8)).isoformat()
        for key in ("reviewed_at", "novelty"):
            changed = copy.deepcopy(review)
            if key == "novelty":
                changed[key]["searched_at"] = old
            else:
                changed[key] = old
            write_json(self.root / "research/fixture/review.json", changed)
            with self.assertRaises(EvidenceError):
                release_gate(self.root, "fixture")

    def test_modified_paper_is_rejected_after_positive_review(self):
        self.fixture_review()
        (self.root / "research/fixture/proof.md").write_text("changed", encoding="utf-8")
        with self.assertRaisesRegex(EvidenceError, "changed"):
            release_gate(self.root, "fixture")

    def test_private_files_are_excluded_and_unexpected_files_block(self):
        write_json(self.root / ".local/private.json", {"private": True})
        self.assertNotIn(".local/private.json", public_files(self.root))
        (self.root / ".env").write_text("test", encoding="utf-8")
        with self.assertRaises(EvidenceError):
            public_files(self.root)

    def test_credential_patterns_block_publication(self):
        (self.root / "README.md").write_text("ghp" + "_" + "X" * 30, encoding="utf-8")
        with self.assertRaisesRegex(EvidenceError, "credential"):
            public_files(self.root)

    def test_paper_directory_without_release_record_is_rejected(self):
        (self.root / "papers/unreviewed").mkdir(parents=True)
        (self.root / "papers/unreviewed/paper.pdf").write_bytes(b"%PDF-1.7")
        with self.assertRaisesRegex(EvidenceError, "Ungated"):
            audit_releases(self.root)

    def test_historical_release_is_frozen_against_working_file_changes(self):
        self.fixture_review()
        release(self.root, "fixture")
        self.assertEqual(len(audit_releases(self.root)), 1)
        (self.root / "research/fixture/proof.md").write_text("working revision", encoding="utf-8")
        self.p["open_status"]["assessment"] = "resolved_in_prior_work"
        write_json(self.root / "registry/fixture.json", self.p)
        self.assertEqual(len(audit_releases(self.root)), 1)
        (self.root / "papers/fixture/research/fixture/proof.md").write_text("tampered", encoding="utf-8")
        with self.assertRaisesRegex(EvidenceError, "changed"):
            audit_releases(self.root)

    def test_review_requires_explicit_statement_and_proof_files(self):
        review = self.fixture_review()
        review["artifacts"].pop("research/fixture/statement.md")
        review["candidate_hash"] = digest(review["artifacts"])
        write_json(self.root / "research/fixture/review.json", review)
        with self.assertRaisesRegex(EvidenceError, "explicit statement"):
            release_gate(self.root, "fixture")


if __name__ == "__main__":
    unittest.main()
