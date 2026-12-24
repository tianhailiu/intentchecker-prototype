"""Code that implements the confirmed specification with NumPy's np.average."""

import numpy as np


def reference_value(d, s):
    v = 1 / s**2
    return np.average(d, weights=np.minimum(v, 4 * np.min(v)))
