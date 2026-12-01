# Round 002: the complete two-arc neighborhood

Status: completed internal search diagnostic. The original Caccetta-Haggkvist
conjecture remains unresolved here. Novelty of this diagnostic has not been established;
it is not submitted as a new-result paper. Review: the current GPT conversation, with
no independent expert review.

Let C(3d,d), d >= 2, have arcs u -> u+s for 1 <= s <= d, modulo 3d. Its triangle
count is d. A two-arc replacement removes two distinct arcs and adds two previously
absent distinct arcs, preserving the outdegree at every vertex and the oriented-graph
condition. The two changed tails can coincide. Additions may reverse a removed arc.

## Completed claim

Every such two-arc replacement strictly increases the triangle count. Consequently,
switching from single-arc descent to two-arc descent does not escape this initial
construction. This is a local statement about one graph family, not a global extremal
bound or a result about all graphs satisfying the original conjecture's hypotheses.

## Proof

First suppose each of the two single replacements is already legal in the original
graph. Every new step belongs to [d+1,2d-1], creates s-d+1 >= 2 triangles, and the
removed arc destroys at most one. Each individual triangle increment is at least one.

If the tails coincide, a directed triangle contains at most one outgoing arc of that
tail, so triangle count is linear in that adjacency row. The two increments add.

If the tails are distinct u and v, the only interaction comes from triangles using
an edited arc out of both tails. Write E for the signed row edits and A for the original
adjacency matrix. The exact interaction is

    E_uv * sum_x E_vx*A_xu + E_vu * sum_x E_ux*A_xv.

There are no cubic edit terms: a directed triangle uses one outgoing arc from each of
three distinct tails, whereas only two tails change. At most one of E_uv and E_vu is
nonzero. Two deletions would require an original digon; two additions would create a
final digon; a deletion and opposite addition would not have been individually legal.
The remaining sum is a difference of two zero-one entries, so the interaction is at
least -1. The combined increment is therefore at least 1+1-1=1.

It remains to include coordinated reversals, which an enumerator checking only original
single-move legality would incorrectly omit. Translate the original arc to 0 -> a,
1 <= a <= d. The replacement removes 0 -> a and a -> a+t, 1 <= t <= d, and adds
a -> 0 and 0 -> b. Necessarily d+1 <= b <= 2d-1: any original incoming arc at 0
could only be removed by its own tail, which is already a, and a was an out-neighbor.

The arc 0 -> b creates b-d+1 >= 2 triangles. The reversed arc a -> 0 creates a-1
triangles, via intermediate vertices 1,...,a-1. These counts do not interact: there
is no arc b -> a, and neither removed arc lies on their required two-step return paths.
At most one original triangle is destroyed. If a < d, the first removed arc belongs to
none; if a=d, any other removed step-d arc belongs to the same original triangle.
The total increment is at least 2+(a-1)-1 >= 1.

All cases are covered. Degree preservation forces the multiset of removed tails to
equal that of added tails; there cannot be two distinct reversal pairs with only two
removed arcs in an oriented graph. This completes the diagnostic proof.

## Exact finite cross-check

The enumerator anchors one changed tail at 0 using translation symmetry, includes both
coincident tails and coordinated reversals, and checks legality after both edits.
Its counts concern anchored changes, not isomorphism classes or all labeled placements.

| d | vertices | anchored changes | changes reversing a removed arc | minimum triangle increase |
| --- | --- | --- | --- | --- |
| 2 | 6 | 24 | 8 | 1 |
| 3 | 9 | 309 | 36 | 1 |
| 4 | 12 | 1,650 | 96 | 1 |
| 6 | 18 | 15,630 | 360 | 1 |

An independently expressed arc-set enumerator agrees on the complete histograms for
d=2 and d=3. The production routine also cross-checks selected graphs and every new
best graph using direct enumeration of vertex triples. Saved witnesses retain exact
degree, orientation and a two-removed/two-added difference from the original graph.

Evidence: [frozen run](../../runs/two-arc-round-002/run.json),
[results](../../runs/two-arc-round-002/results.json), and the corresponding code snapshots.
For an explicit replay with the current implementation, call `two_arc_profile(d)` from
`research_harness.diagnostics`; do not repeat it on every heartbeat without a reason.

## Research decision

The single- and two-arc descent routes are now explained. No new result about the
original conjecture follows, and no more random seeds are justified by this work alone.
Next research should identify a structurally different attack or select a more tractable
original open problem. The stalled-round count is two. Do not turn neighborhood size
three into another automatic benchmark unless it addresses a precise new mechanism.
