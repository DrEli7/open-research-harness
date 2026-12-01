# Round 003: super-Narayana coefficientwise row log-concavity

Status: original open-target intake and bounded exact calibration. No new theorem
or counterexample is claimed. The same GPT conversation performed the work and review;
there is no independent expert review.

## Original target

Rodelet-Causse and Tevlin's [2025 paper](https://arxiv.org/html/2505.09821v1),
Section 6.4, Conjecture 2, asks for coefficientwise q-log-concavity of a row of
super-Narayana polynomials. Their original unshifted definition is

    N(n,m,k;q) = G(2m,m;q) G(n,k;q) G(n,k+m;q) / G(n,m;q),

where G is the Gaussian binomial, 0 <= m <= n, and 0 <= k <= n-m. The target is

    D(n,m,k;q) = N(n,m,k;q)^2 - N(n,m,k-1;q) N(n,m,k+1;q)

in Z_nonnegative[q], for every interior k. This is the standard coefficientwise
nonnegative cone; it is not strict positivity at every degree. Every N has constant
coefficient one, so the displayed difference has constant coefficient zero.

Significance assessment: 4/5, an editorial judgment. This is an explicitly posed
infinite-parameter conjecture about q-super-Catalan refinements in a published paper.
It asks for a structural strengthening beyond coefficientwise row unimodality.
Exact polynomial witnesses are independently checkable; a proof would require a
uniform argument rather than an extension of a numerical range.

## Scope of the literature check

The classical t-log-convexity conjecture numbered 3 in that paper is excluded:
[Zeng, arXiv:2610.28691v2](https://arxiv.org/html/2610.28691v2), Remark 9.17,
explicitly proves it, with a stronger coefficientwise Hankel-total-positivity result.
That remark distinguishes the remaining formal-q questions from the classical limit.

[Tevlin, arXiv:2611.15811v1](https://arxiv.org/html/2611.15811v1), Corollary 2,
proves coefficientwise unimodality and symmetry of rows as the index k varies.
This does not assert the quadratic log-concavity difference above. It also must not
be confused with unimodality of each individual polynomial's coefficients in q.

The dated searches found no full resolution of Conjecture 2. Admission is based on
that bounded primary-source comparison, not on a guarantee of global novelty.
Before releasing any result, search its exact statement again and inspect close work.

## Completed elementary reduction

Put r=n-m. The row is symmetric: N_k=N_(r-k). The known coefficientwise unimodality
implies N_(k+1)-N_k has nonnegative coefficients on the increasing half of the row.

Widths r=0 and r=1 have no interior index. If r=2s with s>=1, the central difference factors as

    D_s = (N_s-N_(s-1)) (N_s+N_(s-1)).

If r=2s+1 with s>=1, the two central differences are equal and factor as

    D_s = D_(s+1) = N_s (N_s-N_(s-1)).

They are nonnegative by the known theorem. Therefore the unresolved part consists
of the noncentral indices 1 <= k <= floor(r/2)-1, together with their symmetric copies.
In particular all widths r <= 3 follow immediately from the existing theorem; do not
advertise these cases as a new contribution.

## Exact algebraic bottleneck

Let b=n-m-k and use [a]=1+q+...+q^(a-1). Cancellation of Gaussian products gives

    N_(k-1)/N_k = [k][k+m] / ([b+1][b+m+1]),
    N_(k+1)/N_k = [b][b+m] / ([k+1][k+m+1]).

Consequently D_k is N_k^2 times one minus the product of these two rational ratios.
For every real q>0 the four denominator factors are strictly larger than their
numerator counterparts, so D_k(q)>0 follows at once. This numerical positivity
does not control individual coefficient signs. Testing real q values cannot refute
or prove the formal-q coefficientwise target.

The row is a product of two Gaussian-binomial sequences times a shared rational
factor G(2m,m)/G(n,m). Its positivity at real q does not imply coefficientwise
positivity. Thus ordinary Gaussian-binomial log-concavity cannot simply be multiplied
by this factor to close the conjecture. A valid quotient-positivity argument, Schur
model, cancellation-free identity, or exact negative coefficient is still needed.

## Actual finite computation

The exact implementation uses Gaussian Pascal recurrence, integer convolution and
monic long division with a checked zero remainder. It checks each polynomial's
degree, coefficient positivity, palindromicity and classical evaluation at q=1.
An independently expressed integer product at q=2 checks each generated polynomial.
Tests also compare the recurrence and product at q=3 and q=5 on a smaller range.
Evaluation cross-checks calibrate the implementation; they are not coefficient proofs.

The saved bound 0 <= m <= n <= 20 contains:

- 231 parameter rows;
- 1,771 generated polynomials and independent integer-product checks;
- 1,330 exact adjacent log-concavity differences;
- zero negative coefficients found in those differences.

This is bounded calibration, not proof of the universal statement or a new verification
frontier. Do not repeat it or enlarge the range without a mathematical reason.

Evidence: [run](../../runs/qnarayana-round-003/run.json),
[results](../../runs/qnarayana-round-003/results.json),
[implementation](../../research_harness/qnarayana.py), and frozen code in the run directory.
Explicit replay, when justified:

```console
python -c "from research_harness.qnarayana import bounded_probe; print(bounded_probe(20))"
```

## Next bottleneck

Work on a noncentral difference, starting with the first off-center inequality rather
than the already settled center. Seek a uniform representation handling the rational
normalization. A proposed reduction must preserve all m,n,k quantifiers and the
unshifted q-polynomials. Record failure mechanisms. If the lane stalls, select another
valuable original question rather than repeatedly producing finite scans.
