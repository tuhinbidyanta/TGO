import numpy as np
from ._array import calc


def first_break(x, threshold):
    """First absolute threshold crossing, or -1 if absent."""
    if threshold <= 0:
        raise ValueError("positive threshold required")
    mask = calc("pick", x, 0, threshold)
    return np.where(mask.any(axis=-1), mask.argmax(axis=-1), -1)


def horizon(section, seed, radius=4):
    x = np.asarray(section)
    if x.ndim != 2 or not 0 <= seed < x.shape[1] or radius < 0:
        raise ValueError("check section and seed")
    picks = []
    for row in x:
        lo = max(0, seed - radius)
        seed = lo + np.argmax(abs(row[lo : seed + radius + 1]))
        picks.append(seed)
    return np.asarray(picks)


def fault_score(section, radius=4):
    from scipy.ndimage import uniform_filter1d

    a = np.asarray(section, float)
    if a.ndim != 2 or radius < 0:
        raise ValueError("check trace matrix and window")

    def avg(x):
        return uniform_filter1d(x, 2 * radius + 1, axis=-1)

    l, r = a[:-1], a[1:]
    den = np.sqrt(np.maximum(avg(l * l) * avg(r * r), 0))
    return np.clip(
        1 - np.divide(avg(l * r), den, out=np.ones_like(den), where=den > 1e-14), 0, 2
    )
