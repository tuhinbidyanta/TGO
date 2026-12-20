import numpy as np
from . import _native


def arr(x):
    return np.ascontiguousarray(x, dtype=np.float64)


def calc(op, x, y=0, *args):
    x, y = np.broadcast_arrays(x, y)
    return np.asarray(
        _native.calculate(
            op, arr(x).ravel(), arr(y).ravel(), [*args, *([0.0] * (4 - len(args)))]
        )
    ).reshape(x.shape)
