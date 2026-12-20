def section(data, dt=1.0, ax=None):
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots()
    ax.imshow(
        data.T,
        aspect="auto",
        cmap="seismic",
        extent=(-0.5, len(data) - 0.5, (data.shape[1] - 0.5) * dt, -0.5 * dt),
    )
    ax.set(xlabel="Trace", ylabel="Time (s)")
    return ax


def velocity(model, dx=1.0, ax=None):
    import matplotlib.pyplot as plt

    if ax is None:
        _, ax = plt.subplots()
    h, w = model.shape
    image = ax.imshow(model, extent=(-dx / 2, (w - 0.5) * dx, (h - 0.5) * dx, -dx / 2))
    ax.figure.colorbar(image, ax=ax, label="Velocity (m/s)")
    ax.set(xlabel="Distance (m)", ylabel="Depth (m)")
    return ax


def well(depth, **curves):
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(1, len(curves), sharey=True, squeeze=False)
    for ax, (name, values) in zip(axes[0], curves.items()):
        ax.plot(values, depth)
        ax.set_title(name)
    axes[0, 0].invert_yaxis()
    return fig
