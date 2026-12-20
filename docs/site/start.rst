Get started
===========

The documentation is public. The TGO distribution is private. Use a wheel supplied by the maintainer or an authorized checkout. Avoid installing an unrelated distribution by name.

Install from a checkout
-----------------------

Use Python 3.10 or newer, stable Rust with Cargo and a native linker. Start in the project root.

.. code-block:: bash

   python -m venv .venv
   source .venv/bin/activate
   python -m pip install ".[io,plot,test,advanced,formats]"
   python -m pytest -q
   python examples/invert.py

On Windows activate with ``.venv\\Scripts\\Activate.ps1`` in PowerShell. For an existing wheel use ``python -m pip install path/to/package.whl`` with the actual wheel path. Compatible wheels need no Rust compiler.

Choose dependencies
-------------------

* **Core** — install with ``python -m pip install .`` for NumPy and the compiled extension.
* **io** — SEG-Y, LAS and DLIS readers use segyio, lasio and dlisio.
* **formats** — extended readers for tables, waveforms, geospatial grids and scientific archives.
* **plot** — Matplotlib for gathers, velocity sections and logs.
* **advanced** — SciPy for spatial statistics, joint inversion and fault scores. PyTorch for differentiable imaging.
* **test** — pytest and reader and plotting dependencies. Install advanced too for all numerical tests.

Check the installation
----------------------

.. code-block:: python

   import tgo as tg
   print(tg.__version__)
   assert tg.ricker(25, 0.001, 100).shape == (100,)

For import problems check the active interpreter with ``python -m pip show tgo``. Rebuild after Rust changes. Verify ``torch.cuda.is_available()`` before constructing a CUDA tensor.
