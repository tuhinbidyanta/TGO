"""Trace operations on the last axis. CMP gathers use (offset,time)."""

import numpy as np
from ._array import arr
from . import _native


def _trace(x, op, dt=1.0, a=0.0, b=0.0):
    x = arr(x)
    if x.shape[-1] < 2:
        raise ValueError("need two or more samples")
    return _native.traces(x.reshape(-1, x.shape[-1]), op, dt, a, b).reshape(x.shape)


def bandpass(x, dt, low, high):
    return _trace(x, "bandpass", dt, low, high)


def envelope(x):
    return _trace(x, "envelope")


def phase(x):
    return _trace(x, "phase")


def agc(x, radius=10):
    return _trace(x, "agc", a=radius)


def rms(x, radius=10):
    if radius < 0 or radius > np.shape(x)[-1]:
        raise ValueError("invalid radius")
    return _trace(x, "rms", a=radius)


def _cmp(x, offsets, dt, v, op):
    x = arr(x)
    if x.ndim != 2 or not np.isfinite(offsets).all():
        raise ValueError("invalid gather or offsets")
    return np.asarray(_native.gather(x, offsets, dt, arr(v).ravel(), op))


def semblance(x, offsets, dt, velocities):
    return _cmp(x, offsets, dt, velocities, "scan").reshape(-1, np.shape(x)[1])


def nmo(x, offsets, dt, velocity):
    return _cmp(x, offsets, dt, velocity, "nmo").reshape(np.shape(x))


def stack(x, offsets, dt, velocity):
    return _cmp(x, offsets, dt, velocity, "stack")


def migrate(section, dt, dx, velocity, aperture):
    x = arr(section)
    return np.asarray(_native.migrate(x, dt, dx, velocity, aperture)).reshape(x.shape)


def deconvolve(x, wavelet, water=0.001):
    x = arr(x)
    if not x.size:
        raise ValueError("empty input")
    return np.asarray(
        _native.deconvolve(x.reshape(-1, x.shape[-1]), wavelet, water)
    ).reshape(x.shape)
