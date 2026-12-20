"""Optional file adapters. SEG-Y traces stay in disk order."""

import numpy as np


def read_segy(path, headers=None):
    import segyio

    with segyio.open(str(path), "r", ignore_geometry=True) as f:
        return {
            **(
                {
                    "headers": {
                        name: f.attributes(byte)[:] for name, byte in headers.items()
                    }
                }
                if headers
                else {}
            ),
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


from pathlib import Path
import json
from .datastructure import Dataset


def read_binary(path, dtype, shape, order="C"):
    """Read a headerless grid with explicit byte order and dimensions."""
    if not shape or any(i <= 0 for i in shape) or np.dtype(dtype).kind not in "iufc":
        raise ValueError("positive shape and numeric dtype required")
    import math

    if Path(path).stat().st_size != math.prod(shape) * np.dtype(dtype).itemsize:
        raise ValueError("byte count does not match shape and dtype")
    return np.memmap(path, dtype=dtype, mode="r", shape=tuple(shape), order=order)


def read_table(path, **kwargs):
    import pandas as pd

    ext = Path(path).suffix.lower()
    if ext == ".xlsx":
        return pd.read_excel(path, **kwargs)
    if ext == ".parquet":
        return pd.read_parquet(path, **kwargs)
    if ext == ".tsv":
        kwargs.setdefault("sep", "\t")
    if ext in (".xyz", ".txt"):
        kwargs.setdefault("sep", r"\s+")
        kwargs.setdefault("header", None)
    return pd.read_csv(path, **kwargs)


def read_hdf5(path, key="/"):
    import h5py

    with h5py.File(path, "r") as f:

        def load(node, seen):
            if isinstance(node, h5py.Dataset):
                return node[()]
            if node.id in seen:
                raise ValueError("cyclic HDF5 group")
            return {
                k: load(node[k], seen | {node.id})
                for k in node
                if isinstance(node.get(k, getlink=True), h5py.HardLink)
            }

        return load(f[key], set())


def read_netcdf(path):
    from netCDF4 import Dataset as NC

    def group(g):
        return {
            "dimensions": {k: list(v.dimensions) for k, v in g.variables.items()},
            "variables": {k: v[:] for k, v in g.variables.items()},
            "units": {
                k: v.units for k, v in g.variables.items() if hasattr(v, "units")
            },
            "groups": {k: group(v) for k, v in g.groups.items()},
        }

    with NC(str(path)) as f:
        return group(f)


def read_raster(path):
    import rasterio

    with rasterio.open(path) as src:
        return dict(
            bands=src.read(masked=True),
            crs=str(src.crs),
            transform=tuple(src.transform)[:6],
            nodata=src.nodata,
        )


def read_waveforms(path):
    from obspy import read

    fmt = {".su": "SU", ".sac": "SAC", ".mseed": "MSEED", ".miniseed": "MSEED"}[
        Path(path).suffix.lower()
    ]
    return [
        dict(id=t.id, start=str(t.stats.starttime), dt=t.stats.delta, samples=t.data)
        for t in read(str(path), format=fmt)
    ]


def read_npz(path):
    with np.load(path, allow_pickle=False) as z:
        return {k: z[k] for k in z.files}


def read_json(path):
    with open(path, encoding="utf8") as f:
        return json.load(f)


def read_mat(path):
    from scipy.io import loadmat

    return {k: v for k, v in loadmat(path).items() if not k.startswith("__")}


def read_zarr(path):
    import zarr

    def walk(node):
        if isinstance(node, zarr.Array):
            return node
        return {k: walk(v) for k, v in node.members()}

    return walk(zarr.open(str(path), mode="r"))


_READERS = {
    "segy sgy": read_segy,
    "las": read_las,
    "dlis": read_dlis,
    "npy": read_npy,
    "npz": read_npz,
    "dat bin raw": read_binary,
    "csv tsv xyz txt xlsx parquet": read_table,
    "mat": read_mat,
    "json geojson": read_json,
    "h5 hdf5": read_hdf5,
    "nc nc4 netcdf": read_netcdf,
    "tif tiff": read_raster,
    "su sac mseed miniseed": read_waveforms,
    "zarr": read_zarr,
}


def formats():
    return {ext: fn.__name__ for group, fn in _READERS.items() for ext in group.split()}


def read(path, *, axes=None, **kwargs):
    """Dispatch by suffix and return a diagram-ready Dataset."""
    ext = Path(path).suffix.lower().lstrip(".")
    fn = next(
        (reader for names, reader in _READERS.items() if ext in names.split()), None
    )
    if fn is None:
        raise ValueError("Unsupported extension. See tgo.io.formats()")
    data = fn(path, **kwargs)
    if axes is None:
        if fn is read_segy:
            axes = {
                "traces": ["trace", "time"],
                "offsets": ["trace"],
                "samples_ms": ["time"],
            }
        if fn is read_netcdf:

            def nc_axes(node):
                return {
                    "variables": node["dimensions"],
                    "groups": {k: nc_axes(v) for k, v in node["groups"].items()},
                }

            axes = nc_axes(data)
        if fn is read_las:
            axes = {k: ["sample"] for k in data}
        if fn is read_raster:
            axes = {"bands": ["band", "row", "column"]}
    return Dataset(data, ext.upper(), axes, {"file": Path(path).name})
