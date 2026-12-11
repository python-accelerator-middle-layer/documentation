# Magnet Models

Each [magnet](magnets.md) has a **model**, given in the `model` field of its configuration. The model:

- converts the `hardware` value (the current of the power supply) into the `strength` (the integrated strength of the multipole), and the other way around,
- gives the names of the devices of the magnet in the control system (`powerconverter` or `physics`),
- gives the units of the strength (`unit`) and of the hardware value (`hardware_unit`).

The same model is used in every [control mode](control-modes.md). The simulator works with strengths, so it uses the model to compute the hardware value. The control system works with the power supply, so it uses the model to compute the strength.

## Magnetic Rigidity

The calibration of a magnet gives its integrated field as a function of the current. The strength is the integrated field divided by the magnetic rigidity of the beam:

```{math}
k(I) = \frac{F(I)}{B\rho}, \qquad B\rho = \frac{E}{c}
```

where `F(I)` is the integrated field (for example the integrated gradient of a quadrupole, in T), `E` the beam energy in eV and `c` the speed of light.

`E` is the `energy` of the accelerator. When the energy changes, with `accelerator.set_energy()`, the magnetic rigidity of every model is updated, so the same current gives a different strength. Models that need the rigidity return `nan` when no energy is configured.

## Identity Models

The identity models do no conversion: the strength and the hardware value are the same. They are used when the control system already provides the strength, for example a control system which does the conversion itself.

```yaml
model:
  class: pyaml.magnet.identity_model.IdentityMagnetModel
  physics: AN01-AR/EM-QP/QF.01/strength
  unit: 1/m
```

The device is given either in `physics` (the device gives the strength) or in `powerconverter` (the device gives the hardware value), not both. On a control system, a magnet whose model only has `physics` has no `hardware` attribute raises an error.

`IdentityCFMagnetModel` is the same model for [combined-function magnets](magnets.md#combined-function-magnets), with one device and one unit per multipole.

## Linear Model

`LinearMagnetModel` is the model of most magnets. Without excitation curve, the integrated field is proportional to the current:

```{math}
k = \frac{(I - I_0) \, g \, x}{B\rho}
```

with `g` the `calibration_factor` (integrated field per unit of hardware), `I_0` the `calibration_offset` and `x` the `crosstalk`, a correction factor for the field of the neighbouring magnets (1 by default). For example, a horizontal corrector of SOLEIL:

```yaml
model:
  class: pyaml.magnet.linear_model.LinearMagnetModel
  calibration_factor: 0.0008143
  unit: rad
  hardware_unit: A
  powerconverter: ANS-C01/AE/S1-CH/currentPM
```

### Excitation Curves

At high current the iron of the magnet saturates, and the field is no longer proportional to the current. The model then uses a measured **excitation curve** given in `curve`, which pyAML interpolates linearly. For example, the quadrupoles of SOLEIL:

```yaml
- class: pyaml.magnet.quadrupole.Quadrupole
  name: Q1_001
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    curve:
      class: pyaml.magnet.csvcurve.CSVCurve
      file: curves/quad_short.csv
    unit: 1/m
    hardware_unit: A
    powerconverter: ANS-C01/AE/Q1/currentPM
```

A curve has two columns: the hardware value and the integrated field. `CSVCurve` reads it from a CSV file without header (the path is relative to the configuration file), and `InlineCurve` takes it directly in the configuration, in a `mat` field. The first lines of `quad_short.csv`:

```text
-249.342,-10.506736
-249.001,-10.4992368
-248.501,-10.4881663
```

The curve must be monotonic, so that it can be inverted to compute the current from the strength. With a curve, `calibration_factor`, `calibration_offset` and `crosstalk` are applied to the field column: the field becomes `F(I) * g * x + I_0`. This allows sharing one measured curve between magnets of the same type with different calibrations.

## Spline Model

`SplineMagnetModel` takes the same fields as the linear model, with a mandatory `curve`, but uses a smoothing spline through the points of the curve instead of a linear interpolation. The `alpha` field sets the smoothing: `alpha: 0` (the default) goes exactly through the points, a larger value smooths the measurement noise.

## Combined-Function Model

`LinearCFMagnetModel` converts the currents of the power supplies of a [combined-function magnet](magnets.md#combined-function-magnets) into the strengths of its multipoles. It has one excitation curve per multipole, and an optional `matrix` which gives how the power supplies feed the coils of each multipole:

1. The matrix converts the currents of the power supplies into one *pseudo-current* per multipole.
2. The curve of each multipole converts its pseudo-current into an integrated field, divided by the magnetic rigidity.

The matrix has one row per multipole and one column per power supply. When the number of power supplies is the number of multipoles and the matrix is the identity (the default), each power supply drives one multipole. For example, a sextupole of the ESRF with 4 multipoles driven by 5 power supplies (shortened):

```yaml
- class: pyaml.magnet.cfm_magnet.CombinedFunctionMagnet
  name: SH1A-C04
  mapping:
    - [B0, SH1A-C04-H]
    - [A0, SH1A-C04-V]
    - [A1, SH1A-C04-SQ]
    - [B2, SH1A-C04-S]
  model:
    class: pyaml.magnet.linear_cfm_model.LinearCFMagnetModel
    multipoles: [B0, A0, A1, B2]
    pseudo_factors: [1.0, -1.0, -1.0, -1.0]
    units: [rad, rad, m-1, m-2]
    hardware_units: [A, A, A, A, A]
    curves:
      - class: pyaml.magnet.csvcurve.CSVCurve
        file: sr/magnet_models/SHI_h_strength.csv
      # ... one curve per multipole
    matrix:
      class: pyaml.magnet.csvmatrix.CSVMatrix
      file: sr/magnet_models/SHI_matrix.csv
    powerconverters:
      - srmag/ps-corr-sh1/c04-a-ch1/current
      # ... 5 power supplies
```

with the 4 × 5 matrix `SHI_matrix.csv`:

```text
1,-0.0886,0.0493,0.0886,-0.0493
0,1,-1,1,-1
0,1,1,1,1
-0.35,-1.31,1,1.31,-1
```

`pseudo_factors` scale each pseudo-current, for example to change its sign. `CSVMatrix` reads the matrix from a CSV file, and `InlineMatrix` takes it in a `mat` field.

When the matrix is not the identity, one multipole depends on several power supplies, so the virtual magnets of the combined-function magnet have no `hardware` attribute: the currents are read and set on the combined-function magnet itself.

## Serialized Model

`LinearSerializedMagnetModel` is the model of [magnets in series](magnets.md#magnets-in-series). It has one `powerconverter`, shared by all the magnets, and one excitation curve per magnet in `curves`. A single curve is used for every magnet, for example the sextupole families of SOLEIL:

```yaml
model:
  class: pyaml.magnet.linear_serialized_model.LinearSerializedMagnetModel
  curves:
    class: pyaml.magnet.csvcurve.CSVCurve
    file: curves/sextupole.csv
  unit: 1/m**2
  hardware_unit: A
  powerconverter: ANS/AE/S1/currentPM
```

`calibration_factors`, `calibration_offsets` and `crosstalk` take one value per magnet, or a single value for all of them. Each magnet then has its own strength for a given current.

Since all the magnets share the current, a set of strengths cannot always be reached exactly. To set the strength of the family, pyAML computes the current which gives the requested mean strength. To set the strengths of all the magnets, it computes the current which best matches them, and logs a warning when they are not consistent. The current is limited to the range covered by all the curves.

## Custom Models

A facility can write its own model, for example to use a calibration format of an existing control system. A model is a class derived from `pyaml.magnet.model.MagnetModel` which implements the conversion between strengths and hardware values. See [Use a Custom Class](../how-to/configuration/create-configuration.md#use-your-own-classes).

## See Also

- [Magnets](magnets.md)
- [Units](units.md)
- Tutorial [Magnets and Magnet Models](../tutorials/functionality/03_magnets_and_models.rst)
- [Configure Magnets and Magnet Models](../how-to/configuration/configure-magnets.md)
