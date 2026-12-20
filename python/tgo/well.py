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
