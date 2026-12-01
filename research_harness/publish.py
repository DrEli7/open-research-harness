"""Publish only this repository's reviewed, bounded public file set."""

from __future__ import annotations

import os
import hashlib
import re
import shutil
from pathlib import Path
from datetime import datetime

from .core import (EvidenceError, check_manifest, read_json, release_gate,
                   run_command, safe_path, sha256, utc_now, write_json)


ROOT_FILES = {"README.md", "LICENSE", "CITATION.cff", "AGENTS.md", ".gitignore", ".gitattributes", "pipeline.json", "harness.py"}
PUBLIC_DIRS = {"research_harness", "tests", "docs", "registry", "research", "runs", "papers"}
SUFFIXES = {".py", ".md", ".json", ".jsonl", ".tex", ".bib", ".pdf", ".txt", ".csv", ".lean", ".toml", ".smt2", ".cnf", ".lrat"}
SECRET_PATTERNS = (
    re.compile(r"gh[pousr]_" + r"[A-Za-z0-9]{24,}"),
    re.compile(r"github_pat_" + r"[A-Za-z0-9_]{30,}"),
    re.compile(r"sk-" + r"[A-Za-z0-9_-]{24,}"),
    re.compile(r"-----BEGIN " + r"(?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
)


def public_files(root):
    root = Path(root)
    result = []
    excluded_dirs = {".git", ".local", ".venv", "__pycache__"}
    generated_suffixes = {".aux", ".log", ".out", ".toc", ".pyc"}
    for parent, dirs, files in os.walk(root, followlinks=False):
        for directory in dirs:
            if (Path(parent) / directory).is_symlink():
                raise EvidenceError("Repository contains an unreviewed symbolic link")
        dirs[:] = [d for d in dirs if d not in excluded_dirs]
        for filename in files:
            path = Path(parent) / filename
            relative = path.relative_to(root).as_posix()
            parts = Path(relative).parts
            if path.suffix in generated_suffixes:
                continue
            allowed = (relative in ROOT_FILES
                       or relative == "docs/ci-template.yml"
                       or (parts[0] in PUBLIC_DIRS and (path.suffix in SUFFIXES or filename == "lean-toolchain")))
            if not allowed or filename.startswith(".env") or any(p.lower() in {"credentials", "secrets", "auth.json"} for p in parts):
                raise EvidenceError(f"File is outside the public allowlist: {relative}")
            safe_path(root, relative)
            if path.stat().st_size > 20_000_000:
                raise EvidenceError(f"Oversized public artifact: {relative}")
            if path.suffix != ".pdf":
                text = path.read_text(encoding="utf-8")
                if any(pattern.search(text) for pattern in SECRET_PATTERNS):
                    raise EvidenceError(f"Possible credential in: {relative}")
            result.append(relative)
    return sorted(result)


def audit_releases(root):
    root = Path(root)
    results = []
    papers = root / "papers"
    if not papers.exists():
        return results
    for path in papers.iterdir():
        if path.is_file():
            if path.name != "README.md":
                raise EvidenceError("Paper artifacts must be inside a release directory")
            continue
        release_path = path / "release.json"
        if not release_path.is_file():
            raise EvidenceError(f"Ungated paper directory: {path.name}")
        release = read_json(release_path)
        check_manifest(root, release["public_artifacts"])
        expected = {safe_path(root, p).resolve() for p in release["public_artifacts"]}
        actual = {p.resolve() for p in path.rglob("*") if p.is_file() and p != release_path}
        if expected != actual:
            raise EvidenceError("Paper release has missing or unreviewed files")
        # Historical releases retain their dated review; freshness was checked on release.
        gate = release_gate(path, release["problem_id"], release["review_path"],
                            now=datetime.fromisoformat(release["released_at"]))
        if gate["candidate_hash"] != release["candidate_hash"]:
            raise EvidenceError("Released candidate no longer matches its review")
        results.append(gate)
    return results


def release(root, problem_id):
    root = Path(root)
    gate = release_gate(root, problem_id)
    target = safe_path(root, f"papers/{problem_id}")
    if target.exists():
        raise EvidenceError("Releases are immutable; use a new reviewed version identifier")
    review_path = f"research/{problem_id}/review.json"
    review = read_json(root / review_path)
    # Keep the evidence tree intact. Source basenames are never flattened.
    artifacts = {}
    try:
        for relative in dict.fromkeys([*review["artifacts"], review_path, "pipeline.json", f"registry/{problem_id}.json"]):
            destination = f"papers/{problem_id}/{relative}"
            output = safe_path(root, destination)
            output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(safe_path(root, relative), output)
            artifacts[destination] = sha256(output)
        write_json(target / "release.json", {**gate, "released_at": utc_now(),
                   "review_path": review_path, "public_artifacts": artifacts})
    except Exception:
        # Retain incomplete evidence for inspection; never publish it through audit.
        raise
    return gate


def validate_index_bytes(root, files):
    object_format = run_command(["git", "rev-parse", "--show-object-format"], root).strip()
    if object_format not in {"sha1", "sha256"}:
        raise EvidenceError("Unsupported Git object format")
    entries = run_command(["git", "ls-files", "--stage", "-z"], root).split("\0")
    indexed = set()
    for entry in filter(None, entries):
        header, relative = entry.split("\t", 1)
        mode, object_hash, stage = header.split()
        if relative not in files or stage != "0" or mode not in {"100644", "100755"}:
            raise EvidenceError("Unreviewed or conflicted index entry")
        data = safe_path(root, relative).read_bytes()
        actual = hashlib.new(object_format, f"blob {len(data)}\0".encode("ascii") + data).hexdigest()
        if actual != object_hash:
            raise EvidenceError(f"Git index bytes differ from reviewed artifacts: {relative}")
        indexed.add(relative)
    if indexed != set(files):
        raise EvidenceError("Some public files are absent from the index")


def publish(root, message):
    root = Path(root)
    config = read_json(root / "pipeline.json")
    if config.get("publication_authorized") is not True:
        raise EvidenceError("Repository publication is disabled")
    audit_releases(root)
    files = public_files(root)
    expected = config["repository"]
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", expected):
        raise EvidenceError("Invalid configured repository")
    actual_root = Path(run_command(["git", "rev-parse", "--show-toplevel"], root).strip()).resolve()
    if actual_root != root.resolve():
        raise EvidenceError("Publication requires this dedicated repository root")
    origins = run_command(["git", "remote", "get-url", "--all", "origin"], root).splitlines()
    push_origins = run_command(["git", "remote", "get-url", "--push", "--all", "origin"], root).splitlines()
    permitted = {f"https://github.com/{expected}", f"https://github.com/{expected}.git", f"git@github.com:{expected}.git"}
    if len(origins) != 1 or len(push_origins) != 1 or origins[0] not in permitted or push_origins[0] not in permitted:
        raise EvidenceError("Origin is not the user-authorized GitHub repository")
    branch = run_command(["git", "branch", "--show-current"], root).strip()
    if branch != config["branch"]:
        raise EvidenceError("Unexpected publication branch")
    tracked = set(filter(None, run_command(["git", "ls-files", "-z"], root).split("\0")))
    if tracked - set(files):
        raise EvidenceError("Index contains a private, removed or unreviewed file")
    for offset in range(0, len(files), 60):
        run_command(["git", "add", "--", *files[offset:offset + 60]], root)
    staged = set(filter(None, run_command(["git", "diff", "--cached", "--name-only", "-z"], root).split("\0")))
    if staged - set(files):
        raise EvidenceError("Staged paths escaped the public file set")
    validate_index_bytes(root, files)
    if staged:
        # Use a file: commit messages are data and never shell-expanded.
        message_path = root / ".local" / "commit-message.txt"
        message_path.parent.mkdir(parents=True, exist_ok=True)
        message_path.write_text(message + "\n", encoding="utf-8")
        run_command(["git", "commit", "--file", str(message_path)], root)
    run_command(["git", "push", "--set-upstream", "origin", config["branch"]], root, timeout=60)
    local = run_command(["git", "rev-parse", "HEAD"], root).strip()
    remote = run_command(["git", "ls-remote", "origin", f"refs/heads/{config['branch']}"], root).split()[0]
    if local != remote:
        raise EvidenceError("Remote branch does not match the published local commit")
    record = {"at": utc_now(), "commit": local, "repository": expected,
              "public_files": len(files), "changed_files": len(staged)}
    write_json(root / ".local" / "last-publish.json", record)
    return record
