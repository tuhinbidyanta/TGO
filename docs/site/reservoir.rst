tgo.reservoir
=============

Small dense models for interpretation and appraisal.

.. py:module:: tgo.reservoir

kriging
-------

.. py:function:: kriging(points, values, targets, scale, nugget=1e-08)

   Perform ordinary kriging with exponential covariance.

   **Inputs** — points and targets as coordinate matrices, values per point, scale in coordinate units, nonnegative diagonal nugget.

   :returns: Estimate at each target. Uses SciPy.

oil_volume
----------

.. py:function:: oil_volume(area, thickness, phi, sw, ntg=1.0, bo=1.0)

   Sum volumetric oil initially in place.

   **Inputs** — area in m², net or gross thickness in m, fractional phi, sw and ntg, formation volume factor bo. Use ntg of one for net thickness.

   :returns: Stock tank volume in m³.

joint_inversion
---------------

.. py:function:: joint_inversion(operators, observations, damping=0.01)

   Solve a damped linear system for shared parameters.

   **Inputs** — List of operators with common column count and corresponding observation vectors. Prewhiten blocks before stacking. damping multiplies the identity.

   :returns: Least-squares parameter vector from SciPy.

