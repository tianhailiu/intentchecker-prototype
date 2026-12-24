import numpy as np


def population(x):
    return np.std(x)  # wrong here: np.std divides by n by default


def sample(x):
    return np.std(x, ddof=1)
