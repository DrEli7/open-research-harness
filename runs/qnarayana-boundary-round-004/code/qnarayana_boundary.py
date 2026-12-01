"""Cancellation-free boundary identities for m=2 and m=3, not the full conjecture."""

from .qnarayana import add, difference, multiply, trim


def qint(n, step=1):
    if n == 0:
        return (0,)
    result = [0] * (step * (n - 1) + 1)
    for j in range(n):
        result[step * j] = 1
    return tuple(result)


def shift(poly, degree):
    return trim((0,) * degree + tuple(poly))


def product(*factors):
    result = (1,)
    for factor in factors:
        result = multiply(result, factor)
    return result


def phi6_times_interval(length):
    """(1-q+q^2)[length], written directly with nonnegative coefficients."""
    if type(length) is not int or length < 2:
        raise ValueError("The positive interval identity requires length >= 2")
    result = [0] * (length + 2)
    result[0] = result[length + 1] = 1
    for degree in range(2, length):
        result[degree] = 1
    return tuple(result)


def boundary_factorization(m, r):
    if type(m) is not int or type(r) is not int or m not in (2, 3) or not 2 <= r <= 40 - m:
        raise ValueError("Check only m=2,3 and 2<=r with m+r<=40")
    one_plus_q2 = (1, 0, 1)
    if m == 2:
        base = product(qint(r + 2), qint(r))
        if r % 2 == 0:
            s = r // 2
            # F=[2][4][r+2][r]-[3][r+1][r-1], without subtraction.
            f = add(product((0, 1, 1, 2, 1), base),
                    product(qint(3), add(shift(qint(r), r + 1), shift(qint(r + 1), r - 1))))
            return product(one_plus_q2, qint(s + 1, 2), qint(s, 2), f)
        s = (r - 1) // 2
        u, v = qint(s + 1, 2), qint(s, 2)
        gap = add(shift(v, 1), shift((1,), r - 1))
        p = add(shift(qint(r), r + 1), product(qint(2), u, gap))
        q = add(product(add(shift(u, 1), shift((1,), r + 1)), qint(r)), product(u, gap))
        return product(one_plus_q2, base, add(p, shift(q, 2)))
    # m=3: C_3=[5](1-q+q^2), and interval factors absorb both signed pieces.
    base = product(qint(r + 3), qint(r))
    g = add(product((0, 1, 0, 1, 1), base),
            product(one_plus_q2, add(shift(qint(r), r + 2), shift(qint(r + 2), r - 1))))
    return product(phi6_times_interval(5), phi6_times_interval(r + 3), qint(r), g)


def identity_record(m, r):
    left = difference(m + r, m, 1)
    right = boundary_factorization(m, r)
    if left != right or min(right) < 0:
        raise ArithmeticError("Proposed positive identity failed exact polynomial comparison")
    return {"m": m, "r": r, "n": m + r, "k": 1, "left": list(left), "right": list(right)}


def verify_identity_evidence(result):
    if (result.get("kind") != "exact_boundary_identity_checks"
            or result.get("proves_original_conjecture") is not False
            or result.get("novelty_certified") is not False
            or not result.get("cases")):
        raise ValueError("Boundary evidence must retain its partial scope and novelty limit")
    seen = set()
    for case in result["cases"]:
        key = (case["m"], case["r"])
        if key in seen or case["n"] != sum(key) or case["k"] != 1:
            raise ValueError("Invalid or duplicated boundary parameters")
        seen.add(key)
        expected = identity_record(*key)
        if case != expected:
            raise ValueError("Saved boundary identity differs from exact arithmetic")
    if result.get("identities_checked") != len(seen):
        raise ValueError("Boundary case count is inconsistent")
    return True
