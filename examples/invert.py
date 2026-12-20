"""Small synthetic two-shot inversion. No downloads required."""

import numpy as np
import tgo as tg

g = tg.Geometry(10.0, 0.001, [(5, 8), (5, 22)], [(6, x) for x in range(5, 26, 2)], 4)
source = tg.ricker(25, g.dt, 180)
start = np.full((27, 31), 1800.0)
truth = start.copy()
truth[10:16, 10:21] = 2050
observed = tg.forward(truth, g, source)
result = tg.fwi.FWI(step=40).run(observed, start, g, source, epochs=5)
print("L2 objective", result.loss)
assert result.loss[-1] < result.loss[0]
