tgeo.well
=========

.. py:module:: tgeo.well

Estimate shale volume, porosity, water saturation and permeability from well logs, or separate bound and free fluid volumes from an NMR spectrum. This reference describes **tgeo 0.3.0**. The legacy import ``tgo.well`` exposes the same functions.

.. code-block:: bash

   python -m pip install tgeo

.. list-table::
   :header-rows: 1
   :widths: 29 37 34

   * - Function
     - Measurements
     - Result
   * - :func:`shale_volume`
     - Gamma ray and endpoints
     - Linear shale fraction
   * - :func:`density_porosity`
     - Bulk, matrix and fluid densities
     - Density porosity
   * - :func:`archie`
     - Resistivity and porosity
     - Water saturation
   * - :func:`permeability`
     - Porosity and irreducible saturation
     - Empirical permeability
   * - :func:`nmr`
     - Amplitudes and relaxation times
     - Bound volume, free volume and logarithmic mean time

.. image:: _static/well-tracks.svg
   :alt: Synthetic gamma ray, shale fraction, density porosity, water saturation and permeability versus depth.

**Reading the tracks.** The low gamma-ray interval near 1,015 m has lower estimated shale content. Its higher porosity and resistivity give a lower Archie saturation. The permeability track uses a separate assumed irreducible saturation. The curves are synthetic.

Conventions
-----------

* Pass fractions such as ``0.20`` for 20%. Convert to percent only for display.
* The first four functions return float64 NumPy arrays, including zero-dimensional arrays for scalar inputs. Use ``.item()`` for a Python float. Array pairs follow NumPy broadcasting. Align depths before combining logs.
* Scalar calibration parameters apply across a call. Split the logs into zones if mineralogy or fluid properties change.
* Replace null sentinels such as ``-999.25`` before calculation. The module cannot recognize a tool-specific missing value. Clipping can make a bad measurement look plausible.

The first three functions use the following clipping rule for finite estimates.

.. math::

   C(x) = \min(1,\max(0,x))

Gamma ray and shale volume
--------------------------

.. py:function:: shale_volume(gr, clean, shale)

   Calculate the linear gamma-ray index and use it directly as the shale-volume estimate.

   :param gr: Scalar or array of gamma-ray measurements, typically in API units.
   :param clean: Scalar gamma-ray response of a clean reference bed.
   :param shale: Scalar gamma-ray response of a shale reference bed in the same units.
   :returns: Fractional shale volume with the shape of ``gr``.
   :raises ValueError: If ``shale <= clean``.

.. math::

   I_{\mathrm{GR}} = \frac{\mathrm{GR}-\mathrm{GR}_{\mathrm{clean}}}
   {\mathrm{GR}_{\mathrm{shale}}-\mathrm{GR}_{\mathrm{clean}}},
   \qquad V_{\mathrm{sh}} = C(I_{\mathrm{GR}})

At 65 API with endpoints of 25 and 125 API, the index is :math:`40/100=0.40`. Values beyond either endpoint saturate at zero or one.

.. code-block:: python

   from tgeo import well
   import numpy as np

   vsh = well.shale_volume([10, 25, 65, 125, 140], clean=25, shale=125)
   np.testing.assert_allclose(vsh, [0, 0, 0.4, 1, 1])

**Interpretation.** Choose endpoints from comparable beds in the same interval. Radioactive minerals in clean sands can raise the estimate. This function applies a linear model without a nonlinear age correction.

Density porosity
----------------

.. py:function:: density_porosity(rhob, matrix=2.65, fluid=1.0)

   Estimate porosity from the two-component density balance.

   :param rhob: Bulk density log, scalar or array.
   :param matrix: Solid grain density. The default is 2.65 g/cm³.
   :param fluid: Pore-fluid density. The default is 1.0 g/cm³.
   :returns: Clipped density porosity with the shape of ``rhob``.
   :raises ValueError: If ``matrix <= fluid``.

.. math::

   \rho_b=(1-\phi_D)\rho_{\mathrm{ma}}+\phi_D\rho_f
   \quad\Longrightarrow\quad
   \phi_D=C\!\left(\frac{\rho_{\mathrm{ma}}-\rho_b}
   {\rho_{\mathrm{ma}}-\rho_f}\right)

All three densities must use the same units. A bulk density of 2.32 g/cm³ gives :math:`(2.65-2.32)/(2.65-1.00)=0.20`.

.. code-block:: python

   from tgeo import well
   import numpy as np

   phi = well.density_porosity([2.65, 2.32, 2.155])
   np.testing.assert_allclose(phi, [0, 0.20, 0.30])

**Interpretation.** Check borehole condition, lithology, fluid density and gas effects. The result has no built-in shale correction. Use an independently justified effective porosity for saturation calculations when required.

Archie water saturation
-----------------------

.. py:function:: archie(rt, phi, rw, a=1.0, m=2.0, n=2.0)

   Estimate water saturation for formations where conductive pore water dominates electrical conduction.

   :param rt: True formation resistivity in Ω·m, scalar or array.
   :param phi: Porosity fraction, scalar or array broadcastable with ``rt``.
   :param rw: Positive scalar formation-water resistivity in Ω·m at formation temperature.
   :param a: Positive dimensionless tortuosity coefficient.
   :param m: Positive cementation exponent.
   :param n: Positive saturation exponent.
   :returns: Broadcast array of water fractions. Nonpositive resistivity or porosity produces NaN at that sample.
   :raises ValueError: If any of ``rw``, ``a``, ``m`` or ``n`` is nonpositive.

.. math::

   F=\frac{a}{\phi^m},\qquad R_0=F R_w,\qquad
   S_w=C\!\left[\left(\frac{aR_w}{R_t\phi^m}\right)^{1/n}\right]

For :math:`R_t=10` Ω·m, :math:`R_w=0.1` Ω·m and :math:`\phi=0.20`, the default parameters give :math:`S_w=\sqrt{0.1/(10\times0.20^2)}=0.50`.

.. code-block:: python

   from tgeo import well
   import numpy as np

   sw = well.archie([10, 40, 0], phi=0.20, rw=0.10)
   np.testing.assert_allclose(sw, [0.50, 0.25, np.nan], equal_nan=True)
   hydrocarbon_fraction = 1 - sw  # assuming only water and hydrocarbons

**Interpretation.** Clay conductivity can violate Archie's assumptions. The function does not consume a shale-volume curve. Check water resistivity and exponents if many results clip to one.

Permeability
------------

.. py:function:: permeability(phi, swi, coefficient=8581.0)

   Evaluate the Timur-type empirical relation implemented in this release.

   :param phi: Nonnegative porosity fraction.
   :param swi: Positive irreducible water saturation fraction, broadcastable with ``phi``.
   :param coefficient: Scalar calibration coefficient for fractional inputs and the desired permeability unit.
   :returns: Unclipped permeability array in the calibration units.

.. math::

   k = K\frac{\phi^{4.4}}{S_{wi}^{2}},\qquad K_{\mathrm{default}}=8581

For :math:`\phi=0.20` and :math:`S_{wi}=0.25`, the default equation gives approximately 115.40. Report this as mD only when the calibration supports that unit. The coefficient changes if porosity and saturation are entered as percentages.

.. code-block:: python

   from tgeo import well
   import numpy as np

   k = well.permeability(0.20, 0.25)
   np.testing.assert_allclose(k, 115.39576366)
   # Calibrate K against one illustrative reference sample.
   coefficient = 90.0 * 0.25**2 / 0.20**4.4
   np.testing.assert_allclose(well.permeability(0.20, 0.25, coefficient), 90.)

.. warning::

   Archie estimates current water saturation. Irreducible water saturation is a separate input. The kernel does not validate the physical range. A zero denominator can yield infinity or NaN, and squaring a negative saturation can hide a bad input. Mask invalid values and calibrate with representative core measurements.

NMR fluid partition
-------------------

.. py:function:: nmr(amplitude, t2, cutoff=33.0)

   Split each spectrum into bound and free contributions, then compute its amplitude-weighted geometric mean relaxation time.

   :param amplitude: Nonnegative per-bin amplitudes with shape ``(..., bins)``. Each spectrum must have positive total amplitude.
   :param t2: One-dimensional vector of positive bin times in milliseconds. Its length must match the last amplitude dimension.
   :param cutoff: Scalar boundary in milliseconds. A bin exactly at the cutoff belongs to the bound component.
   :returns: Tuple ``(bvi, ffi, t2lm)``. Each result has the leading shape of the input. A single spectrum returns three scalar values.
   :raises ValueError: For mismatched bin counts, non-vector times, nonpositive times, negative amplitudes or any zero-total spectrum.

For amplitudes :math:`A_i`, bin times :math:`T_{2,i}` and cutoff :math:`T_c`, the implemented sums are

.. math::

   \mathrm{BVI}=\sum_{T_{2,i}\le T_c} A_i,\qquad
   \mathrm{FFI}=\sum_{T_{2,i}>T_c} A_i

.. math::

   T_{2,\mathrm{LM}} =
   \exp\!\left(\frac{\sum_i A_i \ln T_{2,i}}{\sum_i A_i}\right)

With equal amplitudes at 10 and 100 ms, :math:`T_{2,\mathrm{LM}}=\sqrt{10\times100}\approx31.62` ms. The cutoff changes the partition but leaves the logarithmic mean unchanged.

.. code-block:: python

   from tgeo import well
   import numpy as np

   times = np.array([10., 33., 100.])
   amplitudes = np.array([[.10, .00, .10], [.03, .06, .12]])
   bvi, ffi, t2lm = well.nmr(amplitudes, times)
   np.testing.assert_allclose(bvi, [.10, .09])
   np.testing.assert_allclose(ffi, [.10, .12])
   np.testing.assert_allclose(bvi + ffi, amplitudes.sum(axis=-1))
   np.testing.assert_allclose(t2lm[0], np.sqrt(1000.))

**Units and calibration.** BVI and FFI retain the amplitude units. Porosity-scaled bins yield bulk-volume fractions. Normalized bins yield relative contributions. The function sums bin weights directly, so convert a continuous spectral density to per-bin weights first. Check all values for finiteness. Calibrate the cutoff for the formation.

From LAS to interpretation
--------------------------

Install ``python -m pip install "tgeo[io,plot]"`` for file reading and plotting. This example assumes a LAS file with depth in metres, bulk density in g/cm³ and resistivity in Ω·m. Adapt the mnemonics, missing-value sentinel and calibration to your survey.

.. code-block:: python

   import numpy as np
   import tgeo as tg

   logs = tg.io.read_las("well.las")
   print(list(logs))
   depth, gr, rho, rt = (np.asarray(logs[k], dtype=float)
                         for k in ("DEPT", "GR", "RHOB", "RT"))
   valid = np.isfinite([depth, gr, rho, rt]).all(axis=0)
   valid &= (gr != -999.25) & (rho > 0) & (rt > 0)
   vsh = tg.well.shale_volume(np.where(valid, gr, np.nan), 25, 125)
   phi = tg.well.density_porosity(np.where(valid, rho, np.nan))
   clean = valid & (vsh < 0.15) & (phi > 0)
   sw = tg.well.archie(np.where(clean, rt, np.nan), phi, rw=0.1)
   fig = tg.plot.well(depth, GR=gr, VSH=vsh, PHID=phi, SW=sw)
   fig.savefig("well-tracks.png", dpi=160, bbox_inches="tight")

The 0.15 screen is illustrative. Check the density model before using density porosity as a proxy for connected pore volume. Excluded saturation samples remain blank.

See also :doc:`io`, :doc:`plot` and :doc:`rockphysics`.
