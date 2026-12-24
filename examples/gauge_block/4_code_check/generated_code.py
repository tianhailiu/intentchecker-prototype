"""Code and test as an AI assistant could generate them from the first task description."""

import numpy as np


def reference_value(d, s):
    w = 1 / s
    return np.sum(w * d) / np.sum(w)


def test_reference_value():
    # With equal uncertainties, every weighting method gives 20 nm.
    assert np.isclose(reference_value(np.array([10.0, 30.0]), np.array([5.0, 5.0])), 20.0)
