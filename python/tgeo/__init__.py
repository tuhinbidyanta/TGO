"""Alternate import spelling for TGO."""

import sys
from tgo import *
from tgo import __version__

for name in (
    "io",
    "datastructure",
    "datadtructure",
    "fwi",
    "seismic",
    "interpretation",
    "fields",
    "ml",
    "reservoir",
    "plot",
    "rockphysics",
    "well",
):
    sys.modules[__name__ + "." + name] = globals()[name]
