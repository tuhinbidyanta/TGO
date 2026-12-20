Methods and limits
==================

Sampling and stability
----------------------

For the Rust solver keep maximum velocity times dt divided by dx below 0.707. The experimental PyTorch backend uses a stricter 0.5 limit. Refine the grid until travel times and amplitudes converge. Both solvers add the source at each update, sample after the update and fix the outer nodes at zero. The sponge reduces some boundary reflections. Inspect late arrivals before using them in a loss.

Memory
------

The Rust adjoint stores a full shot history, about 8 × nz × nx × nt bytes. It refuses histories above 2 GiB per shot. The PyTorch backend can recompute blocks during differentiation. Larger grids still require careful memory planning.

Imaging
-------

The acoustic Born operator J maps a velocity perturbation to scattered data. RTM applies its transpose. LSRTM iteratively minimizes the squared difference between predicted scattered data and measured scattered data. Remove the background response before migration. Full waveform inversion instead fits total data with a nonlinear propagator.

What has been checked
---------------------

Version 0.2.0 passed small synthetic CPU tests on Linux, including a directional gradient check for Rust, agreement between the 2D acoustic solvers, Born adjoint tests and objective reduction in 2D and 3D. This does not establish field accuracy. CUDA execution, cross-platform builds and representative DLIS files still require independent checks.

The elastic model assumes constant density and uses a vertical source and vertical receiver component. The release excludes anisotropy, attenuation, distributed MPI, dedicated CUDA kernels and dynamic reservoir flow. Avoid interpreting a discontinuity score as a confirmed fault or a volumetric estimate as recoverable reserves.
