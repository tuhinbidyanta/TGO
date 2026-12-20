"""2D constant density acoustic modelling and least squares inversion."""

from dataclasses import dataclass
import numpy as np
from . import _native
from ._array import arr, calc


@dataclass(frozen=True)
class Geometry:
    dx: float
    dt: float
    sources: list
    receivers: list
    pad: int = 0


@dataclass
class Result:
    velocity: np.ndarray
    loss: list
    predicted: np.ndarray


def ricker(frequency, dt, nt, delay=None):
    return np.asarray(
        _native.ricker(
            frequency,
            dt,
            nt,
            1.5 / frequency if delay is None and frequency > 0 else delay or 0.0,
        )
    )


def _run(model, g, wavelet, observed=None):
    v = arr(model)
    if not np.isfinite(wavelet).all() or not np.isfinite(v).all():
        raise ValueError("nonfinite input")
    if observed is not None and v.size * len(wavelet) * 8 > 2**31:
        raise MemoryError(
            "wavefield history exceeds 2 GiB per shot; reduce grid or duration"
        )
    shape = (len(g.sources), len(wavelet), len(g.receivers))
    if observed is not None:
        if np.shape(observed) != shape:
            raise ValueError(f"expected observations {shape}")
        observed = arr(observed).ravel()
        if not np.isfinite(observed).all():
            raise ValueError("nonfinite observations")
    pred, loss, grad = _native.solve(
        v, g.dx, g.dt, g.sources, g.receivers, wavelet, g.pad, observed
    )
    return np.asarray(pred).reshape(shape), loss, np.asarray(grad).reshape(v.shape)


def forward(model, geometry, wavelet):
    return _run(model, geometry, wavelet)[0]


def gradient(model, geometry, wavelet, observed):
    _, loss, grad = _run(model, geometry, wavelet, observed)
    return loss, grad


class FWI:
    """Projected steepest descent with backtracking, CPU only."""

    def __init__(self, bounds=(1000.0, 5000.0), step=50.0):
        if not 0 < bounds[0] < bounds[1] or step <= 0:
            raise ValueError("invalid bounds or step")
        self.bounds = bounds
        self.step = step

    def run(self, observed, initial_model, geometry, wavelet, epochs=5):
        v = arr(initial_model).copy()
        if epochs < 0 or v.min() < self.bounds[0] or v.max() > self.bounds[1]:
            raise ValueError("check epochs and velocity bounds")
        pred, loss, grad = _run(v, geometry, wavelet, observed)
        history = [loss]
        for _ in range(epochs):
            norm = np.max(np.abs(grad))
            if not np.isfinite(norm):
                raise ValueError("nonfinite gradient")
            if norm == 0:
                break
            alpha = self.step / norm
            for _ in range(14):
                trial = calc("step", v, grad, alpha, *self.bounds)
                if trial.max() * geometry.dt / geometry.dx < 0.707:
                    new, cost, direction = _run(trial, geometry, wavelet, observed)
                    if cost < loss:
                        v, pred, loss, grad = trial, new, cost, direction
                        history.append(loss)
                        break
                alpha *= 0.5
            else:
                break
        return Result(v, history, pred)

    def multiscale(self, observed, initial_model, geometry, wavelet, cutoffs, epochs=5):
        """Progressively low-pass the source and each receiver trace."""
        from .seismic import bandpass

        stages = []
        model = initial_model
        data = np.asarray(observed).swapaxes(1, 2)
        previous = 0.0
        for high in cutoffs:
            if high <= previous:
                raise ValueError("use increasing positive cutoffs")
            source = bandpass(wavelet, geometry.dt, 0.0, high)
            target = bandpass(data, geometry.dt, 0.0, high).swapaxes(1, 2)
            result = self.run(target, model, geometry, source, epochs)
            stages.append(result)
            model = result.velocity
            previous = high
        if not stages:
            raise ValueError("supply at least one cutoff")
        return stages
