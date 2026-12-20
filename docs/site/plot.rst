tgo.plot
========

Matplotlib views. Call show or savefig after plotting.

.. py:module:: tgo.plot

section
-------

.. py:function:: section(data, dt=1.0, ax=None)

   Display a seismic line.

   **Inputs** — data (trace, time), dt seconds and optional ax.

   :returns: Axes with time increasing downward.

velocity
--------

.. py:function:: velocity(model, dx=1.0, ax=None)

   Render a velocity model.

   **Inputs** — model (z, x) in m/s, dx in metres and optional ax.

   :returns: Axes with depth increasing downward and a color bar.

well
----

.. py:function:: well(depth, **curves)

   Compare curves on linked tracks.

   **Inputs** — depth vector and named curves of equal length, for example GR and RHOB.

   :returns: Figure with one track per curve.

