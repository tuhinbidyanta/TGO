"""Inspect containers and array metadata without scanning numeric samples."""

from collections.abc import Mapping
from html import escape
import numpy as np


class Dataset:
    """Loaded data, source format and optional named dimensions."""

    def __init__(self, data, kind="data", axes=None, metadata=None):
        self.data, self.kind, self.axes, self.metadata = (
            data,
            kind,
            axes,
            metadata or {},
        )

    def __getitem__(self, key):
        return self.data[key]

    def diagram(self, **kwargs):
        return diagram(self, **kwargs)

    def _repr_html_(self):
        return html(self)

    def __repr__(self):
        return f"Dataset({self.kind!r}, {type(self.data).__name__})"


def _children(x):
    if isinstance(x, Dataset):
        yield "data", x.data
        if x.metadata:
            yield "metadata", x.metadata
    elif isinstance(x, Mapping):
        yield from x.items()
    elif isinstance(x, np.ndarray) and x.dtype.names:
        for k in x.dtype.names:
            yield k, x[k]
    elif isinstance(x, (list, tuple)):
        for i, item in enumerate(x):
            yield str(i), item
    elif hasattr(x, "columns"):
        for k in x.columns:
            yield k, x[k]


def _label(x, axes=None):
    if isinstance(x, Dataset):
        return x.kind
    if isinstance(x, Mapping):
        return f"{len(x)} fields"
    if isinstance(x, (list, tuple)):
        return f"{len(x)} items"
    if hasattr(x, "columns"):
        return f"{len(x)} rows × {len(x.columns)} columns"
    if isinstance(x, np.generic):
        return f"{x} ({x.dtype})"
    if hasattr(x, "shape") and hasattr(x, "dtype"):
        names = axes if axes is not None else [f"axis {i}" for i in range(len(x.shape))]
        if len(names) != len(x.shape):
            raise ValueError("one axis name required per dimension")
        shape = " × ".join(f"{k}={n}" for k, n in zip(names, x.shape))
        return f"{shape or 'scalar'} · {x.dtype.name} · {getattr(x,'nbytes',0):,} B"
    return str(x)[:120]


def describe(data, axes=None, limit=30, depth=8):
    """Return nested name, detail and children dictionaries."""
    if limit < 1 or depth < 0:
        raise ValueError("limit must be positive and depth nonnegative")

    def visit(name, x, a, d):
        children = []
        node = dict(name=str(name), detail=_label(x, a), children=children)
        for i, (k, v) in enumerate(_children(x)):
            if i >= limit or d >= depth:
                children.append(
                    dict(name="…", detail="Increase limit or depth", children=[])
                )
                break
            if isinstance(x, Dataset):
                labels = (x.axes if a is None else a) if k == "data" else None
            else:
                labels = a.get(k) if isinstance(a, Mapping) else None
            children.append(visit(k, v, labels, d + 1))
        if (
            not children
            and d < depth
            and len(getattr(x, "shape", ())) > 1
            and hasattr(x, "dtype")
        ):
            for i, n in enumerate(x.shape):
                title = str(a[i]) if a is not None else "dimension"
                children.append(
                    dict(
                        name=f"Axis {i}", detail=f"{title} · {n:,} samples", children=[]
                    )
                )
        return node

    return visit("TGO" if isinstance(data, Dataset) else "data", data, axes, 0)


def html(data, **kwargs):
    def render(node):
        label = "<b>" + escape(node["name"]) + "</b> &nbsp; " + escape(node["detail"])
        if not node["children"]:
            return "<div style='padding:5px'>" + label + "</div>"
        return (
            "<details open><summary style='cursor:pointer;padding:6px'>"
            + label
            + "</summary><div style='border-left:2px solid #159888;margin-left:10px;padding-left:16px'>"
            + "".join(map(render, node["children"]))
            + "</div></details>"
        )

    return (
        "<div style='font:14px/1.5 monospace;overflow:auto'>"
        + render(describe(data, **kwargs))
        + "</div>"
    )


def diagram(data, axes=None, limit=20, depth=5):
    import matplotlib.pyplot as plt
    from textwrap import wrap

    rows = []

    def walk(node, level, parent):
        pos = len(rows)
        label = node["name"] + "   |   " + node["detail"]
        rows.append((level, parent, "\n".join(wrap(label, 85))))
        for c in node["children"]:
            walk(c, level + 1, pos)

    walk(describe(data, axes, limit, depth), 0, None)
    if len(rows) > 400:
        raise ValueError("Select a subtree or reduce limit/depth for plotting")
    heights = [1 + 0.47 * label.count("\n") for _, _, label in rows]
    h = sum(heights)
    fig, ax = plt.subplots(
        figsize=(12 + max(r[0] for r in rows) * 0.38, h * 0.52 + 0.3)
    )
    ax.set(xlim=(-0.2, 12 + max(r[0] for r in rows) * 0.38), ylim=(h, 0))
    ax.axis("off")
    coords = []
    for i, (level, parent, label) in enumerate(rows):
        x = 0.38 * level
        y = sum(heights[:i]) + heights[i] / 2
        coords.append((x, y))
        if parent is not None:
            px, py = coords[parent]
            ax.plot(
                [px + 0.09, px + 0.09, x], [py, y, y], color="#65a49b", lw=1.4, zorder=0
            )
        ax.text(
            x,
            y,
            label,
            va="center",
            fontsize=10,
            fontfamily="monospace",
            color="white" if i == 0 else "#123549",
            bbox=dict(
                boxstyle="round,pad=.4",
                fc="#00695c" if i == 0 else "#e6f4f2",
                ec="none",
            ),
            parse_math=False,
        )
    return fig


def catalog():
    """Illustrative axes only. Reader metadata takes precedence."""
    return {
        "Seismic": {
            "trace": "time",
            "CMP gather": "offset × time",
            "shot gathers": "shot × time × receiver",
            "survey cube": "inline × crossline × time",
            "prestack": "inline × crossline × offset × time",
            "time lapse": "survey × inline × crossline × time",
            "DAS": "channel × time",
            "VSP": "receiver depth × time",
        },
        "Borehole": {
            "LAS": "curve → depth samples",
            "DLIS": "logical file → frame → channels",
            "NMR": "depth × T2 bin",
            "trajectory": "station × MD, inclination, azimuth",
            "checkshot": "depth × travel time",
        },
        "Earth models": {
            "velocity": "z × x or z × y × x",
            "surface": "y × x",
            "reservoir": "layer × row × column",
            "mesh": "vertices + connectivity",
            "wavefield": "time × z × x",
        },
        "Surveys": {
            "gravity and magnetic": "station × coordinates and anomaly",
            "ERT": "measurement × A, B, M, N and resistivity",
            "MT": "station × frequency × 2 × 2 impedance",
            "earthquake": "station → component → time",
            "GPR": "trace × time",
            "raster": "band × row × column",
            "vector": "feature → geometry + properties",
            "geochemistry": "sample × element",
            "core": "sample × properties",
        },
    }
