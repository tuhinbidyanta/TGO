tgo.imaging
===========

Experimental PyTorch backend for 2D and 3D. Supply floating tensors on the desired device. Use tgo.Geometry with the same number of spatial axes. Data order is (shot, time, receiver).

.. py:module:: tgo.imaging

simulate
--------

.. py:function:: simulate(vp, geometry, wavelet, vs=None, block=0)

   Simulate pressure or vertical displacement at unit density.

   **Inputs** — vp in m/s, geometry, wavelet, optional vs in m/s with Vp² greater than twice Vs². Positive block enables checkpointing every block samples.

   :returns: Differentiable shot tensor.

invert
------

.. py:function:: invert(initial, observed, geometry, wavelet, vs=None, epochs=5, loss='l2', block=0)

   Fit acoustic or elastic models with L-BFGS.

   **Inputs** — initial Vp grid, observed tensor, geometry, wavelet, optional starting vs, outer epochs, loss chosen from l2, l1 or ncc, block for checkpointing.

   :returns: Tuple of fitted Vp, Vs or None, and loss history.

born
----

.. py:function:: born(background, perturbation, geometry, wavelet)

   Apply the acoustic velocity Jacobian.

   **Inputs** — background and perturbation velocity grids in m/s, geometry and wavelet.

   :returns: Linearized scattered data.

rtm
---

.. py:function:: rtm(background, data, geometry, wavelet, block=0)

   Backpropagate data with the transposed velocity Jacobian.

   **Inputs** — background velocity, scattered data, geometry, wavelet, optional checkpoint block size.

   :returns: Adjoint image with grid shape.

lsrtm
-----

.. py:function:: lsrtm(background, data, geometry, wavelet, epochs=4)

   Solve the acoustic Born least-squares problem by conjugate gradients.

   **Inputs** — background velocity, scattered data, geometry, wavelet and maximum epochs.

   :returns: Estimated velocity perturbation in m/s.

