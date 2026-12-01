"""Exact polynomial arithmetic for the original super-Narayana row conjecture."""

from __future__ import annotations

from functools import cache
from math import comb
from fractions import Fraction


def trim(poly):
    out = list(poly)
    while len(out) > 1 and out[-1] == 0:
        out.pop()
    return tuple(out)


def add(a, b):
    out = [0] * max(len(a), len(b))
    for i, value in enumerate(a):
        out[i] += value
    for i, value in enumerate(b):
        out[i] += value
    return trim(out)


def multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, av in enumerate(a):
        for j, bv in enumerate(b):
            out[i + j] += av * bv
    return trim(out)


def exact_divide(a, b):
    if not b or b[-1] != 1 or len(a) < len(b):
        raise ValueError("Expected a monic denominator and a polynomial quotient")
    remainder = list(a)
    quotient = [0] * (len(a) - len(b) + 1)
    for i in range(len(quotient) - 1, -1, -1):
        factor = remainder[i + len(b) - 1]
        quotient[i] = factor
        for j, value in enumerate(b):
            remainder[i + j] -= factor * value
    if any(remainder):
        raise ArithmeticError("Nonzero polynomial remainder")
    return trim(quotient)


@cache
def gaussian(n, k):
    if type(n) is not int or type(k) is not int or not 0 <= n <= 100:
        raise ValueError("Gaussian-binomial probe requires integer 0 <= n <= 100")
    if k < 0 or k > n:
        return (0,)
    if k == 0 or k == n:
        return (1,)
    return add(gaussian(n - 1, k), (0,) * (n - k) + gaussian(n - 1, k - 1))


def evaluate(poly, q):
    value = 0
    for coefficient in reversed(poly):
        value = value * q + coefficient
    return value


def gaussian_value(n, k, q):
    """Independent product expression at integer q >= 2, without polynomial DP."""
    numerator = denominator = 1
    for j in range(1, k + 1):
        numerator *= q ** (n - k + j) - 1
        denominator *= q ** j - 1
    value, remainder = divmod(numerator, denominator)
    if remainder:
        raise ArithmeticError("Gaussian product did not evaluate to an integer")
    return value


def narayana(n, m, k):
    if not all(type(x) is int for x in (n, m, k)) or not 0 <= m <= n <= 40 or not 0 <= k <= n - m:
        raise ValueError("Require original integer parameter range and bounded n <= 40")
    result = exact_divide(multiply(multiply(gaussian(2 * m, m), gaussian(n, k)), gaussian(n, k + m)),
                          gaussian(n, m))
    degree = m * m + 2 * k * (n - m - k)
    classical = Fraction(comb(2 * m, m) * comb(n, k) * comb(n, k + m), comb(n, m))
    if (len(result) - 1 != degree or result != result[::-1] or min(result) < 0
            or result[0] != 1 or sum(result) != classical):
        raise ArithmeticError("Polynomial disagrees with its structural identities")
    return result


def difference(n, m, k):
    if not 1 <= k < n - m:
        raise ValueError("A log-concavity difference requires an interior index")
    middle = narayana(n, m, k)
    product = multiply(narayana(n, m, k - 1), narayana(n, m, k + 1))
    return add(multiply(middle, middle), tuple(-c for c in product))


def bounded_probe(max_n=20):
    if type(max_n) is not int or not 2 <= max_n <= 20:
        raise ValueError("The calibration is limited to 2 <= max_n <= 20")
    rows = inequalities = polynomials = independent_checks = 0
    for n in range(max_n + 1):
        for m in range(n + 1):
            row = [narayana(n, m, k) for k in range(n - m + 1)]
            rows += 1
            polynomials += len(row)
            if row != row[::-1]:
                raise ArithmeticError("Row symmetry failed")
            # Independent q=2 product checks calibrate every generated polynomial.
            for k, polynomial in enumerate(row):
                expected = Fraction(gaussian_value(2 * m, m, 2) * gaussian_value(n, k, 2)
                                    * gaussian_value(n, k + m, 2), gaussian_value(n, m, 2))
                if evaluate(polynomial, 2) != expected:
                    raise ArithmeticError("Product evaluation and polynomial recurrence disagree")
                independent_checks += 1
            for k in range(1, n - m):
                inequalities += 1
                candidate = difference(n, m, k)
                negatives = [(i, c) for i, c in enumerate(candidate) if c < 0]
                if negatives:
                    return {"kind": "exact_counterexample_candidate", "n": n, "m": m, "k": k,
                            "negative_coefficients": negatives, "difference": list(candidate),
                            "is_proof_of_universal_statement": False}
    return {"kind": "bounded_exact_calibration", "max_n": max_n, "rows": rows,
            "polynomials_checked": polynomials, "inequalities_checked": inequalities,
            "independent_integer_product_checks": independent_checks, "counterexamples_found": 0,
            "is_proof_of_universal_statement": False, "is_new_mathematical_result": False}
