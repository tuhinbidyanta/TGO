tgo.seismic
===========

Rust kernels process float64 arrays. Time is the last axis. A CMP is one gather shaped (trace, time) with one offset in metres per trace.

.. py:module:: tgo.seismic

bandpass
--------

.. py:function:: bandpass(x, dt, low, high)

   Retain FFT bins within an inclusive frequency band.

   **Inputs** — x traces, dt seconds, low and high in Hz up to Nyquist. Pad edges to limit ringing.

   :returns: Filtered array with original shape.

agc
---

.. py:function:: agc(x, radius=10)

   Divide by local RMS. Avoid before amplitude inversion.

   **Inputs** — x traces, radius in samples on either side.

   :returns: Normalized traces.

rms
---

.. py:function:: rms(x, radius=10)

   Measure local root mean square.

   **Inputs** — x traces and nonnegative integer radius in samples.

   :returns: RMS at each input sample.

phase
-----

.. py:function:: phase(x)

   Compute wrapped analytic phase.

   **Inputs** — x real traces.

   :returns: Radians in the original shape.

envelope
--------

.. py:function:: envelope(x)

   Compute analytic signal magnitude.

   **Inputs** — x real traces.

   :returns: Nonnegative amplitude array.

deconvolve
----------

.. py:function:: deconvolve(x, wavelet, water=0.001)

   Invert a known wavelet in the frequency domain.

   **Inputs** — x traces, causal wavelet starting at index zero, water as positive fraction of peak spectral power. Pad to avoid circular wraparound.

   :returns: Regularized reflectivity estimate of the same shape.

semblance
---------

.. py:function:: semblance(x, offsets, dt, velocities)

   Scan trial RMS velocities using a seven-sample coherence window.

   **Inputs** — x CMP, offsets, dt seconds, velocities vector in m/s.

   :returns: Panel shaped (velocity, time).

nmo
---

.. py:function:: nmo(x, offsets, dt, velocity)

   Interpolate along hyperbolic moveout curves.

   **Inputs** — x CMP, offsets, dt seconds, velocity scalar or vector over time in m/s. No stretch mute.

   :returns: Corrected gather with zero fill.

stack
-----

.. py:function:: stack(x, offsets, dt, velocity)

   Apply NMO then average live samples.

   **Inputs** — Uncorrected x CMP, offsets, dt seconds, velocity in m/s.

   :returns: One stacked trace.

migrate
-------

.. py:function:: migrate(section, dt, dx, velocity, aperture)

   Sum constant-speed diffraction curves.

   **Inputs** — Zero-offset section (trace, time), dt seconds, dx metres, velocity m/s and integer aperture half-width in traces.

   :returns: Migrated section without amplitude correction.

