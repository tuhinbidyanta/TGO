# tgeo

Geoscience tools for Python with a Rust numerical core. Inspect seismic gathers, work with well logs and run small acoustic inversions.

[Documentation](https://tgo-geoscience.loftyorchid7.chatgpt.site) · [API reference](https://tgo-geoscience.loftyorchid7.chatgpt.site/api.html)

Install in a clean Python 3.10+ environment. This distribution also supplies the legacy import name tgo. Avoid installing it alongside the unrelated tgo optimization package.

```bash
python -m pip install tgeo
```

```python
import tgeo as tg
print(tg.__version__)
print(tg.well.density_porosity(2.32))
```

Use `pip install "tgeo[io,plot,formats]"` for additional readers and diagrams. The advanced extra adds PyTorch and SciPy. Experimental research software. Verify results independently before applying them to field data.
