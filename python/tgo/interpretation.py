import numpy as np
from ._array import calc


def first_break(x, threshold):
    """First absolute threshold crossing, or -1 if absent."""
    if threshold <= 0:
        raise ValueError("positive threshold required")
    mask = calc("pick", x, 0, threshold)
    return np.where(mask.any(axis=-1), mask.argmax(axis=-1), -1)
