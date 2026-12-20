import numpy as np


def velocity_prior(features, models, query, ridge=1.0):
    a = np.asarray(features, float)
    y = np.asarray(models, float)
    q = np.asarray(query, float)
    if a.ndim != 2 or len(a) != len(y) or q.shape != (a.shape[1],) or ridge <= 0:
        raise ValueError("check examples and regularization")
    z = a - a.mean(0)
    weights = np.linalg.solve(z @ z.T + ridge * np.eye(len(a)), z @ (q - a.mean(0)))
    return y.mean(0) + np.tensordot(weights, y - y.mean(0), axes=1)
