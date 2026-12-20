"""Fractional petrophysical outputs. Supply calibrated end members."""

from ._array import calc


def shale_volume(gr, clean, shale):
    if shale <= clean:
        raise ValueError("shale GR must exceed clean GR")
    return calc("linear", gr, 0, clean, shale)


def density_porosity(rhob, matrix=2.65, fluid=1.0):
    if matrix <= fluid:
        raise ValueError("invalid density endpoints")
    return calc("linear", rhob, 0, matrix, fluid)


def archie(rt, phi, rw, a=1.0, m=2.0, n=2.0):
    if min(a, m, n, rw) <= 0:
        raise ValueError("positive Archie parameters required")
    return calc("archie", rt, phi, rw, a, m, n)


def permeability(phi, swi, coefficient=8581.0):
    return calc("timur", phi, swi, coefficient, 4.4, 2.0)


def nmr(amplitude, t2, cutoff=33.0):
    import numpy as np

    a, t = np.asarray(amplitude, float), np.asarray(t2, float)
    if (
        t.ndim != 1
        or a.shape[-1] != len(t)
        or np.any(t <= 0)
        or np.any(a < 0)
        or np.any(a.sum(-1) <= 0)
    ):
        raise ValueError("invalid T2 spectrum")
    return (
        a[..., t <= cutoff].sum(-1),
        a[..., t > cutoff].sum(-1),
        np.exp((a @ np.log(t)) / a.sum(-1)),
    )
