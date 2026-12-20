tgo.ml
======

A supervised baseline for small training sets. Hold out survey groups when validating generalization.

.. py:module:: tgo.ml

velocity_prior
--------------

.. py:function:: velocity_prior(features, models, query, ridge=1.0)

   Fit dual ridge regression and predict a starting model.

   **Inputs** — features shaped (examples, features), models shaped (examples, ...), single query vector and positive ridge. Scale features consistently.

   :returns: Predicted grid. Check bounds before inversion.

