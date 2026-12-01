# New-result release format

The live paper directory currently contains no new-result release. Do not use a known
identity or a synthetic theorem to pretend that an open problem was solved.

For target `ID`, create `research/ID/review.json` only after substantive review. Its fields are
checked by `research_harness/core.py::release_gate`:

| Field | Required meaning |
| --- | --- |
| `artifacts` | Repository-relative path to SHA-256 mapping of the exact statement, proof, TeX, PDF, bibliography, verification record, logs, code/data and novelty record |
| `candidate_hash` | Canonical JSON digest of the `artifacts` mapping using `core.digest` |
| `reviewer` | `current-chat-gpt` |
| `independent_review` | `false`; no independent reviewer exists in this workflow |
| `reviewed_at` | Actual UTC timestamp, no more than seven days old when released |
| `contribution.kind` | `complete_solution`, `counterexample`, or `substantive_partial_result` |
| `contribution.precise_claim` | Exact new statement, including hypotheses and quantifiers |
| `contribution.relationship_to_original` | What this establishes about the original public problem |
| `contribution.full_original_scope` | `true` for a claimed resolution; `false` for explicit partial progress |
| `checks` | `correctness`, `semantic_alignment`, `significance`, `adversarial_check`, `attribution`: each has `verdict: pass` and a specific written basis of at least 40 characters |
| `novelty` | `assessment: supported_new`, actual `searched_at`, `search_record`, `closest_prior_work`, `difference` |
| `verification_record` | Path to a hash-bound JSON verification record |
| `pdf_visual_review` | `passed` only after actual rendering and inspection |

The verification record has `status: passed`, one of `formal_proof`, `exact_counterexample`,
or `checked_mathematical_proof` as `method`, plus the exact `scope`, `limitations` and an
array `checks`. Each check records a real `exit_code` and a bound `log` path. Keep full actual
commands, tool versions and outputs in the records. Mathematical prose review is not a Lean
build; distinguish it clearly. A successful Python test command cannot establish an infinite
theorem by itself.

The novelty record contains `candidate_hash_without_search`, the canonical digest of all
other artifacts. It also contains actual `queries` and `primary_sources`, and should record
versions, retrieved dates, close statements, exact overlap and remaining uncertainty. Add
the novelty record to the manifest last, then compute the overall candidate hash. Neither
the review nor `release.json` is included in that hash, avoiding circular hashes.

```console
python harness.py gate ID
python harness.py release ID
python harness.py verify
python harness.py check
python harness.py publish --message "Release a reviewed result with exact scope"
```

`release` preserves the reviewed evidence tree in `papers/ID/` and records a release manifest.
The package includes its registry and policy snapshot and is immutable. Historical audits
recheck the copied evidence tree using the recorded release date, even if subsequent working
research files change. A correction needs a newly reviewed version and an explicit explanation;
never silently overwrite an old release.

The gate validates consistency of declared evidence. It cannot detect a sophisticated false
mathematical argument or prove that every relevant paper has been found. Its tests explicitly
exercise structural fixtures, not acceptance of real mathematical claims. All public releases
remain labeled as not peer reviewed unless a real external review later occurs and is cited.
