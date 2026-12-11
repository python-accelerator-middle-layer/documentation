# Magnets

pyAML has three kinds of magnets. They differ in how magnets of the lattice, multipoles and power supplies are connected:

- a **single-function magnet** drives one multipole of the lattice with one power supply,
- a **combined-function magnet** drives several multipoles of one magnet of the lattice with several power supplies,
- **magnets in series** (serialized magnets) are several magnets of the lattice driven by one power supply.

## Strength and Hardware

Every magnet has two attributes:

- `strength`: the value in physics units, as used by beam dynamics codes. It is the **integrated** strength of the multipole: the integrated gradient of a quadrupole in `1/m`, of a sextupole in `1/m**2`, or the kick of a corrector in `rad`.
- `hardware`: the value of the power supply, usually a current in `A`.

The conversion between the two is done by the [magnet model](magnet-models.md) of the magnet, which also knows the name of the power supply in the control system. The values are read and written in the same [units](units.md) in every control mode.

## Single-Function Magnets

A single-function magnet drives one multipole of one or several elements of the lattice. The class of the magnet sets the multipole, written with the `PolynomB` (normal) and `PolynomA` (skew) convention of pyAT:

| Class | Configuration class | Multipole |
| --- | --- | --- |
| `HCorrector` | `pyaml.magnet.hcorrector.HCorrector` | `B0`, horizontal kick |
| `VCorrector` | `pyaml.magnet.vcorrector.VCorrector` | `A0`, vertical kick |
| `Quadrupole` | `pyaml.magnet.quadrupole.Quadrupole` | `B1` |
| `SkewQuad` | `pyaml.magnet.skewquad.SkewQuad` | `A1` |
| `Sextupole` | `pyaml.magnet.sextupole.Sextupole` | `B2` |
| `SkewSext` | `pyaml.magnet.skewsext.SkewSext` | `A2` |
| `Octupole` | `pyaml.magnet.octupole.Octupole` | `B3` |
| `SkewOctu` | `pyaml.magnet.skewoctu.SkewOctu` | `A3` |

Correctors also have an `angle` attribute, the deflection angle in `rad` computed from the kick.

By default, a magnet drives the element of the lattice with the same name. The `lattice_names` field gives another element. This allows declaring the additional coils of a magnet as separate magnets. For example, a sextupole `SF_001` with a horizontal corrector coil and a skew quadrupole coil, each with its own power supply:

```yaml
- class: pyaml.magnet.sextupole.Sextupole
  name: SF_001
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    calibration_factor: 0.01
    unit: 1/m**2
    hardware_unit: A
    powerconverter: PS/SF_001/main
- class: pyaml.magnet.hcorrector.HCorrector
  name: SF_001_H
  lattice_names: list(SF_001)
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    calibration_factor: 0.0008
    unit: rad
    hardware_unit: A
    powerconverter: PS/SF_001/ch
- class: pyaml.magnet.skewquad.SkewQuad
  name: SF_001_QT
  lattice_names: list(SF_001)
  model:
    class: pyaml.magnet.linear_model.LinearMagnetModel
    calibration_factor: 0.009
    unit: 1/m
    hardware_unit: A
    powerconverter: PS/SF_001/qt
```

The three magnets act on the same lattice element, but each one has its own model and only knows its own power supply: setting the strength of `SF_001_H` changes one current, and only the `B0` multipole. This is correct as long as the coils are **independent**, that is when the current of one coil does not change the field of the others.

## Combined-Function Magnets

In practice the coils of a magnet can **interact**: they share the same iron, so the current of one coil can also produce a field of another multipole. The strength of each multipole then depends on several currents, and the conversion must be done for the whole magnet at once. This is the purpose of a **combined-function magnet** (`CombinedFunctionMagnet`).

Take the same sextupole, now with an interaction between its three coils. It is described by a matrix, which gives the weight of each current in each multipole:

| | Main current | Corrector current | Skew quadrupole current |
| --- | --- | --- | --- |
| `B2` (sextupole) | 1 | **0.5** | 0 |
| `B0` (horizontal kick) | **0.01** | 1 | **0.05** |
| `A1` (skew quadrupole) | 0 | **0.05** | 1 |

The diagonal is the normal effect of each coil, and the other values are the interactions. For example, 1 A in the corrector coil also gives the same sextupole field as 0.5 A in the main coil, and 1 A in the main coil also gives the same kick as 0.01 A in the corrector coil. With independent coils, the matrix would be the identity.

The three coils are declared as one magnet, with a model which includes this matrix:

```yaml
- class: pyaml.magnet.cfm_magnet.CombinedFunctionMagnet
  name: SF_001
  mapping:
    - [B2, SF_001.S]
    - [B0, SF_001.H]
    - [A1, SF_001.QT]
  model:
    class: pyaml.magnet.linear_cfm_model.LinearCFMagnetModel
    multipoles: [B2, B0, A1]
    units: [1/m**2, rad, 1/m]
    hardware_units: [A, A, A]
    curves:                         # one excitation curve per multipole
      - class: pyaml.magnet.inline_curve.InlineCurve
        mat: [[-200, -2.0], [200, 2.0]]
      - class: pyaml.magnet.inline_curve.InlineCurve
        mat: [[-20, -0.016], [20, 0.016]]
      - class: pyaml.magnet.inline_curve.InlineCurve
        mat: [[-20, -0.18], [20, 0.18]]
    matrix:
      class: pyaml.magnet.inline_matrix.InlineMatrix
      mat:
        - [1, 0.5, 0]
        - [0.01, 1, 0.05]
        - [0, 0.05, 1]
    powerconverters: [PS/SF_001/main, PS/SF_001/ch, PS/SF_001/qt]
```

The combined-function magnet drives the lattice element with its own name (here `SF_001`). For each entry of the `mapping`, pyAML creates a **virtual magnet**, a single-function magnet of the class given by the multipole (`Sextupole`, `HCorrector` and `SkewQuad` here) which acts on that multipole of the parent magnet. The names of the virtual magnets are free: they are not elements of the lattice.

The two are accessed differently:

```python
SR = accelerator.design

cfm = SR.combined_function_magnet.get("SF_001")
cfm.strength.get()     # strength of each multipole, in the order of the mapping
cfm.hardware.get()     # current of each power supply

hcor = SR.magnet.get("SF_001.H")
hcor.strength.set(1e-4)   # horizontal kick of SF_001
```

The virtual magnets are ordinary magnets: they can be used in [magnet arrays](arrays.md), for example in the array of horizontal correctors of an orbit correction, without the tool knowing that they belong to a combined-function magnet.

### Setting a Virtual Magnet

A virtual magnet has no power supply of its own. **Setting the strength of one virtual magnet uses the model of the parent magnet, and can change all its currents.** On a control system, pyAML:

1. reads the currents of all the power supplies and converts them into the strengths of all the multipoles,
2. replaces the strength of the requested multipole,
3. converts the strengths back into currents, by inverting the matrix,
4. writes the currents of all the power supplies.

For example, setting the virtual corrector `SF_001.H` from 0 to 0.1 mrad, at 1 GeV:

| | Before | After |
| --- | --- | --- |
| `B2` strength | 0.2115 1/m² | 0.2115 1/m² |
| `B0` strength | 0 | **0.1 mrad** |
| `A1` strength | 0 | 0 |
| Main current | 70.90 A | **70.69 A** |
| Corrector current | -0.71 A | **-0.29 A** |
| Skew quadrupole current | 0.036 A | **0.015 A** |

Only the requested strength changes, but the three currents do: the main current decreases to compensate the sextupole field added by the corrector coil, and the skew quadrupole current compensates its skew quadrupole field. Also note that the corrector current is not zero when the kick is zero, since it compensates the kick of the main coil.

With the single-function magnets of the previous section, only the corrector current would have changed, and the sextupole strength would have been wrong.

As a consequence:

- The virtual magnets have no `hardware` when the matrix is not the identity, since they do not correspond to one power supply: reading it raises an error. Use the `hardware` of the combined-function magnet.
- In the other direction, changing one current with the `hardware` of the combined-function magnet changes several strengths.

## Magnets in Series

Several magnets of the lattice can be powered in series by one power supply. In the SOLEIL storage ring, for example, each of the 12 sextupole families `S1` to `S12` is powered by a single power supply. Such magnets are declared as a `SerializedMagnets` family:

```yaml
- class: pyaml.magnet.serialized_magnet.SerializedMagnets
  name: S1
  function: B2
  elements: [S1_001, S1_002, S1_003, S1_004, S1_005, S1_006]
  model:
    class: pyaml.magnet.linear_serialized_model.LinearSerializedMagnetModel
    curves:
      class: pyaml.magnet.csvcurve.CSVCurve
      file: curves/sextupole.csv
    unit: 1/m**2
    hardware_unit: A
    powerconverter: ANS/AE/S1/currentPM
```

`function` gives the multipole of the magnets (`B2`, sextupoles, here). It can also be a list with one multipole per magnet, for a series mixing several types of magnets. pyAML creates one single-function magnet per element of the family, which acts on the lattice element of the same name.

The family has a **single degree of freedom**, the current of the power supply. Every read or write goes through it:

| Attribute | `get()` returns | `set(x)` |
| --- | --- | --- |
| `family.hardware` | the current `I` | sets `I = x` |
| `family.strength` | the mean strength of the magnets | sets the current that gives this mean strength |
| `family.magnets.strength` | the strength of each magnet | sets the current that best matches the requested strengths |
| `magnet.strength` (one member) | the strength of this magnet | sets the current that gives this strength, the other magnets follow |
| `magnet.hardware` (one member) | the current `I` | sets `I = x`, the other magnets follow |

```python
family = SR.serialized_magnet.get("S1")
family.hardware.get()            # current of the power supply
family.magnets.names()           # ['S1_001', 'S1_002', ...]
family.magnets.strength.get()    # strength of each magnet

SR.magnet.get("S1_002").strength.set(k)   # changes the current, so all the S1 magnets follow
```

A family mixing several types of magnets has no mean strength: its `strength` raises an error, and the strengths are read on `family.magnets`.

In an [array](arrays.md), the family counts as one element, since its magnets cannot be set independently.

## Which One to Use

| | Single-function | Combined-function | In series |
| --- | --- | --- | --- |
| Lattice elements | one (or several with `lattice_names`) | one | several |
| Multipoles | one | several | one per element |
| Power supplies | one | several | one |
| Accessor | `SR.magnet` | `SR.combined_function_magnet` (virtual magnets in `SR.magnet`) | `SR.serialized_magnet` (members in `SR.magnet`) |
| `strength.get()` | one value | one value per multipole | mean strength |

- Use **single-function magnets** whenever each power supply drives one multipole independently, including additional coils on another magnet.
- Use a **combined-function magnet** when the coils of one magnet interact, so that their currents must be converted together.
- Use **magnets in series** when one power supply drives several magnets.

## See Also

- [Magnet Models](magnet-models.md)
- Tutorial [Magnets and Magnet Models](../tutorials/functionality/03_magnets_and_models.rst)
- [Configure Magnets and Magnet Models](../how-to/configuration/configure-magnets.md)
