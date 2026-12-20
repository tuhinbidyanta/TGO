from ._array import calc


def gravity(x, mass, depth, center=0.0):
    if depth <= 0:
        raise ValueError("positive depth required")
    return calc("gravity", x, 0, mass, depth, center)


def magnetic(x, moment, depth, center=0.0):
    if depth <= 0:
        raise ValueError("positive depth required")
    return calc("magnetic", x, 0, moment, depth, center)


def wenner(voltage, current, spacing):
    return calc("wenner", voltage, current, spacing)


def skin_depth(resistivity, frequency):
    return calc("skin", resistivity, frequency)
