import numpy as np
import tgo as t
import pytest
from numpy.testing import assert_allclose as check


def test_gradient():
    g = t.Geometry(10.0, 0.001, [(3, 6), (4, 7)], [(3, 4), (4, 8)], 3)
    w = t.ricker(40, g.dt, 90)
    v = np.full((13, 14), 1700.0)
    d = t.forward(v + 80, g, w)
    loss, grad = t.fwi.gradient(v, g, w, d)
    direction = np.random.default_rng(4).normal(size=v.shape)

    def cost(x):
        return 0.5 * np.sum((t.forward(x, g, w) - d) ** 2)

    check(cost(v), loss)
    check(
        (cost(v + 0.01 * direction) - cost(v - 0.01 * direction)) / 0.02,
        np.sum(grad * direction),
        rtol=1e-5,
    )
    assert t.fwi.FWI().run(d, v, g, w, 2).loss[-1] < loss
    with pytest.raises(ValueError):
        t.forward(v * 10, g, w)
    with pytest.raises(ValueError):
        t.fwi.gradient(v, g, w, d.transpose(0, 2, 1))


def test_fft():
    x = np.arange(1000) * 0.001
    a = np.cos(2 * np.pi * 10 * x)
    check(t.seismic.bandpass(a + np.sin(200 * np.pi * x), 0.001, 5, 20), a, atol=1e-12)
    check(t.seismic.envelope(a), 1.0)
    check(t.seismic.agc(np.ones(20)), 1)
    check(t.seismic.rms(np.ones(20)), 1)
    check(t.interpretation.first_break([[0, 2], [0, 0]], 1), [1, -1])


def test_cmp():
    x = np.zeros((3, 120))
    x[0, 60] = x[1, 65] = x[2, 75] = 1
    offsets = [0, 50, 90]
    check(t.seismic.nmo(x, offsets, 0.001, 2000)[:, 60], 1)
    check(t.seismic.stack(x, offsets, 0.001, 2000)[60], 1)
    scan = t.seismic.semblance(x, offsets, 0.001, [1400, 2000, 2600])
    assert scan[:, 60].argmax() == 1
    check(t.seismic.migrate(x, 0.001, 10, 2000, 0), x)


def test_well():
    check(t.well.shale_volume([10, 50, 90], 10, 90), [0, 0.5, 1])
    check(t.well.density_porosity(2.32), 0.2)
    check(t.well.archie(10, 0.2, 0.1), 0.5)
    ai = t.rockphysics.impedance([2000, 2500, 2200], 2)
    check(t.rockphysics.invert_reflectivity(t.rockphysics.reflectivity(ai), 4000), ai)
    check(t.fields.wenner(1, 2, 10), 10 * np.pi)
    check(t.fields.gravity(0, 1e6, 10), 0.066743)
    check(t.fields.magnetic(0, 100, 10), 20)


def test_files(tmp_path):
    import segyio, lasio

    path = tmp_path / "line.sgy"
    x = np.arange(60, dtype=np.float32).reshape(3, 20)
    segyio.tools.from_array2D(str(path), x, dt=2000)
    d = t.io.read_segy(path)
    check(d["dt"], 0.002)
    check(d["traces"], x)
    las = lasio.LASFile()
    las.append_curve("DEPT", [1.0, 2.0], unit="M")
    las.append_curve("GR", [10.0, 20.0])
    path = tmp_path / "example.las"
    las.write(str(path), version=2.0)
    check(t.io.read_las(path)["GR"], [10, 20])
    assert t.plot.section(x).images
    assert t.plot.velocity(x).images
    assert t.plot.well([1, 2], GR=[10, 20]).axes


def test_stages():
    g = t.Geometry(10.0, 0.001, [(3, 6)], [(3, 4), (4, 8)], 2)
    w = t.ricker(30, g.dt, 120)
    v = np.full((11, 13), 1800.0)
    d = t.forward(v + 100, g, w)
    stages = t.fwi.FWI().multiscale(d, v, g, w, [25, 60], epochs=2)
    assert len(stages) == 2
    assert all(s.loss[-1] < s.loss[0] for s in stages)
