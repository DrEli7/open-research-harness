import tempfile
import unittest
import shutil
import subprocess
from pathlib import Path
from unittest.mock import patch
from datetime import datetime, timezone

from harness import cycle_finish, cycle_start, require_running
from research_harness.core import EvidenceError, read_json, write_json
from research_harness.publish import publish, validate_index_bytes


class OperationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        write_json(self.root / "pipeline.json", {"open_status_max_age_days": 30,
                   "minimum_significance": 4, "max_stalled_rounds": 3,
                   "repository": "DrEli7/open-research-harness", "branch": "main",
                   "publication_authorized": True})

    def test_cycle_lease_excludes_overlapping_writer_and_checks_owner(self):
        lease = cycle_start(self.root)
        with self.assertRaisesRegex(EvidenceError, "already holds"):
            cycle_start(self.root)
        with self.assertRaisesRegex(EvidenceError, "owner"):
            cycle_finish(self.root, "wrong", "test", "test")
        cycle_finish(self.root, lease["run_id"], "test checkpoint", "next exact step")
        self.assertFalse((self.root / ".local/cycle-lease.json").exists())
        self.assertEqual(read_json(self.root / f"runs/{lease['run_id']}/cycle.json")["summary"], "test checkpoint")

    def test_user_stop_flag_prevents_new_cycle(self):
        write_json(self.root / ".local/control.json", {"enabled": False})
        with self.assertRaisesRegex(EvidenceError, "stopped by the user"):
            cycle_start(self.root)

    def test_deadline_uses_the_requested_timezone_and_blocks_at_the_exact_boundary(self):
        write_json(self.root / ".local/control.json", {"enabled": True, "stop_at": "2026-12-02T08:00:00+08:00"})
        self.assertTrue(require_running(self.root, datetime(2026, 12, 1, 23, 59, 59, tzinfo=timezone.utc))["enabled"])
        for stamp in (datetime(2026, 12, 2, 0, 0, 0, tzinfo=timezone.utc),
                      datetime(2026, 12, 2, 1, 0, 0, tzinfo=timezone.utc)):
            with self.assertRaisesRegex(EvidenceError, "deadline reached"):
                require_running(self.root, stamp)

    def test_deadline_without_timezone_is_not_silently_accepted(self):
        write_json(self.root / ".local/control.json", {"enabled": True, "stop_at": "2026-12-02T08:00:00"})
        with self.assertRaisesRegex(EvidenceError, "timezone"):
            require_running(self.root)

    def test_expired_lease_needs_explicit_reconciliation(self):
        write_json(self.root / ".local/cycle-lease.json", {"run_id": "old", "expires_epoch": 0})
        with self.assertRaisesRegex(EvidenceError, "Expired lease"):
            cycle_start(self.root)
        self.assertEqual(read_json(self.root / ".local/cycle-lease.json")["run_id"], "old")

    def test_publication_cannot_target_another_repository(self):
        calls = []

        def git(argv, root, timeout=60):
            calls.append(argv)
            if argv[1:3] == ["rev-parse", "--show-toplevel"]:
                return str(self.root) + "\n"
            if argv[1:3] == ["remote", "get-url"]:
                return "https://github.com/other-owner/unrelated.git\n"
            self.fail("Unexpected git mutation before origin validation")

        with patch("research_harness.publish.run_command", side_effect=git):
            with self.assertRaisesRegex(EvidenceError, "authorized GitHub"):
                publish(self.root, "test")
        self.assertFalse(any("push" in argv for argv in calls))

    def test_publication_does_not_stage_or_push_from_another_branch(self):
        def git(argv, root, timeout=60):
            if argv[1:3] == ["rev-parse", "--show-toplevel"]:
                return str(self.root) + "\n"
            if argv[1:3] == ["remote", "get-url"]:
                return "https://github.com/DrEli7/open-research-harness.git\n"
            if argv[1:3] == ["branch", "--show-current"]:
                return "unexpected-branch\n"
            self.fail("Unexpected git mutation before branch validation")

        with patch("research_harness.publish.run_command", side_effect=git):
            with self.assertRaisesRegex(EvidenceError, "branch"):
                publish(self.root, "test")

    @unittest.skipUnless(shutil.which("git"), "Git is required for byte-preserving index check")
    def test_index_check_detects_post_staging_changes(self):
        subprocess.run(["git", "init", "--quiet"], cwd=self.root, check=True, capture_output=True)
        (self.root / ".gitattributes").write_bytes(b"* -text\n")
        (self.root / "README.md").write_bytes(b"exact bytes\r\n")
        subprocess.run(["git", "add", "--", "pipeline.json", ".gitattributes", "README.md"],
                       cwd=self.root, check=True, capture_output=True)
        paths = ["pipeline.json", ".gitattributes", "README.md"]
        validate_index_bytes(self.root, paths)
        (self.root / "README.md").write_bytes(b"changed\n")
        with self.assertRaisesRegex(EvidenceError, "index bytes differ"):
            validate_index_bytes(self.root, paths)


if __name__ == "__main__":
    unittest.main()
