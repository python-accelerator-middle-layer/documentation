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
Magnets and Magnet Models
==========================================================

This tutorial shows how pyAML converts the strength of a magnet into the current of its
power supply, and the three kinds of magnets: single-function magnets, combined-function
magnets and magnets powered in series.
"""

# %%
# Key Concepts
# ------------
#
# - The **strength** of a magnet is its value in physics units, used by the beam dynamics: the
#   integrated gradient of a quadrupole in ``1/m``, the kick of a corrector in ``rad``...
# - The **hardware** value is the value of the power supply, usually a current in ``A``.
# - The **magnet model** converts one into the other. It depends on the calibration of the
#   magnet and on the beam energy.
#
# See :doc:`Magnets <../../explanation/magnets>` and
# :doc:`Magnet Models <../../explanation/magnet-models>` for more details.
#
# The magnets of this tutorial are created in Python and attached to the ``design`` simulator of
# the ``fodo_1gev_6d`` test lattice, so that no control system is needed. In a real
# configuration, the same objects are declared in YAML, as shown in
# :doc:`Configure Magnets <../../how-to/configuration/configure-magnets>`.

# %%
# Strength and Hardware
# ---------------------
#
# Linear Model
# ~~~~~~~~~~~~
#
# The simplest calibration is a factor between the current and the integrated field. The
# ``LinearMagnetModel`` divides the integrated field by the magnetic rigidity of the beam to
# give the strength. The ``powerconverter`` is the device of the power supply in the
# control system, it is not used by the simulator.

from pyaml_test_lattice import lattices
from pyaml.accelerator import Accelerator
from pyaml.lattice.simulator import Simulator
from pyaml.magnet.quadrupole import Quadrupole
from pyaml.magnet.linear_model import LinearMagnetModel

lattice_file = lattices["fodo_1gev_6d.json"]

qf = Quadrupole(
    name="QF_001",
    model=LinearMagnetModel(
        calibration_factor=0.02,             # integrated gradient per ampere, in T/A
        unit="1/m",                          # unit of the strength
        hardware_unit="A",                   # unit of the hardware value
        powerconverter="PS/QF_001/current",  # not used by the simulator
    ),
)

accelerator = Accelerator(
    facility="pyAML_test_facility",
    machine="pyaml_test_machine",
    energy=1e9,  # beam energy in eV, used to compute the magnetic rigidity
    simulators=[Simulator(name="design", lattice=lattice_file)],
    devices=[qf],
)
SR = accelerator.design

# %%
# The magnet has a ``strength`` and a ``hardware`` attribute. In the simulator, the strength
# is read from the lattice, and the model computes the current needed for it:

quad = SR.magnet.get("QF_001")
print(f"strength: {quad.strength.get():.4f} {quad.strength.unit()}")
print(f"hardware: {quad.hardware.get():.2f} {quad.hardware.unit()}")

# %%
# Setting the current changes the strength, and the other way around:

quad.hardware.set(80.0)
print(f"strength at 80 A: {quad.strength.get():.4f} 1/m")

quad.strength.set(0.5032)
print(f"current for 0.5032 1/m: {quad.hardware.get():.2f} A")

# %%
# Magnetic Rigidity
# ~~~~~~~~~~~~~~~~~
#
# The strength is the integrated field divided by the magnetic rigidity, which is
# proportional to the beam energy. At a higher energy, the same strength needs a higher
# current:

accelerator.set_energy(1.2e9)
print(f"current at 1.2 GeV: {quad.hardware.get():.2f} A")

accelerator.set_energy(1e9)  # back to the nominal energy

# %%
# Excitation Curve
# ~~~~~~~~~~~~~~~~
#
# A real magnet saturates at high current, so a single factor is not enough. The model can
# use instead a measured **excitation curve**: a table of currents and integrated fields,
# interpolated by pyAML. In a configuration, the curve is usually a CSV file
# (``CSVCurve``); here it is given inline (``InlineCurve``).

import numpy as np
from pyaml.magnet.inline_curve import InlineCurve

current = np.linspace(0, 200, 21)
field = 0.025 * current * (1 - 0.0015 * current)  # integrated gradient in T, with saturation

qf2 = Quadrupole(
    name="QF_002",
    model=LinearMagnetModel(
        curve=InlineCurve(np.column_stack([current, field]).tolist()),  # column 1: A, column 2: T
        unit="1/m",
        hardware_unit="A",
    ),
)
accelerator.add(qf2)  # add the magnet to every control mode of the accelerator

quad2 = SR.magnet.get("QF_002")
print(f"QF_002: {quad2.strength.get():.4f} 1/m at {quad2.hardware.get():.2f} A")

# %%
# The operating point is on the excitation curve: its integrated field is the strength
# multiplied by the magnetic rigidity :math:`B\rho = E/c`.

import matplotlib.pyplot as plt
from scipy.constants import speed_of_light

brho = 1e9 / speed_of_light
fig, ax = plt.subplots()
ax.plot(current, field, ".-", label="excitation curve")
ax.plot(current, 0.025 * current, "--", label="without saturation")
ax.plot(quad2.hardware.get(), quad2.strength.get() * brho, "o", label="QF_002")
ax.set_xlabel("Current [A]")
ax.set_ylabel("Integrated gradient [T]")
ax.legend()
plt.show()

# %%
# Combined-Function Magnets
# -------------------------
#
# A **combined-function magnet** is one magnet of the lattice with several multipoles whose
# coils interact: the current of one coil also changes the field of the others. Its model
# converts all the currents into all the strengths at once.
#
# Here the sextupole ``SF_001`` has a main coil, a horizontal corrector coil and a skew
# quadrupole coil. The ``matrix`` of the model gives the weight of each current (column) in
# each multipole (row). The values out of the diagonal are the interactions, they are
# invented for this example.
#
# The ``mapping`` gives a name to each multipole. pyAML then creates one single-function
# magnet per multipole, called a *virtual magnet*, which can be used like any other magnet,
# for example in the corrector arrays of an orbit correction.

from pyaml.magnet.cfm_magnet import CombinedFunctionMagnet
from pyaml.magnet.linear_cfm_model import LinearCFMagnetModel
from pyaml.magnet.inline_matrix import InlineMatrix

cfm = CombinedFunctionMagnet(
    name="SF_001",  # name of the element in the lattice
    mapping=[
        ["B2", "SF_001.S"],   # sextupole       -> virtual Sextupole SF_001.S
        ["B0", "SF_001.H"],   # horizontal kick -> virtual HCorrector SF_001.H
        ["A1", "SF_001.QT"],  # skew quadrupole -> virtual SkewQuad SF_001.QT
    ],
    model=LinearCFMagnetModel(
        multipoles=["B2", "B0", "A1"],
        units=["1/m**2", "rad", "1/m"],
        hardware_units=["A", "A", "A"],
        curves=[  # one excitation curve per multipole: A -> integrated field
            InlineCurve([[-200, -2.0], [200, 2.0]]),
            InlineCurve([[-20, -0.016], [20, 0.016]]),
            InlineCurve([[-20, -0.18], [20, 0.18]]),
        ],
        matrix=InlineMatrix(
            [  # main, corrector and skew quadrupole currents
                [1, 0.5, 0],      # B2: the corrector current also gives a sextupole field
                [0.01, 1, 0.05],  # B0: the two other currents also give a small kick
                [0, 0.05, 1],     # A1: the corrector current also gives a skew quadrupole field
            ]
        ),
        powerconverters=["PS/SF_001/main", "PS/SF_001/ch", "PS/SF_001/qt"],
    ),
)
accelerator.add(cfm)

# %%
# The combined-function magnet is reached with ``combined_function_magnet``. Its
# ``strength`` has one value per multipole, in the order of the ``mapping``, and its
# ``hardware`` one value per power supply:

np.set_printoptions(suppress=True)  # no scientific notation

sextu = SR.combined_function_magnet.get("SF_001")
print("strengths (B2, B0, A1):       ", sextu.strength.get().round(6))
print("currents (main, H, skew quad):", sextu.hardware.get().round(3))

# %%
# The virtual magnets are reached with ``magnet``. Let's set a horizontal kick of 0.1 mrad:

hcor = SR.magnet.get("SF_001.H")
print(type(hcor).__name__)

hcor.strength.set(1e-4)
print("strengths (B2, B0, A1):       ", sextu.strength.get().round(6))
print("currents (main, H, skew quad):", sextu.hardware.get().round(3))

# %%
# Only the kick (``B0``) has changed, the other strengths are the same, but **the three currents
# have changed**: setting a virtual magnet uses the model of the whole magnet, which computes the
# currents of all the power supplies to compensate the interactions between the coils.

# %%
# Magnets in Series
# -----------------
#
# Several magnets can be powered in series by a single power supply. They are declared as a
# ``SerializedMagnets`` family, with a ``LinearSerializedMagnetModel``: here the first four
# defocusing quadrupoles share one power supply.

from pyaml.magnet.serialized_magnet import SerializedMagnets
from pyaml.magnet.linear_serialized_model import LinearSerializedMagnetModel

series = SerializedMagnets(
    name="QD_SERIES",
    function="B1",  # quadrupoles
    elements=["QD_001", "QD_002", "QD_003", "QD_004"],
    model=LinearSerializedMagnetModel(
        curves=InlineCurve([[0, 0.0], [200, -4.0]]),  # same curve for every magnet
        unit="1/m",
        hardware_unit="A",
        powerconverter="PS/QD_SERIES/current",
    ),
)
accelerator.add(series)

# %%
# The family has a single degree of freedom, the current of the power supply. Its
# ``strength`` is the mean strength of its magnets, and ``magnets`` gives the array of its
# magnets:

family = SR.serialized_magnet.get("QD_SERIES")
print(f"current: {family.hardware.get():.2f} A, mean strength: {family.strength.get():.4f} 1/m")
print("magnets:", family.magnets.names())
print("strengths:", family.magnets.strength.get())

# %%
# Setting the strength of one magnet changes the current of the power supply, so all the
# magnets of the family follow:

SR.magnet.get("QD_002").strength.set(-0.50)
print(f"current: {family.hardware.get():.2f} A")
print("strengths:", family.magnets.strength.get())

# %%
# Next Steps
# ----------
#
# - :doc:`Magnets <../../explanation/magnets>` explains the kinds of magnets and when to use
#   each of them.
# - :doc:`Magnet Models <../../explanation/magnet-models>` describes every model and its
#   conversion.
# - :doc:`Configure Magnets <../../how-to/configuration/configure-magnets>` shows how to
#   declare them in a configuration file.
