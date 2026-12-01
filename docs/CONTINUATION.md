# Checkpoint - 1 December 2026

Executor: current conversation's GPT, using the current ChatGPT/Codex subscription.
The user authorized a new public repository and continued automatic research in this chat.
No Go, Qwen, external model API, or new Codex chat is used. Do not alter global routing.

## What was actually done

- Created a dedicated research harness, a problem registry, evidence hashes, cycle leases,
  bounded graph experiments, exact witness checking, paper release gates and safe publication.
- Checked primary sources as of 1 December 2026. Excluded the original Seymour conjecture
  because prior resolution and a November alternative proof exist. The matching strengthening
  remains in literature review until its status and implications are checked.
- Active target: the one-third directed triangle case of Caccetta-Haggkvist. A November 2026
  primary paper still treats the general conjecture as open; no triangle-case solution was
  located in the bounded search. No absolute novelty claim follows.
- Search snapshot: `ch-20261201T132416Z-3586baf8`. Exhaustive calibration covers 59,809
  labeled oriented graphs of orders one through five. Two differently expressed exact triangle
  counters agree. Seeded searches at (n,d)=(18,6),(21,7),(24,8), 12 seeds each and 2,500
  iterations per seed, found minimum triangle counts 6,7,8 and no counterexample.
- Deterministic replay of that search reproduced every saved result exactly.
- Diagnostic snapshot: `diagnostic-20261201T132709Z-6dd54fac`. Exhaustively checked 540,
  882 and 1,344 legal single-arc replacements at the three initial circulants. Every move
  increases the triangle count by at least one.
- Derived the diagnostic explanation: a new arc of step s in [d+1,2d-1] creates s-d+1
  triangles while removal of an old arc destroys at most one. This proves only a local
  search barrier. It is elementary calibration, with no claim of novelty or global optimality.
- Generated a Markdown/TeX/PDF/BibTeX research note. It is not a new-result paper and does
  not pass the new-result gate. The paper directory remains empty of result releases.
- The final two PDF pages were rendered and visually inspected. The actual same-chat
  mathematical review is in `research/ch-triangle/round-001-review.md`.
- All 31 current regression tests passed; the real output is bound to code hash
  `394e3201d5eddaf320d9c3b0b8af8dac046a89cf2e7a7dfc91830286978ea787` in
  `runs/validation-394e3201d5eddaf3/`. Rechecking unchanged code reuses this evidence.
- The hourly same-conversation heartbeat was created and observed ACTIVE. Its private
  scheduler identity is in `.local/scheduler.json`. The initial research lease was closed
  with its exact original run ID; the next cycle can acquire a new lease.
- The first public bootstrap publication reached commit
  `0d2677099fa006b131d9a7f340066e17731d885b`, confirmed by GitHub's branch API. Later
  checkpoint commits may follow it. Actual latest publication is in `.local/last-publish.json`.

## Next actual research step

Do not repeat the baseline, the same seed batch, or the one-arc diagnostic. First inspect
whether a coordinated two-arc move can cross the barrier without increasing the score.
Derive the exact interaction term between the two replacements before coding a bounded
enumerator. Any exhaustive neighborhood statement must retain its finite/local scope.
If this yields no useful structural direction, park this heuristic route rather than
claiming progress from larger seed counts.

In parallel only in the editorial sense, check the precise matching strengthening in
arXiv:2607.18047v1 Conjectures 1.2 and 1.3 against the September and November full proofs
of the weaker conjecture. This is a literature task within the same GPT conversation,
not authorization for another model session. If still unresolved, a complete matching
certificate/Hall obstruction search could be more tractable than the classical main target.

For replacement targets, favor precise conjectures in recent original papers with meaningful
structural gaps and independently checkable outputs. Avoid manufacturing a weak surrogate.
Broader domains are allowed but not a reason to dilute verification.

## Operation

Read `python harness.py status` and `.local/control.json` if present. Acquire the lease with
`cycle-start`; close it with `cycle-finish RUN_ID --summary ... --next-action ...`. A live lease
prevents overlapping cycles. A stale lease must be reconciled with its actual checkpoint.

Refresh primary-source status when necessary. Use the same conversation's GPT. Update the
registry and this checkpoint with real progress, plateau counts, failures and next actions.
Run required checks once for changed inputs. Keep frozen snapshots. New papers require a
fresh exact-candidate novelty record and substantive review. Publish checked useful changes
to the authorized repository; leave private machine coordination under `.local/`.

The heartbeat is intended to run hourly in this same conversation. Its actual activation
and last publication are recorded privately and reported in the conversation; do not treat
this Markdown file as proof that a scheduler is currently running.

Publication setup: the authorized public repository was created successfully. The existing
GitHub CLI login has no workflow scope, so GitHub rejected the initial push containing an
Actions file. The configuration was retained as the inactive `docs/ci-template.yml`; no
account permission was expanded. Local tests and evidence gates are mandatory. The new
repository alone uses direct GitHub connectivity and the existing `gh auth git-credential`
helper, avoiding a stale localhost proxy and a hanging unrelated credential flow. Global
Git, account, ChatGPT and GoFlow configuration were left unchanged.

The CH target's stalled-round count is one because this cycle established an internal
diagnostic but made no new progress on the original mathematical claim. The research
infrastructure is ready; do not count building it as a solved public problem.
