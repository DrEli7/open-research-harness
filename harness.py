#!/usr/bin/env python3
"""Evidence CLI. GPT research runs in the parent conversation's heartbeat."""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sys
import time
import uuid
from math import comb
from datetime import datetime, timezone
from pathlib import Path

from research_harness.core import (EvidenceError, check_manifest, digest, load_problems,
    manifest, problem, read_json, release_gate, safe_path, shortlist, utc_now,
    validate_problem, write_json)
from research_harness.graphs import baseline, circulant, search_ch, verify_ch_counterexample
from research_harness.diagnostics import single_arc_profile, verify_two_arc_profile
from research_harness.notes import build_baseline_note
from research_harness.validation import check, require_validation
from research_harness.publish import audit_releases, public_files, publish, release
from research_harness.qnarayana_boundary import verify_identity_evidence

ROOT = Path(__file__).resolve().parent


def require_running(root, now=None):
    path = Path(root) / ".local/control.json"
    control = read_json(path) if path.exists() else {"enabled": True}
    if control.get("enabled") is False:
        raise EvidenceError("Research is stopped by the user")
    if control.get("stop_at"):
        try:
            deadline = datetime.fromisoformat(control["stop_at"].replace("Z", "+00:00"))
        except (ValueError, AttributeError) as exc:
            raise EvidenceError("Invalid research stop deadline") from exc
        if deadline.tzinfo is None:
            raise EvidenceError("Research stop deadline must include a timezone")
        if (now or datetime.now(timezone.utc)) >= deadline:
            raise EvidenceError("Research stop deadline reached")
    return control


def verify(root, require_visual_review=True):
    problems = load_problems(root)
    if not problems:
        raise EvidenceError("No research problems registered")
    for p in problems:
        errors = validate_problem(p)
        if errors:
            raise EvidenceError(f"{p.get('id')}: {errors}")
    checked_runs = 0
    for path in sorted((root / "runs").glob("*/run.json")):
        record = read_json(path)
        if record["candidate_hash"] != check_manifest(root, record["artifacts"]):
            raise EvidenceError("Run manifest is not bound to its evidence")
        results = read_json(safe_path(root, record["results_path"]))
        if record["results_path"] not in record["artifacts"]:
            raise EvidenceError("Unbound run results")
        for case in results.get("searches", []):
            if case.get("proves_nonexistence") is not False:
                raise EvidenceError("Heuristic search cannot certify nonexistence")
            for item in case["runs"]:
                actual = verify_ch_counterexample(item["best_adjacency_rows"])
                if actual != item["exact_check"] or actual["directed_triangles"] != item["best_triangle_count"]:
                    raise EvidenceError("Saved witness does not match exact independent verification")
                if actual["n"] != case["n"] or any(row.bit_count() != case["d"] for row in item["best_adjacency_rows"]):
                    raise EvidenceError("Witness does not satisfy the declared search domain")
            if case["counterexample_found"] != any(i["exact_check"]["is_counterexample"] for i in case["runs"]):
                raise EvidenceError("Counterexample summary disagrees with certificates")
        for item in results.get("sharpness_examples", []):
            if verify_ch_counterexample(item["adjacency_rows"]) != item["exact_check"]:
                raise EvidenceError("Invalid sharpness example")
        for item in results.get("local_move_profiles", []):
            if single_arc_profile(item["adjacency_rows"]) != item:
                raise EvidenceError("Local move diagnostic disagrees with exhaustive recheck")
        if results.get("scope") == "exact finite local-neighborhood diagnostic only":
            for profile in results["profiles"]:
                verify_two_arc_profile(profile)
        if record.get("problem_id") == "super-narayana-row-log-concavity":
            if results.get("kind") == "bounded_exact_calibration":
                bound = results["max_n"]
                expected = {"rows": comb(bound + 2, 2), "polynomials_checked": comb(bound + 3, 3),
                            "inequalities_checked": comb(bound + 1, 3),
                            "independent_integer_product_checks": comb(bound + 3, 3)}
                if (any(results.get(k) != v for k, v in expected.items())
                        or results.get("is_proof_of_universal_statement") is not False
                        or results.get("is_new_mathematical_result") is not False
                        or results.get("counterexamples_found") != 0):
                    raise EvidenceError("Super-Narayana calibration has invalid scope or case accounting")
            elif results.get("kind") == "exact_boundary_identity_checks":
                verify_identity_evidence(results)
            else:
                raise EvidenceError("A new super-Narayana counterexample needs its own exact verifier")
        checked_runs += 1
    for path in (root / "research").glob("*/notes/*/note.json"):
        note = read_json(path)
        check_manifest(root, note["artifacts"])
        if note.get("kind") != "research_note" or note.get("new_mathematical_result") is not False:
            raise EvidenceError("Research notes must not bypass the new-result release gate")
        if require_visual_review and note.get("pdf_visual_review") != "passed":
            raise EvidenceError("A research-note PDF has not been visually reviewed")
    releases = audit_releases(root)
    count = len(public_files(root))
    return {"status": "passed", "problems": len(problems), "verified_runs": checked_runs,
            "released_papers": len(releases), "public_files": count,
            "proves_open_problems": False}


def cycle_start(root):
    require_running(root)
    local = root / ".local"
    local.mkdir(exist_ok=True)
    lease_path = local / "cycle-lease.json"
    lease = {"run_id": uuid.uuid4().hex, "started_at": utc_now(), "expires_epoch": time.time() + 7200}
    try:
        fd = os.open(lease_path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    except FileExistsError:
        previous = read_json(lease_path)
        if previous.get("expires_epoch", 0) < time.time():
            raise EvidenceError("Expired lease: inspect the prior run, then finish it by its recorded ID")
        raise EvidenceError("A research cycle already holds the lease")
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        json.dump(lease, handle)
    return {**lease, "shortlist": shortlist(root)}


def cycle_finish(root, run_id, summary, next_action):
    path = root / ".local" / "cycle-lease.json"
    lease = read_json(path)
    if lease["run_id"] != run_id:
        raise EvidenceError("Only the owner of this research lease can finish it")
    record = {"run_id": run_id, "started_at": lease["started_at"], "finished_at": utc_now(),
              "executor": "current-chat-gpt", "summary": summary, "next_action": next_action}
    write_json(root / "runs" / run_id / "cycle.json", record)
    path.unlink()
    return record


def experiment(root, seeds, steps, seed_offset, include_baseline):
    p = problem(root, "ch-triangle")
    if p["state"] not in {"active", "review"}:
        raise EvidenceError("CH triangle problem is not active")
    # Explicit fixed targets; data files cannot inject commands or arbitrary code.
    run_id = "ch-" + datetime_id() + "-" + uuid.uuid4().hex[:8]
    target = root / "runs" / run_id
    target.mkdir(parents=True)
    started = utc_now()
    clock = time.monotonic()
    data = {"problem_id": "ch-triangle", "baseline": baseline() if include_baseline else None,
            "searches": [], "sharpness_examples": []}
    for n, d in ((18, 6), (21, 7), (24, 8)):
        data["searches"].append(search_ch(n, d, seeds, steps, seed_offset))
        if time.monotonic() - clock > read_json(root / "pipeline.json")["experiment_time_budget_seconds"]:
            break
    for d in (6, 7, 8):
        rows = circulant(3 * d + 1, d)
        data["sharpness_examples"].append({"d": d, "adjacency_rows": rows,
                                           "exact_check": verify_ch_counterexample(rows)})
    result_path = f"runs/{run_id}/results.json"
    write_json(root / result_path, data)
    source_path = f"runs/{run_id}/code/graphs.py"
    safe_path(root, source_path).parent.mkdir(parents=True)
    shutil.copy2(root / "research_harness" / "graphs.py", root / source_path)
    frozen_problem = f"runs/{run_id}/problem.json"
    write_json(root / frozen_problem, p)
    hashes = manifest(root, [result_path, source_path, frozen_problem])
    record = {"schema_version": 1, "run_id": run_id, "problem_id": p["id"],
              "started_at": started, "finished_at": utc_now(),
              "executor": "current-chat-gpt", "model_deployment_id": "not_exposed",
              "python": platform.python_version(), "platform": platform.system(),
              "parameters": {"seeds": seeds, "steps": steps, "seed_offset": seed_offset,
                             "include_baseline": include_baseline},
              "results_path": result_path, "artifacts": hashes, "candidate_hash": digest(hashes),
              "conclusion": "exact witness checks; heuristic absence is not a proof"}
    write_json(target / "run.json", record)
    write_json(root / "research" / "ch-triangle" / "latest-run.json", {"run_id": run_id})
    return {"run_id": run_id, "elapsed_seconds": round(time.monotonic() - clock, 3),
            "searches": [{"n": s["n"], "d": s["d"], "seeds": len(s["runs"]),
                          "minimum_triangles_found": s["minimum_triangles_found"],
                          "counterexample_found": s["counterexample_found"]} for s in data["searches"]],
            "baseline_graphs": sum(c["graphs_checked"] for c in (data["baseline"] or {}).get("cases", []))}


def datetime_id():
    return utc_now().replace("-", "").replace(":", "").replace("+0000", "Z")


def diagnose(root):
    run_id = "diagnostic-" + datetime_id() + "-" + uuid.uuid4().hex[:8]
    relative = f"runs/{run_id}/results.json"
    profiles = [single_arc_profile(circulant(3 * d, d)) for d in (6, 7, 8)]
    write_json(root / relative, {"local_move_profiles": profiles,
               "is_new_mathematical_result": False, "scope": "finite local neighborhood only"})
    inputs = [relative]
    for name in ("graphs.py", "diagnostics.py"):
        destination = f"runs/{run_id}/code/{name}"
        safe_path(root, destination).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / "research_harness" / name, root / destination)
        inputs.append(destination)
    hashes = manifest(root, inputs)
    write_json(root / f"runs/{run_id}/run.json", {"run_id": run_id, "problem_id": "ch-triangle",
               "executor": "current-chat-gpt", "finished_at": utc_now(), "results_path": relative,
               "artifacts": hashes, "candidate_hash": digest(hashes)})
    write_json(root / "research/ch-triangle/latest-diagnostics.json", {"run_id": run_id})
    return {"run_id": run_id, "profiles": [{k: p[k] for k in ("n", "legal_single_arc_replacements", "minimum_delta", "is_strict_local_minimum")} for p in profiles]}


def reproduce(root, run_id):
    record = read_json(safe_path(root, f"runs/{run_id}/run.json"))
    check_manifest(root, record["artifacts"])
    source_path = f"runs/{run_id}/code/graphs.py"
    if record["artifacts"].get(source_path) != manifest(root, ["research_harness/graphs.py"])["research_harness/graphs.py"]:
        raise EvidenceError("Current graph implementation differs from the frozen run; preserve and inspect the snapshot")
    saved = read_json(safe_path(root, record["results_path"]))
    params = record.get("parameters")
    if not params or record.get("problem_id") != "ch-triangle":
        raise EvidenceError("This replay command supports CH search runs only")
    actual = {"problem_id": "ch-triangle", "baseline": baseline() if params["include_baseline"] else None,
              "searches": [search_ch(s["n"], s["d"], params["seeds"], params["steps"], params["seed_offset"])
                           for s in saved["searches"]], "sharpness_examples": []}
    for d in (6, 7, 8):
        rows = circulant(3 * d + 1, d)
        actual["sharpness_examples"].append({"d": d, "adjacency_rows": rows,
                                             "exact_check": verify_ch_counterexample(rows)})
    if actual != saved:
        raise EvidenceError("Replayed results differ from the saved evidence")
    return {"status": "passed", "run_id": run_id, "saved_results_reproduced": True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("status", "next", "verify", "cycle-start", "diagnose", "build-note", "check"):
        sub.add_parser(name)
    finish = sub.add_parser("cycle-finish")
    finish.add_argument("run_id")
    finish.add_argument("--summary", required=True)
    finish.add_argument("--next-action", required=True)
    exp = sub.add_parser("experiment")
    exp.add_argument("--seeds", type=int, default=8)
    exp.add_argument("--steps", type=int, default=1500)
    exp.add_argument("--seed-offset", type=int, default=0)
    exp.add_argument("--baseline", action="store_true")
    sub.add_parser("reproduce").add_argument("run_id")
    for name in ("gate", "release"):
        sub.add_parser(name).add_argument("problem_id")
    pub = sub.add_parser("publish")
    pub.add_argument("--message", required=True)
    args = parser.parse_args(argv)
    try:
        if args.command in {"cycle-start", "experiment", "diagnose", "build-note", "check", "reproduce", "gate", "release", "publish"}:
            require_running(ROOT)
        if args.command == "status":
            result = {"executor": "current-chat-gpt", "shortlist": shortlist(ROOT),
                      "control": read_json(ROOT / ".local/control.json")
                      if (ROOT / ".local/control.json").exists() else {"enabled": True},
                      "publication": read_json(ROOT / ".local/last-publish.json")
                      if (ROOT / ".local/last-publish.json").exists() else None,
                      "lease": read_json(ROOT / ".local/cycle-lease.json")
                      if (ROOT / ".local/cycle-lease.json").exists() else None}
        elif args.command == "next":
            result = {"shortlist": shortlist(ROOT), "instructions": "Read docs/PROTOCOL.md and docs/CONTINUATION.md; execute the next actual research step in this GPT chat."}
        elif args.command == "verify":
            result = verify(ROOT)
        elif args.command == "check":
            result = check(ROOT)
        elif args.command == "cycle-start":
            result = cycle_start(ROOT)
        elif args.command == "cycle-finish":
            result = cycle_finish(ROOT, args.run_id, args.summary, args.next_action)
        elif args.command == "experiment":
            result = experiment(ROOT, args.seeds, args.steps, args.seed_offset, args.baseline)
        elif args.command == "diagnose":
            result = diagnose(ROOT)
        elif args.command == "build-note":
            verify(ROOT, require_visual_review=False)
            result = build_baseline_note(ROOT)
        elif args.command == "reproduce":
            result = reproduce(ROOT, args.run_id)
        elif args.command == "gate":
            result = release_gate(ROOT, args.problem_id)
        elif args.command == "release":
            result = release(ROOT, args.problem_id)
        elif args.command == "publish":
            verify(ROOT)
            require_validation(ROOT)
            result = publish(ROOT, args.message)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (EvidenceError, ValueError, OSError, KeyError) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
