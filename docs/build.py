import inspect, importlib, re, textwrap
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import tgo

root = Path(__file__).parent / "site"


def illustrations():
    env = {}
    for page in ("index", "start", "tutorials"):
        for code in re.findall(
            r"\.\. code-block:: python\n\n((?:   .*\n|\n)+)",
            (root / f"{page}.rst").read_text(),
        ):
            exec(textwrap.dedent(code), env)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.2), layout="constrained")
    for ax, key, title in zip(
        axes, ["gather", "corrected"], ["Recorded moveout", "After NMO · 2000 m/s"]
    ):
        ax.imshow(
            env[key].T,
            extent=[-10, 610, 600, 0],
            aspect="auto",
            cmap="RdBu_r",
            vmin=-1,
            vmax=1,
            interpolation="bilinear",
        )
        ax.set(title=title, xlabel="Offset (m)", ylabel="Time (ms)", ylim=(470, 235))
    fig.savefig(root / "_static/line.svg")
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.4), layout="constrained")
    r = env["result"]
    for ax, x, title in zip(
        axes, [env["truth"], r.velocity], ["True velocity", "After five updates"]
    ):
        im = ax.imshow(x, vmin=1750, vmax=2050, cmap="viridis")
        ax.set(title=title, xlabel="Horizontal cell", ylabel="Depth cell")
    fig.colorbar(im, ax=axes[:2], label="m/s", shrink=0.75)
    axes[2].plot(r.loss, "o-", color="#007d73")
    axes[2].set(title="Data fit", xlabel="Step", ylabel="L2 objective")
    fig.savefig(root / "_static/inversion.svg")


illustrations()
api = "API reference\n=============\n\nChoose a module or search for a function name. Import the imaging module explicitly with ``from tgo import imaging``.\n\n.. toctree::\n   :maxdepth: 1\n\n"
for section in (root.parent / "reference.txt").read_text().strip().split("\n\n"):
    head, *entries = section.splitlines()
    name, description = head.split("|")
    mod = importlib.import_module("tgo." + name)
    api += "   " + name + "\n"
    if name == "well":
        continue
    title = "tgo." + name
    body = (
        title
        + "\n"
        + "=" * len(title)
        + "\n\n"
        + description
        + "\n\n.. py:module:: "
        + title
        + "\n\n"
    )
    for entry in entries:
        key, summary, params, returns = entry.split("|")
        obj = mod
        for part in key.split("."):
            obj = getattr(obj, part)
        sig = inspect.signature(obj)
        sig = sig.replace(
            parameters=[p for p in sig.parameters.values() if p.name != "self"]
        )
        tag = (
            "class" if inspect.isclass(obj) else "method" if "." in key else "function"
        )
        body += f"{key}\n{'-'*len(key)}\n\n.. py:{tag}:: {key}{sig}\n\n   {summary}\n\n   **Inputs** — {params}\n\n   :returns: {returns}\n\n"
    (root / f"{name}.rst").write_text(body)
(root / "api.rst").write_text(api)

import tempfile
import numpy as np
import tgeo

with tempfile.TemporaryDirectory() as directory:
    path = Path(directory) / "shots.npz"
    np.savez(
        path,
        shots=np.zeros((2, 180, 11), dtype="f4"),
        dt=0.001,
        receiver_x=np.arange(11) * 10,
    )
    d = tgeo.io.read(
        path, axes={"shots": ["shot", "time", "receiver"], "receiver_x": ["receiver"]}
    )
(root / "shots.inc").write_text(tgeo.datastructure.html(d))
(root / "atlas.inc").write_text(tgeo.datastructure.html(tgeo.datastructure.catalog()))
d.diagram().savefig(root / "_static/shots.svg", bbox_inches="tight")


def well_examples():
    import inspect
    import numpy as np
    from tgeo import well

    page = (root / "well.rst").read_text()
    for name, fn in inspect.getmembers(well, inspect.isfunction):
        if fn.__module__ == well.__name__:
            assert f".. py:function:: {name}{inspect.signature(fn)}" in page, name
    for code in re.findall(r"\.\. code-block:: python\n\n((?:   .*\n|\n)+)", page):
        if "read_las" not in code:
            exec(textwrap.dedent(code), {})
    z = np.linspace(1000, 1030, 301)
    sand = np.exp(-(((z - 1015) / 4.7) ** 2))
    gr = 92 - 55 * sand + 4 * np.sin(3 * z) + 3 * np.cos(1.5 * z)
    phi = well.density_porosity(2.49 - 0.2 * sand + 0.018 * np.cos(2 * z))
    vsh = well.shale_volume(gr, 25, 125)
    sw = well.archie(6 + 28 * sand, phi, 0.1)
    k = well.permeability(phi, 0.25)
    fig, axes = plt.subplots(1, 5, figsize=(11, 4.6), sharey=True, layout="constrained")
    for ax, x, label, col in zip(
        axes,
        [gr, vsh, phi, sw, k],
        ["GR (API)", "Shale fraction", "Porosity", "Water saturation", "k (K = 8581)"],
        ["#075e55", "#96531a", "#1561a6", "#513da3", "#ad3731"],
    ):
        ax.axhspan(1011, 1019, color="#e8f5f3")
        ax.grid(alpha=0.25)
        ax.plot(x, z, color=col, lw=2)
        ax.set_title(label, color=col)
        ax.set_ylim(1030, 1000)
    axes[0].set_ylabel("Depth (m)")
    axes[4].set_xscale("log")
    fig.savefig(root / "_static/well-tracks.svg")
    plt.close(fig)


well_examples()
