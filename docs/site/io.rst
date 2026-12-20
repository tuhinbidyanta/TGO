tgo.io
======

Optional readers load traces and curves in file order. Supply a local path as a string or Path object.

.. py:module:: tgo.io

read_segy
---------

.. py:function:: read_segy(path, headers=None)

   Load a SEG-Y line without sorting.

   **Inputs** — path to SEG-Y and optional headers mapping from field name to one-based byte position. Check offset scalars, units and delays manually.

   :returns: Dictionary with traces (trace, sample), offsets, dt in seconds and samples_ms.

read_las
--------

.. py:function:: read_las(path)

   Load a LAS well.

   **Inputs** — path to LAS with curve mnemonics.

   :returns: Dictionary of one-dimensional arrays keyed by mnemonic.

read_dlis
---------

.. py:function:: read_dlis(path)

   Read all frames using dlisio.

   **Inputs** — path to DLIS. Validate vendor-specific channels independently.

   :returns: List of structured arrays, one per frame.

read_npy
--------

.. py:function:: read_npy(path)

   Open an array without eager loading.

   **Inputs** — path to a numeric NPY file. Pickles are disabled.

   :returns: Read-only NumPy memory map.

read
----

.. py:function:: read(path, *, axes=None, **kwargs)

   Open a supported file and retain its format for inspection.

   **Inputs** — path, optional axes list or nested mapping, and keyword arguments for the selected reader.

   :returns: Dataset with data, metadata and a diagram method.

formats
-------

.. py:function:: formats()

   List supported file extensions.

   **Inputs** — No arguments.

   :returns: Dictionary mapping extensions to reader names.

read_binary
-----------

.. py:function:: read_binary(path, dtype, shape, order='C')

   Memory-map headerless numeric data.

   **Inputs** — path, explicit dtype such as >f4 for big-endian float32, shape and C or F order. Byte count must match.

   :returns: Read-only NumPy memory map.

read_table
----------

.. py:function:: read_table(path, **kwargs)

   Read CSV, TSV, XYZ, TXT, XLSX or Parquet.

   **Inputs** — path and pandas reader options. XYZ and TXT default to whitespace with no header.

   :returns: DataFrame by default.

read_npz
--------

.. py:function:: read_npz(path)

   Read a numeric NumPy archive.

   **Inputs** — path to an NPZ file without pickled objects.

   :returns: Dictionary of named arrays.

read_json
---------

.. py:function:: read_json(path)

   Decode JSON or GeoJSON without coordinate conversion.

   **Inputs** — path to UTF-8 JSON.

   :returns: Nested Python data.

read_mat
--------

.. py:function:: read_mat(path)

   Read pre-v7.3 MATLAB data.

   **Inputs** — path. For HDF5-based files inspect with read_hdf5 instead.

   :returns: Dictionary of MATLAB variables.

read_hdf5
---------

.. py:function:: read_hdf5(path, key='/')

   Read HDF5 datasets and nested groups eagerly.

   **Inputs** — path and optional group or dataset key. Only hard links are followed during group traversal.

   :returns: Array, scalar or nested mapping.

read_netcdf
-----------

.. py:function:: read_netcdf(path)

   Read NetCDF variables recursively.

   **Inputs** — path. Loads all groups into memory.

   :returns: Mapping of variables, dimensions, units and groups.

read_zarr
---------

.. py:function:: read_zarr(path)

   Open a local Zarr store in read-only mode.

   **Inputs** — path to a Zarr directory.

   :returns: Lazy array or nested mapping of arrays.

read_raster
-----------

.. py:function:: read_raster(path)

   Read GeoTIFF pixels and spatial metadata.

   **Inputs** — path to a local raster.

   :returns: Masked bands, CRS, affine transform and no-data value.

read_waveforms
--------------

.. py:function:: read_waveforms(path)

   Read SU, SAC or miniSEED using ObsPy.

   **Inputs** — path with matching extension. Check the interpretation of timing metadata for SU.

   :returns: List of trace dictionaries with samples, dt in seconds, start and ID.

