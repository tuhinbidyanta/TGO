"""Optional file adapters. SEG-Y traces stay in disk order."""

import numpy as np


def read_segy(path):
    import segyio

    with segyio.open(str(path), "r", ignore_geometry=True) as f:
        return {
            "traces": f.trace.raw[:],
            "offsets": f.attributes(segyio.TraceField.offset)[:],
            "dt": segyio.tools.dt(f) / 1e6,
            "samples_ms": f.samples.copy(),
        }


def read_las(path):
    import lasio

    las = lasio.read(str(path))
    return {k: np.asarray(las[k]) for k in las.keys()}


def read_dlis(path):
    from dlisio import dlis

    with dlis.load(str(path)) as files:
        return [frame.curves() for file in files for frame in file.frames]


def read_npy(path):
    return np.load(path, allow_pickle=False, mmap_mode="r")
