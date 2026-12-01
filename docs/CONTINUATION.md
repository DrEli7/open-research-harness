# Checkpoint - 2 December 2026 - Round 004

Scheduled stop: the user requested 2 December 2026 at 08:00 Asia/Shanghai,
equivalently 2026-12-02T00:00:00Z. Stop both research and automatic publication then.
Budget the final cycle to finish/checkpoint before this time. `.local/control.json`
and the CLI deadline guard reject new research/publication commands at the boundary;
a scheduled stop check pauses the same heartbeat. Keep local and GitHub artifacts.

Latest completion/shutdown instruction: after the current super-Narayana problem is
genuinely finished and its verified result is saved/published, stop both owned timers
and shut down. Do not select another problem after completion. The existing 08:00
deadline remains; at that point checkpoint any unresolved state, stop, and shut down.
Partial m=2,3 boundary identities do not count as finishing the original conjecture.
The guarded private helper and its receipt requirements are described in AGENTS.md and
`.local/shutdown-plan.json`. Setup passed 8 eligibility checks and 7 integration checks
with sleep/process calls mocked, plus a real dry run; no actual shutdown was started.
Both parent and stop-check prompts were updated and read back through app metadata.

Executor: current conversation's GPT, using the current ChatGPT/Codex subscription.
The user authorized a new public repository and continued automatic research in this chat.
No Go, Qwen, external model API, or new Codex chat is used. Do not alter global routing.

Standing authorization: the user explicitly requested continued problem solving and
GitHub publication, then said they cannot approve each item and authorized all in-scope
operations. Do not ask for routine item-by-item approvals. A requested global plugin
"Allow all actions" setting was unavailable according to the platform, so it did not
change; do not claim it did. The existing hourly heartbeat remains ACTIVE as observed
from its own local schedule record. No duplicate automation was created.

## What was actually done

- Created a dedicated research harness, a problem registry, evidence hashes, cycle leases,
  bounded graph experiments, exact witness checking, paper release gates and safe publication.
- Checked primary sources as of 1 December 2026. Excluded the original Seymour conjecture
  because prior resolution and a November alternative proof exist. The matching strengthening
  remains in literature review until its status and implications are checked.
- Initial target, now parked: the one-third directed triangle case of Caccetta-Haggkvist. A November 2026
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
- The historical bootstrap suite had 31 passing tests; its real output is bound to code hash
  `394e3201d5eddaf320d9c3b0b8af8dac046a89cf2e7a7dfc91830286978ea787` in
  `runs/validation-394e3201d5eddaf3/`. Rechecking unchanged code reuses this evidence.
- The hourly same-conversation heartbeat was created and observed ACTIVE. Its private
  scheduler identity is in `.local/scheduler.json`. The initial research lease was closed
  with its exact original run ID; the next cycle can acquire a new lease.
- The first public bootstrap publication reached commit
  `0d2677099fa006b131d9a7f340066e17731d885b`, confirmed by GitHub's branch API. Later
  checkpoint commits may follow it. Actual latest publication is in `.local/last-publish.json`.

## Next actual research step

The active target is `super-narayana-row-log-concavity`, Rodelet-Causse--Tevlin
arXiv:2505.09821v1, Section 6.4 Conjecture 2. Its definition is the original unshifted
Gaussian-binomial quotient, for all 0<=m<=n and interior 1<=k<n-m. The requested order
is coefficientwise nonnegativity in formal q, not numerical positivity at q>0.
Read `research/super-narayana-row-log-concavity/round-003.md` and its registry entry.

The finite run `qnarayana-round-003` calibrated 231 rows, 1771 polynomials and 1330
adjacent differences for n<=20, with 1771 independent integer product evaluations.
It found no counterexample and is not a proof or a new verification frontier. Do not
repeat or merely enlarge it. Gaussian recurrence, exact monic division, degree,
palindromicity and the q=1 formula are checked. Replay is explicit, not automatic.

Known symmetry and coefficientwise row unimodality handle the central differences.
For width r=n-m, the still-needed indices reduce to 1<=k<=floor(r/2)-1 plus reflection.
The first off-center case is k=1, r>=4. Elementary Gaussian ratios also imply D_k(q)>0
at every real q>0, so numerical sampling in q cannot close the coefficientwise target.
The main bottleneck is a uniform positivity argument surviving the shared rational
normalization, or an exact negative coefficient. Seek a valid Schur/path identity,
cancellation-free quotient, or another structural argument preserving every quantifier.

Round 004 now supplies written positive identities for the k=1 boundary at m=2 and
m=3 for every width r>=2, plus the reflected index k=r-1. Read
`research/super-narayana-row-log-concavity/round-004-boundary-identities.md` before
starting new work. At m=2, even widths cancel interval factors directly; odd widths
use two explicitly nonnegative differences. At m=3, each signed factor 1-q+q^2 is
absorbed by a q-interval, leaving an explicit positive product. These are limited
partial proofs, not the full conjecture, and novelty is not certified.

The new frozen run `qnarayana-boundary-round-004` compares the proposed forms with
the original Gaussian quotient at 24 chosen pairs, including both parity branches;
all exact coefficient vectors match. These are new identity checks motivated by the
new algebra, not an enlarged baseline scan. Do not rerun them unchanged.

Next seek a uniform version of the interval-absorption mechanism, or inspect the first
uncovered m=2,k=2 family. The m>=4 boundary and all other uncovered noncentral indices
remain open here. Do not accumulate one small parameter lemma after another without
a credible route to a significant original contribution. No result paper is released.

Do not work on the original paper's Conjecture 3 as a new target: Zeng's
arXiv:2610.28691v2 Remark 9.17 explicitly proves the classical t-log-convexity statement
and strengthens it to coefficientwise Hankel total positivity. The registry excludes it.
Tevlin's arXiv:2611.15811v1 Corollary 2 gives row symmetry/unimodality, which is not the
quadratic formal-q assertion. Do not confuse unimodality in k with q-coefficient
unimodality of a fixed polynomial. Source versions and overlap are recorded in
`research/intake/round-003-selection.md`.

The CH local-search lane is parked at stalled_rounds=3. Preserve the initial, single-
and complete two-arc snapshots, including coordinated reversals, but do not schedule
more seed batches or neighborhood-size-three benchmarks. Resume only with a credible
structurally different attack on the original claim.

The strong Seymour matching candidate remains on hold. The November cardinality proof's
Hall assignment does not directly supply the requested root-neighborhood matching.
A later author-site summary claims a 36-vertex blowup counterexample, but its original
page returned HTTP 403 and no certificate or full proof was obtained. This claim is
unverified here. Read `research/strong-seymour/round-002-status.md`; obtain a primary
copy/certificate and verify it before classifying the conjecture as resolved or safely open.
Do not turn inaccessible source material into an openness or novelty claim.

The AustinBGibbons/ssnc notebook remains an unadopted intake lead. Other mathematics,
CS, cryptography and physics directions remain allowed; do not stay in one domain merely
because a verifier has already been written. No new-result paper is released yet.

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

The current regression suite has 46 passing tests, bound to code hash
`31f0fbdcf691263e79f8dded365b601a088f6e914439bb204f118ff6854a08d0` in
`runs/validation-31f0fbdcf691263e/`. This includes the stop boundary/timezone checks,
positive-form identity checks and rejection of altered or overstated boundary evidence.
Current `verify` checks saved witnesses, snapshot
hashes and calibration case accounting without rerunning the unchanged full probes.
The same heartbeat was updated through the app tool to remove its obsolete two-arc
priority and use this new checkpoint. Its status remained ACTIVE; no new task was created.
The later user stop request added an end time to that heartbeat and a separate one-time
08:00 stop check in the same conversation. Its private identity is in
`.local/stop-schedule.json`. These changes were confirmed by the app tool.
The research infrastructure and diagnostics are not solved original public problems.
