tgo.well
========

Use fractional outputs and field-calibrated endpoints. Core log transforms use Rust. NMR statistics use NumPy.

.. py:module:: tgo.well

shale_volume
------------

.. py:function:: shale_volume(gr, clean, shale)

   Linearly scale gamma ray and clip to the unit interval.

   **Inputs** — gr values and clean and shale endpoints in matching units. shale must exceed clean.

   :returns: Shale fraction.

density_porosity
----------------

.. py:function:: density_porosity(rhob, matrix=2.65, fluid=1.0)

   Convert bulk density into porosity.

   **Inputs** — rhob, matrix and fluid in g/cm³. Matrix must be denser than fluid.

   :returns: Clipped fractional porosity.

archie
------

.. py:function:: archie(rt, phi, rw, a=1.0, m=2.0, n=2.0)

   Estimate saturation for a clean formation.

   **Inputs** — rt and rw in Ω·m, phi fractional porosity, a tortuosity factor, m cementation exponent, n saturation exponent.

   :returns: Clipped water fraction with NaN for nonpositive rt or phi.

permeability
------------

.. py:function:: permeability(phi, swi, coefficient=8581.0)

   Evaluate a Timur-type power law.

   **Inputs** — phi and positive irreducible saturation swi as fractions. Calibrate coefficient using core data.

   :returns: Estimated permeability in the calibration units.

nmr
---

.. py:function:: nmr(amplitude, t2, cutoff=33.0)

   Partition a T2 distribution and compute its log mean.

   **Inputs** — Nonnegative amplitude with bins last, positive t2 bin times and cutoff in ms. Supply porosity-scaled amplitudes for pore fractions.

   :returns: Tuple of bound volume, free volume and logarithmic mean T2 in ms.

