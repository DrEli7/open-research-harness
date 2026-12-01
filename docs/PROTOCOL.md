# Research protocol

The research executor is the current GPT conversation. One heartbeat continues one bounded
research cycle; it is not a new model API call created by this repository.

1. Read the checkpoint and respect a user stop flag. Acquire a cycle lease, inspect the
   previous publication state, and resume the existing target rather than rediscovering it.
2. Screen original, publicly posed problems by significance, tractability and verifiability.
   A significance score of at least 4/5 is necessary, with a written rationale. Scores are
   editorial judgments, not objective estimates or model success probabilities.
3. Search the exact problem, equivalent formulations, close results, recent claims, citations
   and current-year literature. Use primary papers or author-maintained sources, record the
   exact query, date, version, locator, finding and unresolved gap. Search is bounded evidence,
   never proof of absolute novelty. Claimed resolutions receive substantive examination.
4. Admit a target only with supported open status. Before a result is released, repeat the
   literature check for its exact statement and parameter range within seven days. A solved
   original problem is excluded even if older papers still call it open.
5. Work on one precise mathematical bottleneck. Preserve definitions and quantifiers. Use
   symbolic derivation, exact algorithms, or a bounded experiment with a meaningful hypothesis.
   Identify assumptions and the exact logical gap. Heuristics may propose witnesses, but a
   separate exact verifier must check them. Approximation and formal certificates require an
   explicit account of their error model or trusted base.
6. Freeze code, inputs, seeds and results. Save failed ideas and why they failed. Do not
   rerun the same successful checks unless inputs, environment or relevant assumptions change.
   Prefer a structural reason to change approach over unbounded computation.
7. Review the strongest actual claim. Distinguish a complete solution, exact counterexample,
   substantive partial result, reproduced known result, conjecture, and research diagnostic.
   Check semantic alignment and adversarial examples. A same-chat GPT review is useful but is
   not an independent expert review, and must not be described as one.
8. Produce statement, proof, bibliography, reproducible code/data, verification evidence,
   Markdown and TeX source, and a PDF. Render and inspect every PDF page. Attribute known
   arguments. Record limitations. Do not claim that the user personally proved or reviewed work.
9. For a genuine new result, bind the review and fresh novelty search to all exact artifacts,
   then run the new-result gate. Otherwise publish only a clearly labeled research note.
10. Verify public files, push the reviewed commit to the authorized GitHub repository, verify
    the remote commit and inspect CI. Update the checkpoint with what remains, then release
    the cycle lease. Authentication or quota failures are checkpoints, not research failures.

Default budget: 45 minutes of focused work per cycle, at most 120 seconds per bounded
experiment command, at most two active problems. Keep the user informed during an active
turn. After three cycles with no substantive progress, park the problem with an explanation
and select a different valuable unresolved original target. Do not keep emitting duplicate notes.

For computer science, state the computational model, input size, resource bounds, worst-case
versus average-case guarantees and dependencies. For cryptography, distinguish proofs under
assumptions from empirical observations. For theoretical physics, identify mathematical versus
physical assumptions, units, regimes and approximations; a numerical fit is not a new physical law.

There is no promise that an open problem will be solved or that an acceptable new paper will
appear on a schedule. The workflow is designed to preserve rigorous progress and useful failures.
