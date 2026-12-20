tgo.rockphysics
===============

Normal-incidence relations for positive impedance logs.

.. py:module:: tgo.rockphysics

impedance
---------

.. py:function:: impedance(vp, rho)

   Multiply velocity by density.

   **Inputs** — vp in m/s and rho in kg/m³, broadcastable.

   :returns: Acoustic impedance in rayl.

reflectivity
------------

.. py:function:: reflectivity(ai)

   Compute interface contrasts.

   **Inputs** — ai positive 1D impedance series.

   :returns: Same length reflection series beginning at zero.

invert_reflectivity
-------------------

.. py:function:: invert_reflectivity(rc, initial)

   Reconstruct impedance recursively.

   **Inputs** — rc exact coefficients with absolute value below one, initial impedance. Index zero is ignored. Do not use a band-limited trace directly.

   :returns: 1D impedance series.

