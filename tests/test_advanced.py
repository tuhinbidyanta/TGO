import numpy as np
from numpy.testing import assert_allclose as check
import pytest
import tgo as t


def test_extra():
    x = np.eye(5)
    check(t.seismic.deconvolve(x, [1], 0.1), x / 1.1, atol=1e-13)
    check(t.interpretation.horizon(x, 0, 1), np.arange(5))
    check(t.well.nmr([0.1, 0.1], [10, 100]), [0.1, 0.1, np.sqrt(1000)])
    assert t.reservoir.oil_volume(100, 10, 0.25, 0.2) == 200
    check(t.ml.velocity_prior([[0], [1]], [[1], [2]], [0.5]), [1.5])
    pytest.importorskip("scipy")
    check(t.interpretation.fault_score(np.array([[1.0, 1.0], [-1.0, -1.0]])), 2)
    check(t.reservoir.kriging([[0], [1]], [1, 3], [[0.5]], 1), [2])
    check(t.reservoir.joint_inversion([x, x], [np.ones(5), np.ones(5)], 0), 1)


@pytest.mark.parametrize("dim", [2, 3])
def test_imaging(dim):
    torch = pytest.importorskip("torch")
    from tgo import imaging as im

    v = torch.full((8,) * dim, 1800.0, dtype=torch.double)
    g = t.Geometry(10.0, 0.001, [(3,) * dim], [(4,) * dim, (3,) * dim], 2)
    w = np.r_[1.0, np.zeros(18)]
    data = im.simulate(v, g, w)
    if dim == 2:
        check(data, t.forward(v.numpy(), g, w), atol=1e-12)
    direction = torch.ones_like(v) * 50
    scattered = im.born(v, direction, g, w)
    image = im.rtm(v, data, g, w, block=6)
    check((image * direction).sum(), (scattered * data).sum(), rtol=1e-8)
    estimate = im.lsrtm(v, scattered, g, w, 2)
    assert (im.born(v, estimate, g, w) - scattered).norm() < scattered.norm()
    for s in [None, v * 0.5]:
        target = im.simulate(v + 50, g, w, s)
        _, _, cost = im.invert(v, target, g, w, s, epochs=1, block=6)
        assert cost[-1] < cost[0]
