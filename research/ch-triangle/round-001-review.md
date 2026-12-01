# Round 001 mathematical and evidence review

Status: no new mathematical result; original open problem unresolved here.
Reviewer: current GPT conversation. This is **not** independent expert review.
Date: 1 December 2026.

The target is the original directed triangle statement, including the oriented-graph
hypotheses and the integer condition `3*d+(v) >= n`. The verifier rejects loops,
antiparallel arcs, negative rows, oversized rows and empty graphs. It checks directed
cycles on three distinct vertices, rather than transitive triangles or length-two walks.

Two integer algorithms were compared on every labeled oriented graph through order five.
The exact number of such graphs at order n is `3^(n*(n-1)/2)`. Summing for n=1,...,5
gives 59,809. This is calibration of already known small cases, not a new verification
frontier. The saved heuristic searches cover only the trajectories actually recorded.

The sharpness examples on `3d+1` vertices have minimum outdegree d, so they fail the
required hypothesis by one vertex and are not counterexamples. The positive-step argument
excludes directed triangles exactly. At `3d` vertices, the only three-step sum reaching
the modulus is `d+d+d`; the step-d arcs partition into d directed triangles.

For the single-arc neighborhood, a legal newly added step is in `[d+1,2d-1]`. The
number of two-step returns is `s-d+1`. Removing the old outgoing arc cannot change a
two-step return path used by the new triangle, since that path ends at the original
tail and has distinct intermediate vertices. The removal destroys one original triangle
only for a step-d arc. Hence the net change is at least one. Exhaustive diagnostics
check all `3*d*d*(d-1)` legal replacements for d=6,7,8 and agree with this calculation.

This argument establishes a strict local search barrier and supplies no inequality for
all graphs with the same degree condition. It cannot establish the conjecture, a global
minimum of d triangles, or a new threshold. The annealing rule permits some uphill moves,
but every seed has the same initial graph, so its diversity is limited. Adding seeds
without an altered structural hypothesis is not an adequate next research step.

The precise search results were replayed deterministically and matched. Every saved
best graph passes direct triple-enumeration verification. Final note sources, bibliography
and PDF have recorded hashes. The final PDF contains two pages; both were rendered and
visually checked for readable formulas, tables, references, clipping and overlap.

Novelty judgment: no novelty asserted for the construction or diagnostic. No new-result
review was created, and the live paper gate blocks this target because such evidence is
absent. Structural gate tests use synthetic temporary fixtures only; no test fixture is
an accepted research result or a public paper.

Next: inspect exact two-arc interaction terms and whether coordinated moves remove the
local obstruction. Preserve the finite/local scope of any conclusion. Check the matching
strengthening's status before investing in a second target. If there is no substantive
route after the configured plateau budget, park the target and choose a different
explicitly posed valuable open problem.
