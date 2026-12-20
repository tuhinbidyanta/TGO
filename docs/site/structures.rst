Data structures
===============

Start with ``tgeo.io.read``. In a notebook, display the returned object to explore its fields. The distribution is called TGO. Both ``import tgeo`` and ``import tgo`` work.

Explore a shot gather
---------------------

Expand or collapse the nodes below. This example uses a synthetic array with two shots, 180 time samples and eleven receivers. Each float32 sample occupies four bytes.

.. raw:: html
   :file: shots.inc

.. code-block:: python

   import numpy as np
   import tgeo
   from tempfile import TemporaryDirectory
   from pathlib import Path

   with TemporaryDirectory() as folder:
       path = Path(folder) / "shots.npz"
       np.savez(path, shots=np.zeros((2, 180, 11), dtype="f4"),
                dt=0.001, receiver_x=np.arange(11)*10)
       d = tgeo.io.read(path, axes={"shots": ["shot", "time", "receiver"],
                                     "receiver_x": ["receiver"]})
   print(d["shots"].shape)
   d.diagram()

.. image:: _static/shots.svg
   :alt: Shot archive showing dimensions, data types, memory and receiver positions

Use ``d.diagram().savefig("shots.png", bbox_inches="tight")`` to export a diagram. Use ``d.data`` to retrieve the underlying object. For direct readers such as ``read_las`` use ``tgeo.datastructure.diagram(logs)`` on the returned mapping.

Inspect your survey
-------------------

.. code-block:: python

   import tgeo as tg

   line = tg.io.read("line.sgy", headers={"inline": 189, "crossline": 193})
   print(line["traces"].shape)
   line.diagram(limit=12, depth=5)

Header positions are examples. Check the survey header specification. A SEG-Y trace matrix is in disk order. Reading two line numbers does not sort the traces into a cube.

For a headerless binary volume, verify dimensions, endianness and storage order before opening.

.. code-block:: python

   cube = tg.io.read("velocity.dat", dtype="<f4", shape=(287, 735, 1252),
                     axes=["inline", "crossline", "time"])
   cube.diagram()

Format guide
------------

.. list-table::
   :header-rows: 1
   :widths: 28 39 33

   * - Domain
     - Extensions
     - Returned content
   * - Reflection seismics
     - segy, sgy
     - Trace matrix, offsets, timing and selected headers
   * - Seismology and SU
     - su, sac, mseed, miniseed
     - List of traces with timing
   * - Well logs
     - las, dlis
     - Curves or channel frames
   * - Models and wavefields
     - npy, npz, dat, bin, raw, mat
     - Arrays or named variables
   * - Multidimensional stores
     - h5, hdf5, nc, nc4, netcdf, zarr
     - Groups and variables
   * - Survey tables
     - csv, tsv, txt, xyz, xlsx, parquet
     - DataFrame
   * - Geospatial and geometry
     - tif, tiff, geojson, json
     - Raster bands or nested records

Use ``tg.io.formats()`` to see the dispatch table. NPY and raw binary files are memory mapped. Zarr arrays are lazy. Other readers can load the full file. For large HDF5 files pass a single dataset key. Reported byte counts describe logical array size, not total process memory.

Geoscience layout atlas
-----------------------

These are illustrative conventions. Unlabelled arrays retain numbered dimensions until you supply names.

.. raw:: html
   :file: atlas.inc

See :doc:`io` and :doc:`datastructure` for the complete signatures.
