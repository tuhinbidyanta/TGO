tgo.datastructure
=================

Inspect loaded data without scanning numeric arrays. The same module is available under ``tgeo.datastructure`` and ``tgeo.datadtructure``. See :doc:`structures` for interactive examples.

.. py:module:: tgo.datastructure

Dataset
-------

.. py:class:: Dataset(data, kind='data', axes=None, metadata=None)

   Wrap loaded content and its axis names.

   **Inputs** — data, format name kind, optional axes and metadata.

   :returns: Notebook-friendly wrapper. Use .data for numerical processing.

Dataset.diagram
---------------

.. py:method:: Dataset.diagram(**kwargs)

   Plot a hierarchy of loaded fields.

   **Inputs** — Optional axes, limit and depth forwarded to diagram.

   :returns: Matplotlib figure.

describe
--------

.. py:function:: describe(data, axes=None, limit=30, depth=8)

   Extract an inspection tree.

   **Inputs** — data, optional axis labels, maximum children per node and depth.

   :returns: Nested dictionaries with name, detail and children.

html
----

.. py:function:: html(data, **kwargs)

   Generate a collapsible notebook tree with escaped labels.

   **Inputs** — data and options accepted by describe.

   :returns: HTML string for IPython display.

diagram
-------

.. py:function:: diagram(data, axes=None, limit=20, depth=5)

   Render a tree with array sizes, names and axes.

   **Inputs** — data, optional axes list or mapping, per-node limit and depth. Select a smaller subtree for more than 400 rows.

   :returns: Matplotlib figure suitable for SVG, PNG or PDF export.

catalog
-------

.. py:function:: catalog()

   Explore common survey and model layouts without a file.

   **Inputs** — No arguments.

   :returns: Mapping of example layouts. Actual axis order varies by survey.

