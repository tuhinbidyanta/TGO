tgo.io
======

Optional readers load traces and curves in file order. Supply a local path as a string or Path object.

.. py:module:: tgo.io

read_segy
---------

.. py:function:: read_segy(path)

   Load a SEG-Y line without sorting.

   **Inputs** — path to SEG-Y. Check offset scalars, units and delays manually.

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

