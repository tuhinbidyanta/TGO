# TGO 0.1.0 | User guide

[Home](../README.md) · [Seismic](#seismic) · [Wells](#wells) · [FWI](#fwi) · [Fields](#fields) · [Limits](#limits)

## Install

Use an account with access to this private repository. Install Python 3.10 or later, stable Rust with Cargo and your platform's C linker. Windows users can use Visual Studio Build Tools with C++ support.

```bash
git clone https://github.com/tuhinbidyanta/TGO.git
cd TGO
python -m venv .venv
source .venv/bin/activate
python -m pip install ".[io,plot,test]"
python -m pytest -q
python examples/invert.py
```

In Windows PowerShell activate with `.venv\Scripts\Activate.ps1`. For only the core, install with `python -m pip install .`. To develop locally run `python -m pip install maturin` and `maturin develop --release` in the active environment. Rebuild after Rust changes.

## Seismic

Trace functions operate along the final axis. Sampling intervals are seconds, offsets metres, velocity m/s and frequency Hz. Numerical arrays are converted to contiguous float64 when necessary. Process large volumes in blocks of whole traces.

```python
import numpy as np
import tgo as tg
import matplotlib.pyplot as plt

# Single CMP with a hyperbolic event
dt = 0.001
offsets = np.arange(0, 601, 20)
time = np.arange(800) * dt
arrival = np.hypot(0.3, offsets / 2000)
q = (np.pi * 30 * (time[None, :] - arrival[:, None])) ** 2
cmp = (1 - 2*q) * np.exp(-q)
filtered = tg.seismic.bandpass(cmp, dt, 5, 85)
velocities = np.arange(1500, 2601, 25)
scan = tg.seismic.semblance(filtered, offsets, dt, velocities)
speed = velocities[scan[:, 300].argmax()]
corrected = tg.seismic.nmo(filtered, offsets, dt, speed)
trace = tg.seismic.stack(filtered, offsets, dt, speed)
tg.plot.section(corrected, dt)
plt.show()
```

| Call | Result and assumptions |
|---|---|
| `io.read_segy(path)` | Dictionary with traces in file order, raw offsets, samples_ms and dt. Check header units, delay, offset scaling and CMP membership before processing. |
| `io.read_npy(path)` | Read-only memory map. No geometry inferred. |
| `seismic.bandpass(x, dt, low, high)` | Rectangular FFT mask with inclusive bounds. Taper or pad input to reduce ringing and wraparound. |
| `seismic.envelope(x)`, `phase(x)` | Analytic amplitude and wrapped phase in radians. |
| `seismic.rms(x, radius)`, `agc(x, radius)` | Moving RMS and RMS-normalized traces. Radius in samples. Avoid AGC for amplitude-sensitive inversion. |
| `seismic.semblance(cmp, offsets, dt, velocities)` | Velocity by time panel with a seven-sample window. |
| `seismic.nmo`, `seismic.stack` | Linear interpolation with scalar or per-time RMS velocity. Stack applies NMO internally and averages live samples. No stretch mute. |
| `seismic.migrate(section, dt, dx, velocity, aperture)` | Zero-offset constant-speed diffraction sum. Aperture is a half-width in traces. No amplitude correction. |
| `interpretation.first_break(x, threshold)` | Index of first absolute threshold crossing or −1. |

## Wells

```python
import tgo as tg
logs = tg.io.read_las("well.las")
vsh = tg.well.shale_volume(logs["GR"], clean=25, shale=125)
phi = tg.well.density_porosity(logs["RHOB"], matrix=2.65, fluid=1.0)
sw = tg.well.archie(logs["RT"], phi, rw=0.1)
fig = tg.plot.well(logs["DEPT"], Vsh=vsh, Phi=phi, Sw=sw)
fig.savefig("tracks.png")
```

Map mnemonics to your file. Calibrate GR endpoints and density values in g/cm³. Linear shale fraction, density porosity and Archie saturation are clipped to [0, 1]. Archie assumes clean rock and uses resistivities in Ω·m at formation temperature. Defaults are a=1, m=n=2. Nonpositive porosity or formation resistivity gives NaN.

- `well.permeability(phi, swi, coefficient=8581)` evaluates coefficient × φ^4.4 / Swi² with fractional porosity and positive irreducible water saturation. Calibrate against core data before interpreting mD.
- `io.read_dlis(path)` returns structured arrays by frame. Check channels and units independently.
- `rockphysics.impedance(vp, rho)` multiplies velocity and density. Use SI units for rayl. `reflectivity(ai)` returns a normal-incidence series with a leading zero. `invert_reflectivity(rc, initial)` reconstructs impedance recursively from the first impedance and exact coefficients. A band-limited seismic trace is unsuitable as direct input.

## FWI

Run [the complete example](../examples/invert.py) first. It generates two shots over a velocity anomaly, then estimates velocity from a homogeneous start.

```python
import numpy as np
import tgo as tg
g = tg.Geometry(10., .001, [(4, 8)], [(4, x) for x in range(4, 21)], pad=3)
w = tg.ricker(30, g.dt, 150)
start = np.full((24, 25), 1800.)
observed = tg.forward(start + 80, g, w)
loss, gradient = tg.fwi.gradient(start, g, w, observed)
solver = tg.fwi.FWI(bounds=(1400., 3000.), step=40.)
stages = solver.multiscale(observed, start, g, w, [20., 45.], epochs=3)
result = stages[-1]
print(result.loss, result.predicted.shape)
tg.plot.velocity(result.velocity, g.dx)
```

- Model shape is (depth, distance) on a square grid. Geometry accepts dx in metres, dt in seconds, lists of interior (z, x) integer grid indices and sponge width in cells. Receivers are shared across shots. Boundary nodes are fixed at zero.
- Output shape is (shot, time, receiver). For trace filtering swap the last two axes first. The same Ricker sequence is injected additively for each shot. Default delay is 1.5/frequency seconds. The first sample records the first updated field.
- Keep vmax × dt / dx below 0.707. Check spatial dispersion and boundary reflections independently. The optional damping sponge is approximate.
- `FWI.run(observed, initial_model, geometry, wavelet, epochs=5)` uses the discrete adjoint of the second-order constant-density acoustic update. The loss is half the sum of squared residuals. The maximum proposed velocity increment is step in m/s before projection onto bounds. The solver halves rejected steps and stops after 14 unsuccessful trials or a zero gradient.
- Multiscale stages low-pass both source and observations using increasing cutoffs. Pad records to limit FFT edge effects. Compare loss within each stage because the target changes.
- Each result contains velocity, predicted data and loss including the initial value. The two-shot example reduced loss from 16.4655 to 7.4321 in five updates in a local Linux run. This checks optimization behavior only.

## Fields

Use SI inputs with positive depths, spacing, frequency and resistivity.

| Function in tg.fields | Output |
|---|---|
| gravity(x, mass, depth, center=0) | Vertical point-mass anomaly in mGal |
| magnetic(x, moment, depth, center=0) | Vertical field of a vertical dipole in nT for moment in A·m² |
| wenner(voltage, current, spacing) | Apparent resistivity in Ω·m for nonzero current |
| skin_depth(resistivity, frequency) | Nonmagnetic homogeneous half-space skin depth in metres |

## Limits

CPU only. The solver stores one shot's full time history during inversion, about 8 × nz × nx × nt bytes plus working arrays. The wrapper rejects histories above 2 GiB. Smaller runs can still exceed available RAM. No survey geometry reconstruction, source estimation or field calibration is automatic.

Future work includes checkpointing, CUDA, MPI, elastic and 3D propagation, RTM, L-BFGS, additional misfits, deconvolution, advanced log and NMR interpretation, horizon and fault tracking, ML, geostatistics, reservoir simulation and joint inversion. These are outside the current release.

## Developer map

Rust kernels live in [lib.rs](../src/lib.rs), [earth.rs](../src/earth.rs) and [wave.rs](../src/wave.rs). The [Python package](../python/tgo) handles conversions, optional I/O, stage control, line search and plots. The current release uses a single Rust crate. [Tests](../tests/test_tgo.py) cover numerical identities, synthetic gathers, file round trips, plots, gradient consistency and optimization. DLIS requires separate validation on representative files.
