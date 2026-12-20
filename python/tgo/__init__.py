from . import ml, reservoir

"""TGO CPU geoscience toolkit."""

from . import seismic, well, rockphysics, fields, io, plot, fwi, interpretation
from .fwi import Geometry, forward, ricker

__version__ = "0.3.0"

import sys
from . import datastructure

datadtructure = datastructure
sys.modules[__name__ + ".datadtructure"] = datastructure
