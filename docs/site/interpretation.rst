tgo.interpretation
==================

Pick events on arrays with samples last. Check polarity and inspect picks visually.

.. py:module:: tgo.interpretation

first_break
-----------

.. py:function:: first_break(x, threshold)

   Find the first absolute amplitude threshold crossing.

   **Inputs** — x traces, positive threshold in amplitude units.

   :returns: Sample index or −1 per trace.

horizon
-------

.. py:function:: horizon(section, seed, radius=4)

   Follow the strongest nearby absolute peak.

   **Inputs** — section (trace, time), seed sample on first trace, search radius in samples.

   :returns: Picked sample per trace. May jump between events.

fault_score
-----------

.. py:function:: fault_score(section, radius=4)

   Estimate adjacent trace discontinuity with SciPy.

   **Inputs** — section (trace, time) and moving window radius in samples.

   :returns: One minus normalized dot product, shape (traces − 1, time). Polarity reversals can also score highly.

