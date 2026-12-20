# TGO • Geoscience in Python and Rust

[Documentation](docs/README.md) · [Two-shot inversion](examples/invert.py) · [Numerical checks](tests/test_tgo.py)

TGO 0.1.0 is a CPU research prototype. Process CMP gathers, evaluate well logs and run small 2D acoustic inversions from Python. Rust implements the numerical kernels. Python manages file formats, array conversions, workflows and plotting.

```mermaid
flowchart TD
 A[Python API] --> B[PyO3 and NumPy]
 B --> C[Trace processing and migration]
 B --> D[Petrophysics and potential fields]
 B --> E[Acoustic solver and discrete adjoint]
 E --> F[Velocity updates]
 F --> E
```

With Python 3.10+, current stable Rust and a native linker, run from the cloned repository:

```bash
python -m pip install ".[io,plot,test]"
python -m pytest -q
python examples/invert.py
```

The example uses synthetic data only. See [scope and limitations](docs/README.md#limits) before applying these routines to a survey.
