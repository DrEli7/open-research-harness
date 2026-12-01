"""Run changed-code tests once and bind their real output to the exact code."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from .core import EvidenceError, check_manifest, digest, manifest, read_json, utc_now, write_json


def code_manifest(root):
    root = Path(root)
    paths = ["harness.py", "pipeline.json", "docs/ci-template.yml", ".gitattributes"]
    for directory in ("research_harness", "tests"):
        paths.extend(p.relative_to(root).as_posix() for p in (root / directory).glob("*.py"))
    return manifest(root, paths)


def require_validation(root):
    root = Path(root)
    path = root / ".local/validation.json"
    if not path.is_file():
        raise EvidenceError("Run python harness.py check before publishing code")
    record = read_json(path)
    if record.get("status") != "passed" or record.get("code_hash") != digest(code_manifest(root)):
        raise EvidenceError("Code changed after testing; run python harness.py check")
    check_manifest(root, record["test_output_artifacts"])
    return record


def check(root):
    root = Path(root)
    hashes = code_manifest(root)
    code_hash = digest(hashes)
    try:
        previous = require_validation(root)
        return {"status": "passed", "reused_unchanged_tests": True,
                "code_hash": code_hash, "evidence": previous["evidence"]}
    except (EvidenceError, KeyError, OSError):
        pass
    result = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                            cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
    output = result.stdout + result.stderr
    # Failed logs may contain local paths; keep them private until explicitly reviewed.
    private = root / ".local/last-test-output.txt"
    private.parent.mkdir(parents=True, exist_ok=True)
    private.write_text(output, encoding="utf-8")
    if result.returncode:
        raise EvidenceError(f"Unit tests failed ({result.returncode}); see .local/last-test-output.txt")
    if hashes != code_manifest(root):
        raise EvidenceError("Code changed while tests were running")
    relative = f"runs/validation-{code_hash[:16]}/tests.txt"
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(output, encoding="utf-8")
    evidence = {"status": "passed", "checked_at": utc_now(), "exit_code": result.returncode,
                "command": ["python", "-m", "unittest", "discover", "-s", "tests", "-v"],
                "code_artifacts": hashes, "code_hash": code_hash,
                "test_output_artifacts": manifest(root, [relative]), "evidence": relative}
    write_json(root / ".local/validation.json", evidence)
    write_json(path.parent / "verification.json", evidence)
    return {"status": "passed", "reused_unchanged_tests": False, "code_hash": code_hash,
            "evidence": relative, "test_output": output}
