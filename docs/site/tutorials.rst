Tutorials
=========

Correct a CMP gather
--------------------

Generate a reflector at 300 ms zero-offset time. Search for the velocity that flattens the event.

.. code-block:: python

   import numpy as np
   import tgo as tg
   dt = .001
   offsets = np.arange(0, 601, 20)
   t = np.arange(600)*dt
   arrival = np.hypot(.3, offsets/2000)
   q = (np.pi*30*(t[None,:]-arrival[:,None]))**2
   gather = (1-2*q)*np.exp(-q)
   speeds = np.arange(1500, 2601, 25)
   panel = tg.seismic.semblance(gather, offsets, dt, speeds)
   speed = speeds[panel[:,300].argmax()]
   corrected = tg.seismic.nmo(gather, offsets, dt, speed)
   trace = tg.seismic.stack(gather, offsets, dt, speed)
   assert abs(speed-2000) <= 25

Stack the original gather because stack applies NMO internally. For field data, use ``tg.io.read_segy(path)`` and select one CMP. Verify offset units and record delay.

Evaluate a well interval
------------------------

.. code-block:: python

   import tgo as tg
   shale = tg.well.shale_volume([25.,50.,110.], 20, 120)
   phi = tg.well.density_porosity([2.32, 2.40, 2.58])
   sw = tg.well.archie([10., 25., 5.], phi, rw=.1)
   pay = (shale < .35) & (phi > .1) & (sw < .6)
   print(pay)

Calibrate these illustrative cutoffs before using measured logs. Archie assumes clean formations.

Invert two acoustic shots
-------------------------

.. code-block:: python

   import numpy as np
   import tgo as tg
   g = tg.Geometry(10., .001, [(5,8),(5,22)], [(6,x) for x in range(5,26,2)], 4)
   w = tg.ricker(25, g.dt, 180)
   start = np.full((27,31), 1800.)
   truth = start.copy()
   truth[10:16,10:21] = 2050.
   observed = tg.forward(truth, g, w)
   result = tg.fwi.FWI(step=40).run(observed, start, g, w)
   print(result.loss)
   assert result.loss[-1] < result.loss[0]

.. image:: _static/inversion.svg
   :alt: True anomaly, estimated velocity and measured objective history

Five updates reduce the objective from 16.47 to 7.43. Only two shots constrain the image.

Image a 3D perturbation
-----------------------

.. code-block:: python

   import torch
   from tgo import imaging, Geometry, ricker
   device = "cuda" if torch.cuda.is_available() else "cpu"
   v = torch.full((10,10,10), 1800., dtype=torch.float64, device=device)
   g = Geometry(10., .001, [(3,4,4)], [(3,4,5), (3,5,5)], 2)
   w = ricker(40, g.dt, 60)
   dv = torch.zeros_like(v)
   dv[5,4,4] = 80.
   scattered = imaging.born(v, dv, g, w)
   image = imaging.rtm(v, scattered, g, w, block=10)
   estimate = imaging.lsrtm(v, scattered, g, w, epochs=2)
   assert image.shape == estimate.shape == v.shape

For elastic displacement pass ``vs=v*0.5`` to ``imaging.simulate`` and ``imaging.invert``.
