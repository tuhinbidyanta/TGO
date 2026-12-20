TGO for geoscience
==================

Process a seismic gather, estimate rock properties from well logs or invert a wavefield. TGO combines a Rust numerical core with a Python interface and an optional PyTorch imaging backend.

.. image:: _static/line.svg
   :alt: Synthetic gather before and after moveout correction

.. grid:: 1 1 3 3
   :gutter: 3

   .. grid-item-card:: Get started
      :link: start
      :link-type: doc

      Install TGO and check your first result.

   .. grid-item-card:: Tutorials
      :link: tutorials
      :link-type: doc

      Work through a survey and invert two shots.

   .. grid-item-card:: API reference
      :link: api
      :link-type: doc

      Explore signatures, units and return values.

See :doc:`well` for petrophysical equations, worked examples and a multi-track log plot.

First calculation
-----------------

.. code-block:: python

   import tgo as tg
   phi = tg.well.density_porosity(2.32)
   sw = tg.well.archie(rt=10., phi=phi, rw=0.1)
   print(f"Porosity {phi:.0%} · Water saturation {sw:.0%}")
   # Porosity 20% · Water saturation 50%

.. toctree::
   :hidden:

   start
   structures
   tutorials
   api
   methods
