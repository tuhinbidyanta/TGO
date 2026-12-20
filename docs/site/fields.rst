tgo.fields
==========

Analytical reference models. Horizontal positions and positive burial depths are measured in metres.

.. py:module:: tgo.fields

gravity
-------

.. py:function:: gravity(x, mass, depth, center=0.0)

   Vertical attraction of a point mass.

   **Inputs** — x profile, mass in kg, depth and horizontal center.

   :returns: Anomaly in mGal.

magnetic
--------

.. py:function:: magnetic(x, moment, depth, center=0.0)

   Vertical field from a vertical dipole.

   **Inputs** — x profile, moment in A·m², depth and center.

   :returns: Field in nT.

wenner
------

.. py:function:: wenner(voltage, current, spacing)

   Compute apparent resistivity for equal spacing.

   **Inputs** — voltage in V, nonzero current in A, spacing in m.

   :returns: Apparent resistivity in Ω·m.

skin_depth
----------

.. py:function:: skin_depth(resistivity, frequency)

   Estimate attenuation length in a nonmagnetic half-space.

   **Inputs** — Positive resistivity in Ω·m and frequency in Hz.

   :returns: Skin depth in metres.

