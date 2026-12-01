# Round 004: positive boundary identities at m=2 and m=3

Status: written partial proof and exact identity checks. The full original conjecture
is unresolved here. Novelty is not certified, and this limited result is not released
as a new-result paper. All derivation and adversarial review took place in the current
GPT conversation, not through an independent reviewer or a formal proof assistant.

The target is Conjecture 2 of
[Rodelet-Causse and Tevlin](https://arxiv.org/html/2505.09821v1), with the original
unshifted Gaussian-binomial formula recorded in [round 003](round-003.md).
Write [a]=1+q+...+q^(a-1), [a]_2=1+q^2+...+q^(2a-2), and r=n-m.
All inequalities below refer to the coefficientwise order in Z[q].

## Exact partial claim

For m in {2,3}, every integer r>=2, n=m+r, and k=1, the difference

    D_1 = N(n,m,1;q)^2 - N(n,m,0;q)N(n,m,2;q)

has nonnegative coefficients. Row symmetry gives the same assertion at k=r-1.
No claim is made here about other interior indices or all m. Widths r=2,3 were
already covered by the known central reduction; the argument also covers every
noncentral width r>=4 in these two parameter families.

## Common algebra

Put C_m=G(2m,m)/[m+1], with G the Gaussian binomial. Cancellation in the original
formula gives

    N_0 = C_m [m+1],
    N_1 = C_m [n][r],
    N_2 = C_m [n][n-1][r][r-1] / ([2][m+2]).

Thus, with A=[n][r],

    D_1 = C_m^2 A F / ([2][m+2]),
    F = [2][m+2] A - [m+1][n-1][r-1].

Although F is coefficientwise nonnegative, this expression alone does not prove the
claim: division by a positive polynomial need not preserve coefficient signs. The
following cancellations remove that obstruction in the stated families.

## m=2, even width

Here C_2=1+q^2, n=r+2, and [2][4]=[2]^2(1+q^2). If r=2s, set
U=[s+1]_2 and V=[s]_2. Then A=[2]^2 UV and

    D_1 = (1+q^2) U V F.

The subtraction in F can be removed exactly:

    F = (q+q^2+2q^3+q^4) A
        + [3](q^(r+1)[r] + q^(r-1)[r+1]).

Indeed [2][4]-[3]=q+q^2+2q^3+q^4 and
[r+2][r]-[r+1][r-1]=q^(r+1)[r]+q^(r-1)[r+1].
Every factor and summand is in Z_nonnegative[q].

## m=2, odd width

Let r=2s+1>=3, U=[s+1]_2 and V=[s]_2. Now
[r+1]=[2]U and [r-1]=[2]V, so

    D_1 = (1+q^2) A H,
    H = (1+q^2) A - [3]UV.

Define P=A-[2]UV and Q=A-UV. Since [3]=[2]+q^2,

    H = P + q^2 Q.

Both apparent subtractions admit positive forms. With J=qV+q^(r-1),

    P = q^(r+1)[r] + [2]U J,
    Q = (qU+q^(r+1))[r] + U J.

These identities follow from [r]-V=qV+q^(r-1) and
[r+2]-[2]U=q^(r+1). This proves the odd-width case with no quotient or
coefficient subtraction remaining.

## m=3, all widths

The elementary factorization C_3=[5](1-q+q^2) follows from the Gaussian formula.
Let Phi=1-q+q^2 and A=[r+3][r]. Since [4]=[2](1+q^2), cancellation gives

    D_1 = [5] Phi^2 A J,
    J = [5]A - (1+q^2)[r+2][r-1].

The second factor can again be written without subtraction:

    J = (q+q^3+q^4)A
        + (1+q^2)(q^(r+2)[r] + q^(r-1)[r+2]).

For any L>=2 there is a positive interval identity

    R_L = Phi[L] = 1 + sum_(j=2)^(L-1) q^j + q^(L+1).

The sum is empty when L=2. Pairing the two signed factors with distinct intervals
therefore yields

    D_1 = R_5 R_(r+3) [r] J.

All factors have nonnegative integer coefficients. This proves the m=3 claim for
every r>=2, and completes the partial proof.

## Adversarial checks and scope

The proof treats even and odd r separately for m=2; dividing by [2] without that
distinction would omit the needed cancellation. At m=3, the signed Phi factor is
not positive by itself. Its absorption into intervals, valid for lengths at least
two, is essential. Here the lengths are 5 and r+3>=5, so the hypothesis is satisfied.

The exact original Gaussian quotient was compared with the positive formulas at
24 parameter pairs: m=2,3 and r=2,3,4,5,6,7,10,11,16,17,30,31. Both parity branches
and small endpoint widths are represented. Every coefficient vector matched, and
every right-hand coefficient was nonnegative. These finite identities support the
implementation and algebra; the all-width statement rests on the written identities.

The four new tests also check the interval identity, reject altered evidence and
overstated original-conjecture scope, and reject parameters outside this implementation's
declared family. The full suite has 46 passing tests at this checkpoint.

Evidence: [run](../../runs/qnarayana-boundary-round-004/run.json),
[exact coefficient vectors](../../runs/qnarayana-boundary-round-004/results.json),
[implementation](../../research_harness/qnarayana_boundary.py), and frozen sources in
the run directory. No older baseline scan was repeated.

## What remains

This is not a proof of Conjecture 2: m>=4 boundary cases and noncentral k>=2 cases
remain outside the argument. A bounded exact search found no explicit earlier match
for these two boundary identities, but novelty and significance have not received a
complete comparison. No global priority or paper-level contribution is claimed.

The useful mechanism is absorption of a signed cyclotomic factor into a positive
q-interval, together with parity-aware removal of a denominator. The next task is
to find a uniform version that applies beyond two fixed m values, or to examine the
first genuinely uncovered k=2 family. Avoid accumulating isolated parameter notes
without a route toward a meaningful original statement.
