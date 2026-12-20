import numpy as np


def kriging(points, values, targets, scale, nugget=1e-8):
    from scipy.spatial.distance import cdist

    if scale <= 0 or nugget < 0:
        raise ValueError("check covariance parameters")
    n = len(points)
    system = np.ones((n + 1, n + 1))
    system[:n, :n] = np.exp(-cdist(points, points) / scale) + nugget * np.eye(n)
    system[-1, -1] = 0
    rhs = np.vstack([np.exp(-cdist(points, targets) / scale), np.ones(len(targets))])
    return np.asarray(values) @ np.linalg.solve(system, rhs)[:-1]


def oil_volume(area, thickness, phi, sw, ntg=1.0, bo=1.0):
    fields = np.broadcast_arrays(area, thickness, phi, sw, ntg, bo)
    a, h, p, s, n, b = fields
    if (
        any(not np.isfinite(x).all() or np.any(x < 0) for x in fields)
        or np.any(b == 0)
        or any(np.any(x > 1) for x in [p, s, n])
    ):
        raise ValueError("invalid volumes or fractions")
    return float(np.sum(a * h * p * (1 - s) * n / b))


def joint_inversion(operators, observations, damping=0.01):
    from scipy.linalg import lstsq

    if not len(operators) or len(operators) != len(observations) or damping < 0:
        raise ValueError("check data blocks and damping")
    n = np.shape(operators[0])[1]
    return lstsq(
        np.vstack([*operators, damping * np.eye(n)]),
        np.concatenate([*observations, np.zeros(n)]),
    )[0]
