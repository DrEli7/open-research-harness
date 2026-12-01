# Research execution instructions

The latest user instruction sets this workflow's stop deadline to
2 December 2026 at 08:00 Asia/Shanghai (2026-12-02T00:00:00Z). Do not start or
continue research or publication at/after that deadline. End the last cycle before
it, save its checkpoint, and pause this workflow's heartbeat. Preserve all artifacts.
The deadline is recorded in `.local/control.json`; only a later explicit user
instruction can extend it or authorize resumption.

The user explicitly requested GPT execution in the current conversation and authorized
creation of a new public GitHub repository for the research workflow and papers.
On 1 December 2026 the user explicitly reaffirmed standing authorization for the
whole research pipeline and said they cannot watch the computer or approve each item.
Perform necessary in-scope edits, research, tests, document generation and publication
to the authorized repository without asking for item-by-item confirmation. Quality
reviews are GPT work, not requests for user approval. If an actual platform restriction
blocks an action, checkpoint it and continue permitted work without repeated prompts.
Continue in that same conversation. Use the current ChatGPT/Codex GPT subscription.
Do not delegate inference to Go, Qwen, an external API, another chat, or a background
model runner unless the user later changes this instruction. Preserve global account,
GoFlow, permission, billing, credential and model settings.

Read `docs/PROTOCOL.md`, `docs/CONTINUATION.md` and `pipeline.json` before a new cycle.
Use `python harness.py cycle-start` to acquire the cycle lease. If another cycle owns
it, stop this tick without a second writer. The lease does not establish a daemon.
For an expired lease, inspect the previous artifacts; close that exact lease with
`cycle-finish` before starting a new one. Never silently remove a live lease.

Do actual research each cycle: dated primary-source checks, exact claims, mathematical
derivations, or justified bounded experiments. Planning, rephrasing known results,
rerunning unchanged checks and increasing seeds without a reason are not progress.
Save failed approaches and precise next actions. After three stalled cycles, park a
target and select another valuable explicitly posed open problem. The maximum number
of active targets is two. Do not weaken the original quantifiers to claim a solution.

The machine gate checks evidence consistency, not mathematical truth or global novelty.
Never manufacture sources, test output, proof success, independent review, author identity,
or priority. Review correctness, scope, constants, rounding, dependencies, convergence,
and reductions adversarially. Numerical absence is not proof. A formal proof must be
actually built, state-aligned and checked for untrusted assumptions before being cited
as formal verification. Mark same-conversation GPT checking as non-independent.

All newly produced material belongs inside this dedicated repository. Preserve other
research directories in the parent workspace. Store private coordination and intermediate
build artifacts under `.local/` only; do not publish third-party copyrighted full texts,
personal data, account evidence, tokens or chat transcripts.

Publication to `DrEli7/open-research-harness` is already authorized. Publish useful checked
infrastructure and honestly labeled research notes without asking again. New-result papers
must first pass `gate`, `release`, and the public-file audit. Never fake a new paper to test
the live publication route. Do not force-push, rewrite released evidence, create unrelated
repositories, contact others, submit journal manuscripts, or submit to arXiv. Tests may use
temporary structural fixtures but must not present them as mathematical verification.

At the end of each cycle, update continuation and problem state, close the exact lease,
run only required changed-code or new-evidence checks, and publish the reviewed public
changes with `python harness.py publish --message "..."`. The publication script must
remain pinned to the authorized repository and branch. Preserve checkpoint evidence if
network/authentication fails; do not busy-loop or switch accounts/providers.

The existing GitHub login lacks workflow scope. `docs/ci-template.yml` is an inactive
template, not a running Actions workflow. Use the required local test and evidence gates.
Do not broaden account permissions or claim that cloud CI ran.

The Codex heartbeat is the scheduled GPT executor. Python scripts are deterministic tools.
Do not replace the heartbeat with a cron job or start another model session. If the user
asks to stop, set `.local/control.json` to `{"enabled":false}`, finish any safe checkpoint,
and pause this conversation's heartbeat using the app tool. Do not change other automations.
