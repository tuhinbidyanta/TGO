tgo.fwi
=======

Rust CPU modelling uses arrays shaped (z, x). Data use (shot, time, receiver). Geometry, ricker and forward are also exported directly under tgo.

.. py:module:: tgo.fwi

Geometry
--------

.. py:class:: Geometry(dx: float, dt: float, sources: list, receivers: list, pad: int = 0) -> None

   Describe a regular grid and fixed receiver spread.

   **Inputs** — dx in m, dt in s, lists of interior source and receiver index tuples and pad in cells. Use (z, y, x) only for 3D imaging.

   :returns: Acquisition descriptor.

ricker
------

.. py:function:: ricker(frequency, dt, nt, delay=None)

   Sample a Ricker wavelet.

   **Inputs** — frequency in Hz, dt seconds, nt samples, optional delay in seconds defaulting to 1.5 periods.

   :returns: One-dimensional source series.

forward
-------

.. py:function:: forward(model, geometry, wavelet)

   Propagate one acoustic shot per source.

   **Inputs** — model velocity in m/s, geometry and shared wavelet.

   :returns: Predicted shot cube.

gradient
--------

.. py:function:: gradient(model, geometry, wavelet, observed)

   Differentiate half the sum of squared residuals.

   **Inputs** — model in m/s, geometry, wavelet and observed shot cube.

   :returns: Scalar loss and velocity gradient with model shape.

FWI
---

.. py:class:: FWI(bounds=(1000.0, 5000.0), step=50.0)

   Configure projected steepest descent.

   **Inputs** — bounds as minimum and maximum velocities in m/s, step as maximum trial change in m/s.

   :returns: Configured solver.

FWI.run
-------

.. py:method:: FWI.run(observed, initial_model, geometry, wavelet, epochs=5)

   Fit the observed data with backtracking.

   **Inputs** — observed shot cube, initial_model in m/s, geometry, wavelet and maximum epochs.

   :returns: Result with accepted loss history.

FWI.multiscale
--------------

.. py:method:: FWI.multiscale(observed, initial_model, geometry, wavelet, cutoffs, epochs=5)

   Low-pass both observations and wavelet at each stage.

   **Inputs** — As for run with strictly increasing cutoffs in Hz. epochs applies per stage.

   :returns: List of Result objects. Compare loss within a stage.

Result
------

.. py:class:: Result(velocity: numpy.ndarray, loss: list, predicted: numpy.ndarray) -> None

   Store a completed inversion.

   **Inputs** — velocity grid, loss list including initial objective, predicted shot data.

   :returns: Dataclass with those three attributes.

