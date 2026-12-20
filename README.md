# TGO • Geoscience in Python and Rust

[Documentation](https://tgo-geoscience.loftyorchid7.chatgpt.site) · [API reference](https://tgo-geoscience.loftyorchid7.chatgpt.site/api.html) · [Two-shot inversion](examples/invert.py) · [Numerical checks](tests/test_tgo.py)

TGO 0.3.0 is a research prototype with a Rust CPU core and optional differentiable PyTorch backend. Process CMP gathers, evaluate well logs and run small 2D acoustic inversions from Python. Rust implements the numerical kernels. Python manages file formats, array conversions, workflows and plotting.

```mermaid
flowchart TD
 A[Python API] --> B[PyO3 and NumPy]
 B --> C[Trace processing and migration]
 B --> D[Petrophysics and potential fields]
 B --> E[Acoustic solver and discrete adjoint]
 E --> F[Velocity updates]
 F --> E
```

## Install from [PyPI](https://pypi.org/project/tgeo/)

```bash
python -m pip install tgeo
```

For readers and diagrams install ``tgeo[io,formats,plot]``. Use `import tgeo` in Python.

## Build from source

With Python 3.10+, current stable Rust and a native linker, run from the cloned repository:

```bash
python -m pip install ".[io,plot,test,advanced,formats]"
python -m pytest -q
python examples/invert.py
```

The example uses synthetic data only. See [scope and limitations](https://tgo-geoscience.loftyorchid7.chatgpt.site/methods.html) before applying these routines to a survey.

## Explore file structure

[Interactive guide](https://tgo-geoscience.loftyorchid7.chatgpt.site/structures.html) · [Readers](https://tgo-geoscience.loftyorchid7.chatgpt.site/io.html)

```python
import tgeo as tg
survey = tg.io.read("survey.sgy")
survey.diagram().savefig("survey.svg", bbox_inches="tight")
print(tg.io.formats())
```

In a notebook, display the dataset to expand its fields. The existing tgo namespace and direct readers remain available.
