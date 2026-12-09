# ---
# jupyter:
#   jupytext:
#     cell_metadata_filter: -all
#     custom_cell_magics: kql
#     text_representation:
#       extension: .py
#       format_name: percent
#       format_version: '1.3'
#       jupytext_version: 1.11.2
#   kernelspec:
#     display_name: pyaml-documentation
#     language: python
#     name: python3
# ---

# %%
"""
Find and Access Elements
==========================================================

This tutorial starts from an existing configuration and shows how to find what the
accelerator contains, the different ways to access its elements and arrays, and 
how to read and set their attributes and units.
"""

# %%
# Arrays
# ------
#
# An **array** is a named group of elements. Arrays are declared in the ``arrays`` section of
# the configuration, with a class, a name and the list of their elements. For example, the
# ``fodo_1gev_6d`` test lattice used in this tutorial defines (shortened):
#
# .. code-block:: yaml
#
#    arrays:
#      - class: pyaml.arrays.magnet.Magnet
#        name: QForTune
#        elements: [QF_001, QF_002, ..., QD_016]
#      - class: pyaml.arrays.bpm.BPM
#        name: BPM
#        elements: [BPM_001, BPM_002, ..., BPM_016]
#      - class: pyaml.arrays.element.Element
#        name: Cell1
#        elements: [QF_001, SF_001, QD_001, SD_001, BPM_001, COR_001]
#
# The class of the array sets what it contains and what can be done with it:
#
# - ``pyaml.arrays.magnet.Magnet`` gives a ``MagnetArray``, with the ``strength`` and
#   ``hardware`` of all its magnets,
# - ``pyaml.arrays.bpm.BPM`` gives a ``BPMArray``, with the ``position`` (or ``h`` and ``v``)
#   of all its BPMs,
# - ``pyaml.arrays.element.Element`` gives an ``ElementArray``, which can hold any element,
#   for example all the elements of one cell.
#
# Arrays are useful for two reasons:
#
# - **One call for many elements**: reading or setting an array acts on all its elements at
#   once. When the backend supports it, the requests are grouped, for example ``pyaml-cs-oa``
#   sends them concurrently and the simulator computes the closed orbit once for all the BPMs.
# - **Tools refer to arrays by name**: a tuning tool is configured with the names of the arrays
#   it acts on. For example, the tune correction of the test lattice uses
#   ``quad_array_name: QForTune``.
#
# Like the elements, the arrays exist in every control mode, and an element can belong to
# several arrays: ``QF_001`` is in ``QForTune`` and in ``Cell1``. Arrays can also be created
# on the fly by selecting or combining elements, as shown below. Such arrays have no name.

# %%
# What Does the Accelerator Contain?
# ----------------------------------
#
# This part loads an existing configuration and lists what it contains.

# %%
# Load the Accelerator
# ~~~~~~~~~~~~~~~~~~~~
#
# The example uses the ``fodo_1gev_6d`` configuration provided by the ``pyaml-test-lattice``
# package.

# sphinx_gallery_thumbnail_path = '_static/inspect_accelerator.png'
from pyaml_test_lattice import configurations
from pyaml.accelerator import Accelerator

accelerator = Accelerator.load(configurations["pyaml/tango/pyaml-cs-oa/fodo_1gev_6d_pyaml-oa.yaml"])

# %%
# The Yellow Pages
# ~~~~~~~~~~~~~~~~
#
# The **yellow pages** are a directory of everything the accelerator provides: the control
# modes and, sorted by category, the arrays, the tuning tools and the diagnostics. They are
# built automatically by scanning every control mode, so they always reflect what is
# configured.
#
# Printing them gives an overview. For each group, it also shows how to access its entries:

yp = accelerator.yellow_pages
print(yp)

# %%
# Categories and Entries
# ~~~~~~~~~~~~~~~~~~~~~~
# The entries are sorted in categories. ``keys()`` lists the entries of one category, or of
# all categories if none is given.

print(yp.categories())
print("Arrays:     ", yp.keys("Arrays"))
print("Tools:      ", yp.keys("Tools"))
print("Diagnostics:", yp.keys("Diagnostics"))

# %%
# ``has()`` tells whether an entry exists, and ``availability()`` in which control modes it
# can be used.

print(yp.has("QForTune"), yp.has("QF"))
print(yp.availability("DEFAULT_TUNE_CORRECTION"))

# %%
# An entry can be accessed as an attribute of the yellow pages. The result gives the object
# in each control mode where it is available:

qfortune = yp.QForTune
print(qfortune.keys())

# %%
# Accessing Elements
# ------------------
#
# Once you know the names, access the objects through a control mode. In this tutorial, we
# use the ``design`` mode:

SR = accelerator.design

# %%
# Accessor per Element Type
# ~~~~~~~~~~~~~~~~~~~~~~~~~
#
# Each general type of element has an accessor: ``magnet``, ``combined_function_magnet``,
# ``serialized_magnet``, ``diagnostic.bpm``, ... They all follow the same rule:
#
# - ``get(name)`` returns **one element**,
# - ``get_array(name)`` returns **an array** declared in the configuration.
# - ``get_array()`` returns **an array** with all elements of this type.

quad = SR.magnet.get("QF_001")
quads = SR.magnet.get_array("QForTune")
all_magnets = SR.magnet.get_array()
print(quad)
print(quads)
print(all_magnets)

# %%
# A configured array can also be reached as an attribute of the accessor, which allows
# tab completion in an interactive session:

print(SR.magnet.QForTune)

# %%
# An array is also a Python list of elements: it has a length, can be indexed and iterated
# over, and ``names()`` gives the names of its elements.

print(quads.get_name(), len(quads))
print(quads[0])
print(quads.names()[:4])

# %%
# The other accessors work in the same way. Each one returns its own type of object, and
# raises an error if the name is unknown or is an element of another type.

cor = SR.combined_function_magnet.get("COR_001")
bpm = SR.diagnostic.bpm.get("BPM_001")
bpms = SR.diagnostic.bpm.get_array("BPM")
print(cor)
print(bpm)
print(bpms)

# %%
# Access from the Control Mode
# ~~~~~~~~~~~~~~~~~~~~~~~~~~~~
#
# The control mode itself has the same ``get`` and ``get_array`` methods, for any element and
# any array whatever its type. This is useful for arrays mixing several types of elements, such as
# the different cells of a lattice:

print(SR.get("BPM_001"))
cell1 = SR.get_array("Cell1")
print(cell1)

# %%
# The ``[]`` Shortcut
# ~~~~~~~~~~~~~~~~~~~
#
# In an interactive session, ``[]`` is the shortest way to select elements, on a control mode,
# an accessor such as ``magnet`` or an array:
#
# - an exact name returns the element,
# - a pattern returns an array typed after the selected elements.

print(SR["QF_001"])
print(SR["QF_00*"])

# %%
# Patterns accept wildcards, regular expressions (``re:`` prefix), lists of names or patterns,
# and exclusions (``~`` prefix). Indices and slices also work:

# Regular expression: names starting with QF_ or QD_ and ending with 001 or 002
print(SR["re:^Q[FD]_00[12]$"].names())
# List: union of the exact name QF_001 and of the names matching QD_00*
print(SR[["QF_001", "QD_00*"]].names())
# Exclusion: every element of the array Cell1 except those matching BPM*
print(SR.get_array("Cell1")["~BPM*"].names())
# Slice: elements 1 to 3 of the control mode, in the order of the configuration
print(SR[1:4].names())

# %%
# Combine and Filter Arrays
# ~~~~~~~~~~~~~~~~~~~~~~~~~
#
# Arrays can be combined with ``&`` (elements in both), ``|`` (elements in either) and ``-``
# (elements of the first array that are not in the second). The result is typed after its
# elements:

print((cell1 & SR.magnet.QForTune)) # quadrupoles used for tune setting in cell 1
print(SR.magnet["QF*"] | SR.magnet["QD*"]) # QF and QD
print((cell1 - SR.magnet.get_array())) # elements which are not magnets in cell 1

# %%
# ``of_type()`` keeps the elements of a given type, and ``exclude_type()`` removes them:

from pyaml.magnet.magnet import Magnet

print(cell1.of_type(Magnet)) # magnets of cell 1
print(cell1.exclude_type(Magnet)) # elements which are not magnets in cell 1

# %%
# More examples are given in
# :doc:`Select Elements with Patterns <../../how-to/access-elements/select-with-patterns>`
# and :doc:`Combine and Filter Arrays <../../how-to/access-elements/combine-filter-arrays>`.

# %%
# Accessing Element Attributes
# ----------------------------
#
# Elements expose attributes, such as the ``strength`` of a magnet or the ``position`` of a
# BPM, which are read with ``get()`` and written with ``set()``.

# %%
# Read and Set Values
# ~~~~~~~~~~~~~~~~~~~
#
# Elements and arrays have the same attributes. The difference is in the value: a scalar for
# one element, one value per element for an array.

print(SR.magnet.get("QF_001").strength.get()) # return a scalar
print(SR.magnet.QForTune.strength.get()) # return an array of values

# %%
# ``set()`` writes a new value. On one magnet, it takes a scalar:

quad = SR.magnet.get("QF_001")
k0 = quad.strength.get()

quad.strength.set(k0 * 1.01)
print(f"QF_001: {k0:.4f} -> {quad.strength.get():.4f}")

quad.strength.set(k0)   # restore the initial strength

# %%
# On an array, it takes one value per element, here an increase of 0.1% of every
# quadrupole of ``QForTune``:

quads = SR.magnet.QForTune
k = quads.strength.get()

quads.strength.set(k * 1.001)
print("Before:", k[:4])
print("After: ", quads.strength.get()[:4])

quads.strength.set(k)   # restore the initial strengths

# %%
# The same holds for other types of elements like BPMs: ``position`` gives the horizontal and vertical positions, of one
# BPM or of every BPM of the array, and ``h`` and ``v`` give one plane.

print(SR.diagnostic.bpm.get("BPM_001").position.get())
print(SR.diagnostic.bpm.BPM.position.get().shape)
print(SR.diagnostic.bpm.BPM.h.get().shape)

# %%
# Since every control mode has the same content, the same code works with
# ``accelerator.live`` to act on the machine.

# %%
# Units
# ~~~~~
#
# Values are read and written in SI units (the only exception is the beam energy which is in eV).
# The ``unit()`` method gives the unit of an attribute:

print(SR.magnet.get("QF_001").strength.unit())
print(SR.diagnostic.bpm.BPM.position.unit())
print(SR.rf.get("RF").frequency.unit())

# %%
# The control system may use other units. They are declared in the configuration, and pyAML converts
# the values to SI units. ``control_system_unit()`` shows the unit used by the control system, here the RF
# frequency of the ``live`` mode, given in kHz:

print(accelerator.live.rf.get("RF").frequency.control_system_unit())

# %%
# ``get(quantity=True)`` returns a `pint <https://pint.readthedocs.io>`_ quantity, which can be
# converted to other units, and ``set()`` also accepts a quantity:

print(SR.rf.get("RF").frequency.get(quantity=True).to("MHz"))

# %%
# See :doc:`Units <../../explanation/units>` for more details.
