"""State, provenance and release checks. These checks do not prove mathematics."""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
from datetime import datetime, timezone
from pathlib import Path


class EvidenceError(ValueError):
    pass


def utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"))


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + ".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temp, path)


def safe_path(root, relative):
    root = Path(root).resolve()
    if not isinstance(relative, str) or not relative or "\\" in relative:
        raise EvidenceError("Use a nonempty repository-relative POSIX path")
    path = root / relative
    if Path(relative).is_absolute() or ".." in Path(relative).parts:
        raise EvidenceError("Absolute paths and parent traversal are forbidden")
    try:
        path.resolve().relative_to(root)
    except ValueError as exc:
        raise EvidenceError("Path escapes the repository") from exc
    for item in (path, *path.parents):
        if item == root:
            break
        if item.is_symlink():
            raise EvidenceError("Symbolic links are not public research artifacts")
    return path


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def digest(value):
    payload = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def recent(value, days, now=None):
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if stamp.tzinfo is None:
            return False
        age = ((now or datetime.now(timezone.utc)) - stamp).total_seconds()
        return -300 <= age <= days * 86400
    except (ValueError, AttributeError, TypeError):
        return False


def load_problems(root):
    return [read_json(p) for p in sorted((Path(root) / "registry").glob("*.json"))]


def problem(root, problem_id):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,70}", problem_id):
        raise EvidenceError("Invalid problem identifier")
    path = safe_path(root, f"registry/{problem_id}.json")
    if not path.is_file():
        raise EvidenceError(f"Unknown problem: {problem_id}")
    return read_json(path)


def validate_problem(p):
    errors = []
    for name in ("id", "title", "domain", "statement", "state", "sources", "searches", "scores", "next_action"):
        if not p.get(name):
            errors.append(f"missing {name}")
    if p.get("state") not in {"screening", "literature", "active", "review", "parked", "rejected", "published"}:
        errors.append("unknown state")
    statement = p.get("statement", {})
    for name in ("text", "quantifiers", "source_url", "locator"):
        if not statement.get(name):
            errors.append(f"statement missing {name}")
    for name in ("significance", "tractability", "verifiability"):
        score = p.get("scores", {}).get(name)
        if type(score) is not int or not 1 <= score <= 5:
            errors.append(f"invalid score {name}")
    sources = p.get("sources", [])
    for source in sources:
        for field in ("title", "url", "checked_at", "locator", "finding"):
            if not source.get(field):
                errors.append(f"source missing {field}")
        if not source.get("url", "").startswith("https://"):
            errors.append("sources must use HTTPS")
    if not any(s.get("primary") is True for s in sources):
        errors.append("no primary source")
    for search in p.get("searches", []):
        if not all(search.get(k) for k in ("query", "checked_at", "finding", "source_urls")):
            errors.append("incomplete search record")
    if p.get("state") == "rejected" and not p.get("rejection_reason"):
        errors.append("rejected problem needs a reason")
    return errors


def eligible(p, config, now=None):
    if validate_problem(p) or p["state"] in {"parked", "rejected", "published"}:
        return False
    status = p.get("open_status", {})
    return (
        status.get("assessment") == "supported_open"
        and recent(status.get("checked_at"), config["open_status_max_age_days"], now)
        and p["scores"]["significance"] >= config["minimum_significance"]
        and p.get("stalled_rounds", 0) < config["max_stalled_rounds"]
    )


def shortlist(root):
    config = read_json(Path(root) / "pipeline.json")
    items = []
    for p in load_problems(root):
        if eligible(p, config):
            s = p["scores"]
            items.append({"id": p["id"], "state": p["state"],
                          "score": 3 * s["significance"] + 2 * s["tractability"] + 2 * s["verifiability"],
                          "next_action": p["next_action"]})
    return sorted(items, key=lambda x: (x["state"] != "active", -x["score"], x["id"]))


def manifest(root, paths):
    if not paths or len(paths) != len(set(paths)):
        raise EvidenceError("Manifest must contain distinct files")
    result = {}
    for relative in sorted(paths):
        path = safe_path(root, relative)
        if not path.is_file() or path.stat().st_size == 0:
            raise EvidenceError(f"Missing or empty evidence: {relative}")
        result[relative] = sha256(path)
    return result


def check_manifest(root, evidence):
    if not isinstance(evidence, dict) or not evidence:
        raise EvidenceError("Missing artifact hashes")
    actual = manifest(root, list(evidence))
    if actual != evidence:
        raise EvidenceError("Evidence changed after review")
    return digest(actual)


def release_gate(root, problem_id, review_path=None, now=None):
    """Require hash-bound GPT review and exact verification; never infer novelty."""
    root = Path(root)
    config = read_json(root / "pipeline.json")
    p = problem(root, problem_id)
    if validate_problem(p):
        raise EvidenceError("Problem registry is invalid")
    if p.get("open_status", {}).get("assessment") != "supported_open":
        raise EvidenceError("Original target lacks supported open status")
    review = read_json(safe_path(root, review_path or f"research/{problem_id}/review.json"))
    candidate_hash = check_manifest(root, review.get("artifacts"))
    for path in review["artifacts"]:
        if any(part in {".local", ".git", ".venv", "__pycache__"} for part in Path(path).parts):
            raise EvidenceError("Private machine files cannot become paper evidence")
    required = {f"research/{problem_id}/{name}" for name in
                ("statement.md", "proof.md", "manuscript.tex", "manuscript.pdf", "references.bib")}
    if not required.issubset(review["artifacts"]):
        raise EvidenceError("Missing the explicit statement, proof or manuscript source set")
    if review.get("candidate_hash") != candidate_hash:
        raise EvidenceError("Review is not bound to the current artifact set")
    if review.get("reviewer") != "current-chat-gpt" or review.get("independent_review") is not False:
        raise EvidenceError("Record the actual GPT review; do not invent independent review")
    if not recent(review.get("reviewed_at"), config["release_search_max_age_days"], now):
        raise EvidenceError("Review must be refreshed before release")
    novelty = review.get("novelty", {})
    if (novelty.get("assessment") != "supported_new"
            or not recent(novelty.get("searched_at"), config["release_search_max_age_days"], now)
            or not novelty.get("search_record") or not novelty.get("closest_prior_work")
            or not novelty.get("difference")):
        raise EvidenceError("New contribution needs a fresh, documented novelty comparison")
    search_path = novelty["search_record"]
    if search_path not in review["artifacts"]:
        raise EvidenceError("Novelty search must be hash-bound")
    search_record = read_json(safe_path(root, search_path))
    if (search_record.get("candidate_hash_without_search") != digest(
            {k: v for k, v in review["artifacts"].items() if k != search_path})
            or not search_record.get("queries") or not search_record.get("primary_sources")):
        raise EvidenceError("Novelty record does not cover this exact candidate")
    contribution = review.get("contribution", {})
    if contribution.get("kind") not in {"complete_solution", "counterexample", "substantive_partial_result"}:
        raise EvidenceError("A baseline or conjecture is not a new-result paper")
    if not contribution.get("precise_claim") or not contribution.get("relationship_to_original"):
        raise EvidenceError("Specify the claim and its exact relation to the original problem")
    if contribution["kind"] in {"complete_solution", "counterexample"} and contribution.get("full_original_scope") is not True:
        raise EvidenceError("A resolution must cover the complete original statement")
    if contribution["kind"] == "substantive_partial_result" and contribution.get("full_original_scope") is not False:
        raise EvidenceError("Partial progress must remain explicitly partial")
    if p["scores"]["significance"] < config["minimum_significance"]:
        raise EvidenceError("Target does not meet the significance threshold")
    for key in ("correctness", "semantic_alignment", "significance", "adversarial_check", "attribution"):
        verdict = review.get("checks", {}).get(key, {})
        if verdict.get("verdict") != "pass" or len(verdict.get("basis", "")) < 40:
            raise EvidenceError(f"Missing substantive review: {key}")
    verification_path = review.get("verification_record")
    if verification_path not in review["artifacts"]:
        raise EvidenceError("Verification record must be hash-bound")
    verification = read_json(safe_path(root, verification_path))
    if verification.get("status") != "passed" or verification.get("method") not in {"formal_proof", "exact_counterexample", "checked_mathematical_proof"}:
        raise EvidenceError("Search results and simulations are not proof verification")
    if not verification.get("scope") or not verification.get("limitations") or not verification.get("checks"):
        raise EvidenceError("Verification must describe scope, limitations and actual checks")
    for check in verification["checks"]:
        if check.get("exit_code") != 0 or check.get("log") not in review["artifacts"]:
            raise EvidenceError("A required check failed or lacks a bound log")
    suffixes = {Path(p).suffix for p in review["artifacts"]}
    if not {".md", ".tex", ".pdf", ".bib"}.issubset(suffixes):
        raise EvidenceError("Paper needs prose, TeX, PDF and bibliography artifacts")
    pdfs = [safe_path(root, p) for p in review["artifacts"] if p.endswith(".pdf")]
    if any(not p.read_bytes().startswith(b"%PDF-") for p in pdfs):
        raise EvidenceError("Invalid PDF artifact")
    if review.get("pdf_visual_review") != "passed":
        raise EvidenceError("Render and visually inspect the PDF before publishing")
    return {"status": "passed", "problem_id": problem_id, "candidate_hash": candidate_hash,
            "kind": contribution["kind"], "peer_reviewed": False,
            "mathematical_truth_guaranteed_by_software": False}


def run_command(argv, root, timeout=60):
    result = subprocess.run(argv, cwd=root, text=True, encoding="utf-8", errors="replace",
                            capture_output=True, timeout=timeout, shell=False)
    if result.returncode:
        raise EvidenceError(f"Command failed ({result.returncode}): {argv[0]}\n{result.stderr[-2000:]}")
    return result.stdout
