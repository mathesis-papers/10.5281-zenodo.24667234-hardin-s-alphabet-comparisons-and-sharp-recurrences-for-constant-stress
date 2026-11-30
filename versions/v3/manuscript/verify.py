"""Enumerate indexed arrays by transferring between consecutive rows."""

from collections import Counter
from functools import cache
from itertools import product


TABLES = {
    "A235310": (4, 3, ((70, 210, 518), (210, 518, 1106), (518, 1106, 2118))),
    "A235280": (3, 3, ((40, 100, 208), (100, 208, 380), (208, 380, 632))),
    "A235289": (2, 4, ((20, 40, 68), (40, 68, 104), (68, 104, 148))),
    "A235319": (5, 3, ((112, 392, 1120), (392, 1120, 2744), (1120, 2744, 5968))),
}

AXIS = {
    2: ((1, 2), (2, 3), (2,), (3,)),
    3: ((1,), (2, 3, 4, 6), (), (4, 6)),
    4: ((1, 3), (2, 3, 4, 5, 6, 8), (3,), (5, 8)),
    5: ((1, 3), (2, 3, 4, 5, 6, 8, 10, 12), (), (6, 10, 12)),
}


def multiply(left, right):
    result = [0] * (len(left) + len(right) - 1)
    for left_index, left_value in enumerate(left):
        for right_index, right_value in enumerate(right):
            result[left_index + right_index] += left_value * right_value
    return result


def coefficients(linear, quadratic):
    result = [1]
    for root in linear:
        result = multiply(result, [-root, 1])
    for product_value in quadratic:
        result = multiply(result, [-product_value, 0, 1])
    return result


def successors(top, maximum, target, kind):
    """Give each possible next row once, choosing its entries left to right."""
    rows = [(entry,) for entry in range(maximum + 1)]
    for left, right in zip(top, top[1:]):
        if kind == "stress":
            differences = (target, -target) if target else (0,)
            candidates = (
                (prefix, prefix[-1] + right - left + delta)
                for prefix in rows
                for delta in differences
            )
        else:
            candidates = ((prefix, target - prefix[-1] - left - right) for prefix in rows)
        rows = [prefix + (entry,) for prefix, entry in candidates if 0 <= entry <= maximum]
    return rows


def counts(maximum, target, k, height_limit, kind):
    rows = Counter(product(range(maximum + 1), repeat=k + 1))
    transitions = {row: successors(row, maximum, target, kind) for row in rows}
    totals = []
    for _ in range(height_limit):
        next_rows = Counter()
        for top, multiplicity in rows.items():
            for bottom in transitions[top]:
                next_rows[bottom] += multiplicity
        totals.append(sum(next_rows.values()))
        rows = next_rows
    return tuple(totals)


def require(actual, expected, label):
    if actual != expected:
        raise AssertionError(f"{label}: got {actual!r}, expected {expected!r}")


def restrict(lower, upper, offset, odd, deficit):
    if odd:
        return max(lower, offset - deficit), min(upper, offset)
    return max(lower, -offset), min(upper, deficit - offset)


@cache
def fiber_counts(deficit, width):
    """Group profiles by row offset and two intervals of first entries."""
    states = Counter({(0, 0, deficit, 0, deficit): 1})
    for edge in range(1, width + 1):
        next_states = Counter()
        odd = edge % 2
        for (offset, low, high, other_low, other_high), multiplicity in states.items():
            for adjacent_sum in range(deficit + 1):
                new_offset = adjacent_sum - offset
                left, right = restrict(low, high, new_offset, odd, deficit)
                comp_left, comp_right = restrict(other_low, other_high,
                                                 deficit * odd - new_offset, odd, deficit)
                if left <= right and comp_left <= comp_right:
                    next_states[new_offset, left, right, comp_left, comp_right] += multiplicity
        states = next_states
    fibers = Counter()
    for (_, low, high, other_low, other_high), multiplicity in states.items():
        fibers[high - low + 1, other_high - other_low + 1] += multiplicity
    return fibers


def low_twice(deficit, height, width):
    return 2 * sum(mult * size**((height + 2)//2) * other**((height + 1)//2)
                   for (size, other), mult in fiber_counts(deficit, width).items())


def shifted(polynomial, terms, start):
    return sum(value * terms[start + index] for index, value in enumerate(polynomial))


def diagonal_certificate():
    axis_squares = {2, 3, 4, 6}
    products = axis_squares | {left * right for left in axis_squares for right in axis_squares}
    require(sorted(products), [2, 3, 4, 6, 8, 9, 12, 16, 18, 24, 36], "root-product squares")
    require(len(coefficients((1,), products)) - 1, 23, "root-product order")
    linear, squares = (1, 2, -2), (2, 3, 6, 8)
    polynomial = coefficients(linear, squares)
    extra_degree = 23 - (len(polynomial) - 1)
    terms = [low_twice(3, index, index) for index in range(1, 24)]
    residuals = tuple(shifted(polynomial, terms, start) for start in range(extra_degree))
    require(residuals, (0,) * 12, "order-twelve residual")
    deletion_values = []
    for root in linear:
        reduced = coefficients(tuple(other for other in linear if other != root), squares)
        deletion_values.append(shifted(reduced, terms, 0))
    for square in squares:
        reduced = coefficients(linear, tuple(other for other in squares if other != square))
        deletion_values.append(shifted(reduced, terms, 0))
    require(all(deletion_values), True, "each factor is necessary at n=1")
    print(f"A235270: Q3 coefficients (ascending): {polynomial}.")
    print(f"A235270: first 23 diagonal terms: {terms}.")
    print(f"A235270: Q3 residuals at n=1,...,12: {residuals}.")
    print(f"A235270: first residual after deletion of z-1,z-2,z+2,z^2-2,z^2-3,z^2-6,z^2-8: {deletion_values}.")


def main():
    for entry, (deficit, posed_limit, prefix) in TABLES.items():
        for k in range(1, 4):
            expected = tuple(row[k - 1] for row in prefix)
            low = counts(deficit, deficit, k, 3, "sum")
            require(tuple(2 * size for size in low), expected, (entry, k, "block sums"))
            require(tuple(low_twice(deficit, n, k) for n in range(1, 4)), expected,
                    (entry, k, "profile intervals"))
            for increment in range(1, posed_limit + 2):
                maximum, stress = deficit + increment, deficit + 2 * increment
                actual = counts(maximum, stress, k, 3, "stress")
                require(actual, expected, (entry, k, increment, "stress"))
        print(f"{entry}: {9 * (posed_limit + 1)} stress counts and 9 doubled block-sum counts match the OEIS prefix.")
    for deficit, (roots, products, narrow_roots, narrow_products) in AXIS.items():
        wide = coefficients(roots, products)
        narrow = coefficients(narrow_roots, narrow_products)
        for width in (1, 2, 3):
            polynomial = narrow if width == 1 else wide
            literal = counts(deficit + 1, deficit + 2, width, 22, "stress")
            require(tuple(low_twice(deficit, n, width) for n in range(1, 23)), literal,
                    (deficit, width, "row-transfer cross-check"))
            for start in range(23 - len(polynomial)):
                require(sum(value * literal[start + index] for index, value in enumerate(polynomial)),
                        0, (deficit, width, start + 1, "forward shift"))
        print(f"Deficit {deficit}: first-column coefficients (ascending): {narrow}; common axis coefficients: {wide}.")
    for maximum in (1, 2, 3, 4):
        exact = counts(maximum, maximum, 2, 1, "stress")[0]
        uniform = 2 * counts(maximum, maximum, 2, 1, "sum")[0]
        require(exact > uniform, True, (maximum, "strict boundary at 2 by 3"))
    print("Exact row transfer: recurrence checks for widths k=1,2,3 and 1≤n≤22; four strict-boundary checks.")
    diagonal_certificate()


if __name__ == "__main__":
    main()
