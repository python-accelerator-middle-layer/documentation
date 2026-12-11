# Configure Magnets and Magnet Models

This page shows how to declare the common kinds of magnets and magnet models in the `devices` section of a configuration. See [Magnets](../../explanation/magnets.md) and [Magnet Models](../../explanation/magnet-models.md) for the explanation of each case.

## A Magnet with a Calibration Factor

Use a `LinearMagnetModel` with a `calibration_factor`, the integrated field per unit of hardware:

```yaml
- class: pyaml.magnet.hcorrector.HCorrector
  name: CH_001
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    calibration_factor: 0.0008      # T.m/A
    unit: rad
    hardware_unit: A
    powerconverter: PS/CH_001/current
```

`calibration_offset` and `crosstalk` are optional.

## A Magnet with an Excitation Curve

Give the curve in `curve`, here from a CSV file:

```yaml
- class: pyaml.magnet.quadrupole.Quadrupole
  name: QF_001
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    curve:
      class: pyaml.magnet.csvcurve.CSVCurve
      file: curves/quad_curve.csv   # relative to the configuration file
    unit: 1/m
    hardware_unit: A
    powerconverter: PS/QF_001/current
```

The CSV file has no header and two columns, the hardware value and the integrated field, sorted so that the curve is monotonic:

```text
0,0
10,0.24625
20,0.485
```

For a small curve, `InlineCurve` puts the points in the configuration:

```yaml
    curve:
      class: pyaml.magnet.inline_curve.InlineCurve
      mat: [[0, 0], [10, 0.24625], [20, 0.485]]
```

## A Coil on Another Magnet

To declare an additional coil, for example a skew quadrupole coil on a sextupole, use `lattice_names` to point to the element of the lattice:

```yaml
- class: pyaml.magnet.skewquad.SkewQuad
  name: SF_001_QT
  lattice_names: list(SF_001)
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    calibration_factor: 0.009
    unit: 1/m
    hardware_unit: A
    powerconverter: PS/SF_001_QT/current
```

## A Combined-Function Magnet

Declare the magnet with a `mapping` that names each multipole, and a model with one entry per multipole, in the same order:

```yaml
- class: pyaml.magnet.cfm_magnet.CombinedFunctionMagnet
  name: COR_002                     # name of the element in the lattice
  mapping:
    - [B0, COR_002.H]
    - [A0, COR_002.V]
  model:
    class: pyaml.magnet.linear_cfm_model.LinearCFMagnetModel
    multipoles: [B0, A0]
    units: [rad, rad]
    hardware_units: [A, A]
    curves:
      - class: pyaml.magnet.csvcurve.CSVCurve
        file: curves/cor_h.csv
      - class: pyaml.magnet.csvcurve.CSVCurve
        file: curves/cor_v.csv
    powerconverters: [PS/COR_002/H, PS/COR_002/V]
```

`COR_002.H` and `COR_002.V` are then available as an `HCorrector` and a `VCorrector` with `SR.magnet.get()`, and can be listed in magnet arrays. When the power supplies feed several coils, add a `matrix` (`CSVMatrix` or `InlineMatrix`), with one row per multipole and one column per power supply.

## Magnets in Series

List the magnets in `elements`, give their multipole in `function`, and use a `LinearSerializedMagnetModel` with the shared power supply:

```yaml
- class: pyaml.magnet.serialized_magnet.SerializedMagnets
  name: SF_SERIES
  function: B2
  elements: [SF_001, SF_002, SF_003, SF_004]
  model:
    class: pyaml.magnet.linear_serialized_model.LinearSerializedMagnetModel
    curves:
      class: pyaml.magnet.csvcurve.CSVCurve
      file: curves/sextupole.csv     # one curve for all the magnets, or a list with one per magnet
    unit: 1/m**2
    hardware_unit: A
    powerconverter: PS/SF_SERIES/current
```

The magnets of the family must not also be declared as separate magnets.

## Check the Conversion

Load the configuration and compare the strength and the hardware value in the `design` mode:

```python
from pyaml.accelerator import Accelerator

accelerator = Accelerator.load("config.yaml")
quad = accelerator.design.magnet.get("QF_001")

print(quad.strength.get(), quad.strength.unit())   # 0.5032 1/m
print(quad.hardware.get(), quad.hardware.unit())   # 75.8 A
```

The hardware value depends on the beam energy, so check that the `energy` of the accelerator is set.
