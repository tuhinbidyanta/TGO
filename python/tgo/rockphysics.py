import numpy as np
from ._array import calc


def impedance(vp, rho):
    return calc("product", vp, rho)


def reflectivity(ai):
    if np.ndim(ai) != 1 or np.any(np.asarray(ai) <= 0):
        raise ValueError("expected a positive 1D impedance log")
    return calc("rc", ai)


def invert_reflectivity(rc, initial):
    if np.ndim(rc) != 1 or initial <= 0 or np.any(np.abs(rc) >= 1):
        raise ValueError("invalid reflectivity or initial impedance")
    return calc("impedance", rc, 0, initial)
