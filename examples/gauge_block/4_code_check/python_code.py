"""Pure Python code that uses functions outside the built-in executor, so CrossHair checks it."""

import math


def reference_value(d, s):
    """Wrong: silently drops a laboratory with a very large uncertainty."""
    pairs = sorted(zip(map(float, s), map(float, d)))
    if pairs[-1][0] > 50 * pairs[0][0]:
        pairs.pop()  # no requirement allows this
    v = [1 / x**2 for x, _ in pairs]
    v = [min(x, 4 * min(v)) for x in v]
    return math.fsum(a * b for a, (_, b) in zip(v, pairs)) / math.fsum(v)
