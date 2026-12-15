# Units

pyAML works with a fixed set of units, the same in every control mode. This page explains which units are used, how values are converted from the units of the control system, and how to work with explicit units in Python.

## pyAML Units

pyAML uses SI units, like the [pyAT](https://atcollab.github.io/at/p/index.html) simulator:

| Quantity | Unit |
| --- | --- |
| Positions (BPM position, offset, ...) | `m` |
| Angles (BPM tilt, ...) | `rad` |
| Frequencies (RF frequency, ...) | `Hz` |
| Voltages (RF voltage, ...) | `V` |
| Tunes | no unit |
| Beam energy | `eV` (the only exception to SI) |

The units of a magnet are given by its *magnet model* in the configuration:

- `strength` is in the `unit` of the model, for example `1/m` for a quadrupole or `1/m**2` for a sextupole,
- `hardware` is in the `hardware_unit` of the model, for example `A` for a power-supply current (`LinearMagnetModel`). The conversion between the two is described in [Magnet Models](magnet-models.md).

As a result, a value read in one control mode can be written in another one without any conversion, for example to copy the corrector settings of the machine into the simulator (see [Control Modes](control-modes.md)).

## Reading and Writing Values

`get()` returns plain floats (or numpy arrays for arrays) in pyAML units, and `set()` expects values in the same units. `unit()` gives the unit of an attribute:

```python
bpms = accelerator.design.diagnostic.bpm.get_array("BPM")
bpms.position.unit()   # 'm'
bpms.position.get()    # numpy array of shape (number of BPMs, 2), in m
```

## Control-System Units

The control system may use other units, for example BPM positions in `mm` or the RF frequency in `MHz`. The unit of each device is given by the `unit` field of its entry in the [catalog](catalog.md):

```yaml
- class: pyaml_cs_oa.static_catalog_entry.StaticCatalogEntry
  key: AN01-AR/DG-EPOS/BPM.01/x
  device:
    class: pyaml_cs_oa.tangoAtt.TangoAtt
    attribute: AN01-AR/DG-EPOS/BPM.01/x
    unit: mm
```

In the `live` mode, pyAML converts the values between the unit of the device and the pyAML unit of the attribute that uses it: here the horizontal position is read in `mm` from the control system and returned in `m`. `control_system_unit()` gives the unit used by the control system, next to `unit()`.

- The conversion is a multiplication by a constant factor. Units with an offset, such as `degC`, are not accepted.
- A device without unit is assumed to be already in the pyAML unit, and its values are passed unchanged.
- A unit that cannot be converted to the pyAML unit (for example `A` for a BPM position) raises an error when the configuration is loaded.

## Unit Strings

The units written in the configuration (magnet models, catalog entries) can be:

- any unit expression understood by [pint](https://pint.readthedocs.io): unit symbols or names with SI prefixes, combined with `*`, `/` and `**` or `^` for powers, for example `mm`, `MHz`, `kV`, `mrad`, `deg`, `1/m**2`, `T*m`,
- the accelerator notations `m-1`, `m-2` (negative exponents) and `T.m` (product),
- `""` or `none` when no unit is given,
- `1` or `dimensionless` for a dimensionless value.

`unit()` and `control_system_unit()` return the unit in a canonical form, so that two spellings of the same unit compare equal: `m-1`, `1/m` and `m^-1` are all reported as `1/m`.

## Tune Monitors Reading a Frequency

Some tune monitors give the betatron frequency instead of the tune. If the tune device is declared in a frequency unit (`Hz`, `kHz`, ...), pyAML converts the frequency to the fractional tune with the revolution frequency `f_rev = f_RF / h`, where the RF frequency `f_RF` is read on every call from the RF plant of the monitor and `h` is the harmonic number of the accelerator. The RF plant is given by `rf_plant_name`, which is then required:

```yaml
- class: pyaml.diagnostics.tune_monitor.BetatronTuneMonitor
  name: BETATRON_TUNE
  tune_h: DEVICE/HORIZONTAL_TUNE
  tune_v: DEVICE/VERTICAL_TUNE
  rf_plant_name: RF
  tune_above_half: [false, false]
```

A frequency only gives the fractional tune `q` up to the ambiguity between `q` and `1 - q`, since the betatron sidebands are at `(n ± q) f_rev`. pyAML returns the value between 0 and 0.5. Set `tune_above_half` to `true` for a plane whose fractional tune is above the half-integer to get `1 - q` instead.

## pint Quantities

Units are handled internally with [pint](https://pint.readthedocs.io). `set()` also accepts a `pint.Quantity`, which is converted to the unit of the attribute, and `get(quantity=True)` returns a `pint.Quantity` instead of a float:

```python
import pint

rf = accelerator.design.rf.get("RF")
rf.frequency.set(pint.Quantity(351.3, "MHz"))   # written as 351.3e6 Hz
rf.frequency.get(quantity=True).to("MHz")       # 351.3 MHz
```

A quantity in a unit that cannot be converted to the unit of the attribute raises an error and nothing is written.
